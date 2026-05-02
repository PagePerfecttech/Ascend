"""Keyword discovery engine."""
import logging
from typing import List, Dict, Any, Set
from .api_integrations import KeywordAPIIntegrationManager

logger = logging.getLogger(__name__)


class KeywordDiscoveryEngine:
    """Engine for discovering keywords from seed keywords."""

    def __init__(self):
        """Initialize the keyword discovery engine."""
        self.api_manager = KeywordAPIIntegrationManager()

    async def discover_keywords(
        self, seed_keywords: List[str], max_keywords: int = 100
    ) -> List[Dict[str, Any]]:
        """Discover keywords from seed keywords.

        Args:
            seed_keywords: List of seed keywords to expand
            max_keywords: Maximum number of keywords to discover

        Returns:
            List of discovered keywords with metrics
        """
        discovered = {}
        seen_keywords: Set[str] = set(seed_keywords)

        # Discover related keywords for each seed keyword
        for seed in seed_keywords:
            if len(discovered) >= max_keywords:
                break

            related = await self._get_related_keywords(seed)
            for keyword_data in related:
                keyword = keyword_data.get("keyword", "").lower()
                if keyword and keyword not in seen_keywords:
                    seen_keywords.add(keyword)
                    discovered[keyword] = keyword_data

                    if len(discovered) >= max_keywords:
                        break

        return list(discovered.values())

    async def _get_related_keywords(self, keyword: str) -> List[Dict[str, Any]]:
        """Get related keywords from APIs.

        Args:
            keyword: Seed keyword

        Returns:
            List of related keywords
        """
        related = []

        # Try each API
        semrush_related = await self.api_manager.semrush.get_related_keywords(keyword)
        if semrush_related:
            related.extend(semrush_related)

        ahrefs_related = await self.api_manager.ahrefs.get_related_keywords(keyword)
        if ahrefs_related:
            related.extend(ahrefs_related)

        moz_related = await self.api_manager.moz.get_related_keywords(keyword)
        if moz_related:
            related.extend(moz_related)

        # Deduplicate and sort by search volume
        unique_keywords = {}
        for kw in related:
            kw_lower = kw.get("keyword", "").lower()
            if kw_lower not in unique_keywords:
                unique_keywords[kw_lower] = kw
            else:
                # Keep the one with higher search volume
                if kw.get("search_volume", 0) > unique_keywords[kw_lower].get(
                    "search_volume", 0
                ):
                    unique_keywords[kw_lower] = kw

        # Sort by search volume
        sorted_keywords = sorted(
            unique_keywords.values(),
            key=lambda x: x.get("search_volume", 0),
            reverse=True,
        )

        return sorted_keywords[:50]

    async def expand_keyword_cluster(
        self, primary_keyword: str, depth: int = 2
    ) -> List[Dict[str, Any]]:
        """Expand a keyword cluster with multiple levels of related keywords.

        Args:
            primary_keyword: Primary keyword to expand
            depth: Number of levels to expand

        Returns:
            List of keywords in the cluster
        """
        cluster = {primary_keyword.lower(): {"keyword": primary_keyword}}
        to_process = [primary_keyword]
        processed = set()

        for _ in range(depth):
            next_level = []
            for keyword in to_process:
                if keyword in processed:
                    continue

                processed.add(keyword)
                related = await self._get_related_keywords(keyword)

                for kw_data in related[:10]:  # Limit to top 10 per level
                    kw_lower = kw_data.get("keyword", "").lower()
                    if kw_lower not in cluster:
                        cluster[kw_lower] = kw_data
                        next_level.append(kw_data.get("keyword", ""))

            to_process = next_level

        return list(cluster.values())

    async def close(self) -> None:
        """Close the discovery engine."""
        await self.api_manager.close()
