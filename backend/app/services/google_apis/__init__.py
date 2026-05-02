"""Google APIs services package."""
from app.services.google_apis.base_client import (
    BaseGoogleClient,
    GoogleAPIError,
    GoogleAPIRateLimitError,
    GoogleAPIAuthError,
)
from app.services.google_apis.search_console import SearchConsoleClient
from app.services.google_apis.analytics import AnalyticsClient
from app.services.google_apis.ads import AdsClient
from app.services.google_apis.cache_manager import CacheManager

__all__ = [
    "BaseGoogleClient",
    "GoogleAPIError",
    "GoogleAPIRateLimitError",
    "GoogleAPIAuthError",
    "SearchConsoleClient",
    "AnalyticsClient",
    "AdsClient",
    "CacheManager",
]
