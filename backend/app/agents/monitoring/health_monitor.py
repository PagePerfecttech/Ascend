"""Health monitoring for agents."""

import logging
import asyncio
from typing import Dict, List, Any
from datetime import datetime, timedelta

from app.agents.base_agent import BaseAgent
from app.agents.agent_state import AgentStatus

logger = logging.getLogger(__name__)


class HealthMonitor:
    """Monitors health of AI agents.

    Tracks agent status, detects failures, and triggers recovery
    mechanisms.
    """

    def __init__(self, heartbeat_timeout_seconds: int = 60):
        """Initialize health monitor.

        Args:
            heartbeat_timeout_seconds: Timeout for agent heartbeat
        """
        self.heartbeat_timeout_seconds = heartbeat_timeout_seconds
        self.agents: Dict[str, BaseAgent] = {}
        self.health_history: Dict[str, List[Dict[str, Any]]] = {}
        self.is_running = False

        logger.info("HealthMonitor initialized")

    def register_agent(self, agent: BaseAgent) -> None:
        """Register an agent for monitoring.

        Args:
            agent: Agent to monitor
        """
        self.agents[agent.agent_id] = agent
        self.health_history[agent.agent_id] = []
        logger.info(f"Registered agent {agent.name} for monitoring")

    def unregister_agent(self, agent_id: str) -> None:
        """Unregister an agent from monitoring.

        Args:
            agent_id: Agent ID
        """
        if agent_id in self.agents:
            del self.agents[agent_id]
            logger.info(f"Unregistered agent {agent_id} from monitoring")

    async def start_monitoring(self) -> None:
        """Start health monitoring loop."""
        self.is_running = True
        logger.info("Health monitoring started")

        while self.is_running:
            try:
                await self._check_health()
                await asyncio.sleep(10)  # Check every 10 seconds
            except Exception as e:
                logger.error(f"Error in health monitoring: {e}")
                await asyncio.sleep(10)

    async def stop_monitoring(self) -> None:
        """Stop health monitoring."""
        self.is_running = False
        logger.info("Health monitoring stopped")

    async def _check_health(self) -> None:
        """Check health of all agents."""
        for agent_id, agent in self.agents.items():
            health_status = self._get_agent_health(agent)
            self.health_history[agent_id].append(health_status)

            # Keep only last 100 health checks
            if len(self.health_history[agent_id]) > 100:
                self.health_history[agent_id].pop(0)

            # Log unhealthy agents
            if not health_status["is_healthy"]:
                logger.warning(
                    f"Agent {agent.name} is unhealthy: {health_status['reason']}"
                )

    def _get_agent_health(self, agent: BaseAgent) -> Dict[str, Any]:
        """Get health status of an agent.

        Args:
            agent: Agent to check

        Returns:
            Health status dictionary
        """
        is_healthy = agent.state.is_healthy(self.heartbeat_timeout_seconds)
        reason = ""

        if agent.state.status == AgentStatus.ERROR:
            reason = f"Agent in error state: {agent.state.error_message}"
        elif not agent.is_running:
            reason = "Agent is not running"
        elif (
            datetime.utcnow() - agent.state.last_heartbeat
        ).total_seconds() > self.heartbeat_timeout_seconds:
            reason = "Agent heartbeat timeout"

        return {
            "agent_id": agent.agent_id,
            "agent_name": agent.name,
            "is_healthy": is_healthy,
            "status": agent.state.status.value,
            "reason": reason,
            "timestamp": datetime.utcnow().isoformat(),
            "last_heartbeat": agent.state.last_heartbeat.isoformat(),
            "assigned_goals": len(agent.state.assigned_goals),
            "execution_count": len(agent.state.execution_history),
        }

    def get_health_status(self) -> Dict[str, Any]:
        """Get overall health status.

        Returns:
            Health status dictionary
        """
        agent_health = []
        healthy_count = 0
        unhealthy_count = 0

        for agent_id, agent in self.agents.items():
            health = self._get_agent_health(agent)
            agent_health.append(health)

            if health["is_healthy"]:
                healthy_count += 1
            else:
                unhealthy_count += 1

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "total_agents": len(self.agents),
            "healthy_agents": healthy_count,
            "unhealthy_agents": unhealthy_count,
            "health_percentage": (
                (healthy_count / len(self.agents) * 100)
                if self.agents
                else 0
            ),
            "agent_health": agent_health,
        }

    def get_agent_health_history(
        self, agent_id: str, limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get health history for an agent.

        Args:
            agent_id: Agent ID
            limit: Maximum number of records to return

        Returns:
            List of health status records
        """
        history = self.health_history.get(agent_id, [])
        return history[-limit:]

    async def trigger_recovery(self, agent_id: str) -> bool:
        """Trigger recovery for an unhealthy agent.

        Args:
            agent_id: Agent ID

        Returns:
            True if recovery triggered, False otherwise
        """
        agent = self.agents.get(agent_id)
        if not agent:
            logger.warning(f"Agent {agent_id} not found")
            return False

        logger.info(f"Triggering recovery for agent {agent.name}")

        try:
            # Attempt to resume the agent
            await agent.resume()
            return True
        except Exception as e:
            logger.error(f"Error triggering recovery: {e}")
            return False
