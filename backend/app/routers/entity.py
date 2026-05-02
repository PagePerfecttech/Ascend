"""
API routes for entity management.

This module provides REST API endpoints for managing entities,
tracking entity signals, and managing entity relationships.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.entity.entity_manager import EntityManager
from app.schemas.entity import (
    EntityCreate,
    EntityUpdate,
    EntityResponse,
    EntitySignalCreate,
    EntitySignalResponse,
    EntityRelationshipCreate,
    EntityRelationshipResponse,
    AuthorityScoreDetail,
    EntityStats,
)

router = APIRouter(prefix="/api/v1/phase3/entities", tags=["phase3-entities"])


# Entity Management Endpoints

@router.post("", response_model=EntityResponse)
def create_entity(entity_data: EntityCreate, db: Session = Depends(get_db)):
    """
    Create a new entity.
    
    Args:
        entity_data: Entity creation data
        db: Database session
        
    Returns:
        Created entity
    """
    manager = EntityManager(db)
    entity = manager.create_entity(entity_data)
    return entity.to_dict()


@router.get("/{entity_id}", response_model=EntityResponse)
def get_entity(entity_id: str, db: Session = Depends(get_db)):
    """
    Get entity by ID.
    
    Args:
        entity_id: Entity ID
        db: Database session
        
    Returns:
        Entity details
    """
    manager = EntityManager(db)
    entity = manager.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity.to_dict()


@router.get("", response_model=List[EntityResponse])
def list_entities(
    entity_type: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    List entities with optional filtering.
    
    Args:
        entity_type: Filter by entity type
        limit: Maximum number of results
        offset: Offset for pagination
        db: Database session
        
    Returns:
        List of entities
    """
    manager = EntityManager(db)
    entities = manager.list_entities(entity_type=entity_type, limit=limit, offset=offset)
    return [e.to_dict() for e in entities]


@router.put("/{entity_id}", response_model=EntityResponse)
def update_entity(entity_id: str, entity_data: EntityUpdate, db: Session = Depends(get_db)):
    """
    Update an entity.
    
    Args:
        entity_id: Entity ID
        entity_data: Update data
        db: Database session
        
    Returns:
        Updated entity
    """
    manager = EntityManager(db)
    entity = manager.update_entity(entity_id, entity_data)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity.to_dict()


@router.delete("/{entity_id}")
def delete_entity(entity_id: str, db: Session = Depends(get_db)):
    """
    Delete an entity.
    
    Args:
        entity_id: Entity ID
        db: Database session
        
    Returns:
        Success message
    """
    manager = EntityManager(db)
    if not manager.delete_entity(entity_id):
        raise HTTPException(status_code=404, detail="Entity not found")
    return {"message": "Entity deleted successfully"}


# Entity Signal Endpoints

@router.post("/{entity_id}/signals", response_model=EntitySignalResponse)
def add_signal(entity_id: str, signal_data: EntitySignalCreate, db: Session = Depends(get_db)):
    """
    Add a signal to an entity.
    
    Args:
        entity_id: Entity ID
        signal_data: Signal data
        db: Database session
        
    Returns:
        Created signal
    """
    manager = EntityManager(db)
    signal = manager.add_signal(entity_id, signal_data)
    if not signal:
        raise HTTPException(status_code=404, detail="Entity not found")
    return signal.to_dict()


@router.get("/{entity_id}/signals", response_model=List[EntitySignalResponse])
def get_signals(
    entity_id: str,
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """
    Get signals for an entity.
    
    Args:
        entity_id: Entity ID
        limit: Maximum number of results
        offset: Offset for pagination
        db: Database session
        
    Returns:
        List of signals
    """
    manager = EntityManager(db)
    entity = manager.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    signals = manager.get_signals(entity_id, limit=limit, offset=offset)
    return [s.to_dict() for s in signals]


@router.get("/{entity_id}/signals/platform/{platform}", response_model=List[EntitySignalResponse])
def get_signals_by_platform(entity_id: str, platform: str, db: Session = Depends(get_db)):
    """
    Get signals for an entity from a specific platform.
    
    Args:
        entity_id: Entity ID
        platform: Platform name
        db: Database session
        
    Returns:
        List of signals
    """
    manager = EntityManager(db)
    entity = manager.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    signals = manager.get_signals_by_platform(entity_id, platform)
    return [s.to_dict() for s in signals]


# Entity Relationship Endpoints

@router.post("/{entity_id}/relationships", response_model=EntityRelationshipResponse)
def add_relationship(
    entity_id: str,
    relationship_data: EntityRelationshipCreate,
    db: Session = Depends(get_db),
):
    """
    Add a relationship between two entities.
    
    Args:
        entity_id: Source entity ID
        relationship_data: Relationship data
        db: Database session
        
    Returns:
        Created relationship
    """
    manager = EntityManager(db)
    relationship = manager.add_relationship(relationship_data)
    if not relationship:
        raise HTTPException(status_code=404, detail="One or both entities not found")
    return relationship.to_dict()


@router.get("/{entity_id}/relationships", response_model=List[EntityRelationshipResponse])
def get_relationships(entity_id: str, db: Session = Depends(get_db)):
    """
    Get relationships for an entity.
    
    Args:
        entity_id: Entity ID
        db: Database session
        
    Returns:
        List of relationships
    """
    manager = EntityManager(db)
    entity = manager.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    relationships = manager.get_relationships(entity_id)
    return [r.to_dict() for r in relationships]


# Authority Score Endpoints

@router.get("/{entity_id}/authority", response_model=AuthorityScoreDetail)
def get_authority_score(entity_id: str, db: Session = Depends(get_db)):
    """
    Get detailed authority score for an entity.
    
    Args:
        entity_id: Entity ID
        db: Database session
        
    Returns:
        Authority score details
    """
    manager = EntityManager(db)
    entity = manager.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    return manager.get_authority_score(entity_id)


# Statistics Endpoints

@router.get("/{entity_id}/stats", response_model=EntityStats)
def get_entity_stats(entity_id: str, db: Session = Depends(get_db)):
    """
    Get statistics for an entity.
    
    Args:
        entity_id: Entity ID
        db: Database session
        
    Returns:
        Entity statistics
    """
    manager = EntityManager(db)
    entity = manager.get_entity(entity_id)
    if not entity:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    return manager.get_entity_stats(entity_id)
