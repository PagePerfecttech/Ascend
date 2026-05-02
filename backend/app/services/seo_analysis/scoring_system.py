"""SEO scoring system that combines all analysis results."""
import logging
from typing import Dict, List, Optional, Any
from app.schemas.seo_analysis import (
    SEOScoringResult,
    OnPageSEOAnalysisResult,
    TechnicalSEOAuditResult,
    KeywordAnalysisResult,
    ContentAnalysisResult,
    BacklinkAnalysisResult,
    CompetitorAnalysisResult,
)

logger = logging.getLogger(__name__)


class ScoringSystem:
    """System for calculating overall SEO scores."""

    # Weight distribution for overall score
    SCORE_WEIGHTS = {
        "on_page": 0.20,
        "technical": 0.20,
        "keyword": 0.15,
        "content": 0.15,
        "backlink": 0.20,
        "competitor": 0.10,
    }

    def calculate_overall_score(
        self,
        domain: str,
        on_page_result: Optional[OnPageSEOAnalysisResult] = None,
        technical_result: Optional[TechnicalSEOAuditResult] = None,
        keyword_result: Optional[KeywordAnalysisResult] = None,
        content_result: Optional[ContentAnalysisResult] = None,
        backlink_result: Optional[BacklinkAnalysisResult] = None,
        competitor_results: Optional[List[CompetitorAnalysisResult]] = None,
    ) -> SEOScoringResult:
        """Calculate overall SEO score from all analysis results.

        Args:
            domain: Domain being analyzed
            on_page_result: On-page SEO analysis result
            technical_result: Technical SEO audit result
            keyword_result: Keyword analysis result
            content_result: Content analysis result
            backlink_result: Backlink analysis result
            competitor_results: Competitor analysis results

        Returns:
            Overall SEO scoring result
        """
        scores = {}

        # Extract scores from each analysis
        on_page_score = on_page_result.overall_score if on_page_result else 0.0
        technical_score = technical_result.overall_score if technical_result else 0.0
        keyword_score = keyword_result.opportunity_score if keyword_result else 0.0
        content_score = content_result.overall_score if content_result else 0.0
        backlink_score = backlink_result.overall_score if backlink_result else 0.0

        # Calculate competitor score (average of all competitors)
        competitor_score = 0.0
        if competitor_results:
            competitor_scores = [c.overall_competitiveness_score for c in competitor_results]
            competitor_score = sum(competitor_scores) / len(competitor_scores) if competitor_scores else 0.0

        scores["on_page"] = on_page_score
        scores["technical"] = technical_score
        scores["keyword"] = keyword_score
        scores["content"] = content_score
        scores["backlink"] = backlink_score
        scores["competitor"] = competitor_score

        # Calculate weighted overall score
        overall_score = self._calculate_weighted_score(scores)

        # Identify top priorities
        top_priorities = self._identify_top_priorities(
            on_page_result, technical_result, keyword_result,
            content_result, backlink_result, competitor_results
        )

        # Identify quick wins
        quick_wins = self._identify_quick_wins(
            on_page_result, technical_result, keyword_result,
            content_result, backlink_result
        )

        # Identify long-term strategies
        long_term_strategies = self._identify_long_term_strategies(
            on_page_result, technical_result, keyword_result,
            content_result, backlink_result, competitor_results
        )

        return SEOScoringResult(
            domain=domain,
            on_page_score=on_page_score,
            technical_score=technical_score,
            keyword_score=keyword_score,
            content_score=content_score,
            backlink_score=backlink_score,
            competitor_score=competitor_score,
            overall_seo_score=overall_score,
            score_breakdown=scores,
            top_priorities=top_priorities,
            quick_wins=quick_wins,
            long_term_strategies=long_term_strategies,
        )

    def _calculate_weighted_score(self, scores: Dict[str, float]) -> float:
        """Calculate weighted overall score.

        Args:
            scores: Dictionary of individual scores

        Returns:
            Weighted overall score (0-100)
        """
        weighted_sum = 0.0
        total_weight = 0.0

        for category, weight in self.SCORE_WEIGHTS.items():
            score = scores.get(category, 0.0)
            weighted_sum += score * weight
            total_weight += weight

        if total_weight == 0:
            return 0.0

        return min(100.0, max(0.0, weighted_sum / total_weight))

    def _identify_top_priorities(
        self,
        on_page_result: Optional[OnPageSEOAnalysisResult],
        technical_result: Optional[TechnicalSEOAuditResult],
        keyword_result: Optional[KeywordAnalysisResult],
        content_result: Optional[ContentAnalysisResult],
        backlink_result: Optional[BacklinkAnalysisResult],
        competitor_results: Optional[List[CompetitorAnalysisResult]],
    ) -> List[str]:
        """Identify top priority items to address.

        Args:
            on_page_result: On-page analysis
            technical_result: Technical analysis
            keyword_result: Keyword analysis
            content_result: Content analysis
            backlink_result: Backlink analysis
            competitor_results: Competitor analysis

        Returns:
            List of top priorities
        """
        priorities = []

        # Technical priorities (critical issues)
        if technical_result:
            critical_issues = [i for i in technical_result.issues if i.severity == "critical"]
            if critical_issues:
                priorities.append(f"Fix {len(critical_issues)} critical technical issues")

        # On-page priorities
        if on_page_result:
            if on_page_result.overall_score < 50:
                priorities.append("Significantly improve on-page SEO factors")
            high_severity_issues = [i for i in on_page_result.issues if i.severity in ["high", "critical"]]
            if high_severity_issues:
                priorities.append(f"Address {len(high_severity_issues)} high-severity on-page issues")

        # Backlink priorities
        if backlink_result:
            if backlink_result.total_backlinks < 50:
                priorities.append("Build more backlinks - current profile is weak")
            if backlink_result.lost_backlinks:
                priorities.append(f"Replace {len(backlink_result.lost_backlinks)} lost backlinks")

        # Content priorities
        if content_result:
            if content_result.overall_score < 50:
                priorities.append("Improve content quality and optimization")

        # Competitor priorities
        if competitor_results:
            for competitor in competitor_results:
                if competitor.content_gap_keywords:
                    priorities.append(
                        f"Create content for {len(competitor.content_gap_keywords)} gap keywords"
                    )
                    break

        return priorities[:5]  # Return top 5 priorities

    def _identify_quick_wins(
        self,
        on_page_result: Optional[OnPageSEOAnalysisResult],
        technical_result: Optional[TechnicalSEOAuditResult],
        keyword_result: Optional[KeywordAnalysisResult],
        content_result: Optional[ContentAnalysisResult],
        backlink_result: Optional[BacklinkAnalysisResult],
    ) -> List[str]:
        """Identify quick wins - easy improvements with high impact.

        Args:
            on_page_result: On-page analysis
            technical_result: Technical analysis
            keyword_result: Keyword analysis
            content_result: Content analysis
            backlink_result: Backlink analysis

        Returns:
            List of quick wins
        """
        quick_wins = []

        # On-page quick wins
        if on_page_result:
            if not on_page_result.title:
                quick_wins.append("Add missing title tag")
            if not on_page_result.meta_description:
                quick_wins.append("Add missing meta description")
            if not on_page_result.h1_tags:
                quick_wins.append("Add H1 tag with target keyword")
            if on_page_result.images_count > 0 and on_page_result.images_with_alt_text < on_page_result.images_count:
                quick_wins.append(f"Add alt text to {on_page_result.images_count - on_page_result.images_with_alt_text} images")

        # Technical quick wins
        if technical_result:
            if not technical_result.has_sitemap:
                quick_wins.append("Create and submit sitemap.xml")
            if not technical_result.has_robots_txt:
                quick_wins.append("Create robots.txt file")
            if not technical_result.ssl_configured:
                quick_wins.append("Configure SSL/HTTPS")

        # Keyword quick wins
        if keyword_result:
            low_difficulty = [k for k in keyword_result.analyzed_keywords if k.keyword_difficulty < 30]
            if low_difficulty:
                quick_wins.append(f"Target {len(low_difficulty)} low-difficulty keywords")

        # Content quick wins
        if content_result:
            if content_result.word_count < 500:
                quick_wins.append("Expand content to 1,500+ words")
            if content_result.readability_score < 60:
                quick_wins.append("Improve content readability")

        return quick_wins[:5]  # Return top 5 quick wins

    def _identify_long_term_strategies(
        self,
        on_page_result: Optional[OnPageSEOAnalysisResult],
        technical_result: Optional[TechnicalSEOAuditResult],
        keyword_result: Optional[KeywordAnalysisResult],
        content_result: Optional[ContentAnalysisResult],
        backlink_result: Optional[BacklinkAnalysisResult],
        competitor_results: Optional[List[CompetitorAnalysisResult]],
    ) -> List[str]:
        """Identify long-term strategies for sustained growth.

        Args:
            on_page_result: On-page analysis
            technical_result: Technical analysis
            keyword_result: Keyword analysis
            content_result: Content analysis
            backlink_result: Backlink analysis
            competitor_results: Competitor analysis

        Returns:
            List of long-term strategies
        """
        strategies = []

        # Content strategy
        if keyword_result:
            if keyword_result.long_tail_keywords:
                strategies.append(
                    f"Build long-tail keyword strategy around {len(keyword_result.long_tail_keywords)} keywords"
                )
            if keyword_result.keyword_gaps:
                strategies.append(
                    f"Develop content strategy for {len(keyword_result.keyword_gaps)} gap keywords"
                )

        # Link building strategy
        if backlink_result:
            if backlink_result.backlink_opportunities:
                strategies.append(
                    f"Execute link-building strategy targeting {len(backlink_result.backlink_opportunities)} opportunities"
                )

        # Competitor strategy
        if competitor_results:
            for competitor in competitor_results:
                if competitor.content_gap_keywords:
                    strategies.append(
                        "Develop content strategy to outrank competitors on gap keywords"
                    )
                    break

        # Technical optimization
        if technical_result:
            if technical_result.core_web_vitals_score < 75:
                strategies.append("Implement comprehensive Core Web Vitals optimization program")

        # Content quality
        if content_result:
            strategies.append("Build comprehensive content library covering all search intents")

        # Brand authority
        strategies.append("Build brand authority through consistent content and link acquisition")

        return strategies[:5]  # Return top 5 strategies

    def get_score_interpretation(self, score: float) -> str:
        """Get interpretation of a score.

        Args:
            score: Score value (0-100)

        Returns:
            Interpretation string
        """
        if score >= 80:
            return "Excellent - Strong SEO foundation"
        elif score >= 60:
            return "Good - Solid SEO performance"
        elif score >= 40:
            return "Fair - Needs improvement"
        elif score >= 20:
            return "Poor - Significant issues"
        else:
            return "Critical - Major SEO problems"

    def get_score_recommendations_by_category(self, scores: Dict[str, float]) -> Dict[str, str]:
        """Get recommendations for each score category.

        Args:
            scores: Dictionary of scores by category

        Returns:
            Dictionary of recommendations by category
        """
        recommendations = {}

        for category, score in scores.items():
            if score >= 80:
                recommendations[category] = "Maintain current performance"
            elif score >= 60:
                recommendations[category] = "Good performance - minor improvements possible"
            elif score >= 40:
                recommendations[category] = "Needs improvement - focus on key issues"
            else:
                recommendations[category] = "Critical - requires immediate attention"

        return recommendations
