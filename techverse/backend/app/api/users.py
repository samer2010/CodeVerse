from fastapi import APIRouter, HTTPException, Depends, status, UploadFile, File, Query, BackgroundTasks
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import shutil
import os
from datetime import datetime
from decimal import Decimal
import logging

from app.core.database import get_db
from app.models.user import User, UserProfile, UserPreference, UserActivity
from app.schemas.user import (
    UserResponse, UserUpdate, SkillUpdate, UserPublicProfile,
    UserStatsResponse, UserSearchResponse, PasswordChangeRequest,
    UserPreferences, UserAchievement, UserRanking
)
from app.utils.security import get_current_user, get_password_hash, verify_password, require_permission
from app.utils.user_utils import UserStatistics, UserValidation
from app.core.config import settings
from app.core.redis import get_redis

logger = logging.getLogger(__name__)

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token")

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user's full profile"""
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    return UserResponse.from_orm(current_user)

@router.get("/users/{user_id}", response_model=UserPublicProfile)
async def get_user_public_profile(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get public profile of a user"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Log profile view activity
    activity = UserActivity(
        user_id=user_id,
        activity_type="profile_view",
        activity_data={"viewer_id": "anonymous"}  # Would be current user ID if authenticated
    )
    db.add(activity)
    db.commit()
    
    return UserPublicProfile.from_orm(user)

@router.put("/users/profile", response_model=UserResponse)
async def update_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update user profile information"""
    # Update user fields
    update_data = user_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="profile_update",
        activity_data={"fields_updated": list(update_data.keys())}
    )
    db.add(activity)
    db.commit()
    
    return UserResponse.from_orm(current_user)

@router.put("/users/skills", response_model=UserResponse)
async def update_user_skills(
    skills_data: SkillUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update user skills"""
    current_user.skills = skills_data.skills
    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="skills_update",
        activity_data={"skills_count": len(skills_data.skills)}
    )
    db.add(activity)
    db.commit()
    
    return UserResponse.from_orm(current_user)

@router.post("/users/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload user avatar"""
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/gif", "image/webp"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only JPEG, PNG, GIF, and WebP images are allowed"
        )
    
    # Validate file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > settings.MAX_AVATAR_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds {settings.MAX_AVATAR_SIZE // 1024 // 1024}MB limit"
        )
    
    # Generate unique filename
    file_extension = file.filename.split('.')[-1]
    filename = f"avatar_{current_user.id}_{int(datetime.utcnow().timestamp())}.{file_extension}"
    file_path = os.path.join(settings.UPLOAD_DIR, "avatars", filename)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Update user avatar URL
    current_user.avatar_url = f"/uploads/avatars/{filename}"
    current_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(current_user)
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="avatar_upload",
        activity_data={"filename": filename}
    )
    db.add(activity)
    db.commit()
    
    return {"avatar_url": current_user.avatar_url}

@router.get("/users/stats", response_model=UserStatsResponse)
async def get_user_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user statistics and achievements"""
    stats = UserStatistics.calculate_user_stats(current_user.id, db)
    return stats

@router.get("/users/search", response_model=UserSearchResponse)
async def search_users(
    query: str = Query(..., min_length=2, description="Search query"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """Search users by username, name, or skills"""
    search_query = f"%{query}%"
    
    # Search in username, full_name, and skills
    users_query = db.query(User).filter(
        (User.username.ilike(search_query)) |
        (User.full_name.ilike(search_query)) |
        (User.skills.ilike(search_query))
    ).filter(User.status == "active")
    
    total_count = users_query.count()
    users = users_query.offset((page - 1) * per_page).limit(per_page).all()
    
    total_pages = (total_count + per_page - 1) // per_page
    
    return UserSearchResponse(
        users=[UserPublicProfile.from_orm(user) for user in users],
        total_count=total_count,
        page=page,
        per_page=per_page,
        total_pages=total_pages
    )

@router.post("/users/change-password")
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Change user password"""
    # Verify current password
    if not verify_password(password_data.current_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )
    
    # Update password
    current_user.password_hash = get_password_hash(password_data.new_password)
    current_user.updated_at = datetime.utcnow()
    db.commit()
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="password_change"
    )
    db.add(activity)
    db.commit()
    
    return {"message": "Password changed successfully"}

