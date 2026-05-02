"""Link portfolio management service."""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class LinkPortfolioManager:
    """Manages and organizes link portfolio for strategic link building."""

    def __init__(self):
        """Initialize the link portfolio manager."""
        self.portfolio_categories = [
            "high_authority",
            "medium_authority",
            "low_authority",
            "niche_relevant",
            "competitor_links",
            "brand_mentions",
        ]

    async def organize_link_portfolio(
        self,
        goal_id: str,
        backlinks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Organize backlinks into strategic categories.

        Args:
            goal_id: Goal ID
            backlinks: List of backlinks

        Returns:
            Organized portfolio structure
        """
        portfolio = {
            "goal_id": goal_id,
            "organized_at": datetime.utcnow().isoformat(),
            "total_backlinks": len(backlinks),
            "categories": {},
        }

        # Categorize links
        high_authority = [bl for bl in backlinks if bl.get("domain_authority", 0) >= 50]
        medium_authority = [
            bl
            for bl in backlinks
            if 30 <= bl.get("domain_authority", 0) < 50
        ]
        low_authority = [bl for bl in backlinks if bl.get("domain_authority", 0) < 30]

        niche_relevant = [bl for bl in backlinks if bl.get("relevance_score", 0) >= 70]
        competitor_links = [bl for bl in backlinks if bl.get("is_competitor_link", False)]
        brand_mentions = [bl for bl in backlinks if bl.get("is_brand_mention", False)]

        portfolio["categories"] = {
            "high_authority": {
                "count": len(high_authority),
                "links": high_authority,
                "total_authority": sum(bl.get("domain_authority", 0) for bl in high_authority),
            },
            "medium_authority": {
                "count": len(medium_authority),
                "links": medium_authority,
                "total_authority": sum(
                    bl.get("domain_authority", 0) for bl in medium_authority
                ),
            },
            "low_authority": {
                "count": len(low_authority),
                "links": low_authority,
                "total_authority": sum(bl.get("domain_authority", 0) for bl in low_authority),
            },
            "niche_relevant": {
                "count": len(niche_relevant),
                "links": niche_relevant,
            },
            "competitor_links": {
                "count": len(competitor_links),
                "links": competitor_links,
            },
            "brand_mentions": {
                "count": len(brand_mentions),
                "links": brand_mentions,
            },
        }

        return portfolio

    async def create_link_building_strategy(
        self,
        goal_id: str,
        current_portfolio: Dict[str, Any],
        target_metrics: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Create strategic link building plan based on current portfolio and targets.

        Args:
            goal_id: Goal ID
            current_portfolio: Current organized portfolio
            target_metrics: Target metrics to achieve

        Returns:
            Strategic link building plan
        """
        strategy = {
            "goal_id": goal_id,
            "created_at": datetime.utcnow().isoformat(),
            "current_state": current_portfolio,
            "target_metrics": target_metrics,
            "action_plan": [],
        }

        # Analyze gaps
        current_da = sum(
            cat.get("total_authority", 0)
            for cat in current_portfolio.get("categories", {}).values()
        )
        target_da = target_metrics.get("target_domain_authority", current_da * 1.5)
        da_gap = target_da - current_da

        # Create action items
        if da_gap > 0:
            strategy["action_plan"].append(
                {
                    "priority": "high",
                    "action": "acquire_high_authority_links",
                    "description": f"Acquire {int(da_gap / 50)} high-authority links (DA 50+)",
                    "estimated_links_needed": int(da_gap / 50),
                    "target_authority": 50,
                }
            )

        # Diversification strategy
        current_categories = current_portfolio.get("categories", {})
        if current_categories.get("high_authority", {}).get("count", 0) < 10:
            strategy["action_plan"].append(
                {
                    "priority": "high",
                    "action": "increase_high_authority_links",
                    "description": "Build more high-authority links for domain strength",
                    "target_count": 10,
                }
            )

        if current_categories.get("niche_relevant", {}).get("count", 0) < 20:
            strategy["action_plan"].append(
                {
                    "priority": "medium",
                    "action": "increase_niche_relevant_links",
                    "description": "Acquire more niche-relevant links for topical authority",
                    "target_count": 20,
                }
            )

        return strategy

    async def prioritize_link_opportunities(
        self,
        opportunities: List[Dict[str, Any]],
        portfolio_state: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Prioritize link opportunities based on portfolio needs.

        Args:
            opportunities: List of link opportunities
            portfolio_state: Current portfolio state

        Returns:
            Prioritized opportunities list
        """
        prioritized = []

        for opportunity in opportunities:
            priority_score = await self._calculate_opportunity_priority(
                opportunity, portfolio_state
            )

            prioritized.append(
                {
                    **opportunity,
                    "priority_score": priority_score,
                    "priority_level": "critical"
                    if priority_score >= 80
                    else "high"
                    if priority_score >= 60
                    else "medium"
                    if priority_score >= 40
                    else "low",
                }
            )

        # Sort by priority score
        return sorted(prioritized, key=lambda x: x.get("priority_score", 0), reverse=True)

    async def manage_link_campaigns(
        self,
        goal_id: str,
        campaigns: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Manage multiple link building campaigns.

        Args:
            goal_id: Goal ID
            campaigns: List of campaigns

        Returns:
            Campaign management report
        """
        campaign_summary = {
            "goal_id": goal_id,
            "managed_at": datetime.utcnow().isoformat(),
            "total_campaigns": len(campaigns),
            "campaigns": [],
            "aggregate_metrics": {
                "total_opportunities": 0,
                "total_outreach": 0,
                "total_acquired": 0,
                "success_rate": 0,
            },
        }

        total_opportunities = 0
        total_outreach = 0
        total_acquired = 0

        for campaign in campaigns:
            campaign_data = {
                "campaign_id": campaign.get("id"),
                "campaign_name": campaign.get("name"),
                "status": campaign.get("status", "active"),
                "opportunities": campaign.get("opportunities_count", 0),
                "outreach_sent": campaign.get("outreach_sent", 0),
                "links_acquired": campaign.get("links_acquired", 0),
                "success_rate": (
                    campaign.get("links_acquired", 0) / campaign.get("outreach_sent", 1) * 100
                    if campaign.get("outreach_sent", 0) > 0
                    else 0
                ),
            }

            campaign_summary["campaigns"].append(campaign_data)

            total_opportunities += campaign.get("opportunities_count", 0)
            total_outreach += campaign.get("outreach_sent", 0)
            total_acquired += campaign.get("links_acquired", 0)

        # Calculate aggregate metrics
        campaign_summary["aggregate_metrics"] = {
            "total_opportunities": total_opportunities,
            "total_outreach": total_outreach,
            "total_acquired": total_acquired,
            "success_rate": (
                total_acquired / total_outreach * 100 if total_outreach > 0 else 0
            ),
        }

        return campaign_summary

    async def track_portfolio_growth(
        self,
        goal_id: str,
        current_portfolio: Dict[str, Any],
        historical_portfolios: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Track portfolio growth over time.

        Args:
            goal_id: Goal ID
            current_portfolio: Current portfolio state
            historical_portfolios: Historical portfolio snapshots

        Returns:
            Portfolio growth analysis
        """
        growth_analysis = {
            "goal_id": goal_id,
            "analyzed_at": datetime.utcnow().isoformat(),
            "current_backlinks": current_portfolio.get("total_backlinks", 0),
            "growth_metrics": {},
        }

        if historical_portfolios:
            previous_portfolio = historical_portfolios[-1]
            previous_backlinks = previous_portfolio.get("total_backlinks", 0)

            backlink_growth = (
                current_portfolio.get("total_backlinks", 0) - previous_backlinks
            )
            growth_percentage = (
                (backlink_growth / previous_backlinks * 100)
                if previous_backlinks > 0
                else 0
            )

            # Calculate authority growth
            current_authority = sum(
                cat.get("total_authority", 0)
                for cat in current_portfolio.get("categories", {}).values()
            )
            previous_authority = sum(
                cat.get("total_authority", 0)
                for cat in previous_portfolio.get("categories", {}).values()
            )

            authority_growth = current_authority - previous_authority
            authority_growth_percentage = (
                (authority_growth / previous_authority * 100)
                if previous_authority > 0
                else 0
            )

            growth_analysis["growth_metrics"] = {
                "backlink_growth": backlink_growth,
                "backlink_growth_percentage": growth_percentage,
                "authority_growth": authority_growth,
                "authority_growth_percentage": authority_growth_percentage,
                "growth_trend": "accelerating"
                if growth_percentage > 20
                else "steady"
                if growth_percentage > 5
                else "declining",
            }

        return growth_analysis

    async def identify_portfolio_gaps(
        self,
        current_portfolio: Dict[str, Any],
        target_portfolio: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Identify gaps between current and target portfolio.

        Args:
            current_portfolio: Current portfolio state
            target_portfolio: Target portfolio state

        Returns:
            Gap analysis
        """
        gaps = {
            "identified_at": datetime.utcnow().isoformat(),
            "gaps": [],
        }

        current_categories = current_portfolio.get("categories", {})
        target_categories = target_portfolio.get("categories", {})

        for category, target_data in target_categories.items():
            current_count = current_categories.get(category, {}).get("count", 0)
            target_count = target_data.get("count", 0)

            if current_count < target_count:
                gap = target_count - current_count
                gaps["gaps"].append(
                    {
                        "category": category,
                        "current_count": current_count,
                        "target_count": target_count,
                        "gap": gap,
                        "priority": "high" if gap > 10 else "medium" if gap > 5 else "low",
                    }
                )

        return gaps

    async def generate_portfolio_recommendations(
        self,
        portfolio: Dict[str, Any],
        performance_metrics: Dict[str, Any],
    ) -> List[str]:
        """Generate recommendations for portfolio improvement.

        Args:
            portfolio: Current portfolio
            performance_metrics: Performance metrics

        Returns:
            List of recommendations
        """
        recommendations = []

        categories = portfolio.get("categories", {})

        # High authority links
        if categories.get("high_authority", {}).get("count", 0) < 5:
            recommendations.append("Prioritize acquiring more high-authority links (DA 50+)")

        # Niche relevance
        if categories.get("niche_relevant", {}).get("count", 0) < 10:
            recommendations.append("Increase niche-relevant links for topical authority")

        # Dofollow vs nofollow
        dofollow_count = sum(
            1
            for bl in categories.get("high_authority", {}).get("links", [])
            if bl.get("link_type") == "dofollow"
        )
        total_high_authority = categories.get("high_authority", {}).get("count", 0)

        if total_high_authority > 0 and dofollow_count / total_high_authority < 0.7:
            recommendations.append("Negotiate for more dofollow links from high-authority sources")

        # Diversification
        if performance_metrics.get("diversity_score", 0) < 50:
            recommendations.append("Diversify link sources to reduce dependency on few domains")

        return recommendations

    async def _calculate_opportunity_priority(
        self,
        opportunity: Dict[str, Any],
        portfolio_state: Dict[str, Any],
    ) -> float:
        """Calculate priority score for an opportunity."""
        score = 0.0

        # Base estimated value
        score += opportunity.get("estimated_value", 50) * 0.4

        # Authority level
        da = opportunity.get("domain_authority", 0)
        if da >= 50:
            score += 30
        elif da >= 30:
            score += 20
        else:
            score += 10

        # Relevance
        relevance = opportunity.get("relevance_score", 50)
        score += (relevance / 100) * 20

        # Portfolio need
        categories = portfolio_state.get("categories", {})
        if da >= 50 and categories.get("high_authority", {}).get("count", 0) < 5:
            score += 10

        return min(100, score)
