"""
Redis cache configuration and management
"""

import json
import asyncio
from typing import Optional, Any, Dict
import aioredis
import structlog

from app.core.config import settings

logger = structlog.get_logger(__name__)

# Global Redis client
_redis_client: Optional[aioredis.Redis] = None

async def init_redis():
    """Initialize Redis connection"""
    global _redis_client
    try:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL,
            db=settings.REDIS_DB,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
            encoding="utf-8",
            decode_responses=True
        )
        
        # Test connection
        await _redis_client.ping()
        logger.info("Redis connection established successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize Redis: {e}")
        raise

def get_redis_client() -> aioredis.Redis:
    """Get Redis client instance"""
    if _redis_client is None:
        raise RuntimeError("Redis client not initialized. Call init_redis() first.")
    return _redis_client

async def close_redis():
    """Close Redis connection"""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        logger.info("Redis connection closed")

class CacheManager:
    """Cache manager for Redis operations"""
    
    def __init__(self):
        self.redis_client = get_redis_client()
        self.default_ttl = 3600  # 1 hour
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set a key-value pair in cache"""
        try:
            if isinstance(value, (dict, list)):
                value = json.dumps(value)
            await self.redis_client.set(key, value, ex=ttl or self.default_ttl)
            return True
        except Exception as e:
            logger.error(f"Failed to set cache key {key}: {e}")
            return False
    
    async def get(self, key: str) -> Optional[Any]:
        """Get a value from cache"""
        try:
            value = await self.redis_client.get(key)
            if value is None:
                return None
            
            # Try to parse as JSON
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        except Exception as e:
            logger.error(f"Failed to get cache key {key}: {e}")
            return None
    
    async def delete(self, key: str) -> bool:
        """Delete a key from cache"""
        try:
            result = await self.redis_client.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Failed to delete cache key {key}: {e}")
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if a key exists in cache"""
        try:
            result = await self.redis_client.exists(key)
            return result > 0
        except Exception as e:
            logger.error(f"Failed to check cache key {key}: {e}")
            return False
    
    async def expire(self, key: str, ttl: int) -> bool:
        """Set expiration for a key"""
        try:
            return await self.redis_client.expire(key, ttl)
        except Exception as e:
            logger.error(f"Failed to set expiration for key {key}: {e}")
            return False
    
    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment a counter in cache"""
        try:
            return await self.redis_client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Failed to increment cache key {key}: {e}")
            return None
    
    async def set_hash(self, key: str, data: Dict[str, Any], ttl: Optional[int] = None) -> bool:
        """Set a hash in cache"""
        try:
            await self.redis_client.hset(key, mapping=data)
            if ttl:
                await self.redis_client.expire(key, ttl)
            return True
        except Exception as e:
            logger.error(f"Failed to set hash {key}: {e}")
            return False
    
    async def get_hash(self, key: str) -> Optional[Dict[str, Any]]:
        """Get a hash from cache"""
        try:
            result = await self.redis_client.hgetall(key)
            return result if result else None
        except Exception as e:
            logger.error(f"Failed to get hash {key}: {e}")
            return None

# Global cache manager instance
cache_manager = CacheManager()

class SessionManager:
    """Session management using Redis"""
    
    def __init__(self):
        self.redis_client = get_redis_client()
        self.session_ttl = 3600  # 1 hour
    
    async def create_session(self, user_id: str, session_data: Dict[str, Any]) -> str:
        """Create a new session"""
        session_id = f"session:{user_id}:{asyncio.get_event_loop().time()}"
        session_data["user_id"] = user_id
        session_data["created_at"] = asyncio.get_event_loop().time()
        
        await self.redis_client.setex(
            session_id,
            self.session_ttl,
            json.dumps(session_data)
        )
        
        return session_id
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session data"""
        try:
            data = await self.redis_client.get(session_id)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            logger.error(f"Failed to get session {session_id}: {e}")
            return None
    
    async def update_session(self, session_id: str, session_data: Dict[str, Any]) -> bool:
        """Update session data"""
        try:
            await self.redis_client.setex(
                session_id,
                self.session_ttl,
                json.dumps(session_data)
            )
            return True
        except Exception as e:
            logger.error(f"Failed to update session {session_id}: {e}")
            return False
    
    async def delete_session(self, session_id: str) -> bool:
        """Delete a session"""
        try:
            result = await self.redis_client.delete(session_id)
            return result > 0
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {e}")
            return False
    
    async def extend_session(self, session_id: str) -> bool:
        """Extend session TTL"""
        try:
            return await self.redis_client.expire(session_id, self.session_ttl)
        except Exception as e:
            logger.error(f"Failed to extend session {session_id}: {e}")
            return False

# Global session manager instance
session_manager = SessionManager()

class RateLimiter:
    """Rate limiting using Redis"""
    
    def __init__(self):
        self.redis_client = get_redis_client()
    
    async def is_allowed(self, key: str, limit: int, window: int) -> bool:
        """Check if request is allowed based on rate limit"""
        try:
            current = await self.redis_client.get(key)
            if current is None:
                await self.redis_client.setex(key, window, 1)
                return True
            
            count = int(current)
            if count >= limit:
                return False
            
            await self.redis_client.incr(key)
            return True
        except Exception as e:
            logger.error(f"Rate limiting check failed for {key}: {e}")
            return True  # Allow on error
    
    async def get_remaining(self, key: str, limit: int) -> int:
        """Get remaining requests for a key"""
        try:
            current = await self.redis_client.get(key)
            if current is None:
                return limit
            return max(0, limit - int(current))
        except Exception as e:
            logger.error(f"Failed to get remaining requests for {key}: {e}")
            return limit

# Global rate limiter instance
rate_limiter = RateLimiter() 