@router.get("/users/ranking")
async def get_user_ranking(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get user ranking by points"""
    users = db.query(User).filter(
        User.status == "active"
    ).order_by(
        User.points.desc(),
        User.created_at.asc()
    )
    
    total_count = users.count()
    users = users.offset((page - 1) * per_page).limit(per_page).all()
    
    # Calculate ranks
    ranked_users = []
    for index, user in enumerate(users, start=(page - 1) * per_page + 1):
        ranked_users.append(UserRanking(
            user_id=user.id,
            username=user.username,
            points=user.points,
            level=user.level,
            rank=index,
            avatar_url=user.avatar_url
        ))
    
    return {
        "users": ranked_users,
        "total_count": total_count,
        "page": page,
        "per_page": per_page,
        "total_pages": (total_count + per_page - 1) // per_page
    }

@router.get("/users/{user_id}/achievements")
async def get_user_achievements(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user achievements"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    achievements = UserStatistics.get_user_achievements(user_id, db)
    return {"achievements": achievements}

@router.get("/users/top")
async def get_top_users(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get top users by points"""
    top_users = UserStatistics.get_top_users(limit, db)
    return {"users": top_users}

@router.get("/users/{user_id}/rank")
async def get_user_rank(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user global rank"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    rank = UserStatistics.get_user_ranking(user_id, db)
    return {"rank": rank}

@router.get("/users/{user_id}/progress")
async def get_user_progress(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get user learning and activity progress"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    progress = UserStatistics.get_user_progress(user_id, db)
    return progress

@router.get("/users/preferences", response_model=UserPreferences)
async def get_user_preferences(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get user preferences"""
    preferences = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not preferences:
        # Create default preferences if not exists
        preferences = UserPreference(
            user_id=current_user.id,
            **get_default_preferences()
        )
        db.add(preferences)
        db.commit()
        db.refresh(preferences)
    
    return UserPreferences.from_orm(preferences)

@router.put("/users/preferences", response_model=UserPreferences)
async def update_user_preferences(
    preferences_data: UserPreferences,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update user preferences"""
    preferences = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    
    if not preferences:
        preferences = UserPreference(user_id=current_user.id)
        db.add(preferences)
    
    update_data = preferences_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(preferences, field, value)
    
    db.commit()
    db.refresh(preferences)
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="preferences_update",
        activity_data={"fields_updated": list(update_data.keys())}
    )
    db.add(activity)
    db.commit()
    
    return UserPreferences.from_orm(preferences)

@router.delete("/users/account")
async def delete_account(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete user account (soft delete)"""
    current_user.status = "inactive"
    current_user.email = f"deleted_{current_user.id}_{int(datetime.utcnow().timestamp())}@deleted.com"
    current_user.username = f"deleted_user_{current_user.id}"
    current_user.phone = None
    current_user.updated_at = datetime.utcnow()
    
    db.commit()
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="account_deletion"
    )
    db.add(activity)
    db.commit()
    
    return {"message": "Account deleted successfully"}

@router.post("/users/{user_id}/follow")
async def follow_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Follow another user"""
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot follow yourself"
        )
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user or not target_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Implement follow logic (using Redis for performance)
    redis_client = await get_redis()
    follow_key = f"user:{current_user.id}:following"
    follower_key = f"user:{user_id}:followers"
    
    # Check if already following
    if await redis_client.sismember(follow_key, user_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already following this user"
        )
    
    # Add to following/followers sets
    await redis_client.sadd(follow_key, user_id)
    await redis_client.sadd(follower_key, current_user.id)
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="follow",
        activity_data={"target_user_id": user_id}
    )
    db.add(activity)
    
    target_activity = UserActivity(
        user_id=user_id,
        activity_type="followed",
        activity_data={"follower_id": current_user.id}
    )
    db.add(target_activity)
    
    db.commit()
    
    return {"message": f"Started following user {target_user.username}"}

@router.post("/users/{user_id}/unfollow")
async def unfollow_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Unfollow another user"""
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Implement unfollow logic
    redis_client = await get_redis()
    follow_key = f"user:{current_user.id}:following"
    follower_key = f"user:{user_id}:followers"
    
    # Remove from following/followers sets
    await redis_client.srem(follow_key, user_id)
    await redis_client.srem(follower_key, current_user.id)
    
    # Log activity
    activity = UserActivity(
        user_id=current_user.id,
        activity_type="unfollow",
        activity_data={"target_user_id": user_id}
    )
    db.add(activity)
    db.commit()
    
    return {"message": f"Stopped following user {target_user.username}"}

# Helper functions
def get_default_preferences() -> Dict[str, Any]:
    return {
        "email_notifications": True,
        "push_notifications": True,
        "sms_notifications": False,
        "marketing_emails": False,
        "profile_visibility": "public",
        "show_online_status": True,
        "show_activity_status": True,
        "allow_messages": "everyone",
        "theme": "dark",
        "language": "ar",
        "content_language": "all",
        "auto_play_videos": False,
        "download_quality": "hd",
        "learning_style": "visual",
        "difficulty_level": "adaptive",
        "daily_goal_minutes": 30,
        "preferred_currency": "USD",
        "crypto_preferences": {},
        "tax_settings": {}
    }