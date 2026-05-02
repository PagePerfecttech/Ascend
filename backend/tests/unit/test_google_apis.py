"""Unit tests for Google APIs integration."""
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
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
from app.services.google_service import GoogleService


class TestBaseGoogleClient:
    """Tests for BaseGoogleClient."""

    def test_google_api_error_creation(self):
        """Test GoogleAPIError creation."""
        error = GoogleAPIError("Test error", status_code=400)
        assert error.message == "Test error"
        assert error.status_code == 400

    def test_rate_limit_error_creation(self):
        """Test GoogleAPIRateLimitError creation."""
        error = GoogleAPIRateLimitError("Rate limited", status_code=429)
        assert error.message == "Rate limited"
        assert error.status_code == 429

    def test_auth_error_creation(self):
        """Test GoogleAPIAuthError creation."""
        error = GoogleAPIAuthError("Auth failed", status_code=401)
        assert error.message == "Auth failed"
        assert error.status_code == 401


class TestSearchConsoleClient:
    """Tests for SearchConsoleClient."""

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_search_console_initialization(self, mock_build, mock_credentials):
        """Test SearchConsoleClient initialization."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = SearchConsoleClient()
            assert client.service is not None

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_get_search_analytics(self, mock_build, mock_credentials):
        """Test get_search_analytics method."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock the API response
        mock_request = Mock()
        mock_request.execute.return_value = {
            "rows": [
                {
                    "keys": ["test keyword", "https://example.com"],
                    "impressions": 100,
                    "clicks": 10,
                    "ctr": 0.1,
                    "position": 5.0,
                }
            ]
        }
        mock_service.searchanalytics.return_value.query.return_value = mock_request

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = SearchConsoleClient()
            result = client.get_search_analytics(
                site_url="https://example.com",
                start_date="2024-01-01",
                end_date="2024-01-31",
            )

            assert result["site_url"] == "https://example.com"
            assert result["total_rows"] == 1
            assert len(result["rows"]) == 1

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_get_ranking_data(self, mock_build, mock_credentials):
        """Test get_ranking_data method."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock the API response
        mock_request = Mock()
        mock_request.execute.return_value = {
            "rows": [
                {
                    "keys": ["test keyword", "https://example.com"],
                    "impressions": 100,
                    "clicks": 10,
                    "ctr": 0.1,
                    "position": 5.0,
                }
            ]
        }
        mock_service.searchanalytics.return_value.query.return_value = mock_request

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = SearchConsoleClient()
            result = client.get_ranking_data(
                site_url="https://example.com",
                start_date="2024-01-01",
                end_date="2024-01-31",
            )

            assert result["site_url"] == "https://example.com"
            assert result["total_keywords"] == 1
            assert len(result["ranking_data"]) == 1


class TestAnalyticsClient:
    """Tests for AnalyticsClient."""

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_analytics_initialization(self, mock_build, mock_credentials):
        """Test AnalyticsClient initialization."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = AnalyticsClient(property_id="123456")
            assert client.property_id == "123456"
            assert client.service is not None

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_get_traffic_metrics(self, mock_build, mock_credentials):
        """Test get_traffic_metrics method."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock the API response
        mock_request = Mock()
        mock_request.execute.return_value = {
            "rows": [
                {
                    "dimensionValues": ["2024-01-01"],
                    "metricValues": [{"value": "100"}, {"value": "50"}, {"value": "200"}],
                }
            ]
        }
        mock_service.properties.return_value.runReport.return_value = mock_request

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = AnalyticsClient(property_id="123456")
            result = client.get_traffic_metrics(
                property_id="123456",
                start_date="2024-01-01",
                end_date="2024-01-31",
            )

            assert result["property_id"] == "123456"
            assert result["total_rows"] == 1
            assert len(result["rows"]) == 1

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_get_organic_traffic(self, mock_build, mock_credentials):
        """Test get_organic_traffic method."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock the API response
        mock_request = Mock()
        mock_request.execute.return_value = {
            "rows": [
                {
                    "dimensionValues": ["2024-01-01", "google", "organic"],
                    "metricValues": [{"value": "100"}, {"value": "50"}, {"value": "200"}],
                }
            ]
        }
        mock_service.properties.return_value.runReport.return_value = mock_request

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = AnalyticsClient(property_id="123456")
            result = client.get_organic_traffic(
                property_id="123456",
                start_date="2024-01-01",
                end_date="2024-01-31",
            )

            assert result["property_id"] == "123456"
            assert result["total_rows"] == 1


