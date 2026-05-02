"""Schemas for agent-related API requests and responses."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class AgentStatusResponse(BaseModel):
    """Agent status response."""

    agent_id: str
    agent_type: str
    name: str
    status: str
    assigned_goals: List[str]
    current_task: Optional[Dict[str, Any]] = None
    is_healthy: bool
    execution_count: int
    error_message: Optional[str] = None


class AgentPerformanceMetrics(BaseModel):
    """Agent performance metrics."""

    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    success_rate: float
    avg_execution_time_seconds: float
    assigned_goals: int


class AssignGoalRequest(BaseModel):
    """Request to assign a goal to agents."""

    goal_id: str
    dimensions: List[str] = Field(
        ..., description="List of optimization dimensions"
    )


class AssignGoalResponse(BaseModel):
    """Response from assigning a goal."""

    goal_id: str
    assigned_agent_ids: List[str]
    assigned_agent_count: int


class SubmitTaskRequest(BaseModel):
    """Request to submit a task to agents."""

    goal_id: str
    task_type: str
    parameters: Dict[str, Any] = Field(default_factory=dict)


class SubmitTaskResponse(BaseModel):
    """Response from submitting a task."""

    goal_id: str
    task_assignments: Dict[str, str]  # agent_id -> task_id
    assigned_agent_count: int


class OrchestratorStatusResponse(BaseModel):
    """Orchestrator status response."""

    is_running: bool
    total_agents: int
    agents_by_type: Dict[str, int]
    total_goals: int
    agent_statuses: List[AgentStatusResponse]


class GoalStatusResponse(BaseModel):
    """Goal status response."""

    goal_id: str
    assigned_agents: int
    agent_statuses: List[AgentStatusResponse]


class HealthStatusResponse(BaseModel):
    """Health status response."""

    timestamp: str
    total_agents: int
    healthy_agents: int
    unhealthy_agents: int
    health_percentage: float
    agent_health: List[Dict[str, Any]]


class PauseGoalRequest(BaseModel):
    """Request to pause a goal."""

    goal_id: str


class ResumeGoalRequest(BaseModel):
    """Request to resume a goal."""

    goal_id: str
