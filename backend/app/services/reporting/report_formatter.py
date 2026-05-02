"""Report formatting service for different output modes."""

from typing import Dict, List, Any, Optional
from ..schemas.reporting import OutputMode, ExecutiveReport, OperatorReport, SpecialistReport


class ReportFormatter:
    """Format analysis results for different audiences."""
    
    def format_report(self, analysis: Dict[str, Any], mode: OutputMode) -> Dict[str, Any]:
        """
        Format report based on output mode.
        
        Args:
            analysis: Analysis data dictionary
            mode: Output mode (executive, operator, specialist)
            
        Returns:
            Formatted report dictionary
            
        Raises:
            ValueError: If mode is unknown
        """
        if mode == OutputMode.EXECUTIVE:
            return self._format_executive(analysis).dict()
        elif mode == OutputMode.OPERATOR:
            return self._format_operator(analysis).dict()
        elif mode == OutputMode.SPECIALIST:
            return self._format_specialist(analysis).dict()
        else:
            raise ValueError(f"Unknown output mode: {mode}")
    
    def _format_executive(self, analysis: Dict[str, Any]) -> ExecutiveReport:
        """Format for executives - high-level overview."""
        return ExecutiveReport(
            composite_score=analysis.get("composite_score", 0),
            grade=analysis.get("grade", "F"),
            grade_description=analysis.get("grade_description", "Unknown"),
            top_5_actions=self._extract_top_actions(analysis, 5),
            executive_summary=self._generate_executive_summary(analysis),
            key_metrics=self._extract_key_metrics(analysis),
            timeline_to_results=self._estimate_timeline(analysis),
            next_steps=self._generate_next_steps_executive(analysis),
        )
    
    def _format_operator(self, analysis: Dict[str, Any]) -> OperatorReport:
        """Format for operators - detailed with priorities."""
        return OperatorReport(
            composite_score=analysis.get("composite_score", 0),
            grade=analysis.get("grade", "F"),
            findings=analysis.get("findings", []),
            prioritized_actions=self._prioritize_actions(analysis),
            metrics=analysis.get("metrics", {}),
            next_steps=self._generate_next_steps_operator(analysis),
            component_breakdown=analysis.get("component_scores", {}),
        )
    
    def _format_specialist(self, analysis: Dict[str, Any]) -> SpecialistReport:
        """Format for specialists - technical deep-dive."""
        return SpecialistReport(
            detailed_analysis=analysis.get("detailed_analysis", {}),
            technical_specs=analysis.get("technical_specs", {}),
            data_sources=analysis.get("data_sources", []),
            methodology=analysis.get("methodology", "Multi-dimensional SEO analysis"),
            raw_data=analysis.get("raw_data", {}),
            recommendations=analysis.get("recommendations", []),
        )
    
    def _extract_top_actions(self, analysis: Dict[str, Any], count: int) -> List[str]:
        """Extract top N actions."""
        actions = analysis.get("recommendations", [])
        return [a.get("title", "Action") for a in actions[:count]]
    
    def _generate_executive_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate executive summary."""
        score = analysis.get("composite_score", 0)
        grade = analysis.get("grade", "F")
        
        summaries = {
            "A": f"Excellent SEO foundation with score {score}/100. Minor optimizations recommended.",
            "B": f"Good SEO performance with score {score}/100. Several opportunities for improvement.",
            "C": f"Fair SEO performance with score {score}/100. Significant optimization needed.",
            "D": f"Poor SEO performance with score {score}/100. Major issues require attention.",
            "F": f"Critical SEO issues with score {score}/100. Urgent action required.",
        }
        
        return summaries.get(grade, f"SEO performance score: {score}/100")
    
    def _extract_key_metrics(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key metrics for executive view."""
        return {
            "organic_traffic_potential": analysis.get("organic_traffic_potential", 0),
            "keyword_opportunities": analysis.get("keyword_count", 0),
            "competitor_gap": analysis.get("competitor_gap", 0),
            "estimated_improvement": 100 - analysis.get("composite_score", 0),
        }
    
    def _estimate_timeline(self, analysis: Dict[str, Any]) -> str:
        """Estimate timeline to see results."""
        score = analysis.get("composite_score", 0)
        
        if score >= 80:
            return "3-6 months"
        elif score >= 60:
            return "2-4 months"
        else:
            return "1-3 months"
    
    def _prioritize_actions(self, analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prioritize actions by P0/P1/P2."""
        actions = analysis.get("recommendations", [])
        prioritized = []
        
        for action in actions:
            impact = action.get("impact", 0.5)
            effort = action.get("effort", 0.5)
            
            if impact > 0.8 and effort < 0.5:
                priority = "P0"
            elif impact > 0.5:
                priority = "P1"
            else:
                priority = "P2"
            
            roi = impact / effort if effort > 0 else 0
            
            prioritized.append({
                **action,
                "priority": priority,
                "roi": round(roi, 2),
            })
        
        return sorted(prioritized, key=lambda x: x["roi"], reverse=True)
    
    def _generate_next_steps_executive(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate next steps for executive."""
        return [
            "Review the top 5 recommended actions above",
            "Allocate budget and resources for implementation",
            "Set timeline for improvements",
            "Schedule follow-up review in 30 days",
            "Monitor key metrics for progress",
        ]
    
    def _generate_next_steps_operator(self, analysis: Dict[str, Any]) -> List[str]:
        """Generate next steps for operator."""
        return [
            "Review prioritized actions above",
            "Allocate resources to P0 items first",
            "Schedule implementation timeline",
            "Set up tracking for metrics",
            "Plan follow-up audit in 30 days",
        ]
