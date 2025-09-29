import os
from dotenv import load_dotenv
from pydantic import BaseSettings, Field, validator, AnyUrl
from typing import List, Optional, Dict, Any
import redis.asyncio as redis
from enum import Enum

load_dotenv()

class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

class DatabaseType(str, Enum):
    MYSQL = "mysql"
    POSTGRESQL = "postgresql"
    MONGODB = "mongodb"

class Settings(BaseSettings):
    # Application
    ENVIRONMENT: Environment = Field(Environment.DEVELOPMENT, env="ENVIRONMENT")
    DEBUG: bool = Field(False, env="DEBUG")
    APP_NAME: str = Field("TechVerse", env="APP_NAME")
    APP_VERSION: str = Field("1.0.0", env="APP_VERSION")
    DOMAIN: str = Field("localhost", env="DOMAIN")
    PORT: int = Field(8000, env="PORT")
    FRONTEND_URL: str = Field("http://localhost:3000", env="FRONTEND_URL")
    API_URL: str = Field("http://localhost:8000", env="API_URL")
    
    # Database - MySQL (Primary)
    MYSQL_HOST: str = Field("localhost", env="MYSQL_HOST")
    MYSQL_PORT: int = Field(3306, env="MYSQL_PORT")
    MYSQL_DATABASE: str = Field("techverse_db", env="MYSQL_DATABASE")
    MYSQL_USER: str = Field("techverse_user", env="MYSQL_USER")
    MYSQL_PASSWORD: str = Field("TechVerseSecure2024!", env="MYSQL_PASSWORD")
    
    # Database - PostgreSQL (Analytics)
    POSTGRES_HOST: str = Field("localhost", env="POSTGRES_HOST")
    POSTGRES_PORT: int = Field(5432, env="POSTGRES_PORT")
    POSTGRES_DB: str = Field("techverse_analytics", env="POSTGRES_DB")
    POSTGRES_USER: str = Field("techverse_user", env="POSTGRES_USER")
    POSTGRES_PASSWORD: str = Field("TechVerseSecure2024!", env="POSTGRES_PASSWORD")
    
    # Database - MongoDB (Chat & Media)
    MONGO_HOST: str = Field("localhost", env="MONGO_HOST")
    MONGO_PORT: int = Field(27017, env="MONGO_PORT")
    MONGO_DATABASE: str = Field("techverse_chat", env="MONGO_DATABASE")
    MONGO_USER: str = Field("techverse_user", env="MONGO_USER")
    MONGO_PASSWORD: str = Field("MongoSecure2024!", env="MONGO_PASSWORD")
    
    # Redis
    REDIS_HOST: str = Field("localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(6379, env="REDIS_PORT")
    REDIS_PASSWORD: Optional[str] = Field(None, env="REDIS_PASSWORD")
    REDIS_DB: int = Field(0, env="REDIS_DB")
    
    # Security
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALGORITHM: str = Field("HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(1440, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(30, env="REFRESH_TOKEN_EXPIRE_DAYS")
    BCRYPT_ROUNDS: int = Field(12, env="BCRYPT_ROUNDS")
    JWT_SECRET: str = Field(..., env="JWT_SECRET")
    
    # Email
    SMTP_HOST: Optional[str] = Field(None, env="SMTP_HOST")
    SMTP_PORT: Optional[int] = Field(None, env="SMTP_PORT")
    SMTP_USER: Optional[str] = Field(None, env="SMTP_USER")
    SMTP_PASSWORD: Optional[str] = Field(None, env="SMTP_PASSWORD")
    EMAIL_FROM: Optional[str] = Field(None, env="EMAIL_FROM")
    EMAIL_VERIFICATION_ENABLED: bool = Field(True, env="EMAIL_VERIFICATION_ENABLED")
    
    # Payment & Blockchain
    STRIPE_SECRET_KEY: Optional[str] = Field(None, env="STRIPE_SECRET_KEY")
    STRIPE_PUBLISHABLE_KEY: Optional[str] = Field(None, env="STRIPE_PUBLISHABLE_KEY")
    STRIPE_WEBHOOK_SECRET: Optional[str] = Field(None, env="STRIPE_WEBHOOK_SECRET")
    
    BLOCKCHAIN_NETWORK: str = Field("goerli", env="BLOCKCHAIN_NETWORK")
    INFURA_PROJECT_ID: Optional[str] = Field(None, env="INFURA_PROJECT_ID")
    INFURA_PROJECT_SECRET: Optional[str] = Field(None, env="INFURA_PROJECT_SECRET")
    ETHERSCAN_API_KEY: Optional[str] = Field(None, env="ETHERSCAN_API_KEY")
    
    TECHCOIN_CONTRACT_ADDRESS: Optional[str] = Field(None, env="TECHCOIN_CONTRACT_ADDRESS")
    STAKING_CONTRACT_ADDRESS: Optional[str] = Field(None, env="STAKING_CONTRACT_ADDRESS")
    
    # AI & ML
    OPENAI_API_KEY: Optional[str] = Field(None, env="OPENAI_API_KEY")
    DEEPSEEK_API_KEY: Optional[str] = Field(None, env="DEEPSEEK_API_KEY")
    DEEPSEEK_MODEL: str = Field("deepseek-chat", env="DEEPSEEK_MODEL")
    DEEPSEEK_MAX_TOKENS: int = Field(4096, env="DEEPSEEK_MAX_TOKENS")
    DEEPSEEK_TEMPERATURE: float = Field(0.7, env="DEEPSEEK_TEMPERATURE")
    
    # File Upload
    UPLOAD_DIR: str = Field("/uploads", env="UPLOAD_DIR")
    MAX_FILE_SIZE: int = Field(10485760, env="MAX_FILE_SIZE")  # 10MB
    MAX_AVATAR_SIZE: int = Field(2097152, env="MAX_AVATAR_SIZE")  # 2MB
    ALLOWED_FILE_TYPES: List[str] = Field(
        ["image/jpeg", "image/png", "image/gif", "video/mp4", "application/pdf"],
        env="ALLOWED_FILE_TYPES"
    )
    
    # CORS
    CORS_ORIGINS: List[str] = Field(["http://localhost:3000"], env="CORS_ORIGINS")
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(100, env="RATE_LIMIT_REQUESTS")
    RATE_LIMIT_WINDOW: int = Field(900, env="RATE_LIMIT_WINDOW")
    AUTH_RATE_LIMIT_REQUESTS: int = Field(5, env="AUTH_RATE_LIMIT_REQUESTS")
    AUTH_RATE_LIMIT_WINDOW: int = Field(900, env="AUTH_RATE_LIMIT_WINDOW")
    
    # Cache
    CACHE_TTL: int = Field(300, env="CACHE_TTL")
    SESSION_TTL: int = Field(86400, env="SESSION_TTL")
    
    # Message Queue
    RABBITMQ_HOST: str = Field("rabbitmq", env="RABBITMQ_HOST")
    RABBITMQ_PORT: int = Field(5672, env="RABBITMQ_PORT")
    RABBITMQ_USER: str = Field("admin", env="RABBITMQ_USER")
    RABBITMQ_PASSWORD: str = Field("RabbitSecure2024!", env="RABBITMQ_PASSWORD")
    
    # External APIs
    GITHUB_API_KEY: Optional[str] = Field(None, env="GITHUB_API_KEY")
    LINKEDIN_API_KEY: Optional[str] = Field(None, env="LINKEDIN_API_KEY")
    TWITTER_API_KEY: Optional[str] = Field(None, env="TWITBER_API_KEY")
    
    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("ALLOWED_FILE_TYPES", pre=True)
    def parse_allowed_file_types(cls, v):
        if isinstance(v, str):
            return [ft.strip() for ft in v.split(",")]
        return v
    
    @property
    def mysql_url(self) -> str:
        return f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
    
    @property
    def postgres_url(self) -> str:
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    @property
    def mongo_url(self) -> str:
        return f"mongodb://{self.MONGO_USER}:{self.MONGO_PASSWORD}@{self.MONGO_HOST}:{self.MONGO_PORT}/{self.MONGO_DATABASE}?authSource=admin"
    
    @property
    def redis_url(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    @property
    def rabbitmq_url(self) -> str:
        return f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASSWORD}@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}//"
    
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == Environment.PRODUCTION
    
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == Environment.DEVELOPMENT
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

# Redis connection pool
async def get_redis_pool():
    return redis.Redis(
        host=settings.REDIS_HOST,
        port=settings.REDIS_PORT,
        password=settings.REDIS_PASSWORD,
        db=settings.REDIS_DB,
        decode_responses=True,
        health_check_interval=30
    )