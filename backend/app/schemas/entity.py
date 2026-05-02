"""
Pydantic schemas for entity management.

This module defines request/response schemas for entity-related API endpoints.
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


# Entity Schemas

class EntityCreate(BaseModel):
    """Schema for creating an entity."""
    name: str = Field(..., description="Entity name")
    entity_type: str = Field(..., description="Entity type (brand, person, organization, product)")
    description: Optional[str] = Field(None, description="Entity description")
    website: Optional[str] = Field(None, description="Primary website URL")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class EntityUpdate(BaseModel):
    """Schema for updating an entity."""
    name: Optional[str] = Field(None, description="Entity name")
    description: Optional[str] = Field(None, description="Entity description")
    website: Optional[str] = Field(None, description="Primary website URL")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class EntityResponse(BaseModel):
    """Schema for entity response."""
    id: str
    name: str
    entity_type: str
    description: Optional[str]
    website: Optional[str]
    authority_score: float
    mention_count: int
    signal_count: int
    created_at: Optional[str]
    updated_at: Optional[str]
    metadata: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Entity Signal Schemas

class EntitySignalCreate(BaseModel):
    """Schema for creating an entity signal."""
    signal_type: str = Field(..., description="Signal type (mention, citation, link, reference)")
    source: str = Field(..., description="Source of signal")
    platform: str = Field(..., description="Platform (LinkedIn, Reddit, YouTube, Wikipedia, etc.)")
    content: Optional[str] = Field(None, description="Signal content")
    url: Optional[str] = Field(None, description="URL to signal")
    authority_score: Optional[float] = Field(0.5, description="Authority score (0-1)")
    sentiment: Optional[float] = Field(0.0, description="Sentiment score (-1 to 1)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class EntitySignalResponse(BaseModel):
    """Schema for entity signal response."""
    id: str
    entity_id: str
    signal_type: str
    source: str
    platform: str
    content: Optional[str]
    url: Optional[str]
    authority_score: float
    sentiment: float
    created_at: Optional[str]
    detected_at: Optional[str]
    metadata: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Entity Relationship Schemas

class EntityRelationshipCreate(BaseModel):
    """Schema for creating an entity relationship."""
    source_entity_id: str = Field(..., description="Source entity ID")
    target_entity_id: str = Field(..., description="Target entity ID")
    relationship_type: str = Field(..., description="Relationship type (parent, subsidiary, competitor, partner)")
    strength: Optional[float] = Field(0.5, description="Relationship strength (0-1)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class EntityRelationshipResponse(BaseModel):
    """Schema for entity relationship response."""
    id: str
    source_entity_id: str
    target_entity_id: str
    relationship_type: str
    strength: float
    created_at: Optional[str]
    updated_at: Optional[str]
    metadata: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Authority Score Schemas

class AuthorityScoreDetail(BaseModel):
    """Schema for detailed authority score."""
    entity_id: str
    authority_score: float
    total_signals: int
    avg_authority: float
    avg_sentiment: float
    platform_breakdown: Dict[str, Any]


class EntityStats(BaseModel):
    """Schema for entity statistics."""
    entity_id: str
    name: str
    entity_type: str
    authority_score: float
    signal_count: int
    relationship_count: int
    created_at: Optional[str]
    updated_at: Optional[str]
