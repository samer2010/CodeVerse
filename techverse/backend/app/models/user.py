from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float, Text, JSON, Enum, DECIMAL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy import ForeignKey
from datetime import datetime
import enum
from typing import Optional, List, Dict, Any

Base = declarative_base()

# Enums for user types and levels
class UserLevel(enum.Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    MASTER = "master"

class UserRole(enum.Enum):
    STUDENT = "student"
    DEVELOPER = "developer"
    INSTRUCTOR = "instructor"
    MENTOR = "mentor"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class UserStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

class VerificationStatus(enum.Enum):
    UNVERIFIED = "unverified"
    EMAIL_VERIFIED = "email_verified"
    PHONE_VERIFIED = "phone_verified"
    ID_VERIFIED = "id_verified"
    FULLY_VERIFIED = "fully_verified"

class User(Base):
    __tablename__ = "users"

    # Basic Information
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    bio = Column(Text)
    avatar_url = Column(String(255))
    cover_url = Column(String(255))
    
    # Contact Information
    phone = Column(String(20), unique=True, index=True)
    phone_verified = Column(Boolean, default=False)
    location = Column(String(100))
    timezone = Column(String(50), default="UTC")
    language = Column(String(10), default="ar")  # Default Arabic
    
    # Social Profiles
    website = Column(String(255))
    github_url = Column(String(255))
    linkedin_url = Column(String(255))
    twitter_url = Column(String(255))
    portfolio_url = Column(String(255))
    
    # Skills & Expertise
    skills = Column(JSON)  # {"Python": "expert", "React": "advanced", ...}
    expertise_areas = Column(JSON)  # ["Web Development", "AI/ML", "Cybersecurity"]
    certifications = Column(JSON)  # List of certifications
    
    # Financial Information
    balance = Column(DECIMAL(20, 8), default=0.00000000)  # For cryptocurrency support
    fiat_balance = Column(DECIMAL(15, 2), default=0.00)   # For fiat currency
    techcoin_balance = Column(DECIMAL(20, 8), default=0.00000000)  # TechCoin balance
    
    # Stats & Progress
    level = Column(Enum(UserLevel), default=UserLevel.BEGINNER)
    points = Column(Integer, default=0)
    xp = Column(Integer, default=0)
    rank = Column(Integer, default=0)
    completion_rate = Column(Float, default=0.0)
    
    # Roles & Permissions
    role = Column(Enum(UserRole), default=UserRole.STUDENT)
    status = Column(Enum(UserStatus), default=UserStatus.ACTIVE)
    verification_status = Column(Enum(VerificationStatus), default=VerificationStatus.UNVERIFIED)
    is_instructor = Column(Boolean, default=False)
    is_mentor = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    is_moderator = Column(Boolean, default=False)
    
    # Security & Preferences
    two_factor_enabled = Column(Boolean, default=False)
    two_factor_secret = Column(String(100))
    last_login = Column(DateTime)
    login_count = Column(Integer, default=0)
    failed_login_attempts = Column(Integer, default=0)
    preferences = Column(JSON)  # User preferences
    
    # Blockchain & Web3
    wallet_address = Column(String(255), unique=True, index=True)
    wallet_connected = Column(Boolean, default=False)
    nft_tokens = Column(JSON)  # NFT tokens owned
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_activity = Column(DateTime, default=datetime.utcnow)
    email_verified_at = Column(DateTime)
    phone_verified_at = Column(DateTime)
    
    # Relationships
    courses = relationship("Course", back_populates="instructor")
    enrolled_courses = relationship("CourseEnrollment", back_populates="user")
    projects = relationship("Project", back_populates="owner")
    marketplace_items = relationship("MarketplaceItem", back_populates="seller")
    transactions = relationship("Transaction", back_populates="user")
    chat_sessions = relationship("AIChat", back_populates="user")
    messages = relationship("ChatMessage", back_populates="user")
    ratings = relationship("Rating", back_populates="user")
    bug_reports = relationship("BugReport", back_populates="reporter")
    partners = relationship("Partnership", back_populates="user")
    
    # Indexes
    __table_args__ = (
        Index('ix_users_email_verified', 'email_verified_at'),
        Index('ix_users_phone_verified', 'phone_verified_at'),
        Index('ix_users_status', 'status'),
        Index('ix_users_level', 'level'),
        Index('ix_users_created_at', 'created_at'),
    )

class UserProfile(Base):
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Professional Information
    title = Column(String(100))
    company = Column(String(100))
    experience_years = Column(Integer, default=0)
    education = Column(JSON)  # List of education history
    work_experience = Column(JSON)  # List of work experience
    
    # Social Metrics
    followers_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    post_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    
    # Achievement System
    badges = Column(JSON)  # List of earned badges
    achievements = Column(JSON)  # List of achievements
    streak_days = Column(Integer, default=0)
    last_streak_date = Column(DateTime)
    
    # Analytics
    profile_views = Column(Integer, default=0)
    search_appearances = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0.0)
    
    # Verification Documents
    id_document_url = Column(String(255))
    address_document_url = Column(String(255))
    verification_notes = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User", back_populates="profile")

