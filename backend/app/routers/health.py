"""Health check endpoints for monitoring database and system status."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.core.database import get_db
from typing import Dict, Any, List

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/", response_model=Dict[str, Any])
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint.
    
    Returns:
        Health status
    """
    return {
        "status": "ok",
        "service": "ai-seo-agent-saas",
        "message": "Service is running"
    }


@router.get("/db", response_model=Dict[str, Any])
async def db_health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Database health check endpoint.
    
    Tests basic database connectivity and returns status.
    
    Args:
        db: Database session
        
    Returns:
        Database connection status
    """
    try:
        # Test basic connection
        result = db.execute(text("SELECT 1"))
        result.scalar()
        
        # Get PostgreSQL version
        version_result = db.execute(text("SELECT version()"))
        version = version_result.scalar()
        
        return {
            "status": "ok",
            "database": "connected",
            "message": "Database connection successful",
            "postgresql_version": version
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "database": "disconnected",
                "message": f"Database connection failed: {str(e)}"
            }
        )


@router.get("/db/tables", response_model=Dict[str, Any])
async def db_tables_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Check if all required database tables exist.
    
    Verifies that all 10 core entities have been created.
    
    Args:
        db: Database session
        
    Returns:
        Table existence status
    """
    required_tables = [
        'users',
        'seo_goals',
        'ai_agents',
        'execution_logs',
        'ranking_records',
        'backlinks',
        'content',
        'competitors',
        'brand_mentions',
        'analytics_metrics'
    ]
    
    try:
        # Get list of existing tables
        result = db.execute(text("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname = 'public'
            ORDER BY tablename
        """))
        existing_tables = {row[0] for row in result}
        
        # Find missing tables
        missing_tables = set(required_tables) - existing_tables
        
        status = "ok" if not missing_tables else "error"
        
        return {
            "status": status,
            "required_tables": required_tables,
            "existing_tables": sorted(list(existing_tables)),
            "missing_tables": sorted(list(missing_tables)),
            "table_count": len(existing_tables),
            "message": "All required tables present" if not missing_tables else f"Missing tables: {', '.join(missing_tables)}"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "message": f"Failed to check tables: {str(e)}"
            }
        )


@router.get("/db/indexes", response_model=Dict[str, Any])
async def db_indexes_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Check database indexes for query optimization.
    
    Returns information about all indexes in the public schema.
    
    Args:
        db: Database session
        
    Returns:
        Index information
    """
    try:
        # Get index information
        result = db.execute(text("""
            SELECT 
                schemaname,
                tablename,
                indexname,
                pg_size_pretty(pg_relation_size(indexrelid)) as index_size
            FROM pg_stat_user_indexes
            WHERE schemaname = 'public'
            ORDER BY tablename, indexname
        """))
        
        indexes = []
        for row in result:
            indexes.append({
                "schema": row[0],
                "table": row[1],
                "index": row[2],
                "size": row[3]
            })
        
        return {
            "status": "ok",
            "index_count": len(indexes),
            "indexes": indexes,
            "message": f"Found {len(indexes)} indexes"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "message": f"Failed to check indexes: {str(e)}"
            }
        )


@router.get("/db/connections", response_model=Dict[str, Any])
async def db_connections_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Check active database connections.
    
    Returns information about current connections to the database.
    
    Args:
        db: Database session
        
    Returns:
        Connection information
    """
    try:
        # Get connection information
        result = db.execute(text("""
            SELECT 
                datname,
                count(*) as connection_count,
                max(EXTRACT(EPOCH FROM (now() - query_start))) as longest_query_seconds
            FROM pg_stat_activity
            WHERE datname IS NOT NULL
            GROUP BY datname
            ORDER BY connection_count DESC
        """))
        
        connections = []
        for row in result:
            connections.append({
                "database": row[0],
                "connection_count": row[1],
                "longest_query_seconds": row[2]
            })
        
        total_connections = sum(c["connection_count"] for c in connections)
        
        return {
            "status": "ok",
            "total_connections": total_connections,
            "databases": connections,
            "message": f"Total {total_connections} active connections"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "message": f"Failed to check connections: {str(e)}"
            }
        )


@router.get("/db/sizes", response_model=Dict[str, Any])
async def db_sizes_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Check database and table sizes.
    
    Returns size information for the database and all tables.
    
    Args:
        db: Database session
        
    Returns:
        Size information
    """
    try:
        # Get database size
        db_size_result = db.execute(text("""
            SELECT pg_size_pretty(pg_database_size(current_database()))
        """))
        db_size = db_size_result.scalar()
        
        # Get table sizes
        table_result = db.execute(text("""
            SELECT 
                schemaname,
                tablename,
                pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size,
                pg_total_relation_size(schemaname||'.'||tablename) as size_bytes
            FROM pg_tables 
            WHERE schemaname = 'public'
            ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
        """))
        
        tables = []
        for row in table_result:
            tables.append({
                "schema": row[0],
                "table": row[1],
                "size": row[2],
                "size_bytes": row[3]
            })
        
        return {
            "status": "ok",
            "database_size": db_size,
            "table_count": len(tables),
            "tables": tables,
            "message": f"Database size: {db_size}"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "message": f"Failed to check sizes: {str(e)}"
            }
        )


