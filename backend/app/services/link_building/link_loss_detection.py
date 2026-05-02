"""Link loss detection service for monitoring backlink health."""

import logging
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class LinkLossDetection:
    """Detects lost backlinks and alerts users to link health issues."""

    def __init__(self):
        """Initialize the link loss detection service."""
        self.check_interval_days = 7  # Check for lost links weekly

    async def detect_lost_links(
        self,
        current_backlinks: List[Dict[str, Any]],
        previous_backlinks: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Detect backlinks that have been lost since previous check.

        Args:
            current_backlinks: Current list of backlinks
            previous_backlinks: Previous list of backlinks

        Returns:
            Lost links detection report
        """
        current_sources = {bl.get("source_url"): bl for bl in current_backlinks}
        previous_sources = {bl.get("source_url"): bl for bl in previous_backlinks}

        # Identify lost links
        lost_links = []
        for source_url, previous_bl in previous_sources.items():
            if source_url not in current_sources:
                lost_links.append(
                    {
                        "source_url": source_url,
                        "anchor_text": previous_bl.get("anchor_text"),
                        "domain_authority": previous_bl.get("domain_authority"),
                        "page_authority": previous_bl.get("page_authority"),
                        "link_type": previous_bl.get("link_type"),
                        "lost_at": datetime.utcnow().isoformat(),
                        "was_active_for_days": await self._calculate_active_days(
                            previous_bl
                        ),
                    }
                )

        # Categorize lost links by severity
        high_value_losses = [
            bl for bl in lost_links if bl.get("domain_authority", 0) >= 50
        ]
        medium_value_losses = [
            bl
            for bl in lost_links
            if 30 <= bl.get("domain_authority", 0) < 50
        ]
        low_value_losses = [
            bl for bl in lost_links if bl.get("domain_authority", 0) < 30
        ]

        return {
            "detection_date": datetime.utcnow().isoformat(),
            "total_lost_links": len(lost_links),
            "lost_links": lost_links,
            "high_value_losses": high_value_losses,
            "medium_value_losses": medium_value_losses,
            "low_value_losses": low_value_losses,
            "total_authority_lost": sum(bl.get("domain_authority", 0) for bl in lost_links),
            "severity_assessment": await self._assess_severity(lost_links),
            "recommendations": await self._generate_loss_recommendations(lost_links),
        }

    async def monitor_link_health(
        self,
        backlinks: List[Dict[str, Any]],
        goal_id: str,
    ) -> Dict[str, Any]:
        """Monitor overall link health and identify at-risk links.

        Args:
            backlinks: List of backlinks to monitor
            goal_id: Goal ID for context

        Returns:
            Link health monitoring report
        """
        health_metrics = {
            "total_backlinks": len(backlinks),
            "healthy_links": 0,
            "at_risk_links": 0,
            "potentially_lost_links": 0,
            "dofollow_links": 0,
            "nofollow_links": 0,
        }

        at_risk_links = []
        potentially_lost = []

        for backlink in backlinks:
            # Check if link is healthy
            if await self._is_link_healthy(backlink):
                health_metrics["healthy_links"] += 1
            else:
                health_metrics["at_risk_links"] += 1
                at_risk_links.append(backlink)

            # Check if link might be lost
            if await self._is_potentially_lost(backlink):
                health_metrics["potentially_lost_links"] += 1
                potentially_lost.append(backlink)

            # Count link types
            if backlink.get("link_type") == "dofollow":
                health_metrics["dofollow_links"] += 1
            else:
                health_metrics["nofollow_links"] += 1

        # Calculate health score
        health_score = (
            (health_metrics["healthy_links"] / len(backlinks) * 100)
            if backlinks
            else 0
        )

        return {
            "goal_id": goal_id,
            "monitoring_date": datetime.utcnow().isoformat(),
            "health_metrics": health_metrics,
            "health_score": health_score,
            "health_status": "excellent"
            if health_score >= 90
            else "good"
            if health_score >= 75
            else "fair"
            if health_score >= 50
            else "poor",
            "at_risk_links": at_risk_links,
            "potentially_lost_links": potentially_lost,
            "recommendations": await self._generate_health_recommendations(
                health_metrics, at_risk_links
            ),
        }

    async def track_link_status_changes(
        self,
        backlink_id: str,
        previous_status: str,
        current_status: str,
        status_history: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Track status changes for a specific backlink.

        Args:
            backlink_id: ID of the backlink
            previous_status: Previous status
            current_status: Current status
            status_history: Historical status records

        Returns:
            Status change tracking report
        """
        status_change = {
            "backlink_id": backlink_id,
            "previous_status": previous_status,
            "current_status": current_status,
            "changed_at": datetime.utcnow().isoformat(),
            "is_negative_change": current_status == "lost" and previous_status == "active",
        }

        # Analyze status pattern
        status_pattern = await self._analyze_status_pattern(status_history)

        return {
            "status_change": status_change,
            "status_pattern": status_pattern,
            "stability_score": await self._calculate_stability_score(status_history),
            "recommendations": await self._generate_status_recommendations(
                status_change, status_pattern
            ),
        }

    async def predict_link_loss_risk(
        self,
        backlink: Dict[str, Any],
        historical_data: Optional[List[Dict[str, Any]]] = None,
    ) -> Dict[str, Any]:
        """Predict risk of link loss for a backlink.

        Args:
            backlink: Backlink data
            historical_data: Historical data for the backlink

        Returns:
            Link loss risk prediction
        """
        risk_factors = []
        risk_score = 0.0

        # Check source site health
        source_health = await self._assess_source_health(backlink)
        if source_health < 50:
            risk_factors.append("source_site_health_declining")
            risk_score += 20

        # Check link age
        link_age_days = await self._calculate_active_days(backlink)
        if link_age_days < 30:
            risk_factors.append("new_link_higher_risk")
            risk_score += 15

        # Check for nofollow
        if backlink.get("link_type") == "nofollow":
            risk_factors.append("nofollow_link_less_stable")
            risk_score += 10

        # Check historical stability
        if historical_data:
            stability = await self._calculate_stability_score(historical_data)
            if stability < 50:
                risk_factors.append("historically_unstable")
                risk_score += 25

        # Check page authority trend
        if historical_data:
            pa_trend = await self._analyze_authority_trend(historical_data)
            if pa_trend < 0:
                risk_factors.append("source_authority_declining")
                risk_score += 15

        return {
            "backlink_source": backlink.get("source_url"),
            "risk_score": min(100, risk_score),
            "risk_level": "high"
            if risk_score >= 70
            else "medium"
            if risk_score >= 40
            else "low",
            "risk_factors": risk_factors,
            "recommendations": await self._generate_risk_recommendations(
                risk_score, risk_factors
            ),
        }

    async def generate_link_loss_alert(
        self,
        lost_links: List[Dict[str, Any]],
        user_id: str,
        goal_id: str,
    ) -> Dict[str, Any]:
        """Generate alert for lost links.

        Args:
            lost_links: List of lost links
            user_id: User ID
            goal_id: Goal ID

        Returns:
            Alert data
        """
        if not lost_links:
            return {"alert_generated": False, "reason": "no_lost_links"}

        total_authority_lost = sum(bl.get("domain_authority", 0) for bl in lost_links)
        high_value_losses = [bl for bl in lost_links if bl.get("domain_authority", 0) >= 50]

        alert_severity = (
            "critical"
            if len(high_value_losses) > 0
            else "high"
            if total_authority_lost > 100
            else "medium"
        )

        return {
            "alert_generated": True,
            "user_id": user_id,
            "goal_id": goal_id,
            "alert_type": "link_loss",
            "severity": alert_severity,
            "lost_links_count": len(lost_links),
            "high_value_losses_count": len(high_value_losses),
            "total_authority_lost": total_authority_lost,
            "alert_message": await self._generate_alert_message(
                lost_links, total_authority_lost
            ),
            "generated_at": datetime.utcnow().isoformat(),
            "action_items": await self._generate_action_items(lost_links),
        }

    async def _is_link_healthy(self, backlink: Dict[str, Any]) -> bool:
        """Check if a link is healthy."""
        # Link is healthy if:
        # 1. Status is active
        # 2. Source domain authority is reasonable
        # 3. Link hasn't been flagged as suspicious
        status = backlink.get("status", "active")
        da = backlink.get("domain_authority", 0)
        is_suspicious = backlink.get("is_suspicious", False)

        return status == "active" and da >= 10 and not is_suspicious

    async def _is_potentially_lost(self, backlink: Dict[str, Any]) -> bool:
        """Check if a link is potentially lost or at risk."""
        # Link is potentially lost if:
        # 1. Last verified more than 30 days ago
        # 2. Source site has low authority
        # 3. Link is nofollow and old
        last_verified = backlink.get("last_verified_at")
        if last_verified:
            days_since_verified = (
                datetime.utcnow() - datetime.fromisoformat(last_verified)
            ).days
            if days_since_verified > 30:
                return True

        da = backlink.get("domain_authority", 0)
        if da < 15:
            return True

        return False

    async def _calculate_active_days(self, backlink: Dict[str, Any]) -> int:
        """Calculate how many days a link has been active."""
        discovered_at = backlink.get("discovered_at")
        if discovered_at:
            discovered_date = datetime.fromisoformat(discovered_at)
            return (datetime.utcnow() - discovered_date).days
        return 0

    async def _assess_source_health(self, backlink: Dict[str, Any]) -> float:
        """Assess health of the source site (0-100)."""
        # This would integrate with external APIs to check source site health
        # For now, using domain authority as proxy
        da = backlink.get("domain_authority", 0)
        return min(100, da)

    async def _analyze_status_pattern(
        self, status_history: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze pattern in status history."""
        if not status_history:
            return {"pattern": "no_history"}

        status_counts = {}
        for record in status_history:
            status = record.get("status")
            status_counts[status] = status_counts.get(status, 0) + 1

        return {
            "total_records": len(status_history),
            "status_distribution": status_counts,
            "most_common_status": max(status_counts, key=status_counts.get),
        }

    async def _calculate_stability_score(
        self, status_history: List[Dict[str, Any]]
    ) -> float:
        """Calculate stability score based on status history (0-100)."""
        if not status_history or len(status_history) < 2:
            return 50.0

        # Count status changes
        changes = 0
        for i in range(1, len(status_history)):
            if status_history[i].get("status") != status_history[i - 1].get("status"):
                changes += 1

        # Stability = 100 - (changes / total_records * 100)
        stability = 100 - (changes / len(status_history) * 100)
        return max(0, min(100, stability))

    async def _analyze_authority_trend(
        self, historical_data: List[Dict[str, Any]]
    ) -> float:
        """Analyze trend in domain authority over time."""
        if len(historical_data) < 2:
            return 0.0

        first_da = historical_data[0].get("domain_authority", 0)
        last_da = historical_data[-1].get("domain_authority", 0)

        return last_da - first_da

    async def _assess_severity(self, lost_links: List[Dict[str, Any]]) -> str:
        """Assess severity of link losses."""
        if not lost_links:
            return "none"

        total_authority = sum(bl.get("domain_authority", 0) for bl in lost_links)
        high_value_count = len([bl for bl in lost_links if bl.get("domain_authority", 0) >= 50])

        if high_value_count > 0 or total_authority > 200:
            return "critical"
        elif len(lost_links) > 10 or total_authority > 100:
            return "high"
        elif len(lost_links) > 5:
            return "medium"
        else:
            return "low"

    async def _generate_loss_recommendations(
        self, lost_links: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate recommendations for lost links."""
        recommendations = []

        if not lost_links:
            return recommendations

        high_value_losses = [bl for bl in lost_links if bl.get("domain_authority", 0) >= 50]
        if high_value_losses:
            recommendations.append(
                f"Investigate loss of {len(high_value_losses)} high-authority links"
            )
            recommendations.append("Reach out to high-authority sources to restore links")

        recommendations.append("Identify replacement link opportunities")
        recommendations.append("Review content on lost link sources for relevance")

        return recommendations

    async def _generate_health_recommendations(
        self,
        health_metrics: Dict[str, Any],
        at_risk_links: List[Dict[str, Any]],
    ) -> List[str]:
        """Generate recommendations for link health."""
        recommendations = []

        health_score = (
            health_metrics["healthy_links"] / health_metrics["total_backlinks"] * 100
            if health_metrics["total_backlinks"] > 0
            else 0
        )

        if health_score < 75:
            recommendations.append("Link profile health is declining. Investigate at-risk links.")

        if at_risk_links:
            recommendations.append(
                f"Monitor {len(at_risk_links)} at-risk links closely for potential loss"
            )

        if health_metrics["nofollow_links"] > health_metrics["dofollow_links"]:
            recommendations.append("Prioritize acquiring more dofollow links")

        return recommendations

    async def _generate_status_recommendations(
        self,
        status_change: Dict[str, Any],
        status_pattern: Dict[str, Any],
    ) -> List[str]:
        """Generate recommendations for status changes."""
        recommendations = []

        if status_change.get("is_negative_change"):
            recommendations.append("Link was lost. Investigate reason and seek restoration.")

        return recommendations

    async def _generate_risk_recommendations(
        self, risk_score: float, risk_factors: List[str]
    ) -> List[str]:
        """Generate recommendations for link loss risk."""
        recommendations = []

        if risk_score >= 70:
            recommendations.append("High risk of link loss. Monitor closely.")
            recommendations.append("Consider reaching out to source to strengthen relationship.")

        if "source_site_health_declining" in risk_factors:
            recommendations.append("Source site health is declining. Prepare replacement links.")

        if "historically_unstable" in risk_factors:
            recommendations.append("Link has been unstable historically. Diversify link sources.")

        return recommendations

    async def _generate_alert_message(
        self, lost_links: List[Dict[str, Any]], total_authority_lost: float
    ) -> str:
        """Generate alert message for lost links."""
        return f"Alert: {len(lost_links)} backlinks lost, totaling {total_authority_lost:.0f} domain authority points."

    async def _generate_action_items(
        self, lost_links: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate action items for lost links."""
        action_items = []

        for link in lost_links[:5]:  # Top 5 lost links
            action_items.append(
                {
                    "action": "investigate_link_loss",
                    "source_url": link.get("source_url"),
                    "priority": "high"
                    if link.get("domain_authority", 0) >= 50
                    else "medium",
                    "description": f"Investigate why link from {link.get('source_url')} was lost",
                }
            )

        return action_items
