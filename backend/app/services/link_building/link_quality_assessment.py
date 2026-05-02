"""Link quality assessment service."""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class LinkQualityAssessment:
    """Assesses the quality of backlink opportunities and existing backlinks."""

    def __init__(self):
        """Initialize the link quality assessment service."""
        self.quality_factors = {
            "domain_authority": 0.25,
            "page_authority": 0.20,
            "relevance": 0.25,
            "link_type": 0.15,
            "anchor_text": 0.10,
            "traffic": 0.05,
        }

    async def assess_link_quality(
        self, backlink_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assess the quality of a backlink.

        Args:
            backlink_data: Backlink data including domain authority, relevance, etc.

        Returns:
            Quality assessment with score and recommendations
        """
        quality_score = self._calculate_quality_score(backlink_data)
        quality_tier = self._determine_quality_tier(quality_score)
        risk_factors = self._identify_risk_factors(backlink_data)
        recommendations = self._generate_recommendations(backlink_data, quality_score)

        return {
            "quality_score": quality_score,
            "quality_tier": quality_tier,
            "risk_factors": risk_factors,
            "recommendations": recommendations,
            "is_high_quality": quality_score >= 70,
            "is_safe": len(risk_factors) == 0,
        }

    async def assess_opportunity_quality(
        self, opportunity: Dict[str, Any], domain_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assess the quality of a backlink opportunity.

        Args:
            opportunity: Backlink opportunity data
            domain_context: Context about the target domain

        Returns:
            Opportunity quality assessment
        """
        opportunity_score = self._calculate_opportunity_score(
            opportunity, domain_context
        )
        feasibility = self._assess_feasibility(opportunity)
        roi_estimate = self._estimate_roi(opportunity, opportunity_score)
        timeline = self._estimate_timeline(opportunity)

        return {
            "opportunity_score": opportunity_score,
            "feasibility": feasibility,
            "roi_estimate": roi_estimate,
            "timeline": timeline,
            "recommended": opportunity_score >= 65 and feasibility >= 0.6,
        }

    async def batch_assess_links(
        self, backlinks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Assess quality of multiple backlinks.

        Args:
            backlinks: List of backlink data

        Returns:
            List of quality assessments
        """
        assessments = []
        for backlink in backlinks:
            assessment = await self.assess_link_quality(backlink)
            assessments.append(
                {
                    "backlink": backlink,
                    "assessment": assessment,
                }
            )

        return assessments

    def _calculate_quality_score(self, backlink_data: Dict[str, Any]) -> float:
        """Calculate overall quality score for a backlink."""
        score = 0.0

        # Domain authority (0-100)
        da = backlink_data.get("domain_authority", 0)
        da_score = min(100, (da / 100) * 100)
        score += da_score * self.quality_factors["domain_authority"]

        # Page authority (0-100)
        pa = backlink_data.get("page_authority", 0)
        pa_score = min(100, (pa / 100) * 100)
        score += pa_score * self.quality_factors["page_authority"]

        # Relevance (0-100)
        relevance = backlink_data.get("relevance_score", 50)
        score += relevance * self.quality_factors["relevance"]

        # Link type (dofollow = 100, nofollow = 50)
        link_type = backlink_data.get("link_type", "nofollow")
        link_type_score = 100 if link_type == "dofollow" else 50
        score += link_type_score * self.quality_factors["link_type"]

        # Anchor text quality (0-100)
        anchor_text = backlink_data.get("anchor_text", "")
        anchor_score = self._assess_anchor_text_quality(anchor_text)
        score += anchor_score * self.quality_factors["anchor_text"]

        # Traffic estimate (0-100)
        traffic = backlink_data.get("estimated_traffic", 0)
        traffic_score = min(100, (traffic / 1000) * 100)
        score += traffic_score * self.quality_factors["traffic"]

        return min(100, score)

    def _determine_quality_tier(self, quality_score: float) -> str:
        """Determine quality tier based on score."""
        if quality_score >= 85:
            return "excellent"
        elif quality_score >= 70:
            return "good"
        elif quality_score >= 50:
            return "fair"
        elif quality_score >= 30:
            return "poor"
        else:
            return "very_poor"

    def _identify_risk_factors(self, backlink_data: Dict[str, Any]) -> List[str]:
        """Identify potential risk factors for a backlink."""
        risks = []

        # Low domain authority
        da = backlink_data.get("domain_authority", 0)
        if da < 20:
            risks.append("low_domain_authority")

        # Nofollow link
        link_type = backlink_data.get("link_type", "dofollow")
        if link_type == "nofollow":
            risks.append("nofollow_link")

        # Low relevance
        relevance = backlink_data.get("relevance_score", 50)
        if relevance < 40:
            risks.append("low_relevance")

        # Suspicious anchor text
        anchor_text = backlink_data.get("anchor_text", "")
        if self._is_suspicious_anchor(anchor_text):
            risks.append("suspicious_anchor_text")

        # From low-quality source
        source_quality = backlink_data.get("source_quality", "unknown")
        if source_quality == "low":
            risks.append("low_quality_source")

        return risks

    def _generate_recommendations(
        self, backlink_data: Dict[str, Any], quality_score: float
    ) -> List[str]:
        """Generate recommendations for a backlink."""
        recommendations = []

        if quality_score >= 80:
            recommendations.append("Prioritize acquiring this link")
            recommendations.append("Consider outreach for link placement")

        if quality_score >= 60 and quality_score < 80:
            recommendations.append("Good opportunity, worth pursuing")
            recommendations.append("Ensure content relevance before outreach")

        if quality_score < 60:
            recommendations.append("Lower priority, focus on higher-quality opportunities")

        # Link type recommendations
        link_type = backlink_data.get("link_type", "dofollow")
        if link_type == "nofollow":
            recommendations.append("Negotiate for dofollow link if possible")

        # Relevance recommendations
        relevance = backlink_data.get("relevance_score", 50)
        if relevance < 50:
            recommendations.append("Improve content relevance to source site")

        return recommendations

    def _calculate_opportunity_score(
        self, opportunity: Dict[str, Any], domain_context: Dict[str, Any]
    ) -> float:
        """Calculate score for a backlink opportunity."""
        score = 0.0

        # Base estimated value
        estimated_value = opportunity.get("estimated_value", 50)
        score += estimated_value * 0.4

        # Difficulty (inverse - lower difficulty = higher score)
        difficulty_map = {"low": 100, "medium": 60, "high": 30}
        difficulty = opportunity.get("difficulty", "medium")
        difficulty_score = difficulty_map.get(difficulty, 50)
        score += difficulty_score * 0.3

        # Priority
        priority_map = {"high": 100, "medium": 60, "low": 30}
        priority = opportunity.get("priority", "medium")
        priority_score = priority_map.get(priority, 50)
        score += priority_score * 0.3

        return min(100, score)

    def _assess_feasibility(self, opportunity: Dict[str, Any]) -> float:
        """Assess feasibility of pursuing an opportunity (0-1)."""
        difficulty_map = {"low": 0.9, "medium": 0.6, "high": 0.3}
        difficulty = opportunity.get("difficulty", "medium")
        return difficulty_map.get(difficulty, 0.5)

    def _estimate_roi(
        self, opportunity: Dict[str, Any], opportunity_score: float
    ) -> Dict[str, Any]:
        """Estimate ROI for pursuing an opportunity."""
        estimated_value = opportunity.get("estimated_value", 50)
        difficulty_map = {"low": 2, "medium": 5, "high": 10}
        difficulty = opportunity.get("difficulty", "medium")
        estimated_hours = difficulty_map.get(difficulty, 5)

        return {
            "estimated_link_value": estimated_value,
            "estimated_hours": estimated_hours,
            "value_per_hour": estimated_value / estimated_hours if estimated_hours > 0 else 0,
            "roi_score": opportunity_score,
        }

    def _estimate_timeline(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        """Estimate timeline for pursuing an opportunity."""
        difficulty_map = {
            "low": {"min_days": 1, "max_days": 3},
            "medium": {"min_days": 3, "max_days": 14},
            "high": {"min_days": 7, "max_days": 30},
        }
        difficulty = opportunity.get("difficulty", "medium")
        timeline = difficulty_map.get(difficulty, {"min_days": 3, "max_days": 14})

        return {
            "estimated_min_days": timeline["min_days"],
            "estimated_max_days": timeline["max_days"],
            "difficulty": difficulty,
        }

    def _assess_anchor_text_quality(self, anchor_text: str) -> float:
        """Assess quality of anchor text (0-100)."""
        if not anchor_text:
            return 50  # Neutral if no anchor text

        # Exact match keywords are best
        if len(anchor_text.split()) <= 3:
            return 90

        # Partial match is good
        if len(anchor_text.split()) <= 5:
            return 75

        # Longer anchor text is less ideal
        return 60

    def _is_suspicious_anchor(self, anchor_text: str) -> bool:
        """Check if anchor text is suspicious."""
        suspicious_patterns = [
            "click here",
            "read more",
            "link",
            "website",
            "homepage",
            "page",
        ]

        if not anchor_text:
            return False

        anchor_lower = anchor_text.lower()
        return any(pattern in anchor_lower for pattern in suspicious_patterns)
