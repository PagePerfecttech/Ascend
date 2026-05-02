"""Competitor analyzer for SEO analysis."""
import logging
from typing import Any, Dict, List, Optional
from app.schemas.seo_analysis import (
    CompetitorAnalysisResult,
    CompetitorKeywordRanking,
)
from .base_analyzer import BaseAnalyzer

logger = logging.getLogger(__name__)


class CompetitorAnalyzer(BaseAnalyzer):
    """Analyzer for competitor analysis and intelligence."""

    async def analyze(
        self,
        target_domain: str,
        competitor_domain: str,
        target_keywords: Optional[List[str]] = None,
        **kwargs
    ) -> CompetitorAnalysisResult:
        """Analyze competitor and compare with target domain.

        Args:
            target_domain: Our domain
            competitor_domain: Competitor domain to analyze
            target_keywords: Keywords to analyze
            **kwargs: Additional arguments

        Returns:
            Competitor analysis result
        """
        target_keywords = target_keywords or []

        # Get competitor keyword rankings
        competitor_keywords = self._get_competitor_keywords(competitor_domain, **kwargs)

        # Get target domain keyword rankings
        target_keywords_rankings = self._get_target_keywords(target_domain, target_keywords, **kwargs)

        # Identify content gaps
        content_gap_keywords = self._identify_content_gaps(
            competitor_keywords, target_keywords_rankings
        )

        # Calculate backlink gap
        competitor_backlinks = kwargs.get("competitor_backlinks", 200)
        target_backlinks = kwargs.get("target_backlinks", 100)
        backlink_gap = competitor_backlinks - target_backlinks

        # Calculate traffic gap
        competitor_traffic = kwargs.get("competitor_traffic", 5000)
        target_traffic = kwargs.get("target_traffic", 2000)
        estimated_traffic_gap = competitor_traffic - target_traffic

        # Get strategy summaries
        content_strategy = self._analyze_content_strategy(competitor_domain, **kwargs)
        link_strategy = self._analyze_link_strategy(competitor_domain, **kwargs)

        # Identify competitive advantages and disadvantages
        advantages, disadvantages = self._identify_competitive_position(
            target_keywords_rankings, competitor_keywords, backlink_gap
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            content_gap_keywords, backlink_gap, estimated_traffic_gap,
            advantages, disadvantages
        )

        # Calculate competitiveness score
        competitiveness_score = self._calculate_competitiveness_score(
            len(content_gap_keywords), backlink_gap, estimated_traffic_gap,
            len(advantages), len(disadvantages)
        )

        return CompetitorAnalysisResult(
            competitor_domain=competitor_domain,
            target_domain=target_domain,
            competitor_keywords=competitor_keywords,
            target_keywords=target_keywords_rankings,
            content_gap_keywords=content_gap_keywords,
            backlink_gap=backlink_gap,
            estimated_traffic_gap=estimated_traffic_gap,
            content_strategy_summary=content_strategy,
            link_building_strategy_summary=link_strategy,
            competitive_advantage_areas=advantages,
            competitive_disadvantage_areas=disadvantages,
            recommendations=recommendations,
            overall_competitiveness_score=competitiveness_score,
        )

    def _get_competitor_keywords(self, domain: str, **kwargs) -> List[CompetitorKeywordRanking]:
        """Get competitor's top keywords."""
        competitor_data = kwargs.get("competitor_data", {}).get(domain, {})
        keywords_data = competitor_data.get("keywords", [])

        keywords = []
        for kw_data in keywords_data[:20]:  # Top 20 keywords
            keywords.append(CompetitorKeywordRanking(
                keyword=kw_data.get("keyword", ""),
                ranking_position=kw_data.get("ranking_position", 10),
                search_volume=kw_data.get("search_volume", 1000),
                traffic_estimate=kw_data.get("traffic_estimate", 100),
            ))

        return keywords

    def _get_target_keywords(
        self,
        domain: str,
        keywords: List[str],
        **kwargs
    ) -> List[CompetitorKeywordRanking]:
        """Get target domain's keyword rankings."""
        target_data = kwargs.get("target_data", {}).get(domain, {})
        keywords_data = target_data.get("keywords", {})

        rankings = []
        for keyword in keywords:
            kw_data = keywords_data.get(keyword, {})
            rankings.append(CompetitorKeywordRanking(
                keyword=keyword,
                ranking_position=kw_data.get("ranking_position", 50),
                search_volume=kw_data.get("search_volume", 1000),
                traffic_estimate=kw_data.get("traffic_estimate", 50),
            ))

        return rankings

    def _identify_content_gaps(
        self,
        competitor_keywords: List[CompetitorKeywordRanking],
        target_keywords: List[CompetitorKeywordRanking],
    ) -> List[str]:
        """Identify content gaps - keywords competitor ranks for but we don't."""
        target_keyword_set = {kw.keyword for kw in target_keywords}
        gaps = []

        for kw in competitor_keywords:
            if kw.keyword not in target_keyword_set and kw.ranking_position <= 10:
                gaps.append(kw.keyword)

        return gaps[:10]  # Return top 10 gaps

    def _analyze_content_strategy(self, domain: str, **kwargs) -> str:
        """Analyze competitor's content strategy."""
        competitor_data = kwargs.get("competitor_data", {}).get(domain, {})

        content_types = competitor_data.get("content_types", {})
        blog_posts = content_types.get("blog_posts", 0)
        guides = content_types.get("guides", 0)
        videos = content_types.get("videos", 0)

        strategy_parts = []

        if blog_posts > 50:
            strategy_parts.append(f"Heavy focus on blog content ({blog_posts} posts)")
        if guides > 10:
            strategy_parts.append(f"Comprehensive guides ({guides} guides)")
        if videos > 5:
            strategy_parts.append(f"Video content strategy ({videos} videos)")

        if not strategy_parts:
            strategy_parts.append("Balanced content approach")

        return "; ".join(strategy_parts)

    def _analyze_link_strategy(self, domain: str, **kwargs) -> str:
        """Analyze competitor's link-building strategy."""
        competitor_data = kwargs.get("competitor_data", {}).get(domain, {})

        link_sources = competitor_data.get("link_sources", {})
        guest_posts = link_sources.get("guest_posts", 0)
        resource_pages = link_sources.get("resource_pages", 0)
        press_releases = link_sources.get("press_releases", 0)
        partnerships = link_sources.get("partnerships", 0)

        strategy_parts = []

        if guest_posts > 10:
            strategy_parts.append(f"Active guest posting ({guest_posts} posts)")
        if resource_pages > 5:
            strategy_parts.append(f"Resource page links ({resource_pages} links)")
        if press_releases > 5:
            strategy_parts.append(f"Press release distribution ({press_releases} releases)")
        if partnerships > 5:
            strategy_parts.append(f"Strategic partnerships ({partnerships} links)")

        if not strategy_parts:
            strategy_parts.append("Organic link acquisition")

        return "; ".join(strategy_parts)

    def _identify_competitive_position(
        self,
        target_keywords: List[CompetitorKeywordRanking],
        competitor_keywords: List[CompetitorKeywordRanking],
        backlink_gap: int,
    ) -> tuple[List[str], List[str]]:
        """Identify competitive advantages and disadvantages."""
        advantages = []
        disadvantages = []

        # Check keyword rankings
        target_top_10 = sum(1 for kw in target_keywords if kw.ranking_position <= 10)
        competitor_top_10 = sum(1 for kw in competitor_keywords if kw.ranking_position <= 10)

        if target_top_10 > competitor_top_10:
            advantages.append(f"Better top-10 rankings ({target_top_10} vs {competitor_top_10})")
        elif target_top_10 < competitor_top_10:
            disadvantages.append(f"Fewer top-10 rankings ({target_top_10} vs {competitor_top_10})")

        # Check backlink gap
        if backlink_gap < 0:
            advantages.append(f"Stronger backlink profile ({abs(backlink_gap)} more links)")
        elif backlink_gap > 50:
            disadvantages.append(f"Significant backlink gap ({backlink_gap} fewer links)")

        # Check keyword diversity
        target_keywords_count = len(target_keywords)
        competitor_keywords_count = len(competitor_keywords)

        if target_keywords_count > competitor_keywords_count:
            advantages.append(f"More keyword diversity ({target_keywords_count} keywords)")
        else:
            disadvantages.append(f"Less keyword diversity ({target_keywords_count} vs {competitor_keywords_count})")

        return advantages or ["Competitive position is similar"], disadvantages or ["No major disadvantages"]

    def _calculate_competitiveness_score(
        self,
        content_gap_count: int,
        backlink_gap: int,
        traffic_gap: int,
        advantages_count: int,
        disadvantages_count: int,
    ) -> float:
        """Calculate overall competitiveness score."""
        score = 50.0  # Start at neutral

        # Content gaps (more gaps = more opportunities = higher score)
        score += min(20, content_gap_count * 2)

        # Backlink gap (negative gap = we're ahead = higher score)
        if backlink_gap < 0:
            score += min(15, abs(backlink_gap) * 0.1)
        else:
            score -= min(15, backlink_gap * 0.05)

        # Traffic gap (negative gap = we're ahead = higher score)
        if traffic_gap < 0:
            score += min(15, abs(traffic_gap) * 0.01)
        else:
            score -= min(15, traffic_gap * 0.005)

        # Advantages vs disadvantages
        score += (advantages_count - disadvantages_count) * 5

        return max(0.0, min(100.0, score))

    def _generate_recommendations(
        self,
        content_gap_keywords: List[str],
        backlink_gap: int,
        traffic_gap: int,
        advantages: List[str],
        disadvantages: List[str],
    ) -> List[str]:
        """Generate competitor analysis recommendations."""
        recommendations = []

        # Content gap opportunities
        if content_gap_keywords:
            recommendations.append(
                f"Create content for {len(content_gap_keywords)} gap keywords: {', '.join(content_gap_keywords[:3])}"
            )

        # Backlink strategy
        if backlink_gap > 50:
            recommendations.append(
                f"Implement aggressive link-building strategy to close {backlink_gap} link gap"
            )
        elif backlink_gap > 0:
            recommendations.append(
                f"Acquire {backlink_gap} more high-quality backlinks to match competitor"
            )

        # Traffic opportunities
        if traffic_gap > 1000:
            recommendations.append(
                f"Focus on high-traffic keywords to close {traffic_gap} traffic gap"
            )

        # Leverage advantages
        if advantages:
            recommendations.append(
                f"Leverage competitive advantages: {advantages[0]}"
            )

        # Address disadvantages
        if disadvantages:
            recommendations.append(
                f"Address competitive disadvantages: {disadvantages[0]}"
            )

        # Reverse engineer competitor strategy
        recommendations.append(
            "Analyze competitor's top-performing content and create better alternatives"
        )

        return recommendations
