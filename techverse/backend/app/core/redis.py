import redis.asyncio as redis
from app.core.config import settings
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Global Redis connection
redis_client: Optional[redis.Redis] = None

async def init_redis():
    """Initialize Redis connection"""
    global redis_client
    
    try:
        redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB,
            decode_responses=True,
            health_check_interval=30,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True,
            max_connections=20
        )
        
        # Test connection
        await redis_client.ping()
        logger.info("✅ Redis connection initialized successfully")
        
    except Exception as e:
        logger.error(f"❌ Redis connection failed: {e}")
        raise

async def close_redis():
    """Close Redis connection"""
    global redis_client
    
    if redis_client:
        await redis_client.close()
        logger.info("✅ Redis connection closed")
        redis_client = None

async def get_redis() -> redis.Redis:
    """Get Redis client instance"""
    if redis_client is None:
        await init_redis()
    
    # Check if connection is still alive
    try:
        await redis_client.ping()
    except Exception:
        logger.warning("Redis connection lost, reinitializing...")
        await init_redis()
    
    return redis_client

# Redis utility functions
async def redis_set(key: str, value: str, expire: int = None):
    """Set value in Redis with optional expiration"""
    client = await get_redis()
    await client.set(key, value, ex=expire)

async def redis_get(key: str) -> Optional[str]:
    """Get value from Redis"""
    client = await get_redis()
    return await client.get(key)

async def redis_delete(key: str):
    """Delete key from Redis"""
    client = await get_redis()
    await client.delete(key)

async def redis_exists(key: str) -> bool:
    """Check if key exists in Redis"""
    client = await get_redis()
    return await client.exists(key) == 1

async def redis_incr(key: str, amount: int = 1) -> int:
    """Increment value in Redis"""
    client = await get_redis()
    return await client.incrby(key, amount)

async def redis_decr(key: str, amount: int = 1) -> int:
    """Decrement value in Redis"""
    client = await get_redis()
    return await client.decrby(key, amount)

async def redis_hset(key: str, field: str, value: str):
    """Set hash field value"""
    client = await get_redis()
    await client.hset(key, field, value)

async def redis_hget(key: str, field: str) -> Optional[str]:
    """Get hash field value"""
    client = await get_redis()
    return await client.hget(key, field)

async def redis_hgetall(key: str) -> dict:
    """Get all hash fields and values"""
    client = await get_redis()
    return await client.hgetall(key)

async def redis_sadd(key: str, *members):
    """Add members to set"""
    client = await get_redis()
    await client.sadd(key, *members)

async def redis_smembers(key: str) -> set:
    """Get all set members"""
    client = await get_redis()
    return await client.smembers(key)

async def redis_sismember(key: str, member: str) -> bool:
    """Check if member is in set"""
    client = await get_redis()
    return await client.sismember(key, member)

async def redis_lpush(key: str, *values):
    """Push values to list (left)"""
    client = await get_redis()
    await client.lpush(key, *values)

async def redis_rpush(key: str, *values):
    """Push values to list (right)"""
    client = await get_redis()
    await client.rpush(key, *values)

async def redis_lrange(key: str, start: int, end: int) -> list:
    """Get range from list"""
    client = await get_redis()
    return await client.lrange(key, start, end)

async def redis_publish(channel: str, message: str):
    """Publish message to channel"""
    client = await get_redis()
    await client.publish(channel, message)

async def redis_subscribe(channel: str):
    """Subscribe to channel and return pubsub object"""
    client = await get_redis()
    pubsub = client.pubsub()
    await pubsub.subscribe(channel)
    return pubsub

async def redis_health_check() -> dict:
    """Check Redis health status"""
    try:
        client = await get_redis()
        ping_result = await client.ping()
        info = await client.info()
        
        return {
            "status": "healthy" if ping_result else "unhealthy",
            "version": info.get("redis_version", "unknown"),
            "used_memory": info.get("used_memory_human", "unknown"),
            "connected_clients": info.get("connected_clients", 0),
            "keys": await client.dbsize()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

# Cache decorator
def redis_cache(expire: int = 300):
    """Decorator to cache function results in Redis"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            key_parts = [func.__module__, func.__name__]
            key_parts.extend(str(arg) for arg in args)
            key_parts.extend(f"{k}={v}" for k, v in kwargs.items())
            cache_key = f"cache:{':'.join(key_parts)}"
            
            # Try to get from cache
            cached = await redis_get(cache_key)
            if cached is not None:
                return cached
            
            # Call function and cache result
            result = await func(*args, **kwargs)
            await redis_set(cache_key, str(result), expire)
            
            return result
        return wrapper
    return decorator

# Rate limiting utility
async def check_rate_limit(key: str, limit: int, window: int) -> bool:
    """Check if rate limit is exceeded"""
    current = await redis_get(key)
    if current is None:
        await redis_set(key, "1", window)
        return True
    
    count = int(current)
    if count >= limit:
        return False
    
    await redis_incr(key)
    return True