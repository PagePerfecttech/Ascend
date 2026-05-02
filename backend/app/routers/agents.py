"""API endpoints for agent management."""

import logging
from fastapi import APIRouter, HTTPException, status
from typing import List

from app.agents.orchestration.orchestrator import AgentOrchestrator
from app.agents.monitoring.health_monitor import HealthMonitor
from app.agents.agent_types import OptimizationDimension
from app.schemas.agents import (
    AgentStatusResponse,
    AssignGoalRequest,
    AssignGoalResponse,
    SubmitTaskRequest,
    SubmitTaskResponse,
    OrchestratorStatusResponse,
    GoalStatusResponse,
    HealthStatusResponse,
    PauseGoalRequest,
    ResumeGoalRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/agents", tags=["agents"])

# Global instances (in production, these would be managed by dependency injection)
orchestrator: AgentOrchestrator = None
health_monitor: HealthMonitor = None


def initialize_agents(orch: AgentOrchestrator, monitor: HealthMonitor):
    """Initialize agent services.

    Args:
        orch: Agent orchestrator
        monitor: Health monitor
    """
    global orchestrator, health_monitor
    orchestrator = orch
    health_monitor = monitor


@router.get("/status", response_model=OrchestratorStatusResponse)
async def get_orchestrator_status():
    """Get orchestrator status.

    Returns:
        Orchestrator status
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    return orchestrator.get_orchestrator_status()


@router.get("/{agent_id}/status", response_model=AgentStatusResponse)
async def get_agent_status(agent_id: str):
    """Get status of a specific agent.

    Args:
        agent_id: Agent ID

    Returns:
        Agent status
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    agent = orchestrator.get_agent(agent_id)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found",
        )

    return agent.get_status()


@router.post("/goals/assign", response_model=AssignGoalResponse)
async def assign_goal(request: AssignGoalRequest):
    """Assign a goal to agents.

    Args:
        request: Assignment request

    Returns:
        Assignment response
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    try:
        # Convert dimension strings to OptimizationDimension enums
        dimensions = [
            OptimizationDimension(dim.lower()) for dim in request.dimensions
        ]

        assigned_agent_ids = await orchestrator.assign_goal(
            request.goal_id, dimensions
        )

        return AssignGoalResponse(
            goal_id=request.goal_id,
            assigned_agent_ids=assigned_agent_ids,
            assigned_agent_count=len(assigned_agent_ids),
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid optimization dimension: {e}",
        )
    except Exception as e:
        logger.error(f"Error assigning goal: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error assigning goal",
        )


@router.post("/tasks/submit", response_model=SubmitTaskResponse)
async def submit_task(request: SubmitTaskRequest):
    """Submit a task to agents.

    Args:
        request: Task submission request

    Returns:
        Task submission response
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    try:
        task_assignments = await orchestrator.submit_task(
            request.goal_id, request.task_type, request.parameters
        )

        return SubmitTaskResponse(
            goal_id=request.goal_id,
            task_assignments=task_assignments,
            assigned_agent_count=len(task_assignments),
        )

    except Exception as e:
        logger.error(f"Error submitting task: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error submitting task",
        )


@router.get("/goals/{goal_id}/status", response_model=GoalStatusResponse)
async def get_goal_status(goal_id: str):
    """Get status of all agents for a goal.

    Args:
        goal_id: Goal ID

    Returns:
        Goal status
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    return orchestrator.get_goal_status(goal_id)


@router.post("/goals/{goal_id}/pause")
async def pause_goal(goal_id: str):
    """Pause all agents for a goal.

    Args:
        goal_id: Goal ID

    Returns:
        Success message
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    try:
        await orchestrator.pause_goal(goal_id)
        return {"message": f"Goal {goal_id} paused"}

    except Exception as e:
        logger.error(f"Error pausing goal: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error pausing goal",
        )


@router.post("/goals/{goal_id}/resume")
async def resume_goal(goal_id: str):
    """Resume all agents for a goal.

    Args:
        goal_id: Goal ID

    Returns:
        Success message
    """
    if not orchestrator:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Agent orchestrator not initialized",
        )

    try:
        await orchestrator.resume_goal(goal_id)
        return {"message": f"Goal {goal_id} resumed"}

    except Exception as e:
        logger.error(f"Error resuming goal: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error resuming goal",
        )


@router.get("/health", response_model=HealthStatusResponse)
async def get_health_status():
    """Get health status of all agents.

    Returns:
        Health status
    """
    if not health_monitor:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health monitor not initialized",
        )

    return health_monitor.get_health_status()


@router.get("/{agent_id}/health")
async def get_agent_health(agent_id: str):
    """Get health status of a specific agent.

    Args:
        agent_id: Agent ID

    Returns:
        Agent health status
    """
    if not health_monitor:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health monitor not initialized",
        )

    history = health_monitor.get_agent_health_history(agent_id, limit=1)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent {agent_id} not found",
        )

    return history[0]
