"""Keyword analyzer for SEO analysis."""
import logging
from typing import Any, Dict, List, Optional
from app.schemas.seo_analysis import (
    KeywordAnalysisResult,
    KeywordMetrics,
)
from .base_analyzer import BaseAnalyzer

logger = logging.getLogger(__name__)


class KeywordAnalyzer(BaseAnalyzer):
    """Analyzer for keyword research and analysis."""

    async def analyze(self, target_keywords: List[str], **kwargs) -> KeywordAnalysisResult:
        """Analyze keywords.

        Args:
            target_keywords: List of target keywords to analyze
            **kwargs: Additional arguments (can include keyword data)

        Returns:
            Keyword analysis result
        """
        analyzed_keywords = []
        long_tail_keywords = []
        question_keywords = []
        semantic_variations = []
        keyword_gaps = []

        # Analyze each target keyword
        for keyword in target_keywords:
            metrics = self._analyze_keyword(keyword, **kwargs)
            analyzed_keywords.append(metrics)

            # Identify long-tail variations
            if len(keyword.split()) >= 3:
                long_tail_keywords.append(metrics)

            # Identify question-based keywords
            if keyword.lower().startswith(("how", "what", "why", "when", "where", "who")):
                question_keywords.append(metrics)

        # Generate semantic variations
        semantic_variations = self._generate_semantic_variations(target_keywords)

        # Identify keyword gaps (keywords competitors rank for but we don't)
        keyword_gaps = self._identify_keyword_gaps(target_keywords, **kwargs)

        # Calculate opportunity score
        opportunity_score = self._calculate_opportunity_score(
            analyzed_keywords, long_tail_keywords, keyword_gaps
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            analyzed_keywords, long_tail_keywords, question_keywords, keyword_gaps
        )

        return KeywordAnalysisResult(
            target_keywords=target_keywords,
            analyzed_keywords=analyzed_keywords,
            long_tail_keywords=long_tail_keywords,
            question_keywords=question_keywords,
            semantic_variations=semantic_variations,
            keyword_gaps=keyword_gaps,
            opportunity_score=opportunity_score,
            recommendations=recommendations,
        )

    def _analyze_keyword(self, keyword: str, **kwargs) -> KeywordMetrics:
        """Analyze a single keyword.

        Args:
            keyword: Keyword to analyze
            **kwargs: Additional data

        Returns:
            Keyword metrics
        """
        # Get keyword data from kwargs or use defaults
        keyword_data = kwargs.get("keyword_data", {}).get(keyword, {})

        search_volume = keyword_data.get("search_volume", self._estimate_search_volume(keyword))
        keyword_difficulty = keyword_data.get("keyword_difficulty", self._estimate_difficulty(keyword))
        search_intent = keyword_data.get("search_intent", self._determine_search_intent(keyword))
        trend = keyword_data.get("trend", "stable")
        cpc = keyword_data.get("cpc", None)
        competition_level = self._determine_competition_level(keyword_difficulty)

        return KeywordMetrics(
            keyword=keyword,
            search_volume=search_volume,
            keyword_difficulty=keyword_difficulty,
            search_intent=search_intent,
            trend=trend,
            cpc=cpc,
            competition_level=competition_level,
        )

    def _estimate_search_volume(self, keyword: str) -> int:
        """Estimate search volume for a keyword."""
        # Simplified estimation based on keyword characteristics
        word_count = len(keyword.split())
        base_volume = 1000

        # Long-tail keywords typically have lower volume
        if word_count >= 4:
            return base_volume // (word_count * 2)
        elif word_count == 3:
            return base_volume // 2
        elif word_count == 2:
            return base_volume
        else:
            return base_volume * 3

    def _estimate_difficulty(self, keyword: str) -> float:
        """Estimate keyword difficulty."""
        # Simplified difficulty estimation
        word_count = len(keyword.split())

        # Longer keywords are typically easier
        if word_count >= 4:
            return 20.0
        elif word_count == 3:
            return 35.0
        elif word_count == 2:
            return 55.0
        else:
            return 75.0

    def _determine_search_intent(self, keyword: str) -> str:
        """Determine search intent for a keyword."""
        keyword_lower = keyword.lower()

        # Commercial intent indicators
        commercial_terms = ["buy", "price", "cost", "deal", "discount", "coupon", "review"]
        if any(term in keyword_lower for term in commercial_terms):
            return "commercial"

        # Transactional intent indicators
        transactional_terms = ["how to", "tutorial", "guide", "steps", "process"]
        if any(term in keyword_lower for term in transactional_terms):
            return "transactional"

        # Navigational intent indicators
        navigational_terms = ["login", "sign in", "app", "official"]
        if any(term in keyword_lower for term in navigational_terms):
            return "navigational"

        # Default to informational
        return "informational"

    def _determine_competition_level(self, difficulty: float) -> str:
        """Determine competition level based on difficulty."""
        if difficulty < 30:
            return "low"
        elif difficulty < 60:
            return "medium"
        else:
            return "high"

    def _generate_semantic_variations(self, keywords: List[str]) -> List[str]:
        """Generate semantic variations of keywords."""
        variations = []

        for keyword in keywords:
            words = keyword.split()

            # Add singular/plural variations
            if words[-1].endswith("s"):
                variations.append(" ".join(words[:-1] + [words[-1][:-1]]))
            else:
                variations.append(" ".join(words + [words[-1] + "s"]))

            # Add common modifiers
            modifiers = ["best", "top", "cheap", "free", "easy", "quick"]
            for modifier in modifiers:
                variations.append(f"{modifier} {keyword}")

        return list(set(variations))

    def _identify_keyword_gaps(self, target_keywords: List[str], **kwargs) -> List[KeywordMetrics]:
        """Identify keyword gaps (opportunities)."""
        gaps = []

        # Generate related keywords that might be gaps
        for keyword in target_keywords:
            related = self._generate_related_keywords(keyword)
            for related_keyword in related[:3]:  # Top 3 related keywords
                metrics = self._analyze_keyword(related_keyword, **kwargs)
                # Only include if difficulty is reasonable
                if metrics.keyword_difficulty < 50:
                    gaps.append(metrics)

        return gaps[:5]  # Return top 5 gaps

    def _generate_related_keywords(self, keyword: str) -> List[str]:
        """Generate related keywords."""
        words = keyword.split()
        related = []

        # Add variations with common prefixes/suffixes
        prefixes = ["best", "top", "cheap", "free", "easy"]
        suffixes = ["tips", "guide", "tutorial", "ideas", "tools"]

        for prefix in prefixes:
            related.append(f"{prefix} {keyword}")

        for suffix in suffixes:
            related.append(f"{keyword} {suffix}")

        return related

    def _calculate_opportunity_score(
        self,
        analyzed_keywords: List[KeywordMetrics],
        long_tail_keywords: List[KeywordMetrics],
        keyword_gaps: List[KeywordMetrics],
    ) -> float:
        """Calculate overall keyword opportunity score."""
        if not analyzed_keywords:
            return 0.0

        # Score based on keyword characteristics
        score = 0.0

        # Low difficulty keywords are opportunities (up to 30 points)
        low_difficulty = sum(1 for k in analyzed_keywords if k.keyword_difficulty < 30)
        score += min(30, low_difficulty * 10)

        # Long-tail keywords are opportunities (up to 20 points)
        score += min(20, len(long_tail_keywords) * 5)

        # Keyword gaps are opportunities (up to 30 points)
        score += min(30, len(keyword_gaps) * 6)

        # High search volume keywords are valuable (up to 20 points)
        high_volume = sum(1 for k in analyzed_keywords if k.search_volume > 1000)
        score += min(20, high_volume * 5)

        return min(100.0, score)

    def _generate_recommendations(
        self,
        analyzed_keywords: List[KeywordMetrics],
        long_tail_keywords: List[KeywordMetrics],
        question_keywords: List[KeywordMetrics],
        keyword_gaps: List[KeywordMetrics],
    ) -> List[str]:
        """Generate keyword recommendations."""
        recommendations = []

        # Recommend targeting low-difficulty keywords
        low_difficulty = [k for k in analyzed_keywords if k.keyword_difficulty < 30]
        if low_difficulty:
            recommendations.append(
                f"Target {len(low_difficulty)} low-difficulty keywords for quick wins"
            )

        # Recommend long-tail keywords
        if long_tail_keywords:
            recommendations.append(
                f"Focus on {len(long_tail_keywords)} long-tail keywords with lower competition"
            )

        # Recommend question-based keywords for featured snippets
        if question_keywords:
            recommendations.append(
                f"Optimize for {len(question_keywords)} question-based keywords to capture featured snippets"
            )

        # Recommend filling keyword gaps
        if keyword_gaps:
            recommendations.append(
                f"Create content for {len(keyword_gaps)} keyword gap opportunities"
            )

        # Recommend high-volume keywords
        high_volume = [k for k in analyzed_keywords if k.search_volume > 5000]
        if high_volume:
            recommendations.append(
                f"Consider targeting {len(high_volume)} high-volume keywords for maximum traffic"
            )

        # Recommend commercial keywords
        commercial = [k for k in analyzed_keywords if k.search_intent == "commercial"]
        if commercial:
            recommendations.append(
                f"Prioritize {len(commercial)} commercial keywords for revenue potential"
            )

        return recommendations
