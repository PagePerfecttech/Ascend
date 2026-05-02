"""Agent state management and lifecycle."""

from enum import Enum
from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict
import json


class AgentStatus(str, Enum):
    """Agent execution status."""

    CREATED = "created"
    IDLE = "idle"
    EXECUTING = "executing"
    PAUSED = "paused"
    ERROR = "error"
    COMPLETED = "completed"


@dataclass
class ExecutionLog:
    """Log entry for agent task execution."""

    task_id: str
    task_type: str
    status: str  # pending, in_progress, completed, failed
    start_time: datetime
    end_time: Optional[datetime] = None
    actions_taken: List[str] = field(default_factory=list)
    results: Dict[str, Any] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)
    metrics_impact: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data["start_time"] = self.start_time.isoformat()
        data["end_time"] = self.end_time.isoformat() if self.end_time else None
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExecutionLog":
        """Create from dictionary."""
        data = data.copy()
        data["start_time"] = datetime.fromisoformat(data["start_time"])
        if data.get("end_time"):
            data["end_time"] = datetime.fromisoformat(data["end_time"])
        return cls(**data)


@dataclass
class AgentConfig:
    """Configuration for an AI agent."""

    agent_id: str
    agent_type: str
    name: str
    description: str
    enabled: bool = True
    max_concurrent_tasks: int = 5
    timeout_seconds: int = 300
    retry_attempts: int = 3
    retry_delay_seconds: int = 5
    custom_config: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentConfig":
        """Create from dictionary."""
        return cls(**data)


@dataclass
class AgentState:
    """Current state of an AI agent."""

    agent_id: str
    agent_type: str
    status: AgentStatus
    assigned_goals: List[str] = field(default_factory=list)
    current_task: Optional[Dict[str, Any]] = None
    execution_history: List[ExecutionLog] = field(default_factory=list)
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None
    last_heartbeat: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "status": self.status.value,
            "assigned_goals": self.assigned_goals,
            "current_task": self.current_task,
            "execution_history": [log.to_dict() for log in self.execution_history],
            "performance_metrics": self.performance_metrics,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "error_message": self.error_message,
            "last_heartbeat": self.last_heartbeat.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentState":
        """Create from dictionary."""
        data = data.copy()
        data["status"] = AgentStatus(data["status"])
        data["execution_history"] = [
            ExecutionLog.from_dict(log) for log in data.get("execution_history", [])
        ]
        data["created_at"] = datetime.fromisoformat(data["created_at"])
        data["updated_at"] = datetime.fromisoformat(data["updated_at"])
        data["last_heartbeat"] = datetime.fromisoformat(data["last_heartbeat"])
        return cls(**data)

    def add_execution_log(self, log: ExecutionLog) -> None:
        """Add an execution log entry."""
        self.execution_history.append(log)
        self.updated_at = datetime.utcnow()

    def update_status(self, status: AgentStatus, error_message: Optional[str] = None) -> None:
        """Update agent status."""
        self.status = status
        self.error_message = error_message
        self.updated_at = datetime.utcnow()
        self.last_heartbeat = datetime.utcnow()

    def is_healthy(self, heartbeat_timeout_seconds: int = 60) -> bool:
        """Check if agent is healthy based on last heartbeat."""
        if self.status == AgentStatus.ERROR:
            return False
        time_since_heartbeat = (datetime.utcnow() - self.last_heartbeat).total_seconds()
        return time_since_heartbeat < heartbeat_timeout_seconds
