"""Router for reporting endpoints."""

import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.seo_goal import SEOGoal
from app.schemas.reporting import (
    OutputMode,
    ReportRequest,
    ReportResponse,
)
from app.services.reporting.report_formatter import ReportFormatter
from app.services.reporting.pdf_generator import PDFGenerator
from app.services.scoring.composite_scorer import CompositeScorer
from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/reports", tags=["Reports"])

# Initialize services
report_formatter = ReportFormatter()
pdf_generator = PDFGenerator()
composite_scorer = CompositeScorer()


@router.post("/generate", response_model=ReportResponse)
async def generate_report(
    request: ReportRequest,
    db: Session = Depends(get_db),
) -> ReportResponse:
    """
    Generate a report for a SEO goal.
    
    Args:
        request: Report generation request
        db: Database session
        
    Returns:
        Generated report response
    """
    try:
        # Get goal from database
        goal = db.query(SEOGoal).filter(SEOGoal.id == request.goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {request.goal_id} not found")
        
        # Prepare analysis data
        analysis = {
            "composite_score": goal.composite_score or 0,
            "grade": goal.grade or "F",
            "grade_description": goal.grade_description or "Unknown",
            "findings": goal.findings or [],
            "recommendations": goal.recommendations or [],
            "metrics": goal.metrics or {},
            "executive_summary": goal.executive_summary or "",
            "component_scores": goal.component_scores or {},
            "organic_traffic_potential": goal.organic_traffic_potential or 0,
            "keyword_count": goal.keyword_count or 0,
            "competitor_gap": goal.competitor_gap or 0,
        }
        
        # Format report based on mode
        formatted_report = report_formatter.format_report(analysis, request.mode)
        
        # Generate PDF if requested
        pdf_url = None
        if request.include_pdf:
            pdf_buffer = pdf_generator.generate_report(
                analysis,
                client_name=goal.client_name or "Client",
                goal_id=str(request.goal_id),
            )
            if pdf_buffer:
                # In production, save to S3 or similar
                # For now, we'll just note that PDF was generated
                pdf_url = f"/api/v1/reports/{request.goal_id}/pdf"
        
        # Create response
        response = ReportResponse(
            goal_id=request.goal_id,
            mode=request.mode,
            report=formatted_report,
            generated_at=datetime.now(),
            pdf_url=pdf_url,
        )
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@router.get("/{goal_id}")
async def get_report(
    goal_id: str,
    mode: OutputMode = Query(OutputMode.EXECUTIVE, description="Output mode"),
    db: Session = Depends(get_db),
) -> ReportResponse:
    """
    Get a report for a SEO goal.
    
    Args:
        goal_id: SEO Goal ID
        mode: Output mode (executive, operator, specialist)
        db: Database session
        
    Returns:
        Report response
    """
    try:
        # Get goal from database
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Prepare analysis data
        analysis = {
            "composite_score": goal.composite_score or 0,
            "grade": goal.grade or "F",
            "grade_description": goal.grade_description or "Unknown",
            "findings": goal.findings or [],
            "recommendations": goal.recommendations or [],
            "metrics": goal.metrics or {},
            "executive_summary": goal.executive_summary or "",
            "component_scores": goal.component_scores or {},
            "organic_traffic_potential": goal.organic_traffic_potential or 0,
            "keyword_count": goal.keyword_count or 0,
            "competitor_gap": goal.competitor_gap or 0,
        }
        
        # Format report based on mode
        formatted_report = report_formatter.format_report(analysis, mode)
        
        # Create response
        response = ReportResponse(
            goal_id=goal_id,
            mode=mode,
            report=formatted_report,
            generated_at=datetime.now(),
        )
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get report: {str(e)}")


@router.get("/{goal_id}/pdf")
async def get_pdf_report(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Download a PDF report for a SEO goal.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        PDF file response
    """
    try:
        # Get goal from database
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Prepare analysis data
        analysis = {
            "composite_score": goal.composite_score or 0,
            "grade": goal.grade or "F",
            "grade_description": goal.grade_description or "Unknown",
            "findings": goal.findings or [],
            "recommendations": goal.recommendations or [],
            "metrics": goal.metrics or {},
            "executive_summary": goal.executive_summary or "",
            "component_scores": goal.component_scores or {},
            "organic_traffic_potential": goal.organic_traffic_potential or 0,
            "keyword_count": goal.keyword_count or 0,
            "competitor_gap": goal.competitor_gap or 0,
        }
        
        # Generate PDF
        pdf_buffer = pdf_generator.generate_report(
            analysis,
            client_name=goal.client_name or "Client",
            goal_id=str(goal_id),
        )
        
        if not pdf_buffer:
            raise HTTPException(status_code=500, detail="PDF generation failed")
        
        return FileResponse(
            pdf_buffer,
            media_type="application/pdf",
            filename=f"SEO_Report_{goal_id}.pdf",
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


@router.post("/{goal_id}/composite-score")
async def calculate_composite_score(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Calculate and update composite score for a goal.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        Composite score result
    """
    try:
        # Get goal from database
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Create mock analysis results object
        class AnalysisResults:
            def __init__(self, goal):
                self.technical_score = goal.technical_score or 0
                self.on_page_score = goal.on_page_score or 0
                self.keyword_score = goal.keyword_score or 0
                self.content_score = goal.content_score or 0
                self.backlink_score = goal.backlink_score or 0
                self.competitor_score = goal.competitor_score or 0
        
        analysis_results = AnalysisResults(goal)
        
        # Calculate composite score
        score_result = composite_scorer.calculate_score(analysis_results)
        
        # Update goal with composite score
        goal.composite_score = score_result.composite_score
        goal.grade = score_result.grade
        goal.grade_description = score_result.grade_description
        goal.component_scores = score_result.component_scores
        goal.weighted_scores = score_result.weighted_scores
        goal.last_score_update = datetime.now()
        
        db.commit()
        
        # Get insights
        insights = composite_scorer.get_score_insights(score_result)
        
        return {
            "goal_id": goal_id,
            "composite_score": score_result.composite_score,
            "grade": score_result.grade,
            "grade_description": score_result.grade_description,
            "component_scores": score_result.component_scores,
            "insights": insights,
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating composite score: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Score calculation failed: {str(e)}")


@router.get("/{goal_id}/insights")
async def get_score_insights(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Get insights from composite score.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        Score insights
    """
    try:
        # Get goal from database
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Create score result from goal data
        from app.services.scoring.composite_scorer import CompositeScoreResult
        
        score_result = CompositeScoreResult(
            composite_score=goal.composite_score or 0,
            grade=goal.grade or "F",
            grade_description=goal.grade_description or "Unknown",
            grade_color=goal.grade_color or "#6b7280",
            component_scores=goal.component_scores or {},
            weighted_scores=goal.weighted_scores or {},
        )
        
        # Get insights
        insights = composite_scorer.get_score_insights(score_result)
        
        return insights
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting insights: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get insights: {str(e)}")
