"""Base analyzer class for SEO analysis."""
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import httpx
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseAnalyzer(ABC):
    """Base class for all SEO analyzers."""

    def __init__(self, timeout: int = 30):
        """Initialize the base analyzer.

        Args:
            timeout: Request timeout in seconds
        """
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)

    async def close(self) -> None:
        """Close the HTTP client."""
        await self.client.aclose()

    async def fetch_url(self, url: str) -> Optional[str]:
        """Fetch URL content.

        Args:
            url: URL to fetch

        Returns:
            HTML content or None if fetch fails
        """
        try:
            response = await self.client.get(url, follow_redirects=True)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"Failed to fetch {url}: {str(e)}")
            return None

    async def fetch_json(self, url: str, headers: Optional[Dict[str, str]] = None) -> Optional[Dict[str, Any]]:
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

    @abstractmethod
    async def analyze(self, domain: str, **kwargs) -> Dict[str, Any]:
        """Perform analysis.

        Args:
            domain: Domain to analyze
            **kwargs: Additional arguments

        Returns:
            Analysis result
        """
        pass

    def _get_timestamp(self) -> str:
        """Get current timestamp in ISO format."""
        return datetime.utcnow().isoformat()

    def _calculate_score(self, metrics: Dict[str, float], weights: Dict[str, float]) -> float:
        """Calculate weighted score.

        Args:
            metrics: Dictionary of metric values (0-100)
            weights: Dictionary of weights for each metric

        Returns:
            Weighted score (0-100)
        """
        if not metrics or not weights:
            return 0.0

        total_weight = sum(weights.values())
        if total_weight == 0:
            return 0.0

        weighted_sum = sum(
            metrics.get(key, 0) * weight
            for key, weight in weights.items()
        )

        return min(100.0, max(0.0, weighted_sum / total_weight))
