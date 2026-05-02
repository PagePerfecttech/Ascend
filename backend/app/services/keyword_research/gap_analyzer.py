"""Keyword gap analysis engine."""
import logging
from typing import List, Dict, Any, Set

logger = logging.getLogger(__name__)


class KeywordGapAnalyzer:
    """Analyzer for keyword gaps between target and competitors."""

    def __init__(self):
        """Initialize the gap analyzer."""
        pass

    def analyze_keyword_gap(
        self,
        target_keywords: List[Dict[str, Any]],
        competitor_keywords: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Analyze keyword gap between target and competitor.

        Args:
            target_keywords: List of target domain keywords
            competitor_keywords: List of competitor domain keywords

        Returns:
            Gap analysis result
        """
        target_kw_set = {
            kw.get("keyword", "").lower() for kw in target_keywords
        }
        competitor_kw_set = {
            kw.get("keyword", "").lower() for kw in competitor_keywords
        }

        # Find gap keywords (competitor has but target doesn't)
        gap_keywords_set = competitor_kw_set - target_kw_set

        # Get full data for gap keywords
        gap_keywords = [
            kw for kw in competitor_keywords
            if kw.get("keyword", "").lower() in gap_keywords_set
        ]

        # Sort by search volume
        gap_keywords.sort(
            key=lambda x: x.get("search_volume", 0), reverse=True
        )

        # Calculate opportunity score
        opportunity_score = self._calculate_gap_opportunity_score(gap_keywords)

        return {
            "target_keywords_count": len(target_kw_set),
            "competitor_keywords_count": len(competitor_kw_set),
            "gap_keywords_count": len(gap_keywords),
            "gap_percentage": (len(gap_keywords) / len(competitor_kw_set)) * 100 if competitor_kw_set else 0,
            "gap_keywords": gap_keywords[:50],  # Top 50 gaps
            "opportunity_score": opportunity_score,
            "total_gap_search_volume": sum(
                kw.get("search_volume", 0) for kw in gap_keywords
            ),
            "average_gap_difficulty": sum(
                kw.get("keyword_difficulty", 0) for kw in gap_keywords
            ) / len(gap_keywords) if gap_keywords else 0,
        }

    def _calculate_gap_opportunity_score(
        self, gap_keywords: List[Dict[str, Any]]
    ) -> float:
        """Calculate opportunity score for gap keywords.

        Args:
            gap_keywords: List of gap keywords

        Returns:
            Opportunity score (0-100)
        """
        if not gap_keywords:
            return 0.0

        score = 0.0

        # High search volume keywords (up to 30 points)
        high_volume = sum(
            1 for k in gap_keywords if k.get("search_volume", 0) > 1000
        )
        score += min(30, high_volume * 3)

        # Low difficulty keywords (up to 40 points)
        low_difficulty = sum(
            1 for k in gap_keywords if k.get("keyword_difficulty", 0) < 40
        )
        score += min(40, low_difficulty * 4)

        # Moderate difficulty keywords (up to 20 points)
        moderate_difficulty = sum(
            1 for k in gap_keywords if 40 <= k.get("keyword_difficulty", 0) < 60
        )
        score += min(20, moderate_difficulty * 2)

        # Long-tail keywords (up to 10 points)
        long_tail = sum(
            1 for k in gap_keywords if len(k.get("keyword", "").split()) >= 3
        )
        score += min(10, long_tail)

        return min(100.0, score)

    def find_quick_win_keywords(
        self,
        target_keywords: List[Dict[str, Any]],
        competitor_keywords: List[Dict[str, Any]],
        difficulty_threshold: float = 40.0,
        volume_threshold: int = 100,
    ) -> List[Dict[str, Any]]:
        """Find quick win keywords (low difficulty, decent volume).

        Args:
            target_keywords: List of target domain keywords
            competitor_keywords: List of competitor domain keywords
            difficulty_threshold: Maximum difficulty for quick wins
            volume_threshold: Minimum search volume for quick wins

        Returns:
            List of quick win keywords
        """
        gap_analysis = self.analyze_keyword_gap(target_keywords, competitor_keywords)
        gap_keywords = gap_analysis.get("gap_keywords", [])

        quick_wins = [
            kw for kw in gap_keywords
            if kw.get("keyword_difficulty", 0) <= difficulty_threshold
            and kw.get("search_volume", 0) >= volume_threshold
        ]

        # Sort by opportunity (high volume, low difficulty)
        quick_wins.sort(
            key=lambda x: (
                x.get("search_volume", 0) / (x.get("keyword_difficulty", 1) + 1)
            ),
            reverse=True,
        )

        return quick_wins[:20]

    def find_strategic_keywords(
        self,
        target_keywords: List[Dict[str, Any]],
        competitor_keywords: List[Dict[str, Any]],
        difficulty_threshold: float = 60.0,
        volume_threshold: int = 1000,
    ) -> List[Dict[str, Any]]:
        """Find strategic keywords (higher difficulty but high volume).

        Args:
            target_keywords: List of target domain keywords
            competitor_keywords: List of competitor domain keywords
            difficulty_threshold: Maximum difficulty for strategic keywords
            volume_threshold: Minimum search volume for strategic keywords

        Returns:
            List of strategic keywords
        """
        gap_analysis = self.analyze_keyword_gap(target_keywords, competitor_keywords)
        gap_keywords = gap_analysis.get("gap_keywords", [])

        strategic = [
            kw for kw in gap_keywords
            if kw.get("keyword_difficulty", 0) <= difficulty_threshold
            and kw.get("search_volume", 0) >= volume_threshold
        ]

        # Sort by search volume
        strategic.sort(
            key=lambda x: x.get("search_volume", 0), reverse=True
        )

        return strategic[:20]

    def analyze_multiple_competitors(
        self,
        target_keywords: List[Dict[str, Any]],
        competitors: List[Dict[str, List[Dict[str, Any]]]],
    ) -> Dict[str, Any]:
        """Analyze keyword gaps against multiple competitors.

        Args:
            target_keywords: List of target domain keywords
            competitors: List of competitor data dictionaries with 'name' and 'keywords'

        Returns:
            Multi-competitor gap analysis
        """
        target_kw_set = {
            kw.get("keyword", "").lower() for kw in target_keywords
        }

        all_competitor_keywords = {}
        competitor_analyses = []

        for competitor in competitors:
            competitor_name = competitor.get("name", "Unknown")
            competitor_kws = competitor.get("keywords", [])

            analysis = self.analyze_keyword_gap(target_keywords, competitor_kws)
            competitor_analyses.append({
                "competitor": competitor_name,
                **analysis,
            })

            # Collect all competitor keywords
            for kw in competitor_kws:
                kw_lower = kw.get("keyword", "").lower()
                if kw_lower not in all_competitor_keywords:
                    all_competitor_keywords[kw_lower] = kw

        # Find keywords that appear in multiple competitors
        competitor_keyword_counts = {}
        for competitor in competitors:
            for kw in competitor.get("keywords", []):
                kw_lower = kw.get("keyword", "").lower()
                if kw_lower not in competitor_keyword_counts:
                    competitor_keyword_counts[kw_lower] = 0
                competitor_keyword_counts[kw_lower] += 1

        # Find keywords that appear in all competitors
        common_gap_keywords = [
            all_competitor_keywords[kw]
            for kw, count in competitor_keyword_counts.items()
            if count == len(competitors) and kw not in target_kw_set
        ]

        # Sort by search volume
        common_gap_keywords.sort(
            key=lambda x: x.get("search_volume", 0), reverse=True
        )

        return {
            "target_keywords_count": len(target_kw_set),
            "competitor_count": len(competitors),
            "competitor_analyses": competitor_analyses,
            "common_gap_keywords": common_gap_keywords[:30],
            "common_gap_count": len(common_gap_keywords),
            "total_unique_competitor_keywords": len(all_competitor_keywords),
            "average_gap_per_competitor": sum(
                a.get("gap_keywords_count", 0) for a in competitor_analyses
            ) / len(competitor_analyses) if competitor_analyses else 0,
        }

    def get_gap_recommendations(
        self,
        target_keywords: List[Dict[str, Any]],
        competitor_keywords: List[Dict[str, Any]],
    ) -> List[str]:
        """Get recommendations based on keyword gap analysis.

        Args:
            target_keywords: List of target domain keywords
            competitor_keywords: List of competitor domain keywords

        Returns:
            List of recommendations
        """
        gap_analysis = self.analyze_keyword_gap(target_keywords, competitor_keywords)
        recommendations = []

        gap_count = gap_analysis.get("gap_keywords_count", 0)
        gap_percentage = gap_analysis.get("gap_percentage", 0)
        opportunity_score = gap_analysis.get("opportunity_score", 0)

        # Recommendation based on gap size
        if gap_percentage > 50:
            recommendations.append(
                f"Significant keyword gap detected ({gap_percentage:.1f}%). "
                "Consider expanding your keyword strategy to cover competitor keywords."
            )
        elif gap_percentage > 30:
            recommendations.append(
                f"Moderate keyword gap ({gap_percentage:.1f}%). "
                "Identify and target high-opportunity gap keywords."
            )

        # Recommendation based on opportunity score
        if opportunity_score > 70:
            recommendations.append(
                "High-opportunity gap keywords identified. "
                "Prioritize creating content for low-difficulty, high-volume gap keywords."
            )
        elif opportunity_score > 50:
            recommendations.append(
                "Moderate-opportunity gap keywords available. "
                "Focus on quick-win keywords with low difficulty."
            )

        # Recommendation based on total gap search volume
        total_gap_volume = gap_analysis.get("total_gap_search_volume", 0)
        if total_gap_volume > 100000:
            recommendations.append(
                f"Gap keywords represent {total_gap_volume:,} monthly searches. "
                "This is a significant traffic opportunity."
            )

        return recommendations
