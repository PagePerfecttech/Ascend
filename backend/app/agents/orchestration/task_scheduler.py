"""Task Scheduler - schedules and manages agent tasks."""

import logging
import asyncio
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class TaskScheduleType(str, Enum):
    """Task schedule types."""

    ONCE = "once"
    RECURRING = "recurring"
    CRON = "cron"


class TaskScheduler:
    """Schedules and manages agent tasks.

    Handles task scheduling, recurring tasks, and task execution
    coordination.
    """

    def __init__(self):
        """Initialize the task scheduler."""
        self.scheduled_tasks: Dict[str, Dict[str, Any]] = {}
        self.recurring_tasks: Dict[str, Dict[str, Any]] = {}
        self.is_running = False

        logger.info("TaskScheduler initialized")

    async def schedule_task(
        self,
        task_id: str,
        goal_id: str,
        task_type: str,
        parameters: Dict[str, Any],
        execute_at: datetime,
        callback: Optional[Callable] = None,
    ) -> str:
        """Schedule a task to execute at a specific time.

        Args:
            task_id: Task ID
            goal_id: Goal ID
            task_type: Type of task
            parameters: Task parameters
            execute_at: When to execute the task
            callback: Optional callback after execution

        Returns:
            Task ID
        """
        self.scheduled_tasks[task_id] = {
            "task_id": task_id,
            "goal_id": goal_id,
            "task_type": task_type,
            "parameters": parameters,
            "execute_at": execute_at,
            "callback": callback,
            "status": "scheduled",
            "created_at": datetime.utcnow(),
        }

        logger.info(
            f"Task {task_id} scheduled for {execute_at} "
            f"(in {(execute_at - datetime.utcnow()).total_seconds():.0f}s)"
        )

        return task_id

    async def schedule_recurring_task(
        self,
        task_id: str,
        goal_id: str,
        task_type: str,
        parameters: Dict[str, Any],
        interval_seconds: int,
        max_executions: Optional[int] = None,
        callback: Optional[Callable] = None,
    ) -> str:
        """Schedule a recurring task.

        Args:
            task_id: Task ID
            goal_id: Goal ID
            task_type: Type of task
            parameters: Task parameters
            interval_seconds: Interval between executions
            max_executions: Maximum number of executions (None = infinite)
            callback: Optional callback after each execution

        Returns:
            Task ID
        """
        self.recurring_tasks[task_id] = {
            "task_id": task_id,
            "goal_id": goal_id,
            "task_type": task_type,
            "parameters": parameters,
            "interval_seconds": interval_seconds,
            "max_executions": max_executions,
            "callback": callback,
            "status": "active",
            "execution_count": 0,
            "created_at": datetime.utcnow(),
            "next_execution": datetime.utcnow() + timedelta(seconds=interval_seconds),
        }

        logger.info(
            f"Recurring task {task_id} scheduled with interval {interval_seconds}s"
        )

        return task_id

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a scheduled task.

        Args:
            task_id: Task ID

        Returns:
            True if cancelled, False if not found
        """
        if task_id in self.scheduled_tasks:
            del self.scheduled_tasks[task_id]
            logger.info(f"Scheduled task {task_id} cancelled")
            return True

        if task_id in self.recurring_tasks:
            del self.recurring_tasks[task_id]
            logger.info(f"Recurring task {task_id} cancelled")
            return True

        return False

    async def get_pending_tasks(self) -> List[Dict[str, Any]]:
        """Get all pending tasks ready for execution.

        Returns:
            List of pending tasks
        """
        now = datetime.utcnow()
        pending = []

        # Check scheduled tasks
        for task_id, task in list(self.scheduled_tasks.items()):
            if task["status"] == "scheduled" and task["execute_at"] <= now:
                pending.append(task)

        # Check recurring tasks
        for task_id, task in list(self.recurring_tasks.items()):
            if (
                task["status"] == "active"
                and task["next_execution"] <= now
                and (
                    task["max_executions"] is None
                    or task["execution_count"] < task["max_executions"]
                )
            ):
                pending.append(task)

        return pending

    async def mark_task_executed(self, task_id: str) -> None:
        """Mark a task as executed.

        Args:
            task_id: Task ID
        """
        if task_id in self.scheduled_tasks:
            task = self.scheduled_tasks[task_id]
            task["status"] = "executed"
            task["executed_at"] = datetime.utcnow()
            logger.info(f"Scheduled task {task_id} marked as executed")

        elif task_id in self.recurring_tasks:
            task = self.recurring_tasks[task_id]
            task["execution_count"] += 1
            task["last_execution"] = datetime.utcnow()
            task["next_execution"] = datetime.utcnow() + timedelta(
                seconds=task["interval_seconds"]
            )

            # Check if max executions reached
            if (
                task["max_executions"]
                and task["execution_count"] >= task["max_executions"]
            ):
                task["status"] = "completed"
                logger.info(
                    f"Recurring task {task_id} completed "
                    f"({task['execution_count']} executions)"
                )
            else:
                logger.info(
                    f"Recurring task {task_id} executed "
                    f"({task['execution_count']}/{task['max_executions']})"
                )

    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a task.

        Args:
            task_id: Task ID

        Returns:
            Task status or None if not found
        """
        if task_id in self.scheduled_tasks:
            return self.scheduled_tasks[task_id]

        if task_id in self.recurring_tasks:
            return self.recurring_tasks[task_id]

        return None

    def get_scheduler_status(self) -> Dict[str, Any]:
        """Get scheduler status.

        Returns:
            Status dictionary
        """
        return {
            "is_running": self.is_running,
            "scheduled_tasks": len(self.scheduled_tasks),
            "recurring_tasks": len(self.recurring_tasks),
            "pending_tasks": len(asyncio.run(self.get_pending_tasks())),
        }
