"""Link building API endpoints."""

import logging
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.link_building import LinkBuildingService
from app.services.outreach import outreach_service
from app.schemas.link_building import (
    LinkOpportunityCreate,
    LinkOpportunityUpdate,
    LinkOpportunityResponse,
    BacklinkCreate,
    BacklinkResponse,
    LinkPortfolioResponse,
    CompetitorBacklinkAnalysisRequest,
    CompetitorBacklinkAnalysisResponse,
    OutreachMessageRequest,
    OutreachMessageResponse,
    BulkOutreachRequest,
    BulkOutreachResponse,
    MessageValidationResponse,
    StrategyRecommendationResponse,
    LinkLossDetectionResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/link-building", tags=["link-building"])


# ==================== Link Opportunity Endpoints ====================

@router.post("/opportunities", response_model=LinkOpportunityResponse)
def create_link_opportunity(
    goal_id: UUID,
    opportunity: LinkOpportunityCreate,
    db: Session = Depends(get_db),
):
    """Create a new link opportunity."""
    try:
        service = LinkBuildingService(db)
        created = service.create_link_opportunity(
            goal_id=goal_id,
            website_url=opportunity.website_url,
            domain_authority=opportunity.domain_authority,
            page_authority=opportunity.page_authority,
            spam_score=opportunity.spam_score,
            relevance_score=opportunity.relevance_score,
            traffic_estimate=opportunity.traffic_estimate,
            contact_email=opportunity.contact_email,
            contact_name=opportunity.contact_name,
            notes=opportunity.notes,
            metadata=opportunity.metadata,
        )
        return created
    except Exception as e:
        logger.error(f"Error creating link opportunity: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/opportunities", response_model=List[LinkOpportunityResponse])
def get_link_opportunities(
    goal_id: UUID,
    status: Optional[str] = Query(None),
    min_relevance: Optional[float] = Query(None),
    min_domain_authority: Optional[float] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Get link opportunities for a goal."""
    try:
        service = LinkBuildingService(db)
        opportunities = service.get_link_opportunities(
            goal_id=goal_id,
            status=status,
            min_relevance=min_relevance,
            min_domain_authority=min_domain_authority,
            limit=limit,
        )
        return opportunities
    except Exception as e:
        logger.error(f"Error getting link opportunities: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/opportunities/{opportunity_id}", response_model=LinkOpportunityResponse)
def update_link_opportunity(
    opportunity_id: UUID,
    update: LinkOpportunityUpdate,
    db: Session = Depends(get_db),
):
    """Update a link opportunity."""
    try:
        service = LinkBuildingService(db)
        updated = service.update_link_opportunity(
            opportunity_id=opportunity_id,
            **update.dict(exclude_unset=True),
        )
        return updated
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error updating link opportunity: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Backlink Endpoints ====================

@router.post("/backlinks/discover")
def discover_backlinks(
    goal_id: UUID,
    backlinks_data: List[dict],
    db: Session = Depends(get_db),
):
    """Discover and store backlinks."""
    try:
        service = LinkBuildingService(db)
        created = service.discover_backlinks(
            goal_id=goal_id,
            backlinks_data=backlinks_data,
        )
        return {
            "count": len(created),
            "backlinks": [
                {
                    "id": str(b.id),
                    "source_url": b.source_url,
                    "quality_score": b.quality_score,
                }
                for b in created
            ],
        }
    except Exception as e:
        logger.error(f"Error discovering backlinks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/backlinks", response_model=List[BacklinkResponse])
def get_backlinks(
    goal_id: UUID,
    status: Optional[str] = Query(None),
    min_quality: Optional[float] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Get backlinks for a goal."""
    try:
        service = LinkBuildingService(db)
        backlinks = service.get_backlinks(
            goal_id=goal_id,
            status=status,
            min_quality=min_quality,
            limit=limit,
        )
        return backlinks
    except Exception as e:
        logger.error(f"Error getting backlinks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Link Portfolio Endpoints ====================

@router.get("/portfolio", response_model=LinkPortfolioResponse)
def get_link_portfolio(
    goal_id: UUID,
    db: Session = Depends(get_db),
):
    """Get link portfolio summary."""
    try:
        service = LinkBuildingService(db)
        portfolio = service.get_link_portfolio(goal_id=goal_id)
        return portfolio
    except Exception as e:
        logger.error(f"Error getting link portfolio: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Competitor Analysis Endpoints ====================

@router.post("/competitor-analysis", response_model=CompetitorBacklinkAnalysisResponse)
def analyze_competitor_backlinks(
    goal_id: UUID,
    request: CompetitorBacklinkAnalysisRequest,
    db: Session = Depends(get_db),
):
    """Analyze competitor backlinks."""
    try:
        service = LinkBuildingService(db)
        analysis = service.analyze_competitor_backlinks(
            goal_id=goal_id,
            competitor_backlinks=request.competitor_backlinks,
        )
        return analysis
    except Exception as e:
        logger.error(f"Error analyzing competitor backlinks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Link Loss Detection Endpoints ====================

@router.post("/detect-link-loss", response_model=LinkLossDetectionResponse)
def detect_link_loss(
    goal_id: UUID,
    db: Session = Depends(get_db),
):
    """Detect lost backlinks."""
    try:
        service = LinkBuildingService(db)
        lost_backlinks = service.detect_link_loss(goal_id=goal_id)
        return {
            "lost_backlinks": lost_backlinks,
            "count": len(lost_backlinks),
        }
    except Exception as e:
        logger.error(f"Error detecting link loss: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Outreach Endpoints ====================

@router.post("/outreach/generate-message", response_model=OutreachMessageResponse)
def generate_outreach_message(request: OutreachMessageRequest):
    """Generate an outreach message."""
    try:
        message = outreach_service.generate_outreach_message(
            template_type=request.template_type,
            contact_name=request.contact_name,
            article_title=request.article_title,
            topic=request.topic,
            link_url=request.link_url,
            sender_name=request.sender_name,
            key_points=request.key_points,
            broken_url=request.broken_url,
        )
        return {
            "message": message,
            "template_type": request.template_type,
        }
    except Exception as e:
        logger.error(f"Error generating outreach message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/outreach/bulk-generate", response_model=BulkOutreachResponse)
def bulk_generate_outreach_messages(request: BulkOutreachRequest):
    """Generate outreach messages for multiple opportunities."""
    try:
        messages = outreach_service.generate_bulk_outreach_messages(
            opportunities=request.opportunities,
            template_type=request.template_type,
            sender_name=request.sender_name,
        )
        return {
            "messages": messages,
            "count": len(messages),
        }
    except Exception as e:
        logger.error(f"Error generating bulk outreach messages: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/outreach/validate-message", response_model=MessageValidationResponse)
def validate_outreach_message(message: str):
    """Validate an outreach message."""
    try:
        validation = outreach_service.validate_message(message)
        return validation
    except Exception as e:
        logger.error(f"Error validating message: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/outreach/templates")
def get_outreach_templates():
    """Get available outreach templates."""
    try:
        templates = outreach_service.get_template_list()
        return templates
    except Exception as e:
        logger.error(f"Error getting templates: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== Strategy Recommendation Endpoints ====================

@router.get("/strategy-recommendations", response_model=StrategyRecommendationResponse)
def get_strategy_recommendations(
    goal_id: UUID,
    db: Session = Depends(get_db),
):
    """Get link building strategy recommendations."""
    try:
        service = LinkBuildingService(db)
        recommendations = service.generate_strategy_recommendations(goal_id=goal_id)
        return recommendations
    except Exception as e:
        logger.error(f"Error generating strategy recommendations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
