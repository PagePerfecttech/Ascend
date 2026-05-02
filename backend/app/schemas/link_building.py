"""Schemas for link building API endpoints."""

from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# ==================== Link Opportunity Schemas ====================

class LinkOpportunityCreate(BaseModel):
    """Schema for creating a link opportunity."""
    
    website_url: str = Field(..., description="URL of potential linking website")
    domain_authority: Optional[float] = Field(None, ge=0, le=100, description="Domain authority score")
    page_authority: Optional[float] = Field(None, ge=0, le=100, description="Page authority score")
    spam_score: Optional[float] = Field(None, ge=0, le=100, description="Spam score")
    relevance_score: Optional[float] = Field(None, ge=0, le=100, description="Relevance to niche")
    traffic_estimate: Optional[int] = Field(None, ge=0, description="Estimated monthly traffic")
    contact_email: Optional[str] = Field(None, description="Contact email")
    contact_name: Optional[str] = Field(None, description="Contact person name")
    notes: Optional[str] = Field(None, description="Additional notes")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class LinkOpportunityUpdate(BaseModel):
    """Schema for updating a link opportunity."""
    
    outreach_status: Optional[str] = Field(None, description="Outreach status")
    outreach_attempts: Optional[int] = Field(None, ge=0, description="Number of outreach attempts")
    last_outreach_date: Optional[datetime] = Field(None, description="Date of last outreach")
    notes: Optional[str] = Field(None, description="Additional notes")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class LinkOpportunityResponse(BaseModel):
    """Schema for link opportunity response."""
    
    id: UUID
    goal_id: UUID
    website_url: str
    domain_authority: Optional[float]
    page_authority: Optional[float]
    spam_score: Optional[float]
    relevance_score: Optional[float]
    traffic_estimate: Optional[int]
    contact_email: Optional[str]
    contact_name: Optional[str]
    outreach_status: str
    outreach_attempts: int
    last_outreach_date: Optional[datetime]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Backlink Schemas ====================

class BacklinkCreate(BaseModel):
    """Schema for creating a backlink."""
    
    source_url: str = Field(..., description="URL of the page linking to us")
    target_url: str = Field(..., description="URL being linked to")
    anchor_text: Optional[str] = Field(None, description="Anchor text of the link")
    domain_authority: Optional[float] = Field(None, ge=0, le=100, description="Domain authority")
    page_authority: Optional[float] = Field(None, ge=0, le=100, description="Page authority")
    link_type: str = Field("dofollow", description="Link type (dofollow/nofollow)")


class BacklinkResponse(BaseModel):
    """Schema for backlink response."""
    
    id: UUID
    goal_id: UUID
    source_url: str
    target_url: str
    anchor_text: Optional[str]
    domain_authority: Optional[float]
    page_authority: Optional[float]
    link_type: str
    status: str
    quality_score: Optional[float]
    discovered_at: datetime
    lost_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Link Portfolio Schemas ====================

class LinkPortfolioResponse(BaseModel):
    """Schema for link portfolio response."""
    
    total_backlinks: int
    active_backlinks: int
    lost_backlinks: int
    average_quality: float
    average_domain_authority: float
    dofollow_count: int
    nofollow_count: int
    top_backlinks: List[Dict[str, Any]]


# ==================== Competitor Analysis Schemas ====================

class CompetitorBacklinkAnalysisRequest(BaseModel):
    """Schema for competitor backlink analysis request."""
    
    competitor_backlinks: List[Dict[str, Any]] = Field(..., description="List of competitor backlinks")


class CompetitorBacklinkAnalysisResponse(BaseModel):
    """Schema for competitor backlink analysis response."""
    
    total_backlinks: int
    average_domain_authority: float
    average_page_authority: float
    top_sources: List[Dict[str, Any]]
    opportunities: List[Dict[str, Any]]


# ==================== Outreach Schemas ====================

class OutreachMessageRequest(BaseModel):
    """Schema for outreach message generation request."""
    
    template_type: str = Field("generic", description="Type of template to use")
    contact_name: Optional[str] = Field(None, description="Name of contact person")
    article_title: Optional[str] = Field(None, description="Title of article being referenced")
    topic: Optional[str] = Field(None, description="Topic of the content")
    link_url: Optional[str] = Field(None, description="URL to link to")
    sender_name: Optional[str] = Field(None, description="Name of sender")
    key_points: Optional[str] = Field(None, description="Key points covered")
    broken_url: Optional[str] = Field(None, description="URL of broken link")


class OutreachMessageResponse(BaseModel):
    """Schema for outreach message response."""
    
    message: str = Field(..., description="Generated outreach message")
    template_type: str = Field(..., description="Template type used")


class BulkOutreachRequest(BaseModel):
    """Schema for bulk outreach message generation."""
    
    opportunities: List[Dict[str, Any]] = Field(..., description="List of opportunities")
    template_type: str = Field("generic", description="Type of template to use")
    sender_name: Optional[str] = Field(None, description="Name of sender")


class BulkOutreachResponse(BaseModel):
    """Schema for bulk outreach response."""
    
    messages: Dict[str, str] = Field(..., description="Generated messages by opportunity ID")
    count: int = Field(..., description="Number of messages generated")


class MessageValidationResponse(BaseModel):
    """Schema for message validation response."""
    
    is_valid: bool
    issues: List[str]
    suggestions: List[str]
    length: int
    word_count: int


# ==================== Strategy Recommendation Schemas ====================

class StrategyRecommendationResponse(BaseModel):
    """Schema for strategy recommendation response."""
    
    priority_actions: List[Dict[str, Any]]
    opportunities: List[Dict[str, Any]]
    risks: List[Dict[str, Any]]


# ==================== Link Loss Detection Schemas ====================

class LinkLossDetectionResponse(BaseModel):
    """Schema for link loss detection response."""
    
    lost_backlinks: List[BacklinkResponse]
    count: int = Field(..., description="Number of lost backlinks detected")
