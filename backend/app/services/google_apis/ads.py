"""Google Ads API integration."""
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from app.services.google_apis.base_client import BaseGoogleClient, GoogleAPIError
from app.core.config import settings

logger = logging.getLogger(__name__)


class AdsClient(BaseGoogleClient):
    """Google Ads API client."""

    SERVICE_NAME = "googleads"
    SERVICE_VERSION = "v16"
    SCOPES = [
        "https://www.googleapis.com/auth/adwords",
    ]

    def __init__(self, customer_id: Optional[str] = None):
        """Initialize the Ads client.

        Args:
            customer_id: The Google Ads customer ID
        """
        self.customer_id = customer_id
        super().__init__()

    def get_campaign_data(
        self,
        customer_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get campaign performance data from Google Ads.

        Args:
            customer_id: The Google Ads customer ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Campaign performance data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            customer_id = customer_id or self.customer_id
            if not customer_id:
                raise GoogleAPIError("Customer ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            logger.info(
                f"Fetching campaign data for customer {customer_id} "
                f"from {start_date} to {end_date}"
            )

            # Build GAQL query
            query = f"""
                SELECT
                    campaign.id,
                    campaign.name,
                    campaign.status,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.conversion_value
                FROM campaign
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                ORDER BY campaign.id
            """

            request = self.service.customers().searchStream(
                customerId=customer_id,
                body={"query": query},
            )

            response = self._execute_request(request)

            # Parse response
            campaigns = []
            for batch in response:
                for row in batch.get("results", []):
                    campaigns.append(
                        {
                            "campaign_id": row.get("campaign", {}).get("id"),
                            "campaign_name": row.get("campaign", {}).get("name"),
                            "campaign_status": row.get("campaign", {}).get("status"),
                            "impressions": row.get("metrics", {}).get("impressions", 0),
                            "clicks": row.get("metrics", {}).get("clicks", 0),
                            "cost": row.get("metrics", {}).get("cost_micros", 0) / 1_000_000,
                            "conversions": row.get("metrics", {}).get("conversions", 0),
                            "conversion_value": row.get("metrics", {}).get("conversion_value", 0),
                        }
                    )

            logger.info(f"Retrieved {len(campaigns)} campaigns")

            return {
                "customer_id": customer_id,
                "start_date": start_date,
                "end_date": end_date,
                "campaigns": campaigns,
                "total_campaigns": len(campaigns),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching campaign data: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch campaign data: {str(e)}")

    def get_keyword_data(
        self,
        customer_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get keyword performance data from Google Ads.

        Args:
            customer_id: The Google Ads customer ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Keyword performance data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            customer_id = customer_id or self.customer_id
            if not customer_id:
                raise GoogleAPIError("Customer ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            logger.info(
                f"Fetching keyword data for customer {customer_id} "
                f"from {start_date} to {end_date}"
            )

            # Build GAQL query
            query = f"""
                SELECT
                    ad_group.id,
                    ad_group.name,
                    ad_group_criterion.keyword.text,
                    ad_group_criterion.keyword.match_type,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.conversion_value
                FROM ad_group_criterion
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                AND ad_group_criterion.type = 'KEYWORD'
                ORDER BY metrics.impressions DESC
            """

            request = self.service.customers().searchStream(
                customerId=customer_id,
                body={"query": query},
            )

            response = self._execute_request(request)

            # Parse response
            keywords = []
            for batch in response:
                for row in batch.get("results", []):
                    keywords.append(
                        {
                            "ad_group_id": row.get("ad_group", {}).get("id"),
                            "ad_group_name": row.get("ad_group", {}).get("name"),
                            "keyword": row.get("ad_group_criterion", {}).get("keyword", {}).get("text"),
                            "match_type": row.get("ad_group_criterion", {}).get("keyword", {}).get("match_type"),
                            "impressions": row.get("metrics", {}).get("impressions", 0),
                            "clicks": row.get("metrics", {}).get("clicks", 0),
                            "cost": row.get("metrics", {}).get("cost_micros", 0) / 1_000_000,
                            "conversions": row.get("metrics", {}).get("conversions", 0),
                            "conversion_value": row.get("metrics", {}).get("conversion_value", 0),
                        }
                    )

            logger.info(f"Retrieved {len(keywords)} keywords")

            return {
                "customer_id": customer_id,
                "start_date": start_date,
                "end_date": end_date,
                "keywords": keywords,
                "total_keywords": len(keywords),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching keyword data: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch keyword data: {str(e)}")

    def get_ad_group_data(
        self,
        customer_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get ad group performance data from Google Ads.

        Args:
            customer_id: The Google Ads customer ID
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Ad group performance data

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            customer_id = customer_id or self.customer_id
            if not customer_id:
                raise GoogleAPIError("Customer ID not configured")

            # Default to last 30 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

            logger.info(
                f"Fetching ad group data for customer {customer_id} "
                f"from {start_date} to {end_date}"
            )

            # Build GAQL query
            query = f"""
                SELECT
                    campaign.id,
                    campaign.name,
                    ad_group.id,
                    ad_group.name,
                    ad_group.status,
                    metrics.impressions,
                    metrics.clicks,
                    metrics.cost_micros,
                    metrics.conversions,
                    metrics.conversion_value
                FROM ad_group
                WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
                ORDER BY ad_group.id
            """

            request = self.service.customers().searchStream(
                customerId=customer_id,
                body={"query": query},
            )

            response = self._execute_request(request)

            # Parse response
            ad_groups = []
            for batch in response:
                for row in batch.get("results", []):
                    ad_groups.append(
                        {
                            "campaign_id": row.get("campaign", {}).get("id"),
                            "campaign_name": row.get("campaign", {}).get("name"),
                            "ad_group_id": row.get("ad_group", {}).get("id"),
                            "ad_group_name": row.get("ad_group", {}).get("name"),
                            "ad_group_status": row.get("ad_group", {}).get("status"),
                            "impressions": row.get("metrics", {}).get("impressions", 0),
                            "clicks": row.get("metrics", {}).get("clicks", 0),
                            "cost": row.get("metrics", {}).get("cost_micros", 0) / 1_000_000,
                            "conversions": row.get("metrics", {}).get("conversions", 0),
                            "conversion_value": row.get("metrics", {}).get("conversion_value", 0),
                        }
                    )

            logger.info(f"Retrieved {len(ad_groups)} ad groups")

            return {
                "customer_id": customer_id,
                "start_date": start_date,
                "end_date": end_date,
                "ad_groups": ad_groups,
                "total_ad_groups": len(ad_groups),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching ad group data: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch ad group data: {str(e)}")
