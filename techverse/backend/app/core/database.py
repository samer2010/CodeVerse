from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import Session
from typing import AsyncGenerator, Generator
import asyncpg
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient

from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# MySQL Database (Primary)
Base = declarative_base()

# Async engine for MySQL
async_engine = create_async_engine(
    settings.mysql_url,
    echo=settings.DEBUG,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600
)

# Async session maker
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

# PostgreSQL connection pool (for analytics)
postgres_pool = None

# MongoDB client
mongo_client = None
mongo_db = None

async def init_databases():
    """Initialize all database connections"""
    global postgres_pool, mongo_client, mongo_db
    
    try:
        # Initialize PostgreSQL connection pool
        postgres_pool = await asyncpg.create_pool(
            dsn=settings.postgres_url.replace("postgresql://", "postgres://"),
            min_size=5,
            max_size=20,
            max_queries=50000,
            max_inactive_connection_lifetime=300,
            timeout=60
        )
        logger.info("✅ PostgreSQL connection pool initialized")
        
        # Initialize MongoDB
        mongo_client = AsyncIOMotorClient(settings.mongo_url)
        mongo_db = mongo_client[settings.MONGO_DATABASE]
        
        # Test MongoDB connection
        await mongo_db.command("ping")
        logger.info("✅ MongoDB connection initialized")
        
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise

async def close_databases():
    """Close all database connections"""
    global postgres_pool, mongo_client
    
    try:
        if postgres_pool:
            await postgres_pool.close()
            logger.info("✅ PostgreSQL connection pool closed")
        
        if mongo_client:
            mongo_client.close()
            logger.info("✅ MongoDB connection closed")
            
    except Exception as e:
        logger.error(f"❌ Error closing databases: {e}")

# Dependency to get MySQL async session
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get MySQL database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            await session.close()

# Dependency to get PostgreSQL connection
async def get_postgres():
    """Get PostgreSQL connection from pool"""
    if not postgres_pool:
        raise Exception("PostgreSQL pool not initialized")
    
    async with postgres_pool.acquire() as connection:
        try:
            yield connection
        finally:
            await postgres_pool.release(connection)

# Dependency to get MongoDB collection
def get_mongo_collection(collection_name: str):
    """Get MongoDB collection"""
    if not mongo_db:
        raise Exception("MongoDB not initialized")
    return mongo_db[collection_name]

# Sync session for legacy code (if needed)
def get_sync_db() -> Generator[Session, None, None]:
    """Get sync database session for legacy operations"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    
    sync_engine = create_engine(
        settings.mysql_url.replace("+async", ""),
        echo=settings.DEBUG,
        pool_size=10,
        max_overflow=5,
        pool_pre_ping=True
    )
    
    SyncSessionLocal = sessionmaker(
        bind=sync_engine,
        autocommit=False,
        autoflush=False
    )
    
    db = SyncSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Database health check
async def check_database_health():
    """Check health of all databases"""
    health_status = {}
    
    try:
        # Check MySQL
        async with AsyncSessionLocal() as session:
            result = await session.execute("SELECT 1")
            health_status["mysql"] = "healthy" if result.scalar() == 1 else "unhealthy"
    except Exception as e:
        health_status["mysql"] = f"unhealthy: {str(e)}"
    
    try:
        # Check PostgreSQL
        if postgres_pool:
            async with postgres_pool.acquire() as conn:
                result = await conn.fetchval("SELECT 1")
                health_status["postgresql"] = "healthy" if result == 1 else "unhealthy"
        else:
            health_status["postgresql"] = "not_initialized"
    except Exception as e:
        health_status["postgresql"] = f"unhealthy: {str(e)}"
    
    try:
        # Check MongoDB
        if mongo_db:
            await mongo_db.command("ping")
            health_status["mongodb"] = "healthy"
        else:
            health_status["mongodb"] = "not_initialized"
    except Exception as e:
        health_status["mongodb"] = f"unhealthy: {str(e)}"
    
    return health_status

# Database utilities
async def create_tables():
    """Create all database tables"""
    from sqlalchemy import create_engine
    
    sync_engine = create_engine(
        settings.mysql_url.replace("+async", ""),
        echo=True
    )
    
    Base.metadata.create_all(bind=sync_engine)
    logger.info("✅ Database tables created successfully")

async def drop_tables():
    """Drop all database tables (for development)"""
    from sqlalchemy import create_engine
    
    sync_engine = create_engine(
        settings.mysql_url.replace("+async", ""),
        echo=True
    )
    
    Base.metadata.drop_all(bind=sync_engine)
    logger.info("✅ Database tables dropped successfully")