class UserPreference(Base):
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Notification Preferences
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=True)
    sms_notifications = Column(Boolean, default=False)
    marketing_emails = Column(Boolean, default=False)
    
    # Privacy Settings
    profile_visibility = Column(String(20), default="public")  # public, private, friends
    show_online_status = Column(Boolean, default=True)
    show_activity_status = Column(Boolean, default=True)
    allow_messages = Column(String(20), default="everyone")  # everyone, friends, none
    
    # Content Preferences
    theme = Column(String(20), default="dark")
    language = Column(String(10), default="ar")
    content_language = Column(String(10), default="all")  # all, arabic, english
    auto_play_videos = Column(Boolean, default=False)
    download_quality = Column(String(10), default="hd")  # sd, hd, ultra_hd
    
    # Learning Preferences
    learning_style = Column(String(20), default="visual")  # visual, auditory, kinesthetic
    difficulty_level = Column(String(20), default="adaptive")  # beginner, intermediate, advanced, adaptive
    daily_goal_minutes = Column(Integer, default=30)
    
    # Marketplace Preferences
    preferred_currency = Column(String(10), default="USD")
    crypto_preferences = Column(JSON)  # Preferred cryptocurrencies
    tax_settings = Column(JSON)  # Tax information
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    user = relationship("User")

class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    session_id = Column(String(100), unique=True, nullable=False)
    device_type = Column(String(50))  # web, mobile, tablet
    device_info = Column(JSON)  # Browser, OS, etc.
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    location = Column(JSON)  # Geo location data
    
    # Session details
    access_token = Column(String(500))
    refresh_token = Column(String(500))
    token_expires = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Security
    last_activity = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    
    # Relationship
    user = relationship("User")

class UserActivity(Base):
    __tablename__ = "user_activities"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    activity_type = Column(String(50), nullable=False)  # login, logout, course_view, purchase, etc.
    activity_data = Column(JSON)  # Additional activity data
    ip_address = Column(String(45))
    user_agent = Column(String(255))
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    user = relationship("User")

# Add relationships to User model
User.profile = relationship("UserProfile", back_populates="user", uselist=False)
User.preferences = relationship("UserPreference", back_populates="user", uselist=False)
User.sessions = relationship("UserSession", back_populates="user")
User.activities = relationship("UserActivity", back_populates="user")

# Helper methods
def get_default_preferences():
    return {
        "theme": "dark",
        "language": "ar",
        "notifications": {
            "email": True,
            "push": True,
            "sms": False
        },
        "privacy": {
            "profile_visibility": "public",
            "show_online_status": True
        }
    }

def get_default_skills():
    return {}

def calculate_user_level(xp: int) -> UserLevel:
    if xp >= 10000:
        return UserLevel.MASTER
    elif xp >= 5000:
        return UserLevel.EXPERT
    elif xp >= 2000:
        return UserLevel.ADVANCED
    elif xp >= 500:
        return UserLevel.INTERMEDIATE
    else:
        return UserLevel.BEGINNER