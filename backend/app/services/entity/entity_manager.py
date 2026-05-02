"""
Entity management service for managing brand entities and their signals.

This module provides services for creating, updating, and managing entities,
tracking entity signals, and calculating authority scores.
"""

import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.models.entity import Entity, EntitySignal, EntityRelationship
from app.schemas.entity import EntityCreate, EntityUpdate, EntitySignalCreate, EntityRelationshipCreate


class EntityManager:
    """
    Service for managing entities and their signals.
    
    Provides methods for:
    - Creating and updating entities
    - Tracking entity signals
    - Managing entity relationships
    - Calculating authority scores
    """
    
    def __init__(self, db: Session):
        """Initialize entity manager with database session."""
        self.db = db
    
    # Entity Management
    
    def create_entity(self, entity_data: EntityCreate) -> Entity:
        """
        Create a new entity.
        
        Args:
            entity_data: Entity creation data
            
        Returns:
            Created entity
        """
        entity = Entity(
            id=str(uuid.uuid4()),
            name=entity_data.name,
            entity_type=entity_data.entity_type,
            description=entity_data.description,
            website=entity_data.website,
            extra_data=entity_data.metadata or {},
        )
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """
        Get entity by ID.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            Entity or None if not found
        """
        return self.db.query(Entity).filter(Entity.id == entity_id).first()
    
    def get_entity_by_name(self, name: str) -> Optional[Entity]:
        """
        Get entity by name.
        
        Args:
            name: Entity name
            
        Returns:
            Entity or None if not found
        """
        return self.db.query(Entity).filter(Entity.name == name).first()
    
    def list_entities(self, entity_type: Optional[str] = None, limit: int = 100, offset: int = 0) -> List[Entity]:
        """
        List entities with optional filtering.
        
        Args:
            entity_type: Filter by entity type
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of entities
        """
        query = self.db.query(Entity)
        if entity_type:
            query = query.filter(Entity.entity_type == entity_type)
        return query.order_by(desc(Entity.authority_score)).limit(limit).offset(offset).all()
    
    def update_entity(self, entity_id: str, entity_data: EntityUpdate) -> Optional[Entity]:
        """
        Update an entity.
        
        Args:
            entity_id: Entity ID
            entity_data: Update data
            
        Returns:
            Updated entity or None if not found
        """
        entity = self.get_entity(entity_id)
        if not entity:
            return None
        
        if entity_data.name:
            entity.name = entity_data.name
        if entity_data.description:
            entity.description = entity_data.description
        if entity_data.website:
            entity.website = entity_data.website
        if entity_data.metadata:
            entity.extra_data.update(entity_data.metadata)
        
        entity.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(entity)
        return entity
    
    def delete_entity(self, entity_id: str) -> bool:
        """
        Delete an entity.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            True if deleted, False if not found
        """
        entity = self.get_entity(entity_id)
        if not entity:
            return False
        
        self.db.delete(entity)
        self.db.commit()
        return True
    
    # Signal Management
    
    def add_signal(self, entity_id: str, signal_data: EntitySignalCreate) -> Optional[EntitySignal]:
        """
        Add a signal to an entity.
        
        Args:
            entity_id: Entity ID
            signal_data: Signal data
            
        Returns:
            Created signal or None if entity not found
        """
        entity = self.get_entity(entity_id)
        if not entity:
            return None
        
        signal = EntitySignal(
            id=str(uuid.uuid4()),
            entity_id=entity_id,
            signal_type=signal_data.signal_type,
            source=signal_data.source,
            platform=signal_data.platform,
            content=signal_data.content,
            url=signal_data.url,
            authority_score=signal_data.authority_score or 0.5,
            sentiment=signal_data.sentiment or 0.0,
            extra_data=signal_data.metadata or {},
        )
        
        self.db.add(signal)
        
        # Update entity metrics
        entity.signal_count += 1
        entity.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(signal)
        
        # Recalculate authority score
        self._recalculate_authority_score(entity_id)
        
        return signal
    
    def get_signals(self, entity_id: str, limit: int = 100, offset: int = 0) -> List[EntitySignal]:
        """
        Get signals for an entity.
        
        Args:
            entity_id: Entity ID
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            List of signals
        """
        return (
            self.db.query(EntitySignal)
            .filter(EntitySignal.entity_id == entity_id)
            .order_by(desc(EntitySignal.created_at))
            .limit(limit)
            .offset(offset)
            .all()
        )
    
    def get_signals_by_platform(self, entity_id: str, platform: str) -> List[EntitySignal]:
        """
        Get signals for an entity from a specific platform.
        
        Args:
            entity_id: Entity ID
            platform: Platform name
            
        Returns:
            List of signals
        """
        return (
            self.db.query(EntitySignal)
            .filter(EntitySignal.entity_id == entity_id, EntitySignal.platform == platform)
            .order_by(desc(EntitySignal.created_at))
            .all()
        )
    
    # Relationship Management
    
    def add_relationship(self, relationship_data: EntityRelationshipCreate) -> Optional[EntityRelationship]:
        """
        Add a relationship between two entities.
        
        Args:
            relationship_data: Relationship data
            
        Returns:
            Created relationship or None if entities not found
        """
        source = self.get_entity(relationship_data.source_entity_id)
        target = self.get_entity(relationship_data.target_entity_id)
        
        if not source or not target:
            return None
        
        relationship = EntityRelationship(
            id=str(uuid.uuid4()),
            source_entity_id=relationship_data.source_entity_id,
            target_entity_id=relationship_data.target_entity_id,
            relationship_type=relationship_data.relationship_type,
            strength=relationship_data.strength or 0.5,
            extra_data=relationship_data.metadata or {},
        )
        
        self.db.add(relationship)
        self.db.commit()
        self.db.refresh(relationship)
        return relationship
    
    def get_relationships(self, entity_id: str) -> List[EntityRelationship]:
        """
        Get relationships for an entity.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            List of relationships
        """
        return (
            self.db.query(EntityRelationship)
            .filter(
                (EntityRelationship.source_entity_id == entity_id) |
                (EntityRelationship.target_entity_id == entity_id)
            )
            .all()
        )
    
    # Authority Score Calculation
    
    def _recalculate_authority_score(self, entity_id: str) -> float:
        """
        Recalculate authority score for an entity based on signals.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            New authority score
        """
        entity = self.get_entity(entity_id)
        if not entity:
            return 0.0
        
        signals = self.get_signals(entity_id, limit=1000)
        if not signals:
            entity.authority_score = 0.0
            self.db.commit()
            return 0.0
        
        # Calculate weighted authority score
        total_score = 0.0
        for signal in signals:
            # Weight by authority and sentiment
            weight = signal.authority_score * (1 + signal.sentiment) / 2
            total_score += weight
        
        # Normalize to 0-100
        authority_score = min(100.0, (total_score / len(signals)) * 100)
        
        entity.authority_score = authority_score
        entity.updated_at = datetime.utcnow()
        self.db.commit()
        
        return authority_score
    
    def get_authority_score(self, entity_id: str) -> Dict[str, Any]:
        """
        Get detailed authority score for an entity.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            Authority score details
        """
        entity = self.get_entity(entity_id)
        if not entity:
            return {}
        
        signals = self.get_signals(entity_id, limit=1000)
        
        # Calculate metrics
        total_signals = len(signals)
        avg_authority = sum(s.authority_score for s in signals) / total_signals if signals else 0.0
        avg_sentiment = sum(s.sentiment for s in signals) / total_signals if signals else 0.0
        
        # Platform breakdown
        platform_breakdown = {}
        for signal in signals:
            if signal.platform not in platform_breakdown:
                platform_breakdown[signal.platform] = {'count': 0, 'avg_authority': 0.0}
            platform_breakdown[signal.platform]['count'] += 1
            platform_breakdown[signal.platform]['avg_authority'] += signal.authority_score
        
        for platform in platform_breakdown:
            count = platform_breakdown[platform]['count']
            platform_breakdown[platform]['avg_authority'] /= count
        
        return {
            'entity_id': entity_id,
            'authority_score': entity.authority_score,
            'total_signals': total_signals,
            'avg_authority': avg_authority,
            'avg_sentiment': avg_sentiment,
            'platform_breakdown': platform_breakdown,
        }
    
    # Statistics
    
    def get_entity_stats(self, entity_id: str) -> Dict[str, Any]:
        """
        Get statistics for an entity.
        
        Args:
            entity_id: Entity ID
            
        Returns:
            Entity statistics
        """
        entity = self.get_entity(entity_id)
        if not entity:
            return {}
        
        signals = self.get_signals(entity_id, limit=1000)
        relationships = self.get_relationships(entity_id)
        
        return {
            'entity_id': entity_id,
            'name': entity.name,
            'entity_type': entity.entity_type,
            'authority_score': entity.authority_score,
            'signal_count': len(signals),
            'relationship_count': len(relationships),
            'created_at': entity.created_at.isoformat() if entity.created_at else None,
            'updated_at': entity.updated_at.isoformat() if entity.updated_at else None,
        }
