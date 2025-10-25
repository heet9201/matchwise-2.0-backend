"""
Redis Client for Caching
"""

import redis.asyncio as aioredis
from typing import Optional, Any
import json
from app.config import settings
from app.utils.logger import logger

# Global Redis client
redis_client: Optional[aioredis.Redis] = None


async def init_redis():
    """Initialize Redis connection"""
    global redis_client
    try:
        redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
        # Test connection
        await redis_client.ping()
        logger.info("Redis connection established")
    except Exception as e:
        logger.error(f"Redis connection failed: {str(e)}")
        redis_client = None


async def close_redis():
    """Close Redis connection"""
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("Redis connection closed")


async def get_redis() -> Optional[aioredis.Redis]:
    """Get Redis client"""
    return redis_client


async def check_redis_health() -> bool:
    """Check Redis health"""
    try:
        if redis_client:
            await redis_client.ping()
            return True
        return False
    except Exception as e:
        logger.error(f"Redis health check failed: {str(e)}")
        return False


# Cache helper functions
async def cache_get(key: str) -> Optional[Any]:
    """Get value from cache"""
    if not redis_client:
        return None
    try:
        value = await redis_client.get(key)
        if value:
            return json.loads(value)
        return None
    except Exception as e:
        logger.error(f"Cache get error: {str(e)}")
        return None


async def cache_set(key: str, value: Any, ttl: int = None) -> bool:
    """Set value in cache with optional TTL"""
    if not redis_client:
        return False
    try:
        ttl = ttl or settings.CACHE_TTL
        await redis_client.setex(key, ttl, json.dumps(value))
        return True
    except Exception as e:
        logger.error(f"Cache set error: {str(e)}")
        return False


async def cache_delete(key: str) -> bool:
    """Delete value from cache"""
    if not redis_client:
        return False
    try:
        await redis_client.delete(key)
        return True
    except Exception as e:
        logger.error(f"Cache delete error: {str(e)}")
        return False
