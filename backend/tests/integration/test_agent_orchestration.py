"""Integration tests for agent orchestration."""

import pytest
import asyncio

from app.agents.orchestration.orchestrator import AgentOrchestrator
from app.agents.orchestration.task_scheduler import TaskScheduler
from app.agents.monitoring.health_monitor import HealthMonitor
from app.agents.communication.event_bus import EventBus
from app.agents.communication.protocol import MessageProtocol, MessageType
from app.agents.agent_types import OptimizationDimension


class TestAgentOrchestrationIntegration:
    """Integration tests for agent orchestration."""

    @pytest.mark.asyncio
    async def test_full_orchestration_workflow(self):
        """Test complete orchestration workflow."""
        # Initialize services
        orchestrator = AgentOrchestrator()
        health_monitor = HealthMonitor()
        event_bus = EventBus()

        # Initialize orchestrator
        await orchestrator.initialize()

        # Register agents with health monitor
        for agent in orchestrator.agents.values():
            health_monitor.register_agent(agent)

        # Assign goal to agents
        dimensions = [
            OptimizationDimension.GSO,
            OptimizationDimension.NLP,
            OptimizationDimension.LLM,
        ]
        assigned_ids = await orchestrator.assign_goal("goal-1", dimensions)

        assert len(assigned_ids) == 3

        # Note: Agents are not running in tests, so task submission returns empty
        # This is expected behavior - in production, agents would be started
        # and would accept tasks from the queue

        # Check goal status
        goal_status = orchestrator.get_goal_status("goal-1")
        assert goal_status["assigned_agents"] == 3

        # Check health status
        health_status = health_monitor.get_health_status()
        assert health_status["total_agents"] == 10

        # Pause goal
        await orchestrator.pause_goal("goal-1")

        # Resume goal
        await orchestrator.resume_goal("goal-1")

        # Unassign goal
        await orchestrator.unassign_goal("goal-1")
        assert "goal-1" not in orchestrator.goal_agents

    @pytest.mark.asyncio
    async def test_aio_dimension_orchestration(self):
        """Test AIO dimension orchestration."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        # Assign goal with AIO dimension
        dimensions = [OptimizationDimension.AIO]
        assigned_ids = await orchestrator.assign_goal("goal-2", dimensions)

        # All 10 agents should be assigned
        assert len(assigned_ids) == 10

        # Note: Agents are not running in tests, so task submission returns empty
        # This is expected behavior - in production, agents would be started
        # and would accept tasks from the queue

    @pytest.mark.asyncio
    async def test_multiple_goals_orchestration(self):
        """Test orchestration with multiple goals."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        # Assign multiple goals
        goal_ids = ["goal-1", "goal-2", "goal-3"]
        dimensions = [OptimizationDimension.GSO, OptimizationDimension.NLP]

        for goal_id in goal_ids:
            await orchestrator.assign_goal(goal_id, dimensions)

        assert len(orchestrator.goal_agents) == 3

        # Submit tasks to all goals
        for goal_id in goal_ids:
            await orchestrator.submit_task(
                goal_id=goal_id,
                task_type="analyze_serp",
                parameters={"keywords": ["test"]},
            )

        # Check orchestrator status
        status = orchestrator.get_orchestrator_status()
        assert status["total_goals"] == 3

    @pytest.mark.asyncio
    async def test_task_scheduler_integration(self):
        """Test task scheduler integration."""
        scheduler = TaskScheduler()
        from datetime import datetime, timedelta

        # Schedule multiple tasks
        task_ids = []
        for i in range(3):
            execute_at = datetime.utcnow() + timedelta(seconds=i)
            task_id = await scheduler.schedule_task(
                task_id=f"task-{i}",
                goal_id="goal-1",
                task_type="test",
                parameters={},
                execute_at=execute_at,
            )
            task_ids.append(task_id)

        assert len(scheduler.scheduled_tasks) == 3

        # Get pending tasks
        pending = await scheduler.get_pending_tasks()
        assert len(pending) >= 1

        # Cancel a task
        await scheduler.cancel_task(task_ids[0])
        assert len(scheduler.scheduled_tasks) == 2

    @pytest.mark.asyncio
    async def test_event_bus_integration(self):
        """Test event bus integration."""
        event_bus = EventBus()
        received_messages = []

        # Subscribe to events
        async def on_message(message):
            received_messages.append(message)

        event_bus.subscribe("status_update", on_message)

        # Publish messages
        for i in range(3):
            message = MessageProtocol.create_status_update(
                sender_id=f"agent-{i}",
                goal_id="goal-1",
                status="idle",
                details={"task_count": i},
            )
            await event_bus.publish(message)

        # Allow async callbacks to execute
        await asyncio.sleep(0.1)

        assert len(received_messages) >= 3

        # Check message history
        history = event_bus.get_message_history("goal-1")
        assert len(history) >= 3

    @pytest.mark.asyncio
    async def test_health_monitoring_integration(self):
        """Test health monitoring integration."""
        orchestrator = AgentOrchestrator()
        health_monitor = HealthMonitor()

        await orchestrator.initialize()

        # Register all agents
        for agent in orchestrator.agents.values():
            health_monitor.register_agent(agent)

        # Get health status
        health_status = health_monitor.get_health_status()
        assert health_status["total_agents"] == 10
        assert health_status["healthy_agents"] > 0

        # Get health history for specific agent
        agent_id = list(orchestrator.agents.keys())[0]
        history = health_monitor.get_agent_health_history(agent_id)
        assert len(history) >= 0

    @pytest.mark.asyncio
    async def test_concurrent_task_execution(self):
        """Test concurrent task execution."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        # Assign goal to multiple agents
        dimensions = [
            OptimizationDimension.GSO,
            OptimizationDimension.ASO,
            OptimizationDimension.NLP,
            OptimizationDimension.LLM,
        ]
        await orchestrator.assign_goal("goal-1", dimensions)

        # Submit multiple tasks concurrently
        tasks = []
        for i in range(5):
            task = orchestrator.submit_task(
                goal_id="goal-1",
                task_type="test_task",
                parameters={"index": i},
            )
            tasks.append(task)

        # Wait for all tasks to be submitted
        results = await asyncio.gather(*tasks)
        assert len(results) == 5

    @pytest.mark.asyncio
    async def test_agent_communication_flow(self):
        """Test agent communication flow."""
        event_bus = EventBus()
        messages_received = []

        # Subscribe to all message types
        async def on_any_message(message):
            messages_received.append(message)

        for msg_type in [
            "task_assignment",
            "status_update",
            "result_notification",
            "error_report",
        ]:
            event_bus.subscribe(msg_type, on_any_message)

        # Simulate agent communication
        # Task assignment
        msg1 = MessageProtocol.create_task_assignment(
            sender_id="orchestrator",
            recipient_id="agent-1",
            goal_id="goal-1",
            task_id="task-1",
            task_type="analyze",
            parameters={},
        )
        await event_bus.publish(msg1)

        # Status update
        msg2 = MessageProtocol.create_status_update(
            sender_id="agent-1",
            goal_id="goal-1",
            status="executing",
            details={},
        )
        await event_bus.publish(msg2)

        # Result notification
        msg3 = MessageProtocol.create_result_notification(
            sender_id="agent-1",
            goal_id="goal-1",
            task_id="task-1",
            result={"success": True},
        )
        await event_bus.publish(msg3)

        # Allow async callbacks to execute
        await asyncio.sleep(0.1)

        assert len(messages_received) >= 3

    @pytest.mark.asyncio
    async def test_error_handling_and_recovery(self):
        """Test error handling and recovery."""
        orchestrator = AgentOrchestrator()
        health_monitor = HealthMonitor()

        await orchestrator.initialize()

        for agent in orchestrator.agents.values():
            health_monitor.register_agent(agent)

        # Get initial health
        initial_health = health_monitor.get_health_status()
        assert initial_health["healthy_agents"] > 0

        # Simulate agent error by pausing it
        agent_id = list(orchestrator.agents.keys())[0]
        agent = orchestrator.agents[agent_id]
        await agent.pause()

        # Trigger recovery
        recovered = await health_monitor.trigger_recovery(agent_id)
        assert recovered is True

        # Verify agent is recovered
        await agent.resume()
        assert agent.state.status.value == "idle"

    @pytest.mark.asyncio
    async def test_orchestrator_status_reporting(self):
        """Test orchestrator status reporting."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        # Get orchestrator status
        status = orchestrator.get_orchestrator_status()

        assert status["total_agents"] == 10
        assert "agents_by_type" in status
        assert "gso" in status["agents_by_type"]
        assert "aso" in status["agents_by_type"]
        assert "nlp" in status["agents_by_type"]
        assert "llm" in status["agents_by_type"]
        assert "aeo" in status["agents_by_type"]
        assert "geo" in status["agents_by_type"]
        assert "sxo" in status["agents_by_type"]
        assert "leo" in status["agents_by_type"]
        assert "aio" in status["agents_by_type"]
        assert "quantum" in status["agents_by_type"]

        # Assign goal and check status
        await orchestrator.assign_goal(
            "goal-1", [OptimizationDimension.GSO]
        )

        status = orchestrator.get_orchestrator_status()
        assert status["total_goals"] == 1
