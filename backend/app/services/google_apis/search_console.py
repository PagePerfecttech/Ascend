"""Google Search Console API integration."""
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from app.services.google_apis.base_client import BaseGoogleClient, GoogleAPIError
from app.core.config import settings

logger = logging.getLogger(__name__)


class SearchConsoleClient(BaseGoogleClient):
    """Google Search Console API client."""

    SERVICE_NAME = "webmasters"
    SERVICE_VERSION = "v3"
    SCOPES = [
        "https://www.googleapis.com/auth/webmasters",
        "https://www.googleapis.com/auth/webmasters.readonly",
    ]

    def get_search_analytics(
        self,
        site_url: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        dimensions: Optional[List[str]] = None,
        row_limit: int = 25000,
    ) -> Dict[str, Any]:
        """Get search analytics data from Search Console.

        Args:
            site_url: The site URL (defaults to configured site)
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            dimensions: List of dimensions (query, page, country, device, searchType)
            row_limit: Maximum number of rows to return

        Returns:
            Search analytics data with impressions, clicks, CTR, position

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            site_url = site_url or settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
            if not site_url:
                raise GoogleAPIError("Site URL not configured")

            # Default to last 90 days if not specified
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                start_date = (datetime.now() - timedelta(days=90)).strftime("%Y-%m-%d")

            # Default dimensions
            if not dimensions:
                dimensions = ["query", "page"]

            logger.info(
                f"Fetching search analytics for {site_url} "
                f"from {start_date} to {end_date}"
            )

            request = self.service.searchanalytics().query(
                siteUrl=site_url,
                body={
                    "startDate": start_date,
                    "endDate": end_date,
                    "dimensions": dimensions,
                    "rowLimit": row_limit,
                },
            )

            response = self._execute_request(request)

            # Parse response
            rows = response.get("rows", [])
            logger.info(f"Retrieved {len(rows)} search analytics rows")

            return {
                "site_url": site_url,
                "start_date": start_date,
                "end_date": end_date,
                "dimensions": dimensions,
                "rows": rows,
                "total_rows": len(rows),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching search analytics: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch search analytics: {str(e)}")

    def get_crawl_statistics(
        self, site_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get crawl statistics from Search Console.

        Args:
            site_url: The site URL (defaults to configured site)

        Returns:
            Crawl statistics including crawl rate and errors

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            site_url = site_url or settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
            if not site_url:
                raise GoogleAPIError("Site URL not configured")

            logger.info(f"Fetching crawl statistics for {site_url}")

            request = self.service.urlcrawlerrorscounts().query(siteUrl=site_url)
            response = self._execute_request(request)

            logger.info(f"Retrieved crawl statistics for {site_url}")

            return {
                "site_url": site_url,
                "crawl_statistics": response.get("countPerTypes", []),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching crawl statistics: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch crawl statistics: {str(e)}")

    def get_indexation_status(
        self, site_url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get indexation status from Search Console.

        Args:
            site_url: The site URL (defaults to configured site)

        Returns:
            Indexation status including indexed and excluded pages

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            site_url = site_url or settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
            if not site_url:
                raise GoogleAPIError("Site URL not configured")

            logger.info(f"Fetching indexation status for {site_url}")

            request = self.service.sitemaps().list(siteUrl=site_url)
            response = self._execute_request(request)

            logger.info(f"Retrieved indexation status for {site_url}")

            return {
                "site_url": site_url,
                "sitemaps": response.get("sitemap", []),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching indexation status: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch indexation status: {str(e)}")

    def get_ranking_data(
        self,
        site_url: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get ranking data (keywords and positions) from Search Console.

        Args:
            site_url: The site URL (defaults to configured site)
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format

        Returns:
            Ranking data with keywords and average positions

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            # Get search analytics with query dimension to get ranking data
            analytics = self.get_search_analytics(
                site_url=site_url,
                start_date=start_date,
                end_date=end_date,
                dimensions=["query", "page"],
            )

            # Process rows to extract ranking data
            ranking_data = []
            for row in analytics.get("rows", []):
                ranking_data.append(
                    {
                        "keyword": row.get("keys", [None])[0],
                        "page": row.get("keys", [None, None])[1] if len(row.get("keys", [])) > 1 else None,
                        "impressions": row.get("impressions", 0),
                        "clicks": row.get("clicks", 0),
                        "ctr": row.get("ctr", 0),
                        "position": row.get("position", 0),
                    }
                )

            logger.info(f"Retrieved {len(ranking_data)} ranking records")

            return {
                "site_url": analytics["site_url"],
                "start_date": analytics["start_date"],
                "end_date": analytics["end_date"],
                "ranking_data": ranking_data,
                "total_keywords": len(ranking_data),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching ranking data: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch ranking data: {str(e)}")

    def get_url_inspection_data(
        self, site_url: Optional[str] = None, url: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get URL inspection data from Search Console.

        Args:
            site_url: The site URL (defaults to configured site)
            url: The specific URL to inspect

        Returns:
            URL inspection data including indexation status and issues

        Raises:
            GoogleAPIError: If the API request fails
        """
        try:
            site_url = site_url or settings.GOOGLE_SEARCH_CONSOLE_SITE_URL
            if not site_url or not url:
                raise GoogleAPIError("Site URL and URL are required")

            logger.info(f"Fetching URL inspection data for {url}")

            request = self.service.urlInspection().index().inspect(
                body={
                    "inspectionUrl": url,
                    "siteUrl": site_url,
                }
            )

            response = self._execute_request(request)

            logger.info(f"Retrieved URL inspection data for {url}")

            return {
                "url": url,
                "site_url": site_url,
                "inspection_result": response.get("inspectionResult", {}),
            }

        except GoogleAPIError:
            raise
        except Exception as e:
            logger.error(f"Error fetching URL inspection data: {str(e)}")
            raise GoogleAPIError(f"Failed to fetch URL inspection data: {str(e)}")
