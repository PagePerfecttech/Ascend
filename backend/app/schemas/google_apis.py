"""Schemas for Google APIs endpoints."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class SearchAnalyticsRequest(BaseModel):
    """Request schema for search analytics."""

    site_url: Optional[str] = Field(None, description="Site URL")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
    dimensions: Optional[List[str]] = Field(
        None, description="Dimensions (query, page, country, device, searchType)"
    )


class RankingDataRequest(BaseModel):
    """Request schema for ranking data."""

    site_url: Optional[str] = Field(None, description="Site URL")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")


class TrafficMetricsRequest(BaseModel):
    """Request schema for traffic metrics."""

    property_id: Optional[str] = Field(None, description="GA4 property ID")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")
    dimensions: Optional[List[str]] = Field(None, description="Dimensions")
    metrics: Optional[List[str]] = Field(None, description="Metrics")


class OrganicTrafficRequest(BaseModel):
    """Request schema for organic traffic."""

    property_id: Optional[str] = Field(None, description="GA4 property ID")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")


class ConversionDataRequest(BaseModel):
    """Request schema for conversion data."""

    property_id: Optional[str] = Field(None, description="GA4 property ID")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")


class CampaignDataRequest(BaseModel):
    """Request schema for campaign data."""

    customer_id: Optional[str] = Field(None, description="Google Ads customer ID")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")


class KeywordDataRequest(BaseModel):
    """Request schema for keyword data."""

    customer_id: Optional[str] = Field(None, description="Google Ads customer ID")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM-DD)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM-DD)")


class SearchAnalyticsResponse(BaseModel):
    """Response schema for search analytics."""

    site_url: str
    start_date: str
    end_date: str
    dimensions: List[str]
    rows: List[Dict[str, Any]]
    total_rows: int


class RankingDataResponse(BaseModel):
    """Response schema for ranking data."""

    site_url: str
    start_date: str
    end_date: str
    ranking_data: List[Dict[str, Any]]
    total_keywords: int


class TrafficMetricsResponse(BaseModel):
    """Response schema for traffic metrics."""

    property_id: str
    start_date: str
    end_date: str
    dimensions: List[str]
    metrics: List[str]
    rows: List[Dict[str, Any]]
    total_rows: int


class OrganicTrafficResponse(BaseModel):
    """Response schema for organic traffic."""

    property_id: str
    start_date: str
    end_date: str
    organic_traffic: List[Dict[str, Any]]
    total_rows: int


class ConversionDataResponse(BaseModel):
    """Response schema for conversion data."""

    property_id: str
    start_date: str
    end_date: str
    conversion_data: List[Dict[str, Any]]
    total_rows: int


class CampaignDataResponse(BaseModel):
    """Response schema for campaign data."""

    customer_id: str
    start_date: str
    end_date: str
    campaigns: List[Dict[str, Any]]
    total_campaigns: int


class KeywordDataResponse(BaseModel):
    """Response schema for keyword data."""

    customer_id: str
    start_date: str
    end_date: str
    keywords: List[Dict[str, Any]]
    total_keywords: int


class APIErrorResponse(BaseModel):
    """Response schema for API errors."""

    error: str
    message: str
    status_code: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
