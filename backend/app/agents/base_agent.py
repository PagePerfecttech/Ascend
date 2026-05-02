"""Base Agent class with lifecycle management."""

import logging
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Dict, Any, List, Callable
from uuid import uuid4

from app.agents.agent_types import AgentType
from app.agents.agent_state import AgentStatus, AgentConfig, AgentState, ExecutionLog

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all AI agents."""

    def __init__(
        self,
        agent_type: AgentType,
        name: str,
        description: str,
        config: Optional[AgentConfig] = None,
    ):
        """Initialize the base agent.

        Args:
            agent_type: Type of agent (GSO, ASO, NLP, etc.)
            name: Human-readable name for the agent
            description: Description of agent capabilities
            config: Optional agent configuration
        """
        self.agent_id = str(uuid4())
        self.agent_type = agent_type
        self.name = name
        self.description = description

        # Initialize configuration
        if config is None:
            config = AgentConfig(
                agent_id=self.agent_id,
                agent_type=agent_type.value,
                name=name,
                description=description,
            )
        self.config = config

        # Initialize state
        self.state = AgentState(
            agent_id=self.agent_id,
            agent_type=agent_type.value,
            status=AgentStatus.CREATED,
        )

        # Task queue and execution
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.is_running = False
        self.execution_callbacks: List[Callable] = []

        logger.info(f"Agent {self.name} ({self.agent_id}) initialized")

    async def initialize(self) -> None:
        """Initialize the agent (called before execution)."""
        self.state.update_status(AgentStatus.IDLE)
        logger.info(f"Agent {self.name} initialized and ready")

    async def shutdown(self) -> None:
        """Shutdown the agent gracefully."""
        self.is_running = False
        self.state.update_status(AgentStatus.COMPLETED)
        logger.info(f"Agent {self.name} shutdown complete")

    async def start(self) -> None:
        """Start the agent execution loop."""
        if self.is_running:
            logger.warning(f"Agent {self.name} is already running")
            return

        self.is_running = True
        await self.initialize()

        try:
            while self.is_running:
                try:
                    # Get task from queue with timeout
                    task = await asyncio.wait_for(
                        self.task_queue.get(), timeout=1.0
                    )

                    if task is None:  # Shutdown signal
                        break

                    await self._execute_task(task)

                except asyncio.TimeoutError:
                    # No task available, continue waiting
                    continue
                except Exception as e:
                    logger.error(f"Error in agent execution loop: {e}")
                    self.state.update_status(AgentStatus.ERROR, str(e))
                    await asyncio.sleep(self.config.retry_delay_seconds)

        finally:
            await self.shutdown()

    async def submit_task(self, task: Dict[str, Any]) -> str:
        """Submit a task for execution.

        Args:
            task: Task dictionary with task_id, task_type, and parameters

        Returns:
            Task ID
        """
        if not self.is_running:
            raise RuntimeError(f"Agent {self.name} is not running")

        task_id = task.get("task_id", str(uuid4()))
        task["task_id"] = task_id

        await self.task_queue.put(task)
        logger.info(f"Task {task_id} submitted to agent {self.name}")

        return task_id

    async def _execute_task(self, task: Dict[str, Any]) -> None:
        """Execute a single task.

        Args:
            task: Task to execute
        """
        task_id = task.get("task_id", str(uuid4()))
        task_type = task.get("task_type", "unknown")

        logger.info(f"Agent {self.name} executing task {task_id} ({task_type})")

        # Create execution log
        execution_log = ExecutionLog(
            task_id=task_id,
            task_type=task_type,
            status="in_progress",
            start_time=datetime.utcnow(),
        )

        try:
            # Update state
            self.state.status = AgentStatus.EXECUTING
            self.state.current_task = task

            # Execute the task
            result = await self.execute_task(task)

            # Update execution log
            execution_log.status = "completed"
            execution_log.end_time = datetime.utcnow()
            execution_log.results = result

            logger.info(f"Task {task_id} completed successfully")

        except Exception as e:
            logger.error(f"Task {task_id} failed: {e}")
            execution_log.status = "failed"
            execution_log.end_time = datetime.utcnow()
            execution_log.errors.append(str(e))

        finally:
            # Add to history
            self.state.add_execution_log(execution_log)
            self.state.current_task = None
            self.state.status = AgentStatus.IDLE

            # Call callbacks
            for callback in self.execution_callbacks:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(execution_log)
                    else:
                        callback(execution_log)
                except Exception as e:
                    logger.error(f"Error in execution callback: {e}")

    @abstractmethod
    async def execute_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a task specific to this agent type.

        Args:
            task: Task to execute

        Returns:
            Task result dictionary
        """
        pass

    def assign_goal(self, goal_id: str) -> None:
        """Assign a goal to this agent.

        Args:
            goal_id: ID of the goal to assign
        """
        if goal_id not in self.state.assigned_goals:
            self.state.assigned_goals.append(goal_id)
            logger.info(f"Goal {goal_id} assigned to agent {self.name}")

    def unassign_goal(self, goal_id: str) -> None:
        """Unassign a goal from this agent.

        Args:
            goal_id: ID of the goal to unassign
        """
        if goal_id in self.state.assigned_goals:
            self.state.assigned_goals.remove(goal_id)
            logger.info(f"Goal {goal_id} unassigned from agent {self.name}")

    def register_callback(self, callback: Callable) -> None:
        """Register a callback to be called after task execution.

        Args:
            callback: Callback function or coroutine
        """
        self.execution_callbacks.append(callback)

    def get_status(self) -> Dict[str, Any]:
        """Get current agent status.

        Returns:
            Status dictionary
        """
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type.value,
            "name": self.name,
            "status": self.state.status.value,
            "assigned_goals": self.state.assigned_goals,
            "current_task": self.state.current_task,
            "is_healthy": self.state.is_healthy(),
            "execution_count": len(self.state.execution_history),
            "error_message": self.state.error_message,
        }

    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get agent performance metrics.

        Returns:
            Performance metrics dictionary
        """
        total_tasks = len(self.state.execution_history)
        completed_tasks = sum(
            1 for log in self.state.execution_history if log.status == "completed"
        )
        failed_tasks = sum(
            1 for log in self.state.execution_history if log.status == "failed"
        )

        avg_execution_time = 0.0
        if completed_tasks > 0:
            total_time = sum(
                (log.end_time - log.start_time).total_seconds()
                for log in self.state.execution_history
                if log.status == "completed" and log.end_time
            )
            avg_execution_time = total_time / completed_tasks

        return {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "failed_tasks": failed_tasks,
            "success_rate": (
                completed_tasks / total_tasks if total_tasks > 0 else 0.0
            ),
            "avg_execution_time_seconds": avg_execution_time,
            "assigned_goals": len(self.state.assigned_goals),
        }

    async def pause(self) -> None:
        """Pause agent execution."""
        self.state.update_status(AgentStatus.PAUSED)
        logger.info(f"Agent {self.name} paused")

    async def resume(self) -> None:
        """Resume agent execution."""
        if self.state.status == AgentStatus.PAUSED:
            self.state.update_status(AgentStatus.IDLE)
            logger.info(f"Agent {self.name} resumed")

    def __repr__(self) -> str:
        """String representation of the agent."""
        return (
            f"<{self.__class__.__name__} "
            f"id={self.agent_id} "
            f"type={self.agent_type.value} "
            f"status={self.state.status.value}>"
        )
