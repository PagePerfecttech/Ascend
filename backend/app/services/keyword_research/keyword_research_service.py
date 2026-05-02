"""Main keyword research service."""
import logging
from typing import List, Dict, Any, Optional
from .api_integrations import KeywordAPIIntegrationManager
from .keyword_discovery import KeywordDiscoveryEngine
from .difficulty_calculator import KeywordDifficultyCalculator
from .keyword_clustering import KeywordClusteringEngine
from .long_tail_identifier import LongTailKeywordIdentifier
from .question_identifier import QuestionKeywordIdentifier
from .trend_analyzer import KeywordTrendAnalyzer
from .gap_analyzer import KeywordGapAnalyzer

logger = logging.getLogger(__name__)


class KeywordResearchService:
    """Comprehensive keyword research service."""

    def __init__(self):
        """Initialize the keyword research service."""
        self.api_manager = KeywordAPIIntegrationManager()
        self.discovery_engine = KeywordDiscoveryEngine()
        self.difficulty_calculator = KeywordDifficultyCalculator()
        self.clustering_engine = KeywordClusteringEngine()
        self.long_tail_identifier = LongTailKeywordIdentifier()
        self.question_identifier = QuestionKeywordIdentifier()
        self.trend_analyzer = KeywordTrendAnalyzer()
        self.gap_analyzer = KeywordGapAnalyzer()

    async def conduct_comprehensive_research(
        self,
        seed_keywords: List[str],
        include_long_tail: bool = True,
        include_questions: bool = True,
        include_clustering: bool = True,
        include_trends: bool = True,
        include_gap_analysis: bool = False,
        competitor_keywords: Optional[List[Dict[str, Any]]] = None,
        max_keywords: int = 100,
    ) -> Dict[str, Any]:
        """Conduct comprehensive keyword research.

        Args:
            seed_keywords: List of seed keywords
            include_long_tail: Whether to identify long-tail keywords
            include_questions: Whether to identify question keywords
            include_clustering: Whether to cluster keywords
            include_trends: Whether to analyze trends
            include_gap_analysis: Whether to analyze keyword gaps
            competitor_keywords: Optional competitor keywords for gap analysis
            max_keywords: Maximum number of keywords to discover

        Returns:
            Comprehensive keyword research result
        """
        logger.info(f"Starting comprehensive keyword research for {len(seed_keywords)} seed keywords")

        # Step 1: Discover keywords
        discovered_keywords = await self.discovery_engine.discover_keywords(
            seed_keywords, max_keywords=max_keywords
        )
        logger.info(f"Discovered {len(discovered_keywords)} keywords")

        # Step 2: Calculate difficulty for all keywords
        for keyword in discovered_keywords:
            keyword["keyword_difficulty"] = await self.difficulty_calculator.calculate_difficulty(
                keyword.get("keyword", "")
            )

        # Step 3: Identify long-tail keywords
        long_tail_keywords = []
        if include_long_tail:
            long_tail_keywords = self.long_tail_identifier.identify_long_tail_keywords(
                discovered_keywords
            )
            logger.info(f"Identified {len(long_tail_keywords)} long-tail keywords")

        # Step 4: Identify question keywords
        question_keywords = []
        if include_questions:
            question_keywords = self.question_identifier.identify_question_keywords(
                discovered_keywords
            )
            logger.info(f"Identified {len(question_keywords)} question keywords")

        # Step 5: Cluster keywords
        clusters = []
        if include_clustering:
            clusters = self.clustering_engine.cluster_by_semantic_similarity(
                [kw.get("keyword", "") for kw in discovered_keywords]
            )
            logger.info(f"Created {len(clusters)} keyword clusters")

        # Step 6: Analyze trends
        trends = {}
        if include_trends:
            for keyword in discovered_keywords[:20]:  # Analyze top 20 for trends
                trend = self.trend_analyzer.analyze_trend(
                    keyword.get("keyword", ""), []
                )
                trends[keyword.get("keyword", "")] = trend

        # Step 7: Analyze keyword gaps
        gap_analysis = None
        if include_gap_analysis and competitor_keywords:
            gap_analysis = self.gap_analyzer.analyze_keyword_gap(
                discovered_keywords, competitor_keywords
            )
            logger.info(f"Identified {gap_analysis.get('gap_keywords_count', 0)} gap keywords")

        # Calculate overall opportunity score
        opportunity_score = self._calculate_overall_opportunity_score(
            discovered_keywords, long_tail_keywords, question_keywords
        )

        # Generate recommendations
        recommendations = self._generate_research_recommendations(
            discovered_keywords, long_tail_keywords, question_keywords, gap_analysis
        )

        return {
            "seed_keywords": seed_keywords,
            "discovered_keywords": discovered_keywords,
            "long_tail_keywords": long_tail_keywords,
            "question_keywords": question_keywords,
            "clusters": clusters,
            "trends": trends,
            "gap_analysis": gap_analysis,
            "total_keywords_discovered": len(discovered_keywords),
            "opportunity_score": opportunity_score,
            "recommendations": recommendations,
        }

    async def get_keyword_metrics(self, keyword: str) -> Dict[str, Any]:
        """Get comprehensive metrics for a single keyword.

        Args:
            keyword: Keyword to analyze

        Returns:
            Keyword metrics
        """
        # Get data from APIs
        api_data = await self.api_manager.get_keyword_data_from_all_apis(keyword)

        # Calculate difficulty
        difficulty = await self.difficulty_calculator.calculate_difficulty(keyword)

        # Check if long-tail
        keyword_dict = {
            "keyword": keyword,
            "search_volume": api_data.get("search_volume", 0),
            "keyword_difficulty": difficulty,
        }
        is_long_tail = self.long_tail_identifier._is_long_tail(keyword_dict)

        # Check if question keyword
        is_question = self.question_identifier._is_question_keyword(keyword_dict)

        # Calculate featured snippet potential if question
        featured_snippet_potential = 0.0
        if is_question:
            featured_snippet_potential = (
                self.question_identifier.calculate_featured_snippet_potential(
                    keyword_dict
                )
            )

        return {
            "keyword": keyword,
            "search_volume": api_data.get("search_volume", 0),
            "keyword_difficulty": difficulty,
            "cpc": api_data.get("cpc"),
            "is_long_tail": is_long_tail,
            "is_question_keyword": is_question,
            "featured_snippet_potential": featured_snippet_potential,
            "api_sources": api_data.get("api_sources", []),
        }

    async def analyze_keyword_gap(
        self,
        target_keywords: List[Dict[str, Any]],
        competitor_keywords: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Analyze keyword gap between target and competitor.

        Args:
            target_keywords: Target domain keywords
            competitor_keywords: Competitor domain keywords

        Returns:
            Gap analysis result
        """
        return self.gap_analyzer.analyze_keyword_gap(
            target_keywords, competitor_keywords
        )

    def _calculate_overall_opportunity_score(
        self,
        discovered_keywords: List[Dict[str, Any]],
        long_tail_keywords: List[Dict[str, Any]],
        question_keywords: List[Dict[str, Any]],
    ) -> float:
        """Calculate overall opportunity score.

        Args:
            discovered_keywords: All discovered keywords
            long_tail_keywords: Long-tail keywords
            question_keywords: Question keywords

        Returns:
            Overall opportunity score (0-100)
        """
        score = 0.0

        # Low difficulty keywords (up to 30 points)
        low_difficulty = sum(
            1 for k in discovered_keywords if k.get("keyword_difficulty", 0) < 30
        )
        score += min(30, low_difficulty * 3)

        # Long-tail keywords (up to 20 points)
        score += min(20, len(long_tail_keywords) * 2)

        # Question keywords (up to 15 points)
        score += min(15, len(question_keywords) * 1.5)

        # High search volume keywords (up to 20 points)
        high_volume = sum(
            1 for k in discovered_keywords if k.get("search_volume", 0) > 1000
        )
        score += min(20, high_volume * 2)

        # Keyword diversity (up to 15 points)
        if len(discovered_keywords) > 50:
            score += 15
        elif len(discovered_keywords) > 30:
            score += 10
        elif len(discovered_keywords) > 10:
            score += 5

        return min(100.0, score)

    def _generate_research_recommendations(
        self,
        discovered_keywords: List[Dict[str, Any]],
        long_tail_keywords: List[Dict[str, Any]],
        question_keywords: List[Dict[str, Any]],
        gap_analysis: Optional[Dict[str, Any]],
    ) -> List[str]:
        """Generate recommendations based on research results.

        Args:
            discovered_keywords: All discovered keywords
            long_tail_keywords: Long-tail keywords
            question_keywords: Question keywords
            gap_analysis: Gap analysis result

        Returns:
            List of recommendations
        """
        recommendations = []

        # Recommendations based on long-tail keywords
        if long_tail_keywords:
            recommendations.append(
                f"Target {len(long_tail_keywords)} long-tail keywords for quick wins "
                "with lower competition"
            )

        # Recommendations based on question keywords
        if question_keywords:
            recommendations.append(
                f"Create content for {len(question_keywords)} question-based keywords "
                "to capture featured snippets"
            )

        # Recommendations based on difficulty distribution
        low_difficulty = sum(
            1 for k in discovered_keywords if k.get("keyword_difficulty", 0) < 30
        )
        if low_difficulty > 0:
            recommendations.append(
                f"Prioritize {low_difficulty} low-difficulty keywords "
                "for faster ranking improvements"
            )

        # Recommendations based on search volume
        high_volume = sum(
            1 for k in discovered_keywords if k.get("search_volume", 0) > 5000
        )
        if high_volume > 0:
            recommendations.append(
                f"Consider targeting {high_volume} high-volume keywords "
                "for maximum traffic potential"
            )

        # Recommendations based on gap analysis
        if gap_analysis:
            gap_count = gap_analysis.get("gap_keywords_count", 0)
            if gap_count > 0:
                recommendations.append(
                    f"Analyze {gap_count} keyword gaps where competitors rank "
                    "but you don't"
                )

        return recommendations

    async def close(self) -> None:
        """Close all resources."""
        await self.api_manager.close()
        await self.discovery_engine.close()
        await self.difficulty_calculator.close()