@router.get("/db/records", response_model=Dict[str, Any])
async def db_records_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Check record counts in all tables.
    
    Returns the number of records in each table.
    
    Args:
        db: Database session
        
    Returns:
        Record count information
    """
    try:
        tables = [
            'users',
            'seo_goals',
            'ai_agents',
            'execution_logs',
            'ranking_records',
            'backlinks',
            'content',
            'competitors',
            'brand_mentions',
            'analytics_metrics'
        ]
        
        record_counts = {}
        total_records = 0
        
        for table in tables:
            try:
                result = db.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count = result.scalar()
                record_counts[table] = count
                total_records += count
            except Exception as e:
                record_counts[table] = f"Error: {str(e)}"
        
        return {
            "status": "ok",
            "total_records": total_records,
            "record_counts": record_counts,
            "message": f"Total {total_records} records across all tables"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "message": f"Failed to check record counts: {str(e)}"
            }
        )


@router.get("/full", response_model=Dict[str, Any])
async def full_health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Comprehensive health check including all diagnostics.
    
    Performs all health checks and returns complete status.
    
    Args:
        db: Database session
        
    Returns:
        Complete health status
    """
    try:
        # Basic connection test
        db.execute(text("SELECT 1"))
        
        # Get version
        version_result = db.execute(text("SELECT version()"))
        version = version_result.scalar()
        
        # Get table count
        table_result = db.execute(text("""
            SELECT COUNT(*) FROM pg_tables WHERE schemaname = 'public'
        """))
        table_count = table_result.scalar()
        
        # Get index count
        index_result = db.execute(text("""
            SELECT COUNT(*) FROM pg_stat_user_indexes WHERE schemaname = 'public'
        """))
        index_count = index_result.scalar()
        
        # Get database size
        size_result = db.execute(text("""
            SELECT pg_size_pretty(pg_database_size(current_database()))
        """))
        db_size = size_result.scalar()
        
        # Get connection count
        conn_result = db.execute(text("""
            SELECT COUNT(*) FROM pg_stat_activity WHERE datname IS NOT NULL
        """))
        connection_count = conn_result.scalar()
        
        return {
            "status": "ok",
            "service": "ai-seo-agent-saas",
            "database": {
                "connected": True,
                "postgresql_version": version,
                "size": db_size,
                "table_count": table_count,
                "index_count": index_count,
                "active_connections": connection_count
            },
            "message": "All systems operational"
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "service": "ai-seo-agent-saas",
                "database": {
                    "connected": False,
                    "error": str(e)
                },
                "message": "Health check failed"
            }
        )
