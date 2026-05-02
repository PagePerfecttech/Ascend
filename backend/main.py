"""FastAPI Application Entry Point."""
import logging
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import google_apis, llm, agents, seo_analysis, keyword_research
from app.routers import monitoring as monitoring_router
from app.routers import health
from app.agents.orchestration.orchestrator import AgentOrchestrator
from app.agents.monitoring.health_monitor import HealthMonitor
from app.middleware.monitoring import MonitoringMiddleware
from app.monitoring.logger import setup_logging, get_logger
from app.monitoring.metrics import get_metrics_collector
from app.monitoring.alerts import get_alert_manager, log_alert_handler

# Configure centralized logging
setup_logging(settings.LOG_LEVEL)
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Add monitoring middleware
app.add_middleware(MonitoringMiddleware)

# Initialize agent services
orchestrator = AgentOrchestrator()
health_monitor = HealthMonitor()


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting up application")
    
    # Initialize metrics collector
    metrics = get_metrics_collector()
    logger.info("Metrics collector initialized")
    
    # Initialize alert manager
    alert_manager = get_alert_manager()
    alert_manager.register_handler(log_alert_handler)
    logger.info("Alert manager initialized")
    
    # Initialize agents
    await orchestrator.initialize()
    
    # Register agents with health monitor
    for agent in orchestrator.agents.values():
        health_monitor.register_agent(agent)
    
    # Start health monitoring in background
    asyncio.create_task(health_monitor.start_monitoring())
    
    logger.info("Application startup complete")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down application")
    
    await orchestrator.shutdown()
    await health_monitor.stop_monitoring()
    
    logger.info("Application shutdown complete")


# Initialize agent routes
agents.initialize_agents(orchestrator, health_monitor)

# Include routers
app.include_router(google_apis.router)
app.include_router(llm.router)
app.include_router(agents.router)
app.include_router(seo_analysis.router)
app.include_router(keyword_research.router)
app.include_router(monitoring_router.router)
app.include_router(health.router)

logger.info(f"FastAPI app initialized: {settings.APP_NAME} v{settings.APP_VERSION}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