class TestAdsClient:
    """Tests for AdsClient."""

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_ads_initialization(self, mock_build, mock_credentials):
        """Test AdsClient initialization."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = AdsClient(customer_id="1234567890")
            assert client.customer_id == "1234567890"
            assert client.service is not None

    @patch("app.services.google_apis.base_client.Credentials")
    @patch("app.services.google_apis.base_client.build")
    def test_get_campaign_data(self, mock_build, mock_credentials):
        """Test get_campaign_data method."""
        mock_creds = Mock()
        mock_credentials.from_service_account_info.return_value = mock_creds
        mock_service = Mock()
        mock_build.return_value = mock_service

        # Mock the API response
        mock_request = Mock()
        mock_request.execute.return_value = [
            {
                "results": [
                    {
                        "campaign": {"id": "123", "name": "Test Campaign", "status": "ENABLED"},
                        "metrics": {
                            "impressions": 1000,
                            "clicks": 100,
                            "cost_micros": 50000000,
                            "conversions": 10,
                            "conversion_value": 1000,
                        },
                    }
                ]
            }
        ]
        mock_service.customers.return_value.searchStream.return_value = mock_request

        with patch.dict("os.environ", {"GOOGLE_CREDENTIALS_JSON": '{}'}):
            client = AdsClient(customer_id="1234567890")
            result = client.get_campaign_data(
                customer_id="1234567890",
                start_date="2024-01-01",
                end_date="2024-01-31",
            )

            assert result["customer_id"] == "1234567890"
            assert result["total_campaigns"] == 1


class TestCacheManager:
    """Tests for CacheManager."""

    @patch("app.services.google_apis.cache_manager.redis.from_url")
    def test_cache_get_set(self, mock_redis):
        """Test cache get and set operations."""
        mock_client = Mock()
        mock_redis.return_value = mock_client
        mock_client.ping.return_value = True

        cache = CacheManager()
        test_data = {"key": "value"}

        # Test set
        cache.set("test_key", test_data, ttl=3600)
        mock_client.setex.assert_called_once()

        # Test get
        mock_client.get.return_value = b'{"key": "value"}'
        result = cache.get("test_key")
        assert result == test_data

    @patch("app.services.google_apis.cache_manager.redis.from_url")
    def test_cache_delete(self, mock_redis):
        """Test cache delete operation."""
        mock_client = Mock()
        mock_redis.return_value = mock_client
        mock_client.ping.return_value = True

        cache = CacheManager()
        cache.delete("test_key")
        mock_client.delete.assert_called_once_with("test_key")

    @patch("app.services.google_apis.cache_manager.redis.from_url")
    def test_cache_key_generation(self, mock_redis):
        """Test cache key generation."""
        mock_client = Mock()
        mock_redis.return_value = mock_client
        mock_client.ping.return_value = True

        cache = CacheManager()
        key = cache.get_cache_key(
            "search_console",
            "analytics",
            site_url="https://example.com",
            start_date="2024-01-01",
        )

        assert "search_console:analytics" in key
        assert "site_url=https://example.com" in key


class TestGoogleService:
    """Tests for GoogleService."""

    @patch("app.services.google_service.SearchConsoleClient")
    @patch("app.services.google_service.AnalyticsClient")
    @patch("app.services.google_service.AdsClient")
    def test_google_service_initialization(
        self, mock_ads, mock_analytics, mock_search_console
    ):
        """Test GoogleService initialization."""
        service = GoogleService()
        assert service.search_console is not None
        assert service.analytics is not None
        assert service.ads is not None
        assert service.cache is not None

    @patch("app.services.google_service.SearchConsoleClient")
    @patch("app.services.google_service.AnalyticsClient")
    @patch("app.services.google_service.AdsClient")
    def test_get_search_analytics_with_cache(
        self, mock_ads, mock_analytics, mock_search_console
    ):
        """Test get_search_analytics with caching."""
        mock_sc = Mock()
        mock_search_console.return_value = mock_sc
        mock_sc.get_search_analytics.return_value = {
            "site_url": "https://example.com",
            "rows": [],
        }

        service = GoogleService()
        service.cache = Mock()
        service.cache.get.return_value = None
        service.cache.set.return_value = True

        result = service.get_search_analytics(
            site_url="https://example.com",
            use_cache=True,
        )

        assert result["site_url"] == "https://example.com"
        service.cache.set.assert_called_once()

    @patch("app.services.google_service.SearchConsoleClient")
    @patch("app.services.google_service.AnalyticsClient")
    @patch("app.services.google_service.AdsClient")
    def test_clear_cache(self, mock_ads, mock_analytics, mock_search_console):
        """Test clear_cache method."""
        service = GoogleService()
        service.cache = Mock()
        service.cache.clear_pattern.return_value = 5

        deleted = service.clear_cache(api_type="search_console")
        assert deleted == 5
        service.cache.clear_pattern.assert_called_once_with("search_console:*")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
