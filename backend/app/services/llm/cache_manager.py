"""LLM Response Caching Manager."""
import logging
import hashlib
import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class LLMCacheManager:
    """Manages caching of LLM responses."""

    def __init__(self, redis_client=None, ttl: int = 86400):
        """Initialize cache manager.
        
        Args:
            redis_client: Redis client for caching (optional)
            ttl: Time to live for cache entries in seconds (default: 24 hours)
        """
        self.redis_client = redis_client
        self.ttl = ttl
        self.local_cache: Dict[str, Dict[str, Any]] = {}

    @staticmethod
    def _generate_cache_key(prompt: str, model: str, system_prompt: Optional[str] = None) -> str:
        """Generate cache key from prompt and model.
        
        Args:
            prompt: User prompt
            model: Model used
            system_prompt: System prompt (optional)
            
        Returns:
            Cache key
        """
        cache_input = f"{prompt}:{model}:{system_prompt or ''}"
        return f"llm_cache:{hashlib.sha256(cache_input.encode()).hexdigest()}"

    async def get(
        self,
        prompt: str,
        model: str,
        system_prompt: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Get cached response.
        
        Args:
            prompt: User prompt
            model: Model used
            system_prompt: System prompt (optional)
            
        Returns:
            Cached response or None if not found
        """
        cache_key = self._generate_cache_key(prompt, model, system_prompt)

        # Try Redis first
        if self.redis_client:
            try:
                cached = await self.redis_client.get(cache_key)
                if cached:
                    logger.info(f"Cache hit (Redis): {cache_key}")
                    return json.loads(cached)
            except Exception as e:
                logger.warning(f"Redis cache retrieval failed: {str(e)}")

        # Try local cache
        if cache_key in self.local_cache:
            entry = self.local_cache[cache_key]
            if datetime.utcnow() < entry["expires_at"]:
                logger.info(f"Cache hit (local): {cache_key}")
                return entry["data"]
            else:
                del self.local_cache[cache_key]

        logger.info(f"Cache miss: {cache_key}")
        return None

    async def set(
        self,
        prompt: str,
        model: str,
        response: Dict[str, Any],
        system_prompt: Optional[str] = None
    ) -> None:
        """Cache response.
        
        Args:
            prompt: User prompt
            model: Model used
            response: Response to cache
            system_prompt: System prompt (optional)
        """
        cache_key = self._generate_cache_key(prompt, model, system_prompt)

        # Store in Redis
        if self.redis_client:
            try:
                await self.redis_client.setex(
                    cache_key,
                    self.ttl,
                    json.dumps(response)
                )
                logger.info(f"Cached in Redis: {cache_key}")
            except Exception as e:
                logger.warning(f"Redis cache storage failed: {str(e)}")

        # Store in local cache
        self.local_cache[cache_key] = {
            "data": response,
            "expires_at": datetime.utcnow() + timedelta(seconds=self.ttl),
        }
        logger.info(f"Cached locally: {cache_key}")

    async def invalidate(
        self,
        prompt: Optional[str] = None,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None
    ) -> None:
        """Invalidate cache entries.
        
        Args:
            prompt: Specific prompt to invalidate (optional)
            model: Specific model to invalidate (optional)
            system_prompt: Specific system prompt (optional)
        """
        if prompt and model:
            cache_key = self._generate_cache_key(prompt, model, system_prompt)
            
            # Remove from Redis
            if self.redis_client:
                try:
                    await self.redis_client.delete(cache_key)
                    logger.info(f"Invalidated in Redis: {cache_key}")
                except Exception as e:
                    logger.warning(f"Redis cache invalidation failed: {str(e)}")

            # Remove from local cache
            if cache_key in self.local_cache:
                del self.local_cache[cache_key]
                logger.info(f"Invalidated locally: {cache_key}")
        else:
            # Clear all cache
            self.local_cache.clear()
            if self.redis_client:
                try:
                    await self.redis_client.flushdb()
                    logger.info("Cleared all cache")
                except Exception as e:
                    logger.warning(f"Redis cache clear failed: {str(e)}")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        return {
            "local_cache_size": len(self.local_cache),
            "ttl": self.ttl,
            "entries": [
                {
                    "key": key,
                    "expires_at": entry["expires_at"].isoformat(),
                }
                for key, entry in self.local_cache.items()
            ]
        }
