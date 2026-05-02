"""Cache manager for Google API responses."""
import logging
import json
from typing import Any, Dict, Optional
from datetime import datetime, timedelta
import redis
from app.core.config import settings

logger = logging.getLogger(__name__)


class CacheManager:
    """Manages caching of Google API responses using Redis."""

    def __init__(self):
        """Initialize the cache manager."""
        self.redis_client = None
        self._initialize_redis()

    def _initialize_redis(self) -> None:
        """Initialize Redis connection."""
        try:
            if settings.REDIS_URL:
                self.redis_client = redis.from_url(settings.REDIS_URL)
                # Test connection
                self.redis_client.ping()
                logger.info("Redis cache initialized successfully")
            else:
                logger.warning("Redis URL not configured, caching disabled")
        except Exception as e:
            logger.warning(f"Failed to initialize Redis cache: {str(e)}")
            self.redis_client = None

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Get a value from cache.

        Args:
            key: The cache key

        Returns:
            The cached value or None if not found or cache disabled
        """
        try:
            if not self.redis_client:
                return None

            value = self.redis_client.get(key)
            if value:
                logger.debug(f"Cache hit for key: {key}")
                return json.loads(value)
            else:
                logger.debug(f"Cache miss for key: {key}")
                return None
        except Exception as e:
            logger.warning(f"Error retrieving from cache: {str(e)}")
            return None

    def set(
        self,
        key: str,
        value: Dict[str, Any],
        ttl: Optional[int] = None,
    ) -> bool:
        """Set a value in cache.

        Args:
            key: The cache key
            value: The value to cache
            ttl: Time to live in seconds (defaults to 1 hour)

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.redis_client:
                return False

            ttl = ttl or 3600  # Default 1 hour
            self.redis_client.setex(
                key,
                ttl,
                json.dumps(value),
            )
            logger.debug(f"Cached value for key: {key} with TTL: {ttl}s")
            return True
        except Exception as e:
            logger.warning(f"Error setting cache: {str(e)}")
            return False

    def delete(self, key: str) -> bool:
        """Delete a value from cache.

        Args:
            key: The cache key

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.redis_client:
                return False

            self.redis_client.delete(key)
            logger.debug(f"Deleted cache for key: {key}")
            return True
        except Exception as e:
            logger.warning(f"Error deleting from cache: {str(e)}")
            return False

    def clear_pattern(self, pattern: str) -> int:
        """Clear all cache keys matching a pattern.

        Args:
            pattern: The pattern to match (e.g., "search_console:*")

        Returns:
            Number of keys deleted
        """
        try:
            if not self.redis_client:
                return 0

            keys = self.redis_client.keys(pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                logger.debug(f"Deleted {deleted} cache keys matching pattern: {pattern}")
                return deleted
            return 0
        except Exception as e:
            logger.warning(f"Error clearing cache pattern: {str(e)}")
            return 0

    def get_cache_key(
        self,
        api_type: str,
        method: str,
        **kwargs,
    ) -> str:
        """Generate a cache key for an API call.

        Args:
            api_type: Type of API (search_console, analytics, ads)
            method: The API method name
            **kwargs: Additional parameters to include in the key

        Returns:
            The generated cache key
        """
        # Create a deterministic key from parameters
        params = ":".join(f"{k}={v}" for k, v in sorted(kwargs.items()))
        key = f"{api_type}:{method}:{params}"
        return key

    def get_with_fallback(
        self,
        key: str,
        fetch_func,
        ttl: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Get a value from cache or fetch it if not cached.

        Args:
            key: The cache key
            fetch_func: Function to call if cache miss
            ttl: Time to live in seconds

        Returns:
            The cached or fetched value
        """
        # Try to get from cache
        cached_value = self.get(key)
        if cached_value:
            return cached_value

        # Fetch the value
        value = fetch_func()

        # Cache it
        self.set(key, value, ttl)

        return value

    def close(self) -> None:
        """Close the Redis connection."""
        try:
            if self.redis_client:
                self.redis_client.close()
                logger.info("Redis cache connection closed")
        except Exception as e:
            logger.warning(f"Error closing Redis connection: {str(e)}")
