"""Competitor backlink analysis service."""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class CompetitorBacklinkAnalyzer:
    """Analyzes competitor backlink profiles and identifies link building opportunities."""

    def __init__(self):
        """Initialize the competitor backlink analyzer."""
        self.analysis_cache = {}

    async def analyze_competitor_backlinks(
        self,
        competitor_domain: str,
        our_domain: str,
        target_keywords: List[str],
    ) -> Dict[str, Any]:
        """Analyze competitor backlinks and identify opportunities.

        Args:
            competitor_domain: Competitor domain to analyze
            our_domain: Our domain for comparison
            target_keywords: Target keywords for relevance filtering

        Returns:
            Comprehensive competitor backlink analysis
        """
        # Get competitor backlinks
        competitor_backlinks = await self._get_competitor_backlinks(competitor_domain)

        # Get our backlinks
        our_backlinks = await self._get_our_backlinks(our_domain)

        # Identify backlinks we don't have
        missing_backlinks = await self._identify_missing_backlinks(
            competitor_backlinks, our_backlinks
        )

        # Analyze backlink profile
        profile_analysis = await self._analyze_backlink_profile(competitor_backlinks)

        # Identify link building opportunities
        opportunities = await self._identify_opportunities(
            missing_backlinks, target_keywords
        )

        # Calculate competitive gap
        competitive_gap = await self._calculate_competitive_gap(
            competitor_backlinks, our_backlinks
        )

        return {
            "competitor_domain": competitor_domain,
            "our_domain": our_domain,
            "analysis_date": datetime.utcnow().isoformat(),
            "competitor_backlink_count": len(competitor_backlinks),
            "our_backlink_count": len(our_backlinks),
            "missing_backlinks_count": len(missing_backlinks),
            "profile_analysis": profile_analysis,
            "opportunities": opportunities,
            "competitive_gap": competitive_gap,
            "recommendations": await self._generate_recommendations(
                profile_analysis, opportunities, competitive_gap
            ),
        }

    async def compare_multiple_competitors(
        self,
        our_domain: str,
        competitor_domains: List[str],
        target_keywords: List[str],
    ) -> Dict[str, Any]:
        """Compare backlink profiles across multiple competitors.

        Args:
            our_domain: Our domain
            competitor_domains: List of competitor domains
            target_keywords: Target keywords

        Returns:
            Comparative analysis across competitors
        """
        analyses = []
        for competitor in competitor_domains:
            analysis = await self.analyze_competitor_backlinks(
                competitor, our_domain, target_keywords
            )
            analyses.append(analysis)

        # Calculate aggregate insights
        aggregate_insights = await self._calculate_aggregate_insights(analyses)

        return {
            "our_domain": our_domain,
            "competitors_analyzed": len(competitor_domains),
            "individual_analyses": analyses,
            "aggregate_insights": aggregate_insights,
            "top_opportunities": await self._identify_top_opportunities(analyses),
            "competitive_positioning": await self._assess_competitive_positioning(
                our_domain, analyses
            ),
        }

    async def identify_link_gaps(
        self,
        our_domain: str,
        competitor_domains: List[str],
    ) -> Dict[str, Any]:
        """Identify specific link gaps where competitors have links we don't.

        Args:
            our_domain: Our domain
            competitor_domains: List of competitor domains

        Returns:
            Link gap analysis
        """
        all_competitor_sources = set()
        our_sources = set()

        # Collect all competitor sources
        for competitor in competitor_domains:
            competitor_backlinks = await self._get_competitor_backlinks(competitor)
            for backlink in competitor_backlinks:
                all_competitor_sources.add(backlink.get("source_url"))

        # Get our sources
        our_backlinks = await self._get_our_backlinks(our_domain)
        for backlink in our_backlinks:
            our_sources.add(backlink.get("source_url"))

        # Calculate gaps
        gap_sources = all_competitor_sources - our_sources
        gap_analysis = await self._analyze_gap_sources(list(gap_sources))

        return {
            "our_domain": our_domain,
            "competitors_analyzed": len(competitor_domains),
            "total_competitor_sources": len(all_competitor_sources),
            "our_sources": len(our_sources),
            "gap_sources_count": len(gap_sources),
            "gap_percentage": (len(gap_sources) / len(all_competitor_sources) * 100)
            if all_competitor_sources
            else 0,
            "gap_analysis": gap_analysis,
            "priority_gaps": await self._prioritize_gaps(gap_analysis),
        }

    async def track_competitor_link_changes(
        self,
        competitor_domain: str,
        previous_analysis: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Track changes in competitor backlink profile over time.

        Args:
            competitor_domain: Competitor domain
            previous_analysis: Previous analysis for comparison

        Returns:
            Change tracking analysis
        """
        current_analysis = await self.analyze_competitor_backlinks(
            competitor_domain, "", []
        )

        previous_count = previous_analysis.get("competitor_backlink_count", 0)
        current_count = current_analysis.get("competitor_backlink_count", 0)
        link_change = current_count - previous_count

        # Identify new links
        new_links = await self._identify_new_links(
            current_analysis.get("competitor_backlinks", []),
            previous_analysis.get("competitor_backlinks", []),
        )

        # Identify lost links
        lost_links = await self._identify_lost_links(
            current_analysis.get("competitor_backlinks", []),
            previous_analysis.get("competitor_backlinks", []),
        )

        return {
            "competitor_domain": competitor_domain,
            "previous_analysis_date": previous_analysis.get("analysis_date"),
            "current_analysis_date": current_analysis.get("analysis_date"),
            "previous_backlink_count": previous_count,
            "current_backlink_count": current_count,
            "link_change": link_change,
            "link_change_percentage": (link_change / previous_count * 100)
            if previous_count > 0
            else 0,
            "new_links": new_links,
            "lost_links": lost_links,
            "new_link_sources": await self._analyze_new_link_sources(new_links),
            "change_trend": "increasing" if link_change > 0 else "decreasing",
        }

    async def _get_competitor_backlinks(self, domain: str) -> List[Dict[str, Any]]:
        """Get backlinks for a competitor domain."""
        # This would integrate with external APIs like Ahrefs, SEMrush, Moz
        # For now, returning mock data structure
        return [
            {
                "source_url": f"https://example{i}.com/article",
                "anchor_text": "keyword phrase",
                "domain_authority": 50 + i * 5,
                "page_authority": 40 + i * 3,
                "link_type": "dofollow" if i % 2 == 0 else "nofollow",
                "discovered_at": (datetime.utcnow() - timedelta(days=i)).isoformat(),
            }
            for i in range(1, 11)
        ]

    async def _get_our_backlinks(self, domain: str) -> List[Dict[str, Any]]:
        """Get backlinks for our domain."""
        # This would integrate with external APIs
        # For now, returning mock data structure
        return [
            {
                "source_url": f"https://example{i}.com/article",
                "anchor_text": "our brand",
                "domain_authority": 45 + i * 4,
                "page_authority": 35 + i * 2,
                "link_type": "dofollow",
                "discovered_at": (datetime.utcnow() - timedelta(days=i * 2)).isoformat(),
            }
            for i in range(1, 6)
        ]

    async def _identify_missing_backlinks(
        self,
        competitor_backlinks: List[Dict[str, Any]],
        our_backlinks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Identify backlinks competitor has that we don't."""
        our_sources = {bl.get("source_url") for bl in our_backlinks}
        missing = [bl for bl in competitor_backlinks if bl.get("source_url") not in our_sources]
        return missing

    async def _analyze_backlink_profile(
        self, backlinks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze overall backlink profile characteristics."""
        if not backlinks:
            return {
                "total_backlinks": 0,
                "average_domain_authority": 0,
                "average_page_authority": 0,
                "dofollow_percentage": 0,
                "top_sources": [],
            }

        domain_authorities = [bl.get("domain_authority", 0) for bl in backlinks]
        page_authorities = [bl.get("page_authority", 0) for bl in backlinks]
        dofollow_count = sum(1 for bl in backlinks if bl.get("link_type") == "dofollow")

        # Get top sources by authority
        top_sources = sorted(
            backlinks, key=lambda x: x.get("domain_authority", 0), reverse=True
        )[:5]

        return {
            "total_backlinks": len(backlinks),
            "average_domain_authority": sum(domain_authorities) / len(domain_authorities),
            "average_page_authority": sum(page_authorities) / len(page_authorities),
            "dofollow_percentage": (dofollow_count / len(backlinks) * 100),
            "top_sources": [
                {
                    "source_url": s.get("source_url"),
                    "domain_authority": s.get("domain_authority"),
                }
                for s in top_sources
            ],
            "link_type_distribution": {
                "dofollow": dofollow_count,
                "nofollow": len(backlinks) - dofollow_count,
            },
        }

    async def _identify_opportunities(
        self,
        missing_backlinks: List[Dict[str, Any]],
        target_keywords: List[str],
    ) -> List[Dict[str, Any]]:
        """Identify link building opportunities from missing backlinks."""
        opportunities = []

        for backlink in missing_backlinks[:10]:  # Top 10 opportunities
            relevance_score = await self._calculate_relevance_score(
                backlink, target_keywords
            )

            if relevance_score > 40:  # Only include relevant opportunities
                opportunities.append(
                    {
                        "source_url": backlink.get("source_url"),
                        "domain_authority": backlink.get("domain_authority"),
                        "page_authority": backlink.get("page_authority"),
                        "relevance_score": relevance_score,
                        "link_type": backlink.get("link_type"),
                        "priority": "high"
                        if relevance_score > 70
                        else "medium"
                        if relevance_score > 50
                        else "low",
                        "estimated_value": backlink.get("domain_authority", 0) * 1.5,
                    }
                )

        return sorted(opportunities, key=lambda x: x.get("estimated_value", 0), reverse=True)

    async def _calculate_competitive_gap(
        self,
        competitor_backlinks: List[Dict[str, Any]],
        our_backlinks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Calculate competitive gap in backlink profiles."""
        competitor_authority = sum(bl.get("domain_authority", 0) for bl in competitor_backlinks)
        our_authority = sum(bl.get("domain_authority", 0) for bl in our_backlinks)

        gap = competitor_authority - our_authority
        gap_percentage = (gap / competitor_authority * 100) if competitor_authority > 0 else 0

        return {
            "competitor_total_authority": competitor_authority,
            "our_total_authority": our_authority,
            "authority_gap": gap,
            "gap_percentage": gap_percentage,
            "gap_assessment": "significant"
            if gap_percentage > 50
            else "moderate"
            if gap_percentage > 20
            else "small",
        }

    async def _generate_recommendations(
        self,
        profile_analysis: Dict[str, Any],
        opportunities: List[Dict[str, Any]],
        competitive_gap: Dict[str, Any],
    ) -> List[str]:
        """Generate recommendations based on analysis."""
        recommendations = []

        if competitive_gap.get("gap_percentage", 0) > 50:
            recommendations.append(
                "Significant authority gap detected. Prioritize high-quality link acquisition."
            )

        if opportunities:
            recommendations.append(
                f"Found {len(opportunities)} link opportunities from competitor analysis."
            )

        if profile_analysis.get("dofollow_percentage", 0) < 70:
            recommendations.append("Focus on acquiring dofollow links for better SEO impact.")

        if len(opportunities) > 0:
            top_opportunity = opportunities[0]
            recommendations.append(
                f"Top priority: {top_opportunity.get('source_url')} (DA: {top_opportunity.get('domain_authority')})"
            )

        return recommendations

    async def _calculate_relevance_score(
        self, backlink: Dict[str, Any], target_keywords: List[str]
    ) -> float:
        """Calculate relevance score for a backlink."""
        # This would analyze the backlink source for keyword relevance
        # For now, returning a mock score
        return 60.0

    async def _identify_new_links(
        self,
        current_backlinks: List[Dict[str, Any]],
        previous_backlinks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Identify new links acquired since previous analysis."""
        previous_sources = {bl.get("source_url") for bl in previous_backlinks}
        new_links = [bl for bl in current_backlinks if bl.get("source_url") not in previous_sources]
        return new_links

    async def _identify_lost_links(
        self,
        current_backlinks: List[Dict[str, Any]],
        previous_backlinks: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Identify links lost since previous analysis."""
        current_sources = {bl.get("source_url") for bl in current_backlinks}
        lost_links = [bl for bl in previous_backlinks if bl.get("source_url") not in current_sources]
        return lost_links

    async def _analyze_new_link_sources(
        self, new_links: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze characteristics of newly acquired links."""
        if not new_links:
            return {"count": 0, "average_authority": 0}

        authorities = [nl.get("domain_authority", 0) for nl in new_links]
        return {
            "count": len(new_links),
            "average_authority": sum(authorities) / len(authorities),
            "highest_authority": max(authorities),
            "lowest_authority": min(authorities),
        }

    async def _calculate_aggregate_insights(
        self, analyses: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate aggregate insights across multiple competitor analyses."""
        if not analyses:
            return {}

        total_backlinks = sum(a.get("competitor_backlink_count", 0) for a in analyses)
        avg_backlinks = total_backlinks / len(analyses) if analyses else 0

        return {
            "total_competitor_backlinks": total_backlinks,
            "average_backlinks_per_competitor": avg_backlinks,
            "competitors_analyzed": len(analyses),
            "common_link_sources": await self._identify_common_sources(analyses),
        }

    async def _identify_common_sources(
        self, analyses: List[Dict[str, Any]]
    ) -> List[str]:
        """Identify common link sources across competitors."""
        # This would extract common sources from analyses
        return []

    async def _identify_top_opportunities(
        self, analyses: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify top opportunities across all competitor analyses."""
        all_opportunities = []
        for analysis in analyses:
            all_opportunities.extend(analysis.get("opportunities", []))

        return sorted(
            all_opportunities, key=lambda x: x.get("estimated_value", 0), reverse=True
        )[:10]

    async def _assess_competitive_positioning(
        self, our_domain: str, analyses: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Assess our competitive positioning based on backlink analysis."""
        if not analyses:
            return {}

        avg_competitor_backlinks = sum(
            a.get("competitor_backlink_count", 0) for a in analyses
        ) / len(analyses)

        return {
            "average_competitor_backlinks": avg_competitor_backlinks,
            "positioning": "strong" if avg_competitor_backlinks < 50 else "competitive",
        }

    async def _analyze_gap_sources(
        self, gap_sources: List[str]
    ) -> List[Dict[str, Any]]:
        """Analyze characteristics of gap sources."""
        return [
            {
                "source_url": source,
                "priority": "high",
                "estimated_value": 70,
            }
            for source in gap_sources[:10]
        ]

    async def _prioritize_gaps(
        self, gap_analysis: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Prioritize gaps for link building efforts."""
        return sorted(gap_analysis, key=lambda x: x.get("estimated_value", 0), reverse=True)[:5]
