"""Base keyword research service."""
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import httpx
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseKeywordService(ABC):
    """Base class for keyword research services."""

    def __init__(self, timeout: int = 30):
        """Initialize the base keyword service.

        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)

    async def close(self) -> None:
        """Close the HTTP client."""
        await self.client.aclose()

    async def fetch_json(
        self, url: str, headers: Optional[Dict[str, str]] = None
    ) -> Optional[Dict[str, Any]]:
        """Fetch JSON from URL.

        Args:
            url: URL to fetch
            headers: Optional headers

        Returns:
            JSON data or None if fetch fails
        """
        try:
            response = await self.client.get(url, headers=headers, follow_redirects=True)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Failed to fetch JSON from {url}: {str(e)}")
            return None

    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        return datetime.utcnow().isoformat()

    @abstractmethod
    async def get_keyword_data(self, keyword: str) -> Optional[Dict[str, Any]]:
        """Get keyword data from API.

        Args:
            keyword: Keyword to research

        Returns:
            Keyword data or None if fetch fails
        """
        pass
