"""Router for Phase 2 features: Parallel execution, crawling, AEO, vault."""

import logging
from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query, Depends, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.seo_goal import SEOGoal
from app.agents.orchestration.parallel_orchestrator import ParallelOrchestrator, ExecutionMetrics
from app.services.crawling.firecrawl_client import FirecrawlClient
from app.services.seo_analysis.aeo_analyzer import AEOAnalyzer
from app.services.knowledge.vault_manager import KnowledgeVault

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/phase2", tags=["Phase 2 Features"])

# Initialize services
parallel_orchestrator = ParallelOrchestrator(max_workers=6)
execution_metrics = ExecutionMetrics()
firecrawl_client = FirecrawlClient()
aeo_analyzer = AEOAnalyzer()
knowledge_vault = KnowledgeVault()


# ============================================================================
# Feature 1: Parallel Agent Execution
# ============================================================================

@router.post("/analyze/parallel/{goal_id}")
async def analyze_parallel(
    goal_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Run parallel analysis for a goal.
    
    Args:
        goal_id: SEO Goal ID
        background_tasks: Background task queue
        db: Database session
        
    Returns:
        Analysis status and execution metrics
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Run analysis in background
        background_tasks.add_task(
            run_parallel_analysis,
            goal_id,
            goal.target_website_url or "https://example.com",
            db,
        )
        
        return {
            "status": "analysis_started",
            "goal_id": goal_id,
            "message": "Parallel analysis is running in background",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting parallel analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


async def run_parallel_analysis(goal_id: str, url: str, db: Session):
    """Run parallel analysis in background."""
    try:
        logger.info(f"Starting parallel analysis for goal {goal_id}")
        
        # Execute all agents in parallel
        results = await parallel_orchestrator.execute_all_agents(goal_id, url)
        
        # Get execution metrics
        metrics = execution_metrics.get_metrics()
        
        # Save results to database
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if goal:
            goal.analysis_results = results
            goal.execution_metrics = metrics
            goal.status = "completed"
            db.commit()
        
        logger.info(f"Parallel analysis completed for goal {goal_id}")
    
    except Exception as e:
        logger.error(f"Error in parallel analysis: {e}")
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if goal:
            goal.status = "failed"
            goal.error = str(e)
            db.commit()


@router.get("/metrics/execution")
async def get_execution_metrics():
    """
    Get execution metrics.
    
    Returns:
        Execution metrics
    """
    try:
        metrics = execution_metrics.get_metrics()
        return metrics
    
    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")


# ============================================================================
# Feature 2: Real Website Crawling (Firecrawl)
# ============================================================================

@router.post("/crawl/{goal_id}")
async def crawl_website(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Crawl website for a goal.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        Crawl results
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        url = goal.target_website_url or "https://example.com"
        
        # Crawl website
        crawl_result = await firecrawl_client.crawl_website(url)
        
        # Save crawl data
        goal.crawl_data = crawl_result
        goal.last_crawl_date = datetime.now()
        db.commit()
        
        return {
            "goal_id": goal_id,
            "crawl_result": crawl_result,
            "status": "success",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error crawling website: {e}")
        raise HTTPException(status_code=500, detail=f"Crawl failed: {str(e)}")


@router.post("/crawl/{goal_id}/broken-links")
async def check_broken_links(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Check for broken links.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        List of broken links
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        url = goal.target_website_url or "https://example.com"
        
        # Check broken links
        broken_links = await firecrawl_client.check_broken_links(url)
        
        return {
            "goal_id": goal_id,
            "broken_links": broken_links,
            "total_broken": len(broken_links),
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking broken links: {e}")
        raise HTTPException(status_code=500, detail=f"Check failed: {str(e)}")


@router.post("/crawl/{goal_id}/schema")
async def extract_schema(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Extract schema markup.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        Schema data
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        url = goal.target_website_url or "https://example.com"
        
        # Extract schema
        schemas = await firecrawl_client.extract_schema(url)
        
        return {
            "goal_id": goal_id,
            "schemas": schemas,
            "total_schemas": len(schemas),
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error extracting schema: {e}")
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


# ============================================================================
# Feature 3: AEO Analysis
# ============================================================================

@router.post("/aeo/analyze/{goal_id}")
async def analyze_aeo(
    goal_id: str,
    content: Optional[str] = Query(None, description="Content to analyze"),
    db: Session = Depends(get_db),
):
    """
    Analyze content for AEO readiness.
    
    Args:
        goal_id: SEO Goal ID
        content: Content to analyze
        db: Database session
        
    Returns:
        AEO analysis results
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Use provided content or get from goal
        analyze_content = content or goal.content_data or "Sample content"
        url = goal.target_website_url or "https://example.com"
        
        # Analyze AEO
        aeo_result = await aeo_analyzer.analyze(analyze_content, url)
        
        # Save AEO data
        goal.aeo_analysis = aeo_result
        db.commit()
        
        return {
            "goal_id": goal_id,
            "aeo_analysis": aeo_result,
            "status": "success",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing AEO: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/aeo/{goal_id}/score")
async def get_aeo_score(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Get AEO score for a goal.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        AEO score
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        aeo_data = goal.aeo_analysis or {}
        
        return {
            "goal_id": goal_id,
            "aeo_score": aeo_data.get("aeo_score", 0),
            "recommendations": aeo_data.get("recommendations", []),
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting AEO score: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get score: {str(e)}")


# ============================================================================
# Feature 4: Knowledge Vault
# ============================================================================

@router.post("/vault/audit/{goal_id}")
async def save_audit_to_vault(
    goal_id: str,
    db: Session = Depends(get_db),
):
    """
    Save audit to knowledge vault.
    
    Args:
        goal_id: SEO Goal ID
        db: Database session
        
    Returns:
        Vault save status
    """
    try:
        # Get goal
        goal = db.query(SEOGoal).filter(SEOGoal.id == goal_id).first()
        if not goal:
            raise HTTPException(status_code=404, detail=f"Goal {goal_id} not found")
        
        # Prepare analysis data
        analysis = {
            "composite_score": goal.composite_score or 0,
            "grade": goal.grade or "F",
            "executive_summary": goal.executive_summary or "",
            "findings": goal.findings or [],
            "recommendations": goal.recommendations or [],
            "component_scores": goal.component_scores or {},
        }
        
        # Save to vault
        vault_path = knowledge_vault.save_audit(f"audit_{goal_id}", analysis)
        
        return {
            "goal_id": goal_id,
            "vault_path": vault_path,
            "status": "saved",
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error saving audit to vault: {e}")
        raise HTTPException(status_code=500, detail=f"Save failed: {str(e)}")


@router.post("/vault/client/{client_id}")
async def save_client_to_vault(
    client_id: str,
    name: str = Query(..., description="Client name"),
    website: str = Query(..., description="Client website"),
    industry: str = Query(..., description="Client industry"),
):
    """
    Save client profile to knowledge vault.
    
    Args:
        client_id: Client ID
        name: Client name
        website: Client website
        industry: Client industry
        
    Returns:
        Vault save status
    """
    try:
        # Prepare client data
        profile = {
            "name": name,
            "website": website,
            "industry": industry,
            "goals": [],
        }
        
        # Save to vault
        vault_path = knowledge_vault.save_client_profile(client_id, profile)
        
        return {
            "client_id": client_id,
            "vault_path": vault_path,
            "status": "saved",
        }
    
    except Exception as e:
        logger.error(f"Error saving client to vault: {e}")
        raise HTTPException(status_code=500, detail=f"Save failed: {str(e)}")


@router.get("/vault/stats")
async def get_vault_stats():
    """
    Get knowledge vault statistics.
    
    Returns:
        Vault statistics
    """
    try:
        stats = knowledge_vault.get_vault_stats()
        return stats
    
    except Exception as e:
        logger.error(f"Error getting vault stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@router.get("/vault/audits")
async def list_audits():
    """
    List all audits in vault.
    
    Returns:
        List of audit IDs
    """
    try:
        audits = knowledge_vault.list_audits()
        return {"audits": audits, "total": len(audits)}
    
    except Exception as e:
        logger.error(f"Error listing audits: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list audits: {str(e)}")


@router.get("/vault/clients")
async def list_clients():
    """
    List all clients in vault.
    
    Returns:
        List of client IDs
    """
    try:
        clients = knowledge_vault.list_clients()
        return {"clients": clients, "total": len(clients)}
    
    except Exception as e:
        logger.error(f"Error listing clients: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list clients: {str(e)}")


@router.on_event("shutdown")
async def shutdown_services():
    """Close services on shutdown."""
    parallel_orchestrator.close()
    logger.info("Phase 2 services closed")
