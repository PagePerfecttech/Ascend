"""Integrations with keyword research APIs (SEMrush, Ahrefs, Moz)."""
import logging
import os
from typing import Any, Dict, List, Optional
from .base_keyword_service import BaseKeywordService

logger = logging.getLogger(__name__)


class SEMrushIntegration(BaseKeywordService):
    """SEMrush API integration for keyword research."""

    def __init__(self):
        """Initialize SEMrush integration."""
        super().__init__()
        self.api_key = os.getenv("SEMRUSH_API_KEY", "")
        self.base_url = "https://api.semrush.com"

    async def get_keyword_data(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Get keyword data from SEMrush.

        Args:
            keyword: Keyword to research

        Returns:
            Keyword data or None if fetch fails
        """
        if not self.api_key:
            logger.warning("SEMrush API key not configured")
            return None

        try:
            # SEMrush API endpoint for keyword overview
            url = f"{self.base_url}/"
            params = {
                "type": "phrase_all",
                "key": self.api_key,
                "phrase": keyword,
                "database": "us",
            }

            response = await self.client.get(url, params=params)
            response.raise_for_status()

            # Parse SEMrush response (CSV format)
            data = self._parse_semrush_response(response.text)
            return data
        except Exception as e:
            logger.error(f"SEMrush API error for keyword '{keyword}': {str(e)}")
            return None

    def _parse_semrush_response(self, response_text: str) -> Dict[str, Any]:
        """Parse SEMrush CSV response.

        Args:
            response_text: CSV response from SEMrush

        Returns:
            Parsed keyword data
        """
        lines = response_text.strip().split("\n")
        if len(lines) < 2:
            return {}

        # Parse CSV data
        data = {}
        for line in lines[1:]:
            parts = line.split("|")
            if len(parts) >= 3:
                data["search_volume"] = int(parts[1]) if parts[1].isdigit() else 0
                data["keyword_difficulty"] = float(parts[2]) if parts[2] else 0.0
                break

        return data

    async def get_related_keywords(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get related keywords from SEMrush.

        Args:
            keyword: Seed keyword
            limit: Maximum number of related keywords

        Returns:
            List of related keywords
        """
        if not self.api_key:
            return []

        try:
            url = f"{self.base_url}/"
            params = {
                "type": "phrase_related",
                "key": self.api_key,
                "phrase": keyword,
                "database": "us",
                "limit": limit,
            }

            response = await self.client.get(url, params=params)
            response.raise_for_status()

            keywords = self._parse_related_keywords(response.text)
            return keywords
        except Exception as e:
            logger.error(f"SEMrush related keywords error: {str(e)}")
            return []

    def _parse_related_keywords(self, response_text: str) -> List[Dict[str, Any]]:
        """Parse related keywords from SEMrush response.

        Args:
            response_text: CSV response from SEMrush

        Returns:
            List of related keywords
        """
        keywords = []
        lines = response_text.strip().split("\n")

        for line in lines[1:]:
            parts = line.split("|")
            if len(parts) >= 3:
                keywords.append(
                    {
                        "keyword": parts[0],
                        "search_volume": int(parts[1]) if parts[1].isdigit() else 0,
                        "keyword_difficulty": float(parts[2]) if parts[2] else 0.0,
                    }
                )

        return keywords


class AhrefsIntegration(BaseKeywordService):
    """Ahrefs API integration for keyword research."""

    def __init__(self):
        """Initialize Ahrefs integration."""
        super().__init__()
        self.api_key = os.getenv("AHREFS_API_KEY", "")
        self.base_url = "https://api.ahrefs.com/v3"

    async def get_keyword_data(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Get keyword data from Ahrefs.

        Args:
            keyword: Keyword to research

        Returns:
            Keyword data or None if fetch fails
        """
        if not self.api_key:
            logger.warning("Ahrefs API key not configured")
            return None

        try:
            url = f"{self.base_url}/keywords/explorer"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            params = {"keywords": keyword}

            response = await self.fetch_json(url, headers=headers)
            if response and "data" in response:
                data = response["data"][0] if response["data"] else {}
                return {
                    "search_volume": data.get("search_volume", 0),
                    "keyword_difficulty": data.get("keyword_difficulty", 0.0),
                    "cpc": data.get("cpc", None),
                    "clicks": data.get("clicks", 0),
                }
            return None
        except Exception as e:
            logger.error(f"Ahrefs API error for keyword '{keyword}': {str(e)}")
            return None

    async def get_related_keywords(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get related keywords from Ahrefs.

        Args:
            keyword: Seed keyword
            limit: Maximum number of related keywords

        Returns:
            List of related keywords
        """
        if not self.api_key:
            return []

        try:
            url = f"{self.base_url}/keywords/explorer"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            params = {"keywords": keyword, "limit": limit}

            response = await self.fetch_json(url, headers=headers)
            if response and "related_keywords" in response:
                return response["related_keywords"]
            return []
        except Exception as e:
            logger.error(f"Ahrefs related keywords error: {str(e)}")
            return []


class MozIntegration(BaseKeywordService):
    """Moz API integration for keyword research."""

    def __init__(self):
        """Initialize Moz integration."""
        super().__init__()
        self.api_key = os.getenv("MOZ_API_KEY", "")
        self.base_url = "https://api.moz.com/v2"

    async def get_keyword_data(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Get keyword data from Moz.

        Args:
            keyword: Keyword to research

        Returns:
            Keyword data or None if fetch fails
        """
        if not self.api_key:
            logger.warning("Moz API key not configured")
            return None

        try:
            url = f"{self.base_url}/keyword_explorer/keyword_metrics"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            params = {"keywords": [keyword]}

            response = await self.fetch_json(url, headers=headers)
            if response and "results" in response:
                result = response["results"][0] if response["results"] else {}
                return {
                    "search_volume": result.get("monthly_searches", 0),
                    "keyword_difficulty": result.get("keyword_difficulty", 0.0),
                    "cpc": result.get("cpc", None),
                    "priority_score": result.get("priority_score", 0.0),
                }
            return None
        except Exception as e:
            logger.error(f"Moz API error for keyword '{keyword}': {str(e)}")
            return None

    async def get_related_keywords(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get related keywords from Moz.

        Args:
            keyword: Seed keyword
            limit: Maximum number of related keywords

        Returns:
            List of related keywords
        """
        if not self.api_key:
            return []

        try:
            url = f"{self.base_url}/keyword_explorer/related_keywords"
            headers = {"Authorization": f"Bearer {self.api_key}"}
            params = {"keywords": [keyword], "limit": limit}

            response = await self.fetch_json(url, headers=headers)
            if response and "results" in response:
                keywords = []
                for result in response["results"]:
                    keywords.append(
                        {
                            "keyword": result.get("keyword", ""),
                            "search_volume": result.get("monthly_searches", 0),
                            "keyword_difficulty": result.get("keyword_difficulty", 0.0),
                        }
                    )
                return keywords
            return []
        except Exception as e:
            logger.error(f"Moz related keywords error: {str(e)}")
            return []


class KeywordAPIIntegrationManager:
    """Manager for multiple keyword research API integrations."""

    def __init__(self):
        """Initialize the integration manager."""
        self.semrush = SEMrushIntegration()
        self.ahrefs = AhrefsIntegration()
        self.moz = MozIntegration()

    async def get_keyword_data_from_all_apis(self, keyword: str) -> Dict[str, Any]:
        """Get keyword data from all available APIs.

        Args:
            keyword: Keyword to research

        Returns:
            Aggregated keyword data from all APIs
        """
        results = {}

        # Try each API
        semrush_data = await self.semrush.get_keyword_data(keyword)
        if semrush_data:
            results["semrush"] = semrush_data

        ahrefs_data = await self.ahrefs.get_keyword_data(keyword)
        if ahrefs_data:
            results["ahrefs"] = ahrefs_data

        moz_data = await self.moz.get_keyword_data(keyword)
        if moz_data:
            results["moz"] = moz_data

        # Aggregate results
        aggregated = self._aggregate_keyword_data(results)
        return aggregated

    def _aggregate_keyword_data(self, api_results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate keyword data from multiple APIs.

        Args:
            api_results: Results from different APIs

        Returns:
            Aggregated keyword data
        """
        if not api_results:
            return {}

        # Calculate average search volume
        search_volumes = [
            data.get("search_volume", 0) for data in api_results.values()
        ]
        avg_search_volume = (
            sum(search_volumes) // len(search_volumes) if search_volumes else 0
        )

        # Calculate average keyword difficulty
        difficulties = [
            data.get("keyword_difficulty", 0) for data in api_results.values()
        ]
        avg_difficulty = (
            sum(difficulties) / len(difficulties) if difficulties else 0.0
        )

        # Get CPC from any available source
        cpc = None
        for data in api_results.values():
            if data.get("cpc"):
                cpc = data.get("cpc")
                break

        return {
            "search_volume": avg_search_volume,
            "keyword_difficulty": avg_difficulty,
            "cpc": cpc,
            "api_sources": list(api_results.keys()),
        }

    async def close(self) -> None:
        """Close all API connections."""
        await self.semrush.close()
        await self.ahrefs.close()
        await self.moz.close()
