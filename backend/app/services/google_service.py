"""Unified Google APIs service with caching and error handling."""
import logging
from typing import Any, Dict, Optional
from app.services.google_apis.search_console import SearchConsoleClient
from app.services.google_apis.analytics import AnalyticsClient
from app.services.google_apis.ads import AdsClient
from app.services.google_apis.cache_manager import CacheManager
from app.services.google_apis.base_client import GoogleAPIError
from app.core.config import settings

logger = logging.getLogger(__name__)


class GoogleService:
    """Unified service for all Google APIs."""

    def __init__(self):
        """Initialize the Google service."""
        self.search_console = None
        self.analytics = None
        self.ads = None
        self.cache = CacheManager()
        self._initialize_clients()

    def _initialize_clients(self) -> None:
        """Initialize all Google API clients."""
        try:
            self.search_console = SearchConsoleClient()
            logger.info("Search Console client initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize Search Console client: {str(e)}")

        try:
            self.analytics = AnalyticsClient()
            logger.info("Analytics client initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize Analytics client: {str(e)}")

        try:
            self.ads = AdsClient()
            logger.info("Ads client initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize Ads client: {str(e)}")

    # Search Console Methods

    def get_search_analytics(
        self,
        site_url: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get search analytics data with caching.

        Args:
            site_url: The site URL
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Search analytics data

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.search_console:
            raise GoogleAPIError("Search Console client not initialized")

        cache_key = self.cache.get_cache_key(
            "search_console",
            "search_analytics",
            site_url=site_url,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.search_console.get_search_analytics(
            site_url=site_url,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_RANKING_DATA,
            )

        return result

    def get_ranking_data(
        self,
        site_url: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get ranking data with caching.

        Args:
            site_url: The site URL
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Ranking data

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.search_console:
            raise GoogleAPIError("Search Console client not initialized")

        cache_key = self.cache.get_cache_key(
            "search_console",
            "ranking_data",
            site_url=site_url,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.search_console.get_ranking_data(
            site_url=site_url,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_RANKING_DATA,
            )

        return result

    def get_crawl_statistics(
        self,
        site_url: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get crawl statistics with caching.

        Args:
            site_url: The site URL
            use_cache: Whether to use cache

        Returns:
            Crawl statistics

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.search_console:
            raise GoogleAPIError("Search Console client not initialized")

        cache_key = self.cache.get_cache_key(
            "search_console",
            "crawl_statistics",
            site_url=site_url,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.search_console.get_crawl_statistics(site_url=site_url)

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_RANKING_DATA,
            )

        return result

    # Analytics Methods

    def get_traffic_metrics(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get traffic metrics with caching.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Traffic metrics

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.analytics:
            raise GoogleAPIError("Analytics client not initialized")

        cache_key = self.cache.get_cache_key(
            "analytics",
            "traffic_metrics",
            property_id=property_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.analytics.get_traffic_metrics(
            property_id=property_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_TRAFFIC_DATA,
            )

        return result

    def get_organic_traffic(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get organic traffic with caching.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Organic traffic data

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.analytics:
            raise GoogleAPIError("Analytics client not initialized")

        cache_key = self.cache.get_cache_key(
            "analytics",
            "organic_traffic",
            property_id=property_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.analytics.get_organic_traffic(
            property_id=property_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_TRAFFIC_DATA,
            )

        return result

    def get_conversion_data(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get conversion data with caching.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Conversion data

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.analytics:
            raise GoogleAPIError("Analytics client not initialized")

        cache_key = self.cache.get_cache_key(
            "analytics",
            "conversion_data",
            property_id=property_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.analytics.get_conversion_data(
            property_id=property_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_TRAFFIC_DATA,
            )

        return result

    # Ads Methods

    def get_campaign_data(
        self,
        customer_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get campaign data with caching.

        Args:
            customer_id: The Google Ads customer ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Campaign data

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.ads:
            raise GoogleAPIError("Ads client not initialized")

        cache_key = self.cache.get_cache_key(
            "ads",
            "campaign_data",
            customer_id=customer_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.ads.get_campaign_data(
            customer_id=customer_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_CAMPAIGN_DATA,
            )

        return result

    def get_keyword_data(
        self,
        customer_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Get keyword data with caching.

        Args:
            customer_id: The Google Ads customer ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            use_cache: Whether to use cache

        Returns:
            Keyword data

        Raises:
            GoogleAPIError: If the API request fails
        """
        if not self.ads:
            raise GoogleAPIError("Ads client not initialized")

        cache_key = self.cache.get_cache_key(
            "ads",
            "keyword_data",
            customer_id=customer_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            cached = self.cache.get(cache_key)
            if cached:
                return cached

        result = self.ads.get_keyword_data(
            customer_id=customer_id,
            start_date=start_date,
            end_date=end_date,
        )

        if use_cache:
            self.cache.set(
                cache_key,
                result,
                ttl=settings.CACHE_TTL_CAMPAIGN_DATA,
            )

        return result

    def clear_cache(self, api_type: Optional[str] = None) -> int:
        """Clear cache for specific API or all APIs.

        Args:
            api_type: API type to clear (search_console, analytics, ads) or None for all

        Returns:
            Number of cache keys deleted
        """
        if api_type:
            pattern = f"{api_type}:*"
            return self.cache.clear_pattern(pattern)
        else:
            # Clear all
            total = 0
            for api in ["search_console", "analytics", "ads"]:
                total += self.cache.clear_pattern(f"{api}:*")
            return total

    def close(self) -> None:
        """Close all API clients and cache."""
        if self.search_console:
            self.search_console.close()
        if self.analytics:
            self.analytics.close()
        if self.ads:
            self.ads.close()
        self.cache.close()
        logger.info("Google service closed")
