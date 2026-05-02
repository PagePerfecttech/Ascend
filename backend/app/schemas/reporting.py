"""Reporting schemas for different output modes."""

from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class OutputMode(str, Enum):
    """Output mode for reports."""
    
    EXECUTIVE = "executive"
    OPERATOR = "operator"
    SPECIALIST = "specialist"


class ExecutiveReport(BaseModel):
    """Executive summary - high-level overview for decision makers."""
    
    composite_score: int = Field(..., ge=0, le=100, description="Overall score")
    grade: str = Field(..., description="Letter grade (A-F)")
    grade_description: str = Field(..., description="Grade description")
    top_5_actions: List[str] = Field(..., description="Top 5 recommended actions")
    executive_summary: str = Field(..., description="Executive summary")
    key_metrics: Dict[str, Any] = Field(..., description="Key metrics")
    timeline_to_results: str = Field(..., description="Estimated timeline to see results")
    next_steps: List[str] = Field(..., description="Next steps")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "composite_score": 78,
                "grade": "C",
                "grade_description": "Fair - Significant opportunities for optimization",
                "top_5_actions": [
                    "Improve page load speed",
                    "Add internal links",
                    "Optimize meta descriptions",
                    "Create more content",
                    "Build quality backlinks"
                ],
                "executive_summary": "Your website has a fair SEO foundation with significant opportunities for improvement.",
                "key_metrics": {
                    "organic_traffic_potential": 5000,
                    "keyword_opportunities": 150,
                    "competitor_gap": 25,
                    "estimated_improvement": 22
                },
                "timeline_to_results": "2-4 months",
                "next_steps": ["Review recommendations", "Prioritize actions", "Allocate resources"]
            }
        }


class OperatorReport(BaseModel):
    """Detailed findings with prioritization for operators."""
    
    composite_score: int = Field(..., ge=0, le=100, description="Overall score")
    grade: str = Field(..., description="Letter grade (A-F)")
    findings: List[Dict[str, Any]] = Field(..., description="Detailed findings")
    prioritized_actions: List[Dict[str, Any]] = Field(..., description="Prioritized actions (P0, P1, P2)")
    metrics: Dict[str, Any] = Field(..., description="Detailed metrics")
    next_steps: List[str] = Field(..., description="Next steps")
    component_breakdown: Dict[str, Any] = Field(..., description="Breakdown by component")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "composite_score": 78,
                "grade": "C",
                "findings": [
                    {
                        "title": "Slow Page Load",
                        "description": "Homepage loads in 3.2 seconds",
                        "severity": "high",
                        "impact": "Affects rankings and user experience"
                    }
                ],
                "prioritized_actions": [
                    {
                        "priority": "P0",
                        "title": "Optimize Images",
                        "description": "Compress and optimize all images",
                        "impact": 0.9,
                        "effort": 0.3,
                        "roi": 3.0
                    }
                ],
                "metrics": {},
                "next_steps": [],
                "component_breakdown": {}
            }
        }


class SpecialistReport(BaseModel):
    """Technical deep-dive for specialists."""
    
    detailed_analysis: Dict[str, Any] = Field(..., description="Detailed technical analysis")
    technical_specs: Dict[str, Any] = Field(..., description="Technical specifications")
    data_sources: List[str] = Field(..., description="Data sources used")
    methodology: str = Field(..., description="Analysis methodology")
    raw_data: Dict[str, Any] = Field(..., description="Raw analysis data")
    recommendations: List[Dict[str, Any]] = Field(..., description="Technical recommendations")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "detailed_analysis": {},
                "technical_specs": {},
                "data_sources": ["Google Search Console", "Google Analytics", "Crawl Data"],
                "methodology": "Multi-dimensional SEO analysis using industry-standard metrics",
                "raw_data": {},
                "recommendations": []
            }
        }


class ReportRequest(BaseModel):
    """Request for generating a report."""
    
    goal_id: str = Field(..., description="SEO Goal ID")
    mode: OutputMode = Field(default=OutputMode.EXECUTIVE, description="Output mode")
    include_pdf: bool = Field(default=False, description="Include PDF generation")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "goal_id": "550e8400-e29b-41d4-a716-446655440000",
                "mode": "executive",
                "include_pdf": True
            }
        }


class ReportResponse(BaseModel):
    """Response containing generated report."""
    
    goal_id: str = Field(..., description="SEO Goal ID")
    mode: OutputMode = Field(..., description="Output mode")
    report: Dict[str, Any] = Field(..., description="Report content")
    generated_at: datetime = Field(default_factory=datetime.now, description="When report was generated")
    pdf_url: Optional[str] = Field(None, description="URL to PDF report if generated")
    
    class Config:
        """Pydantic config."""
        json_schema_extra = {
            "example": {
                "goal_id": "550e8400-e29b-41d4-a716-446655440000",
                "mode": "executive",
                "report": {},
                "generated_at": "2026-05-01T12:00:00Z",
                "pdf_url": "/api/reports/550e8400-e29b-41d4-a716-446655440000/pdf"
            }
        }
