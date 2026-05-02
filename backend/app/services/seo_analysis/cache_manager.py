"""Cache manager for SEO analysis results."""
import logging
import json
import hashlib
from typing import Any, Dict, Optional
from datetime import datetime, timedelta
import redis
from app.core.config import settings

logger = logging.getLogger(__name__)


class AnalysisCacheManager:
    """Manager for caching SEO analysis results."""

    def __init__(self, redis_url: Optional[str] = None, ttl_hours: int = 24):
        """Initialize cache manager.

        Args:
            redis_url: Redis connection URL
            ttl_hours: Time-to-live for cache entries in hours
        """
        self.redis_url = redis_url or settings.REDIS_URL
        self.ttl_seconds = ttl_hours * 3600
        self.redis_client = None
        self._connect()

    def _connect(self) -> None:
        """Connect to Redis."""
        try:
            if self.redis_url:
                self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
                # Test connection
                self.redis_client.ping()
                logger.info("Connected to Redis for analysis caching")
            else:
                logger.warning("Redis URL not configured - caching disabled")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {str(e)} - caching disabled")
            self.redis_client = None

    def _generate_cache_key(self, analysis_type: str, domain: str, params: Dict[str, Any]) -> str:
        """Generate cache key for analysis.

        Args:
            analysis_type: Type of analysis (on_page, technical, etc.)
            domain: Domain being analyzed
            params: Analysis parameters

        Returns:
            Cache key
        """
        # Create a hash of the parameters
        params_str = json.dumps(params, sort_keys=True, default=str)
        params_hash = hashlib.md5(params_str.encode()).hexdigest()

        return f"seo_analysis:{analysis_type}:{domain}:{params_hash}"

    def get(self, analysis_type: str, domain: str, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get cached analysis result.

        Args:
            analysis_type: Type of analysis
            domain: Domain being analyzed
            params: Analysis parameters

        Returns:
            Cached result or None if not found
        """
        if not self.redis_client:
            return None

        try:
            cache_key = self._generate_cache_key(analysis_type, domain, params)
            cached_data = self.redis_client.get(cache_key)

            if cached_data:
                logger.debug(f"Cache hit for {analysis_type} analysis of {domain}")
                return json.loads(cached_data)
            else:
                logger.debug(f"Cache miss for {analysis_type} analysis of {domain}")
                return None
        except Exception as e:
            logger.warning(f"Error retrieving from cache: {str(e)}")
            return None

    def set(
        self,
        analysis_type: str,
        domain: str,
        params: Dict[str, Any],
        result: Dict[str, Any],
        ttl_hours: Optional[int] = None,
    ) -> bool:
        """Cache analysis result.

        Args:
            analysis_type: Type of analysis
            domain: Domain being analyzed
            params: Analysis parameters
            result: Analysis result to cache
            ttl_hours: Optional custom TTL in hours

        Returns:
            True if cached successfully, False otherwise
        """
        if not self.redis_client:
            return False

        try:
            cache_key = self._generate_cache_key(analysis_type, domain, params)
            ttl = (ttl_hours or 24) * 3600

            # Add metadata to result
            result_with_metadata = {
                **result,
                "_cached_at": datetime.utcnow().isoformat(),
                "_cache_ttl_hours": ttl_hours or 24,
            }

            self.redis_client.setex(
                cache_key,
                ttl,
                json.dumps(result_with_metadata, default=str),
            )

            logger.debug(f"Cached {analysis_type} analysis for {domain}")
            return True
        except Exception as e:
            logger.warning(f"Error caching result: {str(e)}")
            return False

    def invalidate(self, analysis_type: str, domain: str, params: Optional[Dict[str, Any]] = None) -> bool:
        """Invalidate cached analysis result.

        Args:
            analysis_type: Type of analysis
            domain: Domain being analyzed
            params: Optional specific parameters to invalidate

        Returns:
            True if invalidated successfully, False otherwise
        """
        if not self.redis_client:
            return False

        try:
            if params:
                # Invalidate specific analysis
                cache_key = self._generate_cache_key(analysis_type, domain, params)
                self.redis_client.delete(cache_key)
                logger.debug(f"Invalidated {analysis_type} analysis for {domain}")
            else:
                # Invalidate all analyses for domain
                pattern = f"seo_analysis:{analysis_type}:{domain}:*"
                keys = self.redis_client.keys(pattern)
                if keys:
                    self.redis_client.delete(*keys)
                    logger.debug(f"Invalidated all {analysis_type} analyses for {domain}")

            return True
        except Exception as e:
            logger.warning(f"Error invalidating cache: {str(e)}")
            return False

    def invalidate_all(self, domain: str) -> bool:
        """Invalidate all cached analyses for a domain.

        Args:
            domain: Domain to invalidate

        Returns:
            True if invalidated successfully, False otherwise
        """
        if not self.redis_client:
            return False

        try:
            pattern = f"seo_analysis:*:{domain}:*"
            keys = self.redis_client.keys(pattern)
            if keys:
                self.redis_client.delete(*keys)
                logger.debug(f"Invalidated all analyses for {domain}")

            return True
        except Exception as e:
            logger.warning(f"Error invalidating all cache: {str(e)}")
            return False

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics.

        Returns:
            Cache statistics
        """
        if not self.redis_client:
            return {"status": "disabled"}

        try:
            info = self.redis_client.info()
            keys = self.redis_client.keys("seo_analysis:*")

            return {
                "status": "active",
                "total_keys": len(keys),
                "redis_memory_used": info.get("used_memory_human", "unknown"),
                "redis_connected_clients": info.get("connected_clients", 0),
            }
        except Exception as e:
            logger.warning(f"Error getting cache stats: {str(e)}")
            return {"status": "error", "error": str(e)}

    def clear_all(self) -> bool:
        """Clear all SEO analysis cache.

        Returns:
            True if cleared successfully, False otherwise
        """
        if not self.redis_client:
            return False

        try:
            keys = self.redis_client.keys("seo_analysis:*")
            if keys:
                self.redis_client.delete(*keys)
                logger.info(f"Cleared {len(keys)} cached analyses")

            return True
        except Exception as e:
            logger.warning(f"Error clearing cache: {str(e)}")
            return False

    def close(self) -> None:
        """Close Redis connection."""
        if self.redis_client:
            try:
                self.redis_client.close()
                logger.info("Closed Redis connection")
            except Exception as e:
                logger.warning(f"Error closing Redis connection: {str(e)}")
