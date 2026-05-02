"""Composite scoring service for multi-dimensional SEO analysis."""

from typing import Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

from .scoring_config import SCORING_WEIGHTS, GRADE_MAPPING, GRADE_DESCRIPTIONS, GRADE_COLORS


class CompositeScoreResult(BaseModel):
    """Result of composite score calculation."""
    
    composite_score: int = Field(..., ge=0, le=100, description="Overall composite score (0-100)")
    grade: str = Field(..., description="Letter grade (A-F)")
    grade_description: str = Field(..., description="Description of grade")
    grade_color: str = Field(..., description="Color code for grade")
    component_scores: Dict[str, float] = Field(..., description="Individual component scores")
    weighted_scores: Dict[str, float] = Field(..., description="Weighted component scores")
    timestamp: datetime = Field(default_factory=datetime.now, description="When score was calculated")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "composite_score": 78,
                "grade": "C",
                "grade_description": "Fair - Significant opportunities for optimization",
                "grade_color": "#f59e0b",
                "component_scores": {
                    "technical_seo": 85,
                    "on_page_seo": 75,
                    "keyword_strategy": 80,
                    "content_quality": 70,
                    "backlink_profile": 65,
                    "competitor_position": 90,
                },
                "weighted_scores": {
                    "technical_seo": 21.25,
                    "on_page_seo": 15.0,
                    "keyword_strategy": 12.0,
                    "content_quality": 10.5,
                    "backlink_profile": 9.75,
                    "competitor_position": 9.0,
                },
            }
        }


class CompositeScorer:
    """Calculate weighted composite score from multiple dimensions."""
    
    def calculate_score(self, analysis_results: Any) -> CompositeScoreResult:
        """
        Calculate composite score from analysis results.
        
        Args:
            analysis_results: Object with individual analyzer scores
            
        Returns:
            CompositeScoreResult with composite score and grade
            
        Raises:
            ValueError: If required scores are missing
        """
        # Extract individual scores
        component_scores = self._extract_component_scores(analysis_results)
        
        # Validate all components present
        if not all(key in component_scores for key in SCORING_WEIGHTS.keys()):
            missing = set(SCORING_WEIGHTS.keys()) - set(component_scores.keys())
            raise ValueError(f"Missing component scores: {missing}")
        
        # Calculate weighted scores
        weighted_scores = {}
        composite_score = 0.0
        
        for dimension, score in component_scores.items():
            weight = SCORING_WEIGHTS.get(dimension, 0)
            weighted_score = score * weight
            weighted_scores[dimension] = weighted_score
            composite_score += weighted_score
        
        # Round to nearest integer
        composite_score = round(composite_score)
        
        # Get grade
        grade = self._get_grade(composite_score)
        grade_description = GRADE_DESCRIPTIONS.get(grade, "Unknown")
        grade_color = GRADE_COLORS.get(grade, "#6b7280")
        
        return CompositeScoreResult(
            composite_score=composite_score,
            grade=grade,
            grade_description=grade_description,
            grade_color=grade_color,
            component_scores=component_scores,
            weighted_scores=weighted_scores,
        )
    
    def _extract_component_scores(self, analysis_results: Any) -> Dict[str, float]:
        """Extract individual scores from analysis results."""
        return {
            "technical_seo": getattr(analysis_results, "technical_score", 0),
            "on_page_seo": getattr(analysis_results, "on_page_score", 0),
            "keyword_strategy": getattr(analysis_results, "keyword_score", 0),
            "content_quality": getattr(analysis_results, "content_score", 0),
            "backlink_profile": getattr(analysis_results, "backlink_score", 0),
            "competitor_position": getattr(analysis_results, "competitor_score", 0),
        }
    
    def _get_grade(self, score: int) -> str:
        """Get letter grade from numeric score."""
        for threshold, grade in sorted(GRADE_MAPPING.items(), reverse=True):
            if score >= threshold:
                return grade
        return "F"
    
    def get_score_insights(self, result: CompositeScoreResult) -> Dict[str, Any]:
        """
        Generate insights from composite score.
        
        Args:
            result: CompositeScoreResult
            
        Returns:
            Dictionary with insights
        """
        scores = result.component_scores
        strongest = max(scores, key=scores.get)
        weakest = min(scores, key=scores.get)
        
        # Calculate improvement potential
        improvement_potential = 100 - result.composite_score
        
        # Identify areas needing attention
        areas_needing_attention = [
            dim for dim, score in scores.items()
            if score < 70
        ]
        
        # Identify strengths
        strengths = [
            dim for dim, score in scores.items()
            if score >= 80
        ]
        
        return {
            "overall_assessment": result.grade_description,
            "composite_score": result.composite_score,
            "grade": result.grade,
            "strongest_dimension": strongest,
            "strongest_score": scores[strongest],
            "weakest_dimension": weakest,
            "weakest_score": scores[weakest],
            "improvement_potential": improvement_potential,
            "areas_needing_attention": areas_needing_attention,
            "strengths": strengths,
            "recommendation": self._generate_recommendation(result),
        }
    
    def _generate_recommendation(self, result: CompositeScoreResult) -> str:
        """Generate recommendation based on score."""
        if result.grade == "A":
            return "Maintain current SEO practices and focus on staying ahead of competitors."
        elif result.grade == "B":
            return "Address the identified gaps to improve overall SEO performance."
        elif result.grade == "C":
            return "Prioritize optimization in weak areas to significantly improve rankings."
        elif result.grade == "D":
            return "Implement comprehensive SEO improvements across all dimensions."
        else:  # F
            return "Urgent: Conduct a full SEO audit and implement immediate improvements."
    
    def compare_scores(self, current: CompositeScoreResult, previous: CompositeScoreResult) -> Dict[str, Any]:
        """
        Compare current score with previous score.
        
        Args:
            current: Current CompositeScoreResult
            previous: Previous CompositeScoreResult
            
        Returns:
            Dictionary with comparison data
        """
        score_change = current.composite_score - previous.composite_score
        grade_improved = self._grade_rank(current.grade) > self._grade_rank(previous.grade)
        
        component_changes = {}
        for dimension in current.component_scores:
            current_score = current.component_scores.get(dimension, 0)
            previous_score = previous.component_scores.get(dimension, 0)
            component_changes[dimension] = current_score - previous_score
        
        return {
            "score_change": score_change,
            "score_improved": score_change > 0,
            "grade_change": f"{previous.grade} → {current.grade}",
            "grade_improved": grade_improved,
            "component_changes": component_changes,
            "best_improvement": max(component_changes, key=component_changes.get),
            "worst_regression": min(component_changes, key=component_changes.get),
        }
    
    @staticmethod
    def _grade_rank(grade: str) -> int:
        """Get numeric rank for grade (higher is better)."""
        rank_map = {"A": 5, "B": 4, "C": 3, "D": 2, "F": 1}
        return rank_map.get(grade, 0)
