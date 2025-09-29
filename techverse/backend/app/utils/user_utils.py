from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import logging
from decimal import Decimal

from app.models.user import User, UserProfile, UserActivity
from app.models.course import CourseEnrollment
from app.models.marketplace import MarketplaceItem, Transaction
from app.models.project import Project
from app.models.rating import Rating

logger = logging.getLogger(__name__)

class UserStatistics:
    """Utility class for user statistics and analytics"""
    
    @staticmethod
    def calculate_user_stats(user_id: int, db: Session) -> Dict[str, Any]:
        """Calculate comprehensive user statistics"""
        try:
            # Course statistics
            total_courses = db.query(CourseEnrollment).filter(
                CourseEnrollment.user_id == user_id
            ).count()
            
            completed_courses = db.query(CourseEnrollment).filter(
                and_(
                    CourseEnrollment.user_id == user_id,
                    CourseEnrollment.progress == 100
                )
            ).count()
            
            # Marketplace statistics
            marketplace_sales = db.query(MarketplaceItem).filter(
                and_(
                    MarketplaceItem.seller_id == user_id,
                    MarketplaceItem.is_sold == True
                )
            ).count()
            
            total_earnings = db.query(func.sum(Transaction.amount)).filter(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.type == 'income'
                )
            ).scalar() or Decimal('0.00')
            
            total_spent = db.query(func.sum(Transaction.amount)).filter(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.type == 'expense'
                )
            ).scalar() or Decimal('0.00')
            
            # Project statistics
            total_projects = db.query(Project).filter(
                Project.owner_id == user_id
            ).count()
            
            # Rating statistics
            rating_stats = db.query(
                func.avg(Rating.score).label('average_rating'),
                func.count(Rating.id).label('total_reviews')
            ).filter(Rating.rated_user_id == user_id).first()
            
            # Social statistics
            user_profile = db.query(UserProfile).filter(
                UserProfile.user_id == user_id
            ).first()
            
            followers_count = user_profile.followers_count if user_profile else 0
            following_count = user_profile.following_count if user_profile else 0
            
            # Activity statistics (last 30 days)
            thirty_days_ago = datetime.utcnow() - timedelta(days=30)
            recent_activities = db.query(UserActivity).filter(
                and_(
                    UserActivity.user_id == user_id,
                    UserActivity.created_at >= thirty_days_ago
                )
            ).count()
            
            return {
                "user_id": user_id,
                "total_courses": total_courses,
                "completed_courses": completed_courses,
                "total_projects": total_projects,
                "marketplace_sales": marketplace_sales,
                "total_earnings": float(total_earnings),
                "total_spent": float(total_spent),
                "average_rating": float(rating_stats.average_rating) if rating_stats.average_rating else 0.0,
                "total_reviews": rating_stats.total_reviews or 0,
                "followers_count": followers_count,
                "following_count": following_count,
                "recent_activities": recent_activities,
                "completion_rate": (completed_courses / total_courses * 100) if total_courses > 0 else 0.0
            }
            
        except Exception as e:
            logger.error(f"Error calculating user stats for user {user_id}: {e}")
            return {
                "user_id": user_id,
                "error": "Failed to calculate statistics"
            }
    
    @staticmethod
    def get_user_achievements(user_id: int, db: Session) -> List[Dict[str, Any]]:
        """Get user achievements and badges"""
        # This would be implemented based on your achievement system
        # For now, return mock data
        achievements = [
            {
                "id": 1,
                "name": "First Course Completed",
                "description": "Successfully completed your first course",
                "icon_url": "/achievements/first-course.png",
                "earned_at": "2024-01-15T10:30:00Z",
                "progress": 100.0
            },
            {
                "id": 2,
                "name": "Marketplace Seller",
                "description": "Sold your first item in the marketplace",
                "icon_url": "/achievements/marketplace-seller.png",
                "earned_at": "2024-02-01T14:20:00Z",
                "progress": 100.0
            },
            {
                "id": 3,
                "name": "Learning Streak",
                "description": "7 consecutive days of learning",
                "icon_url": "/achievements/learning-streak.png",
                "earned_at": None,
                "progress": 57.1,  # 4 out of 7 days
                "total_required": 7
            }
        ]
        return achievements
    
    @staticmethod
    def get_top_users(limit: int = 10, db: Session = None) -> List[Dict[str, Any]]:
        """Get top users by points"""
        if not db:
            return []
        
        top_users = db.query(User).filter(
            User.status == 'active'
        ).order_by(
            desc(User.points),
            desc(User.xp)
        ).limit(limit).all()
        
        return [
            {
                "user_id": user.id,
                "username": user.username,
                "points": user.points,
                "xp": user.xp,
                "level": user.level.value,
                "avatar_url": user.avatar_url
            }
            for user in top_users
        ]
    
    @staticmethod
    def get_user_ranking(user_id: int, db: Session) -> int:
        """Get user's global ranking by points"""
        # This is a simplified implementation
        # In production, you might want to use Redis sorted sets for ranking
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return 0
        
        # Count users with more points
        users_ahead = db.query(User).filter(
            and_(
                User.status == 'active',
                User.points > user.points
            )
        ).count()
        
        return users_ahead + 1
    
    @staticmethod
    def get_user_progress(user_id: int, db: Session) -> Dict[str, Any]:
        """Get user learning progress and activity metrics"""
        # Last 7 days activity
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        
        daily_activity = db.query(
            func.date(UserActivity.created_at).label('date'),
            func.count(UserActivity.id).label('activity_count')
        ).filter(
            and_(
                UserActivity.user_id == user_id,
                UserActivity.created_at >= seven_days_ago
            )
        ).group_by(func.date(UserActivity.created_at)).all()
        
        # Course progress
        course_progress = db.query(
            CourseEnrollment.course_id,
            CourseEnrollment.progress
        ).filter(
            CourseEnrollment.user_id == user_id
        ).all()
        
        # Skill development
        user = db.query(User).filter(User.id == user_id).first()
        skills = user.skills or {}
        
        return {
            "daily_activity": [
                {"date": str(day.date), "count": day.activity_count}
                for day in daily_activity
            ],
            "course_progress": [
                {"course_id": progress.course_id, "progress": progress.progress}
                for progress in course_progress
            ],
            "skills": skills,
            "current_streak": 4,  # Example value
            "longest_streak": 12  # Example value
        }
    
    @staticmethod
    def update_user_level(user_id: int, xp_gained: int, db: Session):
        """Update user level based on XP gained"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return
        
        user.xp += xp_gained
        user.points += xp_gained // 10  # Convert XP to points
        
        # Calculate new level
        from app.models.user import UserLevel
        if user.xp >= 10000:
            user.level = UserLevel.MASTER
        elif user.xp >= 5000:
            user.level = UserLevel.EXPERT
        elif user.xp >= 2000:
            user.level = UserLevel.ADVANCED
        elif user.xp >= 500:
            user.level = UserLevel.INTERMEDIATE
        else:
            user.level = UserLevel.BEGINNER
        
        db.commit()

class UserValidation:
    """Utility class for user validation and verification"""
    
    @staticmethod
    def validate_username(username: str, db: Session, current_user_id: int = None) -> Dict[str, Any]:
        """Validate username availability and format"""
        errors = []
        
        # Check length
        if len(username) < 3:
            errors.append("Username must be at least 3 characters long")
        if len(username) > 50:
            errors.append("Username must be less than 50 characters long")
        
        # Check format
        if not username.replace('_', '').isalnum():
            errors.append("Username can only contain letters, numbers, and underscores")
        
        if not username[0].isalpha():
            errors.append("Username must start with a letter")
        
        # Check availability (excluding current user)
        query = db.query(User).filter(User.username == username)
        if current_user_id:
            query = query.filter(User.id != current_user_id)
        
        existing_user = query.first()
        if existing_user:
            errors.append("Username is already taken")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "suggestions": UserValidation.generate_username_suggestions(username) if errors else []
        }
    
    @staticmethod
    def validate_email(email: str, db: Session, current_user_id: int = None) -> Dict[str, Any]:
        """Validate email format and availability"""
        errors = []
        
        # Basic email format validation
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            errors.append("Invalid email format")
        
        # Check availability (excluding current user)
        query = db.query(User).filter(User.email == email)
        if current_user_id:
            query = query.filter(User.id != current_user_id)
        
        existing_user = query.first()
        if existing_user:
            errors.append("Email is already registered")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    @staticmethod
    def validate_phone(phone: str, db: Session, current_user_id: int = None) -> Dict[str, Any]:
        """Validate phone number format and availability"""
        errors = []
        
        # Basic phone validation
        import re
        phone_pattern = r'^\+?[1-9]\d{1,14}$'
        if not re.match(phone_pattern, phone):
            errors.append("Invalid phone number format")
        
        # Check availability (excluding current user)
        query = db.query(User).filter(User.phone == phone)
        if current_user_id:
            query = query.filter(User.id != current_user_id)
        
        existing_user = query.first()
        if existing_user:
            errors.append("Phone number is already registered")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    @staticmethod
    def generate_username_suggestions(base_username: str) -> List[str]:
        """Generate username suggestions when requested username is taken"""
        suggestions = []
        
        # Add numbers
        for i in range(1, 10):
            suggestions.append(f"{base_username}{i}")
            suggestions.append(f"{base_username}_{i}")
        
        # Add common suffixes
        suffixes = ['official', 'real', 'true', 'pro', 'dev', 'ai', 'tech']
        for suffix in suffixes:
            suggestions.append(f"{base_username}_{suffix}")
            suggestions.append(f"{suffix}_{base_username}")
        
        return suggestions[:8]  # Return top 8 suggestions
    
    @staticmethod
    def verify_user_identity(user_id: int, verification_data: Dict[str, Any], db: Session) -> bool:
        """Verify user identity for KYC/AML compliance"""
        # This would integrate with identity verification services
        # For now, return mock verification
        return True
    
    @staticmethod
    def check_user_restrictions(user_id: int, db: Session) -> Dict[str, bool]:
        """Check if user has any restrictions"""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"restricted": True, "reasons": ["User not found"]}
        
        restrictions = {
            "can_post": user.status == 'active',
            "can_comment": user.status == 'active',
            "can_message": user.status == 'active',
            "can_purchase": user.status == 'active' and user.verification_status in ['email_verified', 'fully_verified'],
            "can_sell": user.status == 'active' and user.verification_status == 'fully_verified',
            "can_withdraw": user.status == 'active' and user.verification_status == 'fully_verified'
        }
        
        reasons = []
        if user.status != 'active':
            reasons.append("Account is not active")
        if user.verification_status.value < VerificationStatus.EMAIL_VERIFIED.value:
            reasons.append("Email not verified")
        if user.verification_status.value < VerificationStatus.FULLY_VERIFIED.value:
            reasons.append("Identity not fully verified")
        
        return {
            "restricted": not all(restrictions.values()),
            "restrictions": restrictions,
            "reasons": reasons
        }

# Utility functions for user management
def get_user_by_id(user_id: int, db: Session) -> Optional[User]:
    """Get user by ID with error handling"""
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_username(username: str, db: Session) -> Optional[User]:
    """Get user by username with error handling"""
    return db.query(User).filter(User.username == username).first()

def get_user_by_email(email: str, db: Session) -> Optional[User]:
    """Get user by email with error handling"""
    return db.query(User).filter(User.email == email).first()

def search_users_by_skill(skill: str, min_proficiency: str = None, db: Session = None) -> List[User]:
    """Search users by skill and optional proficiency level"""
    if not db:
        return []
    
    query = db.query(User).filter(
        User.skills.like(f'%"{skill}"%')
    )
    
    if min_proficiency:
        # This is a simplified implementation
        # In production, you'd need a more sophisticated approach
        query = query.filter(
            User.skills.like(f'%"{skill}": "{min_proficiency}"%')
        )
    
    return query.limit(50).all()

def get_users_by_ids(user_ids: List[int], db: Session) -> List[User]:
    """Get multiple users by their IDs"""
    if not user_ids:
        return []
    
    return db.query(User).filter(User.id.in_(user_ids)).all()

def update_user_last_activity(user_id: int, db: Session):
    """Update user's last activity timestamp"""
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.last_activity = datetime.utcnow()
        db.commit()