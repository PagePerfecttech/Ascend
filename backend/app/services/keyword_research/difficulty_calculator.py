"""Keyword difficulty calculation engine."""
import logging
from typing import Dict, List, Any
from .api_integrations import KeywordAPIIntegrationManager

logger = logging.getLogger(__name__)


class KeywordDifficultyCalculator:
    """Calculator for keyword difficulty scores."""

    def __init__(self):
        """Initialize the difficulty calculator."""
        self.api_manager = KeywordAPIIntegrationManager()

    async def calculate_difficulty(self, keyword: str) -> float:
        """Calculate difficulty score for a keyword.

        Args:
            keyword: Keyword to calculate difficulty for

        Returns:
            Difficulty score (0-100)
        """
        # Get data from APIs
        api_data = await self.api_manager.get_keyword_data_from_all_apis(keyword)

        if not api_data:
            # Fallback to estimation
            return self._estimate_difficulty(keyword)

        # Use API difficulty score
        difficulty = api_data.get("keyword_difficulty", 0.0)
        return float(difficulty)

    async def calculate_difficulties_batch(self, keywords: List[str]) -> Dict[str, float]:
        """Calculate difficulty scores for multiple keywords.

        Args:
            keywords: List of keywords

        Returns:
            Dictionary mapping keywords to difficulty scores
        """
        difficulties = {}

        for keyword in keywords:
            difficulty = await self.calculate_difficulty(keyword)
            difficulties[keyword] = difficulty

        return difficulties

    def _estimate_difficulty(self, keyword: str) -> float:
        """Estimate keyword difficulty based on keyword characteristics.

        Args:
            keyword: Keyword to estimate difficulty for

        Returns:
            Estimated difficulty score (0-100)
        """
        word_count = len(keyword.split())
        keyword_lower = keyword.lower()

        # Base difficulty based on word count
        if word_count >= 4:
            base_difficulty = 20.0
        elif word_count == 3:
            base_difficulty = 35.0
        elif word_count == 2:
            base_difficulty = 55.0
        else:
            base_difficulty = 75.0

        # Adjust based on keyword characteristics
        # Long-tail modifiers reduce difficulty
        long_tail_modifiers = [
            "how to",
            "best",
            "cheap",
            "free",
            "easy",
            "guide",
            "tutorial",
            "tips",
            "ideas",
        ]
        for modifier in long_tail_modifiers:
            if modifier in keyword_lower:
                base_difficulty *= 0.8
                break

        # Commercial keywords increase difficulty
        commercial_terms = ["buy", "price", "cost", "deal", "discount", "coupon"]
        for term in commercial_terms:
            if term in keyword_lower:
                base_difficulty *= 1.2
                break

        # Question keywords reduce difficulty
        question_starters = ["how", "what", "why", "when", "where", "who"]
        for starter in question_starters:
            if keyword_lower.startswith(starter):
                base_difficulty *= 0.9
                break

        return min(100.0, max(0.0, base_difficulty))

    async def get_difficulty_distribution(
        self, keywords: List[str]
    ) -> Dict[str, Any]:
        """Get difficulty distribution for a set of keywords.

        Args:
            keywords: List of keywords

        Returns:
            Dictionary with difficulty distribution statistics
        """
        difficulties = await self.calculate_difficulties_batch(keywords)

        if not difficulties:
            return {}

        values = list(difficulties.values())
        values.sort()

        low_difficulty = sum(1 for d in values if d < 30)
        medium_difficulty = sum(1 for d in values if 30 <= d < 60)
        high_difficulty = sum(1 for d in values if d >= 60)

        return {
            "total_keywords": len(keywords),
            "average_difficulty": sum(values) / len(values),
            "min_difficulty": min(values),
            "max_difficulty": max(values),
            "median_difficulty": values[len(values) // 2],
            "low_difficulty_count": low_difficulty,
            "medium_difficulty_count": medium_difficulty,
            "high_difficulty_count": high_difficulty,
            "low_difficulty_percentage": (low_difficulty / len(keywords)) * 100,
            "medium_difficulty_percentage": (medium_difficulty / len(keywords)) * 100,
            "high_difficulty_percentage": (high_difficulty / len(keywords)) * 100,
        }

    async def close(self) -> None:
        """Close the calculator."""
        await self.api_manager.close()
