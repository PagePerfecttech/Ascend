"""Cache manager for content optimization services."""
import logging
import json
from typing import Any, Dict, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ContentOptimizationCacheManager:
    """Cache manager for content optimization operations."""

    def __init__(self, ttl_hours: int = 24):
        """Initialize cache manager.

        Args:
            ttl_hours: Time-to-live for cache entries in hours
        """
        self.ttl_hours = ttl_hours
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
        }

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found or expired
        """
        if key not in self.cache:
            self.stats["misses"] += 1
            return None

        entry = self.cache[key]
        if datetime.utcnow() > entry["expires_at"]:
            del self.cache[key]
            self.stats["misses"] += 1
            return None

        self.stats["hits"] += 1
        logger.debug(f"Cache hit for key: {key}")
        return entry["value"]

    def set(self, key: str, value: Any) -> None:
        """Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
        """
        self.cache[key] = {
            "value": value,
            "expires_at": datetime.utcnow() + timedelta(hours=self.ttl_hours),
            "created_at": datetime.utcnow(),
        }
        self.stats["sets"] += 1
        logger.debug(f"Cache set for key: {key}")

    def invalidate(self, key: str) -> None:
        """Invalidate cache entry.

        Args:
            key: Cache key
        """
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"Cache invalidated for key: {key}")

    def invalidate_pattern(self, pattern: str) -> None:
        """Invalidate cache entries matching pattern.

        Args:
            pattern: Pattern to match (e.g., "content_*")
        """
        keys_to_delete = [k for k in self.cache.keys() if pattern in k]
        for key in keys_to_delete:
            del self.cache[key]
        logger.debug(f"Cache invalidated {len(keys_to_delete)} entries matching pattern: {pattern}")

    def clear_all(self) -> None:
        """Clear all cache entries."""
        self.cache.clear()
        logger.debug("All cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics.

        Returns:
            Cache statistics
        """
        total_requests = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total_requests * 100) if total_requests > 0 else 0

        return {
            "hits": self.stats["hits"],
            "misses": self.stats["misses"],
            "sets": self.stats["sets"],
            "total_requests": total_requests,
            "hit_rate": hit_rate,
            "cache_size": len(self.cache),
        }

    def close(self) -> None:
        """Close cache manager."""
        self.clear_all()
        logger.info("Cache manager closed")
