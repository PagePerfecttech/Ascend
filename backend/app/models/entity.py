"""
Entity model for brand identity and entity signal tracking.

This module defines the Entity model for managing brand entities,
tracking entity signals, and managing entity relationships.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, ForeignKey, Table, Text
from sqlalchemy.orm import relationship
from app.models.base import Base


# Association table for entity relationships
entity_relationships = Table(
    'entity_relationships',
    Base.metadata,
    Column('source_entity_id', String(36), ForeignKey('entity.id'), primary_key=True),
    Column('target_entity_id', String(36), ForeignKey('entity.id'), primary_key=True),
    Column('relationship_type', String(50)),
    Column('strength', Float, default=0.5),
)


class Entity(Base):
    """
    Entity model for tracking brand entities and their signals.
    
    Attributes:
        id: Unique identifier
        name: Entity name (brand, person, organization)
        entity_type: Type of entity (brand, person, organization, product)
        description: Entity description
        website: Primary website URL
        authority_score: Overall authority score (0-100)
        mention_count: Total number of mentions tracked
        signal_count: Total number of signals tracked
        last_updated: Last update timestamp
        metadata: Additional metadata (JSON)
        signals: Relationship to EntitySignal objects
        relationships: Relationship to related entities
    """
    
    __tablename__ = 'entity'
    
    id = Column(String(36), primary_key=True)
    name = Column(String(255), nullable=False, index=True)
    entity_type = Column(String(50), nullable=False)  # brand, person, organization, product
    description = Column(Text)
    website = Column(String(255))
    
    # Authority and tracking metrics
    authority_score = Column(Float, default=0.0)  # 0-100
    mention_count = Column(Integer, default=0)
    signal_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    # Additional data
    extra_data = Column(JSON, default={})
    
    # Relationships
    signals = relationship('EntitySignal', back_populates='entity', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Entity {self.name} ({self.entity_type})>'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert entity to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'entity_type': self.entity_type,
            'description': self.description,
            'website': self.website,
            'authority_score': self.authority_score,
            'mention_count': self.mention_count,
            'signal_count': self.signal_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'extra_data': self.extra_data,
        }


class EntitySignal(Base):
    """
    Entity signal model for tracking entity mentions and citations.
    
    Attributes:
        id: Unique identifier
        entity_id: Reference to Entity
        signal_type: Type of signal (mention, citation, link, reference)
        source: Source of signal (platform, URL)
        platform: Platform where signal was found (LinkedIn, Reddit, YouTube, etc.)
        content: Signal content/text
        url: URL to the signal
        authority_score: Authority score of the source (0-100)
        sentiment: Sentiment score (-1 to 1)
        created_at: When signal was detected
        metadata: Additional metadata
    """
    
    __tablename__ = 'entity_signal'
    
    id = Column(String(36), primary_key=True)
    entity_id = Column(String(36), ForeignKey('entity.id'), nullable=False, index=True)
    
    # Signal details
    signal_type = Column(String(50), nullable=False)  # mention, citation, link, reference
    source = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)  # LinkedIn, Reddit, YouTube, Wikipedia, etc.
    content = Column(Text)
    url = Column(String(255))
    
    # Scoring
    authority_score = Column(Float, default=0.5)  # 0-1
    sentiment = Column(Float, default=0.0)  # -1 to 1
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    detected_at = Column(DateTime, default=datetime.utcnow)
    
    # Additional data
    extra_data = Column(JSON, default={})
    
    # Relationships
    entity = relationship('Entity', back_populates='signals')
    
    def __repr__(self):
        return f'<EntitySignal {self.signal_type} from {self.platform}>'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert signal to dictionary."""
        return {
            'id': self.id,
            'entity_id': self.entity_id,
            'signal_type': self.signal_type,
            'source': self.source,
            'platform': self.platform,
            'content': self.content,
            'url': self.url,
            'authority_score': self.authority_score,
            'sentiment': self.sentiment,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'detected_at': self.detected_at.isoformat() if self.detected_at else None,
            'extra_data': self.extra_data,
        }


class EntityRelationship(Base):
    """
    Entity relationship model for tracking relationships between entities.
    
    Attributes:
        id: Unique identifier
        source_entity_id: Source entity ID
        target_entity_id: Target entity ID
        relationship_type: Type of relationship (parent, subsidiary, competitor, partner, etc.)
        strength: Relationship strength (0-1)
        created_at: When relationship was created
        metadata: Additional metadata
    """
    
    __tablename__ = 'entity_relationship'
    
    id = Column(String(36), primary_key=True)
    source_entity_id = Column(String(36), ForeignKey('entity.id'), nullable=False, index=True)
    target_entity_id = Column(String(36), ForeignKey('entity.id'), nullable=False, index=True)
    
    # Relationship details
    relationship_type = Column(String(50), nullable=False)  # parent, subsidiary, competitor, partner
    strength = Column(Float, default=0.5)  # 0-1
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional data
    extra_data = Column(JSON, default={})
    
    def __repr__(self):
        return f'<EntityRelationship {self.relationship_type}>'
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert relationship to dictionary."""
        return {
            'id': self.id,
            'source_entity_id': self.source_entity_id,
            'target_entity_id': self.target_entity_id,
            'relationship_type': self.relationship_type,
            'strength': self.strength,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'extra_data': self.extra_data,
        }
