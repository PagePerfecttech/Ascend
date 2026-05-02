"""Agent Orchestrator - manages agent lifecycle and coordination."""

import logging
import asyncio
from typing import Dict, List, Optional, Any
from uuid import uuid4

from app.agents.base_agent import BaseAgent
from app.agents.agent_types import AgentType, OptimizationDimension, DIMENSION_TO_AGENT
from app.agents.agents import (
    GSOAgent,
    ASOAgent,
    NLPAgent,
    LLMAgent,
    AEOAgent,
    GEOAgent,
    SXOAgent,
    LEOAgent,
    AIOAgent,
    QuantumAgent,
)
from app.agents.communication.event_bus import EventBus
from app.agents.communication.message_queue import (
    MessageQueueFactory,
    MessageQueueType,
    MessageQueueMessage,
)
from app.agents.communication.protocol import MessageProtocol
from app.agents.monitoring.health_monitor import HealthMonitor

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """Orchestrates AI agents for SEO optimization.

    Manages agent provisioning, lifecycle, task assignment, and
    cross-agent communication.
    """

    def __init__(
        self,
        event_bus: Optional[EventBus] = None,
        message_queue_type: MessageQueueType = MessageQueueType.IN_MEMORY,
    ):
        """Initialize the orchestrator.

        Args:
            event_bus: Optional event bus for agent communication
            message_queue_type: Type of message queue to use
        """
        self.agents: Dict[str, BaseAgent] = {}
        self.agents_by_type: Dict[str, List[BaseAgent]] = {}
        self.goal_agents: Dict[str, List[str]] = {}  # goal_id -> [agent_ids]
        self.is_running = False
        self.event_bus = event_bus or EventBus()
        self.message_queue = None
        self.message_queue_type = message_queue_type
        self.health_monitor = HealthMonitor()

        logger.info("AgentOrchestrator initialized")

    async def initialize(self) -> None:
        """Initialize all agents."""
        logger.info("Initializing all agents")

        # Initialize message queue
        self.message_queue = await MessageQueueFactory.create(
            self.message_queue_type
        )
        await MessageQueueFactory.set_instance(self.message_queue)

        # Create all agent types
        agent_classes = [
            GSOAgent,
            ASOAgent,
            NLPAgent,
            LLMAgent,
            AEOAgent,
            GEOAgent,
            SXOAgent,
            LEOAgent,
            AIOAgent,
            QuantumAgent,
        ]

        for agent_class in agent_classes:
            agent = agent_class()
            self.agents[agent.agent_id] = agent
            agent_type = agent.agent_type.value
            if agent_type not in self.agents_by_type:
                self.agents_by_type[agent_type] = []
            self.agents_by_type[agent_type].append(agent)
            
            # Register with health monitor
            self.health_monitor.register_agent(agent)
            
            # Subscribe to agent events
            self._subscribe_to_agent_events(agent)
            
            await agent.initialize()

        logger.info(f"Initialized {len(self.agents)} agents")

    async def start(self) -> None:
        """Start all agents."""
        if self.is_running:
            logger.warning("Orchestrator is already running")
            return

        self.is_running = True
        await self.initialize()

        # Start health monitoring
        monitoring_task = asyncio.create_task(self.health_monitor.start_monitoring())

        # Start all agents
        agent_tasks = [agent.start() for agent in self.agents.values()]
        
        try:
            await asyncio.gather(*agent_tasks, monitoring_task)
        except Exception as e:
            logger.error(f"Error during agent execution: {e}")
            await self.shutdown()

        logger.info("All agents started")

    async def shutdown(self) -> None:
        """Shutdown all agents gracefully."""
        logger.info("Shutting down orchestrator")

        self.is_running = False

        # Stop health monitoring
        await self.health_monitor.stop_monitoring()

        # Shutdown all agents
        tasks = [agent.shutdown() for agent in self.agents.values()]
        await asyncio.gather(*tasks)

        # Disconnect message queue
        if self.message_queue:
            await self.message_queue.disconnect()

        logger.info("Orchestrator shutdown complete")

    async def assign_goal(
        self, goal_id: str, dimensions: List[OptimizationDimension]
    ) -> List[str]:
        """Assign a goal to appropriate agents.

        Args:
            goal_id: Goal ID
            dimensions: List of optimization dimensions

        Returns:
            List of assigned agent IDs
        """
        assigned_agent_ids = []

        # Handle AIO dimension - assign all agents
        if OptimizationDimension.AIO in dimensions:
            for agent in self.agents.values():
                agent.assign_goal(goal_id)
                assigned_agent_ids.append(agent.agent_id)
        else:
            # Assign agents for specific dimensions
            for dimension in dimensions:
                agent_type = DIMENSION_TO_AGENT.get(dimension)
                if agent_type and agent_type in self.agents_by_type:
                    agents = self.agents_by_type[agent_type]
                    if agents:
                        agent = agents[0]  # Use first agent of type
                        agent.assign_goal(goal_id)
                        assigned_agent_ids.append(agent.agent_id)

        self.goal_agents[goal_id] = assigned_agent_ids
        logger.info(
            f"Assigned goal {goal_id} to {len(assigned_agent_ids)} agents"
        )

        return assigned_agent_ids

    async def unassign_goal(self, goal_id: str) -> None:
        """Unassign a goal from all agents.

        Args:
            goal_id: Goal ID
        """
        agent_ids = self.goal_agents.get(goal_id, [])

        for agent_id in agent_ids:
            agent = self.agents.get(agent_id)
            if agent:
                agent.unassign_goal(goal_id)

        if goal_id in self.goal_agents:
            del self.goal_agents[goal_id]

        logger.info(f"Unassigned goal {goal_id} from all agents")

    async def submit_task(
        self, goal_id: str, task_type: str, parameters: Dict[str, Any]
    ) -> Dict[str, str]:
        """Submit a task to assigned agents.

        Args:
            goal_id: Goal ID
            task_type: Type of task
            parameters: Task parameters

        Returns:
            Dictionary mapping agent_id to task_id
        """
        agent_ids = self.goal_agents.get(goal_id, [])

        if not agent_ids:
            logger.warning(f"No agents assigned to goal {goal_id}")
            return {}

        task_assignments = {}

        for agent_id in agent_ids:
            agent = self.agents.get(agent_id)
            if agent and agent.is_running:
                task = {
                    "task_id": str(uuid4()),
                    "task_type": task_type,
                    "goal_id": goal_id,
                    **parameters,
                }

                try:
                    task_id = await agent.submit_task(task)
                    task_assignments[agent_id] = task_id
                except Exception as e:
                    logger.error(f"Error submitting task to agent {agent_id}: {e}")

        logger.info(
            f"Submitted {task_type} task to {len(task_assignments)} agents for goal {goal_id}"
        )

        return task_assignments

    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Get an agent by ID.

        Args:
            agent_id: Agent ID

        Returns:
            Agent or None if not found
        """
        return self.agents.get(agent_id)

    def get_agents_by_type(self, agent_type: AgentType) -> List[BaseAgent]:
        """Get all agents of a specific type.

        Args:
            agent_type: Agent type

        Returns:
            List of agents
        """
        return self.agents_by_type.get(agent_type.value, [])

    def get_goal_agents(self, goal_id: str) -> List[BaseAgent]:
        """Get all agents assigned to a goal.

        Args:
            goal_id: Goal ID

        Returns:
            List of agents
        """
        agent_ids = self.goal_agents.get(goal_id, [])
        return [self.agents[aid] for aid in agent_ids if aid in self.agents]

    def get_orchestrator_status(self) -> Dict[str, Any]:
        """Get orchestrator status.

        Returns:
            Status dictionary
        """
        agent_statuses = [agent.get_status() for agent in self.agents.values()]

        return {
            "is_running": self.is_running,
            "total_agents": len(self.agents),
            "agents_by_type": {
                agent_type: len(agents)
                for agent_type, agents in self.agents_by_type.items()
            },
            "total_goals": len(self.goal_agents),
            "agent_statuses": agent_statuses,
        }

    def get_goal_status(self, goal_id: str) -> Dict[str, Any]:
        """Get status of all agents for a goal.

        Args:
            goal_id: Goal ID

        Returns:
            Status dictionary
        """
        agents = self.get_goal_agents(goal_id)

        return {
            "goal_id": goal_id,
            "assigned_agents": len(agents),
            "agent_statuses": [agent.get_status() for agent in agents],
        }

    async def pause_goal(self, goal_id: str) -> None:
        """Pause all agents for a goal.

        Args:
            goal_id: Goal ID
        """
        agents = self.get_goal_agents(goal_id)

        for agent in agents:
            await agent.pause()

        logger.info(f"Paused {len(agents)} agents for goal {goal_id}")

    async def resume_goal(self, goal_id: str) -> None:
        """Resume all agents for a goal.

        Args:
            goal_id: Goal ID
        """
        agents = self.get_goal_agents(goal_id)

        for agent in agents:
            await agent.resume()

        logger.info(f"Resumed {len(agents)} agents for goal {goal_id}")

    def _subscribe_to_agent_events(self, agent: BaseAgent) -> None:
        """Subscribe to agent events.

        Args:
            agent: Agent to subscribe to
        """
        # Register callback for task execution
        async def on_task_executed(execution_log):
            """Handle task execution completion."""
            # Publish result notification
            message = MessageProtocol.create_result_notification(
                sender_id=agent.agent_id,
                goal_id=execution_log.task_id,
                task_id=execution_log.task_id,
                result=execution_log.results,
            )
            await self.event_bus.publish(message)

            # Publish to message queue
            if self.message_queue:
                queue_message = MessageQueueMessage(
                    message_id=message.message_id,
                    queue_name=f"agent_results_{agent.agent_type.value}",
                    payload=message.to_dict(),
                    priority=1,
                )
                await self.message_queue.publish(
                    f"agent_results_{agent.agent_type.value}", queue_message
                )

        agent.register_callback(on_task_executed)

    async def broadcast_message(
        self, message_type: str, payload: Dict[str, Any]
    ) -> None:
        """Broadcast a message to all agents.

        Args:
            message_type: Type of message
            payload: Message payload
        """
        for agent in self.agents.values():
            message = MessageProtocol.create_status_update(
                sender_id="orchestrator",
                goal_id="broadcast",
                status=message_type,
                details=payload,
            )
            await self.event_bus.publish(message)

        logger.info(f"Broadcasted {message_type} message to all agents")

    def get_orchestrator_status_detailed(self) -> Dict[str, Any]:
        """Get detailed orchestrator status.

        Returns:
            Detailed status dictionary
        """
        base_status = self.get_orchestrator_status()
        
        # Add health information
        health_status = self.health_monitor.get_health_status()
        base_status["health"] = health_status

        # Add message queue status
        if self.message_queue:
            base_status["message_queue"] = self.message_queue.get_queue_status()

        # Add event bus status
        base_status["event_bus"] = self.event_bus.get_event_bus_status()

        return base_status
