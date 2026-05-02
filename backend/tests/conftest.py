"""Pytest configuration and fixtures."""

import os
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.models.base import Base


@pytest.fixture(scope="session")
def db_engine():
    """Create a test database engine."""
    # Use test database URL from environment or default to PostgreSQL
    # Note: For testing with ARRAY types, PostgreSQL is required
    db_url = os.getenv(
        "DATABASE_URL_TEST",
        "postgresql://postgres:postgres@localhost:5432/test_seo_agent"
    )
    
    engine = create_engine(db_url, echo=False)
    
    # Enable foreign keys for SQLite (if used)
    if "sqlite" in db_url:
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Drop all tables after tests
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(db_engine):
    """Create a database session for each test."""
    SessionLocal = sessionmaker(bind=db_engine)
    session = SessionLocal()
    
    yield session
    
    session.rollback()
    session.close()
