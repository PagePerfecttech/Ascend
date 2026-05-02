"""Backlink analyzer for SEO analysis."""
import logging
from typing import Any, Dict, List, Optional
from app.schemas.seo_analysis import (
    BacklinkAnalysisResult,
    BacklinkMetrics,
)
from .base_analyzer import BaseAnalyzer

logger = logging.getLogger(__name__)


class BacklinkAnalyzer(BaseAnalyzer):
    """Analyzer for backlink profile and opportunities."""

    async def analyze(self, domain: str, **kwargs) -> BacklinkAnalysisResult:
        """Analyze backlink profile.

        Args:
            domain: Domain to analyze
            **kwargs: Additional arguments (can include backlink data)

        Returns:
            Backlink analysis result
        """
        # Get backlink data from kwargs or use defaults
        backlink_data = kwargs.get("backlink_data", {})

        total_backlinks = backlink_data.get("total_backlinks", 150)
        referring_domains = backlink_data.get("referring_domains", 45)
        dofollow_links = backlink_data.get("dofollow_links", 120)
        nofollow_links = backlink_data.get("nofollow_links", 30)

        # Parse backlinks
        backlinks_list = backlink_data.get("backlinks", [])
        backlinks = [self._parse_backlink(bl) for bl in backlinks_list]

        # Get top backlinks
        top_backlinks = sorted(backlinks, key=lambda x: x.quality_score, reverse=True)[:10]

        # Find backlink opportunities
        backlink_opportunities = self._find_backlink_opportunities(domain, **kwargs)

        # Get lost backlinks
        lost_backlinks = backlink_data.get("lost_backlinks", [])
        lost_backlinks_parsed = [self._parse_backlink(bl) for bl in lost_backlinks]

        # Determine link velocity
        link_velocity = self._determine_link_velocity(
            backlink_data.get("new_links_last_month", 5),
            backlink_data.get("lost_links_last_month", 2)
        )

        # Calculate overall score
        overall_score = self._calculate_overall_score(
            total_backlinks, referring_domains, dofollow_links,
            len(top_backlinks), len(lost_backlinks_parsed), link_velocity
        )

        # Generate recommendations
        recommendations = self._generate_recommendations(
            total_backlinks, referring_domains, dofollow_links,
            len(top_backlinks), len(lost_backlinks_parsed),
            backlink_opportunities, link_velocity
        )

        return BacklinkAnalysisResult(
            domain=domain,
            total_backlinks=total_backlinks,
            referring_domains=referring_domains,
            dofollow_links=dofollow_links,
            nofollow_links=nofollow_links,
            backlinks=backlinks,
            top_backlinks=top_backlinks,
            backlink_opportunities=backlink_opportunities,
            lost_backlinks=lost_backlinks_parsed,
            link_velocity=link_velocity,
            overall_score=overall_score,
            recommendations=recommendations,
        )

    def _parse_backlink(self, backlink_data: Dict[str, Any]) -> BacklinkMetrics:
        """Parse backlink data into BacklinkMetrics."""
        return BacklinkMetrics(
            source_url=backlink_data.get("source_url", ""),
            target_url=backlink_data.get("target_url", ""),
            anchor_text=backlink_data.get("anchor_text", ""),
            domain_authority=backlink_data.get("domain_authority", 30.0),
            page_authority=backlink_data.get("page_authority", 25.0),
            link_type=backlink_data.get("link_type", "dofollow"),
            relevance_score=backlink_data.get("relevance_score", 70.0),
            quality_score=backlink_data.get("quality_score", 65.0),
        )

    def _find_backlink_opportunities(self, domain: str, **kwargs) -> List[Dict[str, Any]]:
        """Find backlink opportunities."""
        opportunities = []

        # Competitor backlinks (backlinks to competitors but not to us)
        competitor_domains = kwargs.get("competitor_domains", [])
        for competitor in competitor_domains[:3]:
            opportunities.append({
                "type": "competitor_backlink",
                "source": competitor,
                "description": f"Backlinks pointing to {competitor}",
                "priority": "high",
                "estimated_value": 75,
            })

        # Broken link opportunities
        opportunities.append({
            "type": "broken_link",
            "source": "industry_sites",
            "description": "Broken links on industry-related websites",
            "priority": "high",
            "estimated_value": 70,
        })

        # Resource page opportunities
        opportunities.append({
            "type": "resource_page",
            "source": "industry_resources",
            "description": "Resource pages in your industry",
            "priority": "medium",
            "estimated_value": 60,
        })

        # Guest posting opportunities
        opportunities.append({
            "type": "guest_post",
            "source": "industry_blogs",
            "description": "Guest posting opportunities on industry blogs",
            "priority": "medium",
            "estimated_value": 65,
        })

        # Unlinked brand mentions
        opportunities.append({
            "type": "unlinked_mention",
            "source": "web_mentions",
            "description": "Brand mentions without links",
            "priority": "medium",
            "estimated_value": 55,
        })

        return opportunities

    def _determine_link_velocity(self, new_links: int, lost_links: int) -> str:
        """Determine link velocity trend."""
        net_change = new_links - lost_links

        if net_change > 0:
            return "positive"
        elif net_change < 0:
            return "negative"
        else:
            return "neutral"

    def _calculate_overall_score(
        self,
        total_backlinks: int,
        referring_domains: int,
        dofollow_links: int,
        top_backlinks_count: int,
        lost_backlinks_count: int,
        link_velocity: str,
    ) -> float:
        """Calculate overall backlink score."""
        scores = {}

        # Total backlinks (20 points)
        if total_backlinks > 500:
            scores["total"] = 20
        elif total_backlinks > 200:
            scores["total"] = 15
        elif total_backlinks > 50:
            scores["total"] = 10
        else:
            scores["total"] = 5

        # Referring domains (20 points)
        if referring_domains > 100:
            scores["domains"] = 20
        elif referring_domains > 50:
            scores["domains"] = 15
        elif referring_domains > 20:
            scores["domains"] = 10
        else:
            scores["domains"] = 5

        # Dofollow ratio (20 points)
        if total_backlinks > 0:
            dofollow_ratio = dofollow_links / total_backlinks
            scores["dofollow"] = dofollow_ratio * 20
        else:
            scores["dofollow"] = 0

        # Top quality backlinks (20 points)
        scores["quality"] = min(20, top_backlinks_count * 2)

        # Link velocity (10 points)
        if link_velocity == "positive":
            scores["velocity"] = 10
        elif link_velocity == "neutral":
            scores["velocity"] = 5
        else:
            scores["velocity"] = 0

        # Lost backlinks penalty (10 points)
        scores["lost"] = max(0, 10 - (lost_backlinks_count * 2))

        return sum(scores.values())

    def _generate_recommendations(
        self,
        total_backlinks: int,
        referring_domains: int,
        dofollow_links: int,
        top_backlinks_count: int,
        lost_backlinks_count: int,
        backlink_opportunities: List[Dict[str, Any]],
        link_velocity: str,
    ) -> List[str]:
        """Generate backlink recommendations."""
        recommendations = []

        # Low backlink count
        if total_backlinks < 50:
            recommendations.append("Build more backlinks - current count is below industry average")

        # Low referring domains
        if referring_domains < 20:
            recommendations.append("Diversify backlink sources - focus on getting links from more domains")

        # Low dofollow ratio
        if total_backlinks > 0:
            dofollow_ratio = dofollow_links / total_backlinks
            if dofollow_ratio < 0.7:
                recommendations.append("Increase dofollow backlinks - current ratio is below optimal")

        # Lost backlinks
        if lost_backlinks_count > 5:
            recommendations.append(f"Monitor and replace {lost_backlinks_count} lost backlinks")

        # Link velocity
        if link_velocity == "negative":
            recommendations.append("Reverse negative link velocity by acquiring new high-quality backlinks")

        # Backlink opportunities
        if backlink_opportunities:
            high_priority = [o for o in backlink_opportunities if o.get("priority") == "high"]
            if high_priority:
                recommendations.append(
                    f"Pursue {len(high_priority)} high-priority backlink opportunities"
                )

        # Quality backlinks
        if top_backlinks_count < 5:
            recommendations.append("Focus on acquiring backlinks from high-authority domains")

        # Competitor analysis
        recommendations.append("Analyze competitor backlinks and replicate their link-building strategies")

        return recommendations
