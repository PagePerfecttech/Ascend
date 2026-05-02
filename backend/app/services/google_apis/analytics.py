"""Google Analytics 4 API integration."""
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from app.services.google_apis.base_client import BaseGoogleClient, GoogleAPIError
from app.core.config import settings

logger = logging.getLogger(__name__)


class AnalyticsClient(BaseGoogleClient):
    """Google Analytics 4 API client."""

    SERVICE_NAME = "analyticsdata"
    SERVICE_VERSION = "v1beta"
    SCOPES = [
        "https://www.googleapis.com/auth/analytics.readonly",
    ]

    def __init__(self, property_id: Optional[str] = None):
        """Initialize the Analytics client.

        Args:
            property_id: The Google Analytics 4 property ID
        """
        self.property_id = property_id
        super().__init__()

    def get_traffic_metrics(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        dimensions: Optional[List[str]] = None,
        metrics: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Get traffic metrics from Google Analytics 4.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            dimensions: List of dimensions (date, source, medium, etc.)
            metrics: List of metrics (activeUsers, sessions, screenPageViews, etc.)

        Returns:
            Traffic metrics data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            property_id = property_id or self.property_id
            if not property_id:
                raise GoogleAPIError("Property ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            # Default dimensions and metrics
            if not dimensions:
                dimensions = ["date"]
            if not metrics:
                metrics = ["activeUsers", "sessions", "screenPageViews"]

            logger.info(
                f"Fetching traffic metrics for property {property_id} "
                f"from {start_date} to {end_date}"
            )

            request = self.service.properties().runReport(
                property=f"properties/{property_id}",
                body={
                    "dateRanges": [
                        {
                            "startDate": start_date,
                            "endDate": end_date,
                        }
                    ],
                    "dimensions": [{"name": dim} for dim in dimensions],
                    "metrics": [{"name": metric} for metric in metrics],
                },
            )

            response = self._execute_request(request)

            # Parse response
            rows = response.get("rows", [])
            logger.info(f"Retrieved {len(rows)} traffic metric rows")

            return {
                "property_id": property_id,
                "start_date": start_date,
                "end_date": end_date,
                "dimensions": dimensions,
                "metrics": metrics,
                "rows": rows,
                "total_rows": len(rows),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching traffic metrics: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch traffic metrics: {str(e)}")

    def get_organic_traffic(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get organic traffic data from Google Analytics 4.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Organic traffic data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            property_id = property_id or self.property_id
            if not property_id:
                raise GoogleAPIError("Property ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            logger.info(
                f"Fetching organic traffic for property {property_id} "
                f"from {start_date} to {end_date}"
            )

            request = self.service.properties().runReport(
                property=f"properties/{property_id}",
                body={
                    "dateRanges": [
                        {
                            "startDate": start_date,
                            "endDate": end_date,
                        }
                    ],
                    "dimensions": [
                        {"name": "date"},
                        {"name": "source"},
                        {"name": "medium"},
                    ],
                    "metrics": [
                        {"name": "activeUsers"},
                        {"name": "sessions"},
                        {"name": "screenPageViews"},
                    ],
                    "dimensionFilter": {
                        "filter": {
                            "fieldName": "sessionSource",
                            "stringFilter": {
                                "matchType": "EXACT",
                                "value": "google",
                            },
                        }
                    },
                },
            )

            response = self._execute_request(request)

            # Parse response
            rows = response.get("rows", [])
            logger.info(f"Retrieved {len(rows)} organic traffic rows")

            return {
                "property_id": property_id,
                "start_date": start_date,
                "end_date": end_date,
                "organic_traffic": rows,
                "total_rows": len(rows),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching organic traffic: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch organic traffic: {str(e)}")

    def get_conversion_data(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        conversion_event: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get conversion data from Google Analytics 4.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            conversion_event: The conversion event name

        Returns:
            Conversion data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            property_id = property_id or self.property_id
            if not property_id:
                raise GoogleAPIError("Property ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            logger.info(
                f"Fetching conversion data for property {property_id} "
                f"from {start_date} to {end_date}"
            )

            request = self.service.properties().runReport(
                property=f"properties/{property_id}",
                body={
                    "dateRanges": [
                        {
                            "startDate": start_date,
                            "endDate": end_date,
                        }
                    ],
                    "dimensions": [
                        {"name": "date"},
                        {"name": "eventName"},
                    ],
                    "metrics": [
                        {"name": "eventCount"},
                        {"name": "eventValue"},
                    ],
                },
            )

            response = self._execute_request(request)

            # Parse response
            rows = response.get("rows", [])
            logger.info(f"Retrieved {len(rows)} conversion rows")

            return {
                "property_id": property_id,
                "start_date": start_date,
                "end_date": end_date,
                "conversion_data": rows,
                "total_rows": len(rows),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching conversion data: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch conversion data: {str(e)}")

    def get_user_behavior(
        self,
        property_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get user behavior data from Google Analytics 4.

        Args:
            property_id: The GA4 property ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            User behavior data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            property_id = property_id or self.property_id
            if not property_id:
                raise GoogleAPIError("Property ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            logger.info(
                f"Fetching user behavior for property {property_id} "
                f"from {start_date} to {end_date}"
            )

            request = self.service.properties().runReport(
                property=f"properties/{property_id}",
                body={
                    "dateRanges": [
                        {
                            "startDate": start_date,
                            "endDate": end_date,
                        }
                    ],
                    "dimensions": [
                        {"name": "date"},
                        {"name": "pagePath"},
                    ],
                    "metrics": [
                        {"name": "activeUsers"},
                        {"name": "sessions"},
                        {"name": "screenPageViews"},
                        {"name": "averageSessionDuration"},
                        {"name": "bounceRate"},
                    ],
                },
            )

            response = self._execute_request(request)

            # Parse response
            rows = response.get("rows", [])
            logger.info(f"Retrieved {len(rows)} user behavior rows")

            return {
                "property_id": property_id,
                "start_date": start_date,
                "end_date": end_date,
                "user_behavior": rows,
                "total_rows": len(rows),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching user behavior: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch user behavior: {str(e)}")
