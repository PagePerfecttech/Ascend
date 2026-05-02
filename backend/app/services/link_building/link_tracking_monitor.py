"""Link tracking and monitoring service."""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class LinkTrackingMonitor:
    """Tracks and monitors backlink performance and metrics."""

    def __init__(self):
        """Initialize the link tracking monitor."""
        self.tracking_metrics = [
            "domain_authority",
            "page_authority",
            "traffic_estimate",
            "link_type",
            "status",
        ]

    async def track_backlink_performance(
        self,
        backlink_id: str,
        backlink_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Track performance metrics for a backlink.

        Args:
            backlink_id: ID of the backlink
            backlink_data: Current backlink data

        Returns:
            Performance tracking data
        """
        return {
            "backlink_id": backlink_id,
            "tracked_at": datetime.utcnow().isoformat(),
            "domain_authority": backlink_data.get("domain_authority"),
            "page_authority": backlink_data.get("page_authority"),
            "traffic_estimate": backlink_data.get("estimated_traffic", 0),
            "link_type": backlink_data.get("link_type"),
            "status": backlink_data.get("status"),
            "anchor_text": backlink_data.get("anchor_text"),
            "source_url": backlink_data.get("source_url"),
        }

    async def monitor_link_portfolio(
        self,
        goal_id: str,
        backlinks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Monitor overall link portfolio performance.

        Args:
            goal_id: Goal ID
            backlinks: List of backlinks

        Returns:
            Portfolio monitoring report
        """
        if not backlinks:
            return {
                "goal_id": goal_id,
                "monitoring_date": datetime.utcnow().isoformat(),
                "total_backlinks": 0,
                "portfolio_metrics": {},
            }

        # Calculate portfolio metrics
        total_da = sum(bl.get("domain_authority", 0) for bl in backlinks)
        total_pa = sum(bl.get("page_authority", 0) for bl in backlinks)
        total_traffic = sum(bl.get("estimated_traffic", 0) for bl in backlinks)

        avg_da = total_da / len(backlinks)
        avg_pa = total_pa / len(backlinks)

        # Categorize links
        high_authority = [bl for bl in backlinks if bl.get("domain_authority", 0) >= 50]
        medium_authority = [
            bl
            for bl in backlinks
            if 30 <= bl.get("domain_authority", 0) < 50
        ]
        low_authority = [bl for bl in backlinks if bl.get("domain_authority", 0) < 30]

        dofollow_links = [bl for bl in backlinks if bl.get("link_type") == "dofollow"]
        nofollow_links = [bl for bl in backlinks if bl.get("link_type") == "nofollow"]

        # Calculate portfolio health
        portfolio_health = await self._calculate_portfolio_health(backlinks)

        return {
            "goal_id": goal_id,
            "monitoring_date": datetime.utcnow().isoformat(),
            "total_backlinks": len(backlinks),
            "portfolio_metrics": {
                "total_domain_authority": total_da,
                "average_domain_authority": avg_da,
                "total_page_authority": total_pa,
                "average_page_authority": avg_pa,
                "estimated_total_traffic": total_traffic,
            },
            "authority_distribution": {
                "high_authority_count": len(high_authority),
                "medium_authority_count": len(medium_authority),
                "low_authority_count": len(low_authority),
            },
            "link_type_distribution": {
                "dofollow_count": len(dofollow_links),
                "nofollow_count": len(nofollow_links),
                "dofollow_percentage": (len(dofollow_links) / len(backlinks) * 100),
            },
            "portfolio_health": portfolio_health,
            "top_performing_links": await self._identify_top_links(backlinks),
            "underperforming_links": await self._identify_underperforming_links(backlinks),
        }

    async def track_link_acquisition_rate(
        self,
        goal_id: str,
        backlinks: List[Dict[str, Any]],
        time_period_days: int = 30,
    ) -> Dict[str, Any]:
        """Track link acquisition rate over time.

        Args:
            goal_id: Goal ID
            backlinks: List of backlinks
            time_period_days: Time period to analyze

        Returns:
            Link acquisition rate analysis
        """
        cutoff_date = datetime.utcnow() - timedelta(days=time_period_days)

        # Count links acquired in period
        recent_links = [
            bl
            for bl in backlinks
            if datetime.fromisoformat(bl.get("discovered_at", ""))
            > cutoff_date
        ]

        # Calculate acquisition rate
        acquisition_rate = len(recent_links) / time_period_days if time_period_days > 0 else 0

        # Categorize by authority
        high_authority_recent = [
            bl for bl in recent_links if bl.get("domain_authority", 0) >= 50
        ]
        medium_authority_recent = [
            bl
            for bl in recent_links
            if 30 <= bl.get("domain_authority", 0) < 50
        ]

        return {
            "goal_id": goal_id,
            "time_period_days": time_period_days,
            "analysis_date": datetime.utcnow().isoformat(),
            "total_links_acquired": len(recent_links),
            "acquisition_rate_per_day": acquisition_rate,
            "acquisition_rate_per_week": acquisition_rate * 7,
            "acquisition_rate_per_month": acquisition_rate * 30,
            "high_authority_acquisitions": len(high_authority_recent),
            "medium_authority_acquisitions": len(medium_authority_recent),
            "average_authority_acquired": (
                sum(bl.get("domain_authority", 0) for bl in recent_links) / len(recent_links)
                if recent_links
                else 0
            ),
            "trend": await self._analyze_acquisition_trend(backlinks, time_period_days),
        }

    async def monitor_link_quality_trends(
        self,
        goal_id: str,
        backlinks: List[Dict[str, Any]],
        historical_data: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Monitor trends in link quality over time.

        Args:
            goal_id: Goal ID
            backlinks: Current backlinks
            historical_data: Historical backlink data

        Returns:
            Quality trend analysis
        """
        current_avg_da = (
            sum(bl.get("domain_authority", 0) for bl in backlinks) / len(backlinks)
            if backlinks
            else 0
        )

        trend_data = {
            "goal_id": goal_id,
            "monitoring_date": datetime.utcnow().isoformat(),
            "current_average_da": current_avg_da,
            "current_link_count": len(backlinks),
        }

        if historical_data:
            previous_avg_da = (
                sum(hd.get("domain_authority", 0) for hd in historical_data)
                / len(historical_data)
                if historical_data
                else 0
            )
            da_change = current_avg_da - previous_avg_da
            da_change_percentage = (
                (da_change / previous_avg_da * 100) if previous_avg_da > 0 else 0
            )

            trend_data.update(
                {
                    "previous_average_da": previous_avg_da,
                    "da_change": da_change,
                    "da_change_percentage": da_change_percentage,
                    "trend": "improving"
                    if da_change > 0
                    else "declining"
                    if da_change < 0
                    else "stable",
                }
            )

        return trend_data

    async def track_link_source_diversity(
        self,
        backlinks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Track diversity of link sources.

        Args:
            backlinks: List of backlinks

        Returns:
            Source diversity analysis
        """
        if not backlinks:
            return {"total_unique_sources": 0, "diversity_score": 0}

        # Extract unique domains from source URLs
        source_domains = set()
        for bl in backlinks:
            source_url = bl.get("source_url", "")
            if source_url:
                # Extract domain from URL
                domain = source_url.split("/")[2] if "/" in source_url else source_url
                source_domains.add(domain)

        # Calculate diversity score (0-100)
        # More unique sources = higher diversity
        diversity_score = min(100, (len(source_domains) / len(backlinks) * 100))

        # Categorize sources
        source_categories = await self._categorize_sources(backlinks)

        return {
            "total_backlinks": len(backlinks),
            "total_unique_sources": len(source_domains),
            "diversity_score": diversity_score,
            "diversity_level": "high"
            if diversity_score >= 70
            else "medium"
            if diversity_score >= 40
            else "low",
            "source_categories": source_categories,
            "recommendations": await self._generate_diversity_recommendations(
                diversity_score, source_categories
            ),
        }

    async def generate_link_performance_report(
        self,
        goal_id: str,
        backlinks: List[Dict[str, Any]],
        time_period_days: int = 30,
    ) -> Dict[str, Any]:
        """Generate comprehensive link performance report.

        Args:
            goal_id: Goal ID
            backlinks: List of backlinks
            time_period_days: Time period for analysis

        Returns:
            Comprehensive performance report
        """
        portfolio_monitoring = await self.monitor_link_portfolio(goal_id, backlinks)
        acquisition_rate = await self.track_link_acquisition_rate(
            goal_id, backlinks, time_period_days
        )
        source_diversity = await self.track_link_source_diversity(backlinks)

        return {
            "goal_id": goal_id,
            "report_date": datetime.utcnow().isoformat(),
            "time_period_days": time_period_days,
            "portfolio_monitoring": portfolio_monitoring,
            "acquisition_rate": acquisition_rate,
            "source_diversity": source_diversity,
            "summary": await self._generate_report_summary(
                portfolio_monitoring, acquisition_rate, source_diversity
            ),
        }

    async def _calculate_portfolio_health(
        self, backlinks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Calculate overall portfolio health score."""
        if not backlinks:
            return {"health_score": 0, "health_status": "unknown"}

        # Health factors
        avg_da = sum(bl.get("domain_authority", 0) for bl in backlinks) / len(backlinks)
        dofollow_percentage = (
            len([bl for bl in backlinks if bl.get("link_type") == "dofollow"])
            / len(backlinks)
            * 100
        )
        active_percentage = (
            len([bl for bl in backlinks if bl.get("status") == "active"])
            / len(backlinks)
            * 100
        )

        # Calculate health score (0-100)
        health_score = (
            (avg_da / 100 * 40)
            + (dofollow_percentage / 100 * 30)
            + (active_percentage / 100 * 30)
        )

        return {
            "health_score": min(100, health_score),
            "health_status": "excellent"
            if health_score >= 80
            else "good"
            if health_score >= 60
            else "fair"
            if health_score >= 40
            else "poor",
            "factors": {
                "average_domain_authority": avg_da,
                "dofollow_percentage": dofollow_percentage,
                "active_percentage": active_percentage,
            },
        }

    async def _identify_top_links(
        self, backlinks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify top performing links."""
        sorted_links = sorted(
            backlinks,
            key=lambda x: (
                x.get("domain_authority", 0),
                x.get("page_authority", 0),
            ),
            reverse=True,
        )
        return sorted_links[:5]

    async def _identify_underperforming_links(
        self, backlinks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Identify underperforming links."""
        underperforming = [
            bl
            for bl in backlinks
            if bl.get("domain_authority", 0) < 20 and bl.get("link_type") == "nofollow"
        ]
        return underperforming[:5]

    async def _analyze_acquisition_trend(
        self, backlinks: List[Dict[str, Any]], time_period_days: int
    ) -> str:
        """Analyze acquisition trend."""
        cutoff_date = datetime.utcnow() - timedelta(days=time_period_days)
        recent_links = [
            bl
            for bl in backlinks
            if datetime.fromisoformat(bl.get("discovered_at", "")) > cutoff_date
        ]

        if len(recent_links) > time_period_days / 7:
            return "accelerating"
        elif len(recent_links) > 0:
            return "steady"
        else:
            return "declining"

    async def _categorize_sources(
        self, backlinks: List[Dict[str, Any]]
    ) -> Dict[str, int]:
        """Categorize link sources."""
        categories = defaultdict(int)

        for bl in backlinks:
            source_url = bl.get("source_url", "")
            # Simple categorization based on URL patterns
            if "blog" in source_url:
                categories["blogs"] += 1
            elif "news" in source_url:
                categories["news_sites"] += 1
            elif "directory" in source_url:
                categories["directories"] += 1
            else:
                categories["other"] += 1

        return dict(categories)

    async def _generate_diversity_recommendations(
        self, diversity_score: float, source_categories: Dict[str, int]
    ) -> List[str]:
        """Generate recommendations for source diversity."""
        recommendations = []

        if diversity_score < 40:
            recommendations.append("Link profile lacks diversity. Seek links from varied sources.")

        if source_categories.get("blogs", 0) > sum(source_categories.values()) * 0.7:
            recommendations.append("Too many blog links. Diversify with news, directories, etc.")

        return recommendations

    async def _generate_report_summary(
        self,
        portfolio_monitoring: Dict[str, Any],
        acquisition_rate: Dict[str, Any],
        source_diversity: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate summary for performance report."""
        return {
            "total_backlinks": portfolio_monitoring.get("total_backlinks"),
            "total_authority": portfolio_monitoring.get("portfolio_metrics", {}).get(
                "total_domain_authority"
            ),
            "acquisition_rate_per_month": acquisition_rate.get("acquisition_rate_per_month"),
            "diversity_level": source_diversity.get("diversity_level"),
            "key_insights": [
                f"Portfolio contains {portfolio_monitoring.get('total_backlinks')} backlinks",
                f"Acquisition rate: {acquisition_rate.get('acquisition_rate_per_month', 0):.1f} links/month",
                f"Source diversity: {source_diversity.get('diversity_level')}",
            ],
        }
