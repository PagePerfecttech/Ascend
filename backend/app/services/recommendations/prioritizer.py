"""Action prioritization service."""

from typing import List, Dict, Any
from enum import Enum


class Priority(str, Enum):
    """Priority levels."""
    
    P0 = "P0"  # High impact, low effort
    P1 = "P1"  # Medium impact or effort
    P2 = "P2"  # Low impact or high effort


class ActionPrioritizer:
    """Prioritize recommendations by impact and effort."""
    
    def prioritize(self, recommendations: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Prioritize recommendations.
        
        Args:
            recommendations: List of recommendation dictionaries
            
        Returns:
            List of prioritized recommendations sorted by ROI
        """
        prioritized = []
        
        for rec in recommendations:
            impact = rec.get("impact", 0.5)  # 0-1 scale
            effort = rec.get("effort", 0.5)  # 0-1 scale
            
            # Calculate priority
            priority = self._calculate_priority(impact, effort)
            roi = impact / effort if effort > 0 else 0
            
            prioritized.append({
                **rec,
                "priority": priority,
                "roi": round(roi, 2),
                "impact_score": round(impact, 2),
                "effort_score": round(effort, 2),
            })
        
        # Sort by ROI (descending)
        return sorted(prioritized, key=lambda x: x["roi"], reverse=True)
    
    def _calculate_priority(self, impact: float, effort: float) -> Priority:
        """
        Calculate priority based on impact and effort.
        
        Args:
            impact: Impact score (0-1)
            effort: Effort score (0-1)
            
        Returns:
            Priority level
        """
        if impact > 0.8 and effort < 0.5:
            return Priority.P0
        elif impact > 0.5:
            return Priority.P1
        else:
            return Priority.P2
    
    def get_priority_summary(self, recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of priorities.
        
        Args:
            recommendations: List of recommendation dictionaries
            
        Returns:
            Dictionary with priority summary
        """
        prioritized = self.prioritize(recommendations)
        
        p0_items = [r for r in prioritized if r["priority"] == Priority.P0]
        p1_items = [r for r in prioritized if r["priority"] == Priority.P1]
        p2_items = [r for r in prioritized if r["priority"] == Priority.P2]
        
        return {
            "p0_count": len(p0_items),
            "p1_count": len(p1_items),
            "p2_count": len(p2_items),
            "total_count": len(prioritized),
            "p0_items": p0_items,
            "p1_items": p1_items,
            "p2_items": p2_items,
            "total_potential_impact": sum(r.get("impact", 0) for r in prioritized),
            "total_effort": sum(r.get("effort", 0) for r in prioritized),
        }
    
    def get_quick_wins(self, recommendations: List[Dict[str, Any]], count: int = 5) -> List[Dict[str, Any]]:
        """
        Get quick wins (high impact, low effort).
        
        Args:
            recommendations: List of recommendation dictionaries
            count: Number of quick wins to return
            
        Returns:
            List of quick win recommendations
        """
        prioritized = self.prioritize(recommendations)
        return [r for r in prioritized if r["priority"] == Priority.P0][:count]
    
    def get_strategic_initiatives(self, recommendations: List[Dict[str, Any]], count: int = 5) -> List[Dict[str, Any]]:
        """
        Get strategic initiatives (medium impact, medium effort).
        
        Args:
            recommendations: List of recommendation dictionaries
            count: Number of initiatives to return
            
        Returns:
            List of strategic initiative recommendations
        """
        prioritized = self.prioritize(recommendations)
        return [r for r in prioritized if r["priority"] == Priority.P1][:count]
    
    def estimate_implementation_time(self, recommendations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Estimate implementation time for recommendations.
        
        Args:
            recommendations: List of recommendation dictionaries
            
        Returns:
            Dictionary with time estimates
        """
        prioritized = self.prioritize(recommendations)
        
        # Estimate based on effort scores
        p0_time = sum(r.get("effort", 0) for r in prioritized if r["priority"] == Priority.P0) * 10  # days
        p1_time = sum(r.get("effort", 0) for r in prioritized if r["priority"] == Priority.P1) * 20  # days
        p2_time = sum(r.get("effort", 0) for r in prioritized if r["priority"] == Priority.P2) * 30  # days
        
        return {
            "p0_estimated_days": round(p0_time, 1),
            "p1_estimated_days": round(p1_time, 1),
            "p2_estimated_days": round(p2_time, 1),
            "total_estimated_days": round(p0_time + p1_time + p2_time, 1),
            "recommended_timeline": self._get_timeline_recommendation(p0_time + p1_time + p2_time),
        }
    
    @staticmethod
    def _get_timeline_recommendation(total_days: float) -> str:
        """Get timeline recommendation based on total days."""
        if total_days <= 5:
            return "1 week"
        elif total_days <= 10:
            return "2 weeks"
        elif total_days <= 20:
            return "1 month"
        elif total_days <= 40:
            return "2 months"
        else:
            return "3+ months"
