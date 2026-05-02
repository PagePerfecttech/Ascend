"""Content performance tracking service."""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import random

logger = logging.getLogger(__name__)


class ContentPerformanceTracker:
    """Service for tracking content performance."""

    def __init__(self):
        """Initialize performance tracker."""
        self.performance_data: Dict[str, Dict[str, Any]] = {}

    async def track_performance(
        self,
        content_id: str,
        published_url: str,
    ) -> Dict[str, Any]:
        """Track content performance.

        Args:
            content_id: Content ID
            published_url: Published URL

        Returns:
            Performance tracking data
        """
        logger.info(f"Tracking performance for content: {content_id}")

        tracking_data = {
            "content_id": content_id,
            "published_url": published_url,
            "metrics": [],
            "organic_traffic": 0,
            "keyword_rankings": {},
            "engagement_rate": 0.0,
            "conversion_rate": 0.0,
            "estimated_revenue": 0.0,
            "performance_score": 0.0,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }

        self.performance_data[content_id] = tracking_data
        return tracking_data

    async def record_metric(
        self,
        content_id: str,
        metric_name: str,
        metric_value: float,
        metric_unit: str = "",
    ) -> Dict[str, Any]:
        """Record performance metric.

        Args:
            content_id: Content ID
            metric_name: Metric name
            metric_value: Metric value
            metric_unit: Metric unit

        Returns:
            Updated tracking data
        """
        if content_id not in self.performance_data:
            raise ValueError(f"Content not being tracked: {content_id}")

        tracking_data = self.performance_data[content_id]

        # Get previous value for comparison
        previous_metrics = [m for m in tracking_data["metrics"] if m["metric_name"] == metric_name]
        comparison_value = previous_metrics[-1]["metric_value"] if previous_metrics else None

        # Determine trend
        if comparison_value is not None:
            if metric_value > comparison_value:
                trend = "up"
            elif metric_value < comparison_value:
                trend = "down"
            else:
                trend = "stable"
        else:
            trend = "stable"

        metric = {
            "metric_name": metric_name,
            "metric_value": metric_value,
            "metric_unit": metric_unit,
            "recorded_at": datetime.utcnow().isoformat(),
            "comparison_value": comparison_value,
            "trend": trend,
        }

        tracking_data["metrics"].append(metric)

        # Update specific metrics
        if metric_name == "organic_traffic":
            tracking_data["organic_traffic"] = int(metric_value)
        elif metric_name == "engagement_rate":
            tracking_data["engagement_rate"] = metric_value
        elif metric_name == "conversion_rate":
            tracking_data["conversion_rate"] = metric_value
        elif metric_name == "estimated_revenue":
            tracking_data["estimated_revenue"] = metric_value

        # Update performance score
        tracking_data["performance_score"] = self._calculate_performance_score(tracking_data)
        tracking_data["updated_at"] = datetime.utcnow().isoformat()

        logger.info(f"Recorded metric {metric_name} for content {content_id}: {metric_value}")

        return tracking_data

    async def record_keyword_ranking(
        self,
        content_id: str,
        keyword: str,
        ranking_position: int,
    ) -> Dict[str, Any]:
        """Record keyword ranking.

        Args:
            content_id: Content ID
            keyword: Keyword
            ranking_position: Ranking position

        Returns:
            Updated tracking data
        """
        if content_id not in self.performance_data:
            raise ValueError(f"Content not being tracked: {content_id}")

        tracking_data = self.performance_data[content_id]
        tracking_data["keyword_rankings"][keyword] = ranking_position

        logger.info(f"Recorded ranking for keyword '{keyword}': position {ranking_position}")

        return tracking_data

    async def get_performance_summary(self, content_id: str) -> Dict[str, Any]:
        """Get performance summary.

        Args:
            content_id: Content ID

        Returns:
            Performance summary
        """
        if content_id not in self.performance_data:
            raise ValueError(f"Content not being tracked: {content_id}")

        tracking_data = self.performance_data[content_id]

        return {
            "content_id": content_id,
            "published_url": tracking_data["published_url"],
            "metrics": tracking_data["metrics"],
            "organic_traffic": tracking_data["organic_traffic"],
            "keyword_rankings": tracking_data["keyword_rankings"],
            "engagement_rate": tracking_data["engagement_rate"],
            "conversion_rate": tracking_data["conversion_rate"],
            "estimated_revenue": tracking_data["estimated_revenue"],
            "performance_score": tracking_data["performance_score"],
            "created_at": tracking_data["created_at"],
            "updated_at": tracking_data["updated_at"],
        }

    async def simulate_performance_data(self, content_id: str) -> Dict[str, Any]:
        """Simulate performance data for testing.

        Args:
            content_id: Content ID

        Returns:
            Simulated performance data
        """
        if content_id not in self.performance_data:
            raise ValueError(f"Content not being tracked: {content_id}")

        tracking_data = self.performance_data[content_id]

        # Simulate organic traffic
        organic_traffic = random.randint(100, 5000)
        await self.record_metric(content_id, "organic_traffic", organic_traffic, "visits")

        # Simulate engagement rate
        engagement_rate = random.uniform(0.02, 0.15)
        await self.record_metric(content_id, "engagement_rate", engagement_rate, "%")

        # Simulate conversion rate
        conversion_rate = random.uniform(0.001, 0.05)
        await self.record_metric(content_id, "conversion_rate", conversion_rate, "%")

        # Simulate estimated revenue
        estimated_revenue = organic_traffic * conversion_rate * random.uniform(10, 100)
        await self.record_metric(content_id, "estimated_revenue", estimated_revenue, "$")

        # Simulate keyword rankings
        keywords = ["primary keyword", "secondary keyword", "long-tail keyword"]
        for keyword in keywords:
            ranking = random.randint(1, 50)
            await self.record_keyword_ranking(content_id, keyword, ranking)

        logger.info(f"Simulated performance data for content: {content_id}")

        return await self.get_performance_summary(content_id)

    def _calculate_performance_score(self, tracking_data: Dict[str, Any]) -> float:
        """Calculate overall performance score.

        Args:
            tracking_data: Tracking data

        Returns:
            Performance score (0-100)
        """
        score = 0.0

        # Organic traffic score (max 30 points)
        organic_traffic = tracking_data.get("organic_traffic", 0)
        if organic_traffic > 0:
            score += min(30, (organic_traffic / 100) * 30)

        # Engagement rate score (max 25 points)
        engagement_rate = tracking_data.get("engagement_rate", 0)
        if engagement_rate > 0:
            score += min(25, engagement_rate * 100)

        # Conversion rate score (max 25 points)
        conversion_rate = tracking_data.get("conversion_rate", 0)
        if conversion_rate > 0:
            score += min(25, conversion_rate * 100)

        # Keyword ranking score (max 20 points)
        keyword_rankings = tracking_data.get("keyword_rankings", {})
        if keyword_rankings:
            avg_ranking = sum(keyword_rankings.values()) / len(keyword_rankings)
            if avg_ranking <= 10:
                score += 20
            elif avg_ranking <= 20:
                score += 15
            elif avg_ranking <= 30:
                score += 10
            elif avg_ranking <= 50:
                score += 5

        return min(100.0, score)

    async def get_trending_content(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get trending content by performance.

        Args:
            limit: Maximum number of results

        Returns:
            List of trending content
        """
        sorted_content = sorted(
            self.performance_data.values(),
            key=lambda x: x["performance_score"],
            reverse=True
        )

        return sorted_content[:limit]

    async def close(self) -> None:
        """Close service resources."""
        logger.info("Performance tracker closed")
