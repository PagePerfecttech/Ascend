"""Long-tail keyword identification engine."""
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class LongTailKeywordIdentifier:
    """Identifier for long-tail keywords."""

    def __init__(self):
        """Initialize the long-tail identifier."""
        pass

    def identify_long_tail_keywords(
        self, keywords: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify long-tail keywords from a list.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            List of identified long-tail keywords
        """
        long_tail = []

        for keyword in keywords:
            if self._is_long_tail(keyword):
                long_tail.append(keyword)

        return long_tail

    def _is_long_tail(self, keyword: Dict[str, Any]) -> bool:
        """Check if a keyword is a long-tail keyword.

        Args:
            keyword: Keyword dictionary

        Returns:
            True if keyword is long-tail, False otherwise
        """
        keyword_str = keyword.get("keyword", "")
        word_count = len(keyword_str.split())
        search_volume = keyword.get("search_volume", 0)
        difficulty = keyword.get("keyword_difficulty", 0)

        # Long-tail criteria:
        # 1. At least 3 words
        # 2. Lower search volume (typically < 1000)
        # 3. Lower difficulty (typically < 40)
        return word_count >= 3 and search_volume < 1000 and difficulty < 40

    def calculate_long_tail_potential(
        self, keyword: Dict[str, Any]
    ) -> float:
        """Calculate the potential score for a long-tail keyword.

        Args:
            keyword: Keyword dictionary

        Returns:
            Potential score (0-100)
        """
        word_count = len(keyword.get("keyword", "").split())
        search_volume = keyword.get("search_volume", 0)
        difficulty = keyword.get("keyword_difficulty", 0)

        # Score based on characteristics
        score = 0.0

        # More words = higher potential (up to 30 points)
        word_score = min(30, (word_count - 2) * 10)
        score += word_score

        # Lower difficulty = higher potential (up to 40 points)
        difficulty_score = max(0, 40 - (difficulty * 0.4))
        score += difficulty_score

        # Moderate search volume = higher potential (up to 30 points)
        if 100 <= search_volume <= 1000:
            volume_score = 30
        elif search_volume < 100:
            volume_score = 20
        elif search_volume <= 5000:
            volume_score = 15
        else:
            volume_score = 0
        score += volume_score

        return min(100.0, score)

    def rank_long_tail_keywords(
        self, keywords: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rank long-tail keywords by potential.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            Ranked list of long-tail keywords
        """
        long_tail = self.identify_long_tail_keywords(keywords)

        # Calculate potential for each
        for keyword in long_tail:
            keyword["long_tail_potential"] = self.calculate_long_tail_potential(
                keyword
            )

        # Sort by potential
        ranked = sorted(
            long_tail, key=lambda x: x.get("long_tail_potential", 0), reverse=True
        )

        return ranked

    def get_long_tail_opportunities(
        self, keywords: List[Dict[str, Any]], limit: int = 20
    ) -> List[Dict[str, Any]]:
        """Get top long-tail keyword opportunities.

        Args:
            keywords: List of keyword dictionaries
            limit: Maximum number of opportunities to return

        Returns:
            Top long-tail keyword opportunities
        """
        ranked = self.rank_long_tail_keywords(keywords)
        return ranked[:limit]

    def analyze_long_tail_distribution(
        self, keywords: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze the distribution of long-tail keywords.

        Args:
            keywords: List of keyword dictionaries

        Returns:
            Distribution analysis
        """
        long_tail = self.identify_long_tail_keywords(keywords)

        if not long_tail:
            return {
                "total_keywords": len(keywords),
                "long_tail_count": 0,
                "long_tail_percentage": 0.0,
            }

        # Analyze by word count
        word_count_distribution = {}
        for keyword in long_tail:
            word_count = len(keyword.get("keyword", "").split())
            if word_count not in word_count_distribution:
                word_count_distribution[word_count] = 0
            word_count_distribution[word_count] += 1

        # Analyze by difficulty
        difficulty_distribution = {
            "very_easy": sum(1 for k in long_tail if k.get("keyword_difficulty", 0) < 20),
            "easy": sum(1 for k in long_tail if 20 <= k.get("keyword_difficulty", 0) < 30),
            "moderate": sum(1 for k in long_tail if 30 <= k.get("keyword_difficulty", 0) < 40),
        }

        # Analyze by search volume
        volume_distribution = {
            "very_low": sum(1 for k in long_tail if k.get("search_volume", 0) < 100),
            "low": sum(1 for k in long_tail if 100 <= k.get("search_volume", 0) < 500),
            "moderate": sum(1 for k in long_tail if 500 <= k.get("search_volume", 0) < 1000),
        }

        return {
            "total_keywords": len(keywords),
            "long_tail_count": len(long_tail),
            "long_tail_percentage": (len(long_tail) / len(keywords)) * 100 if keywords else 0,
            "word_count_distribution": word_count_distribution,
            "difficulty_distribution": difficulty_distribution,
            "volume_distribution": volume_distribution,
            "average_potential": sum(
                self.calculate_long_tail_potential(k) for k in long_tail
            ) / len(long_tail) if long_tail else 0,
        }
