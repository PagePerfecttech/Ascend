"""Unit tests for AI Agent Framework."""

import pytest
import asyncio
from datetime import datetime

from app.agents.base_agent import BaseAgent
from app.agents.agent_types import AgentType, OptimizationDimension
from app.agents.agent_state import AgentStatus, AgentConfig, ExecutionLog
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
from app.agents.orchestration.orchestrator import AgentOrchestrator
from app.agents.orchestration.task_scheduler import TaskScheduler
from app.agents.communication.protocol import AgentMessage, MessageType, MessageProtocol
from app.agents.communication.event_bus import EventBus
from app.agents.monitoring.health_monitor import HealthMonitor


class TestAgentState:
    """Test agent state management."""

    def test_agent_status_enum(self):
        """Test agent status enum."""
        assert AgentStatus.CREATED.value == "created"
        assert AgentStatus.IDLE.value == "idle"
        assert AgentStatus.EXECUTING.value == "executing"
        assert AgentStatus.PAUSED.value == "paused"
        assert AgentStatus.ERROR.value == "error"
        assert AgentStatus.COMPLETED.value == "completed"

    def test_execution_log_creation(self):
        """Test execution log creation."""
        log = ExecutionLog(
            task_id="task-1",
            task_type="test_task",
            status="completed",
            start_time=datetime.utcnow(),
            actions_taken=["action1", "action2"],
            results={"result": "success"},
        )

        assert log.task_id == "task-1"
        assert log.task_type == "test_task"
        assert log.status == "completed"
        assert len(log.actions_taken) == 2

    def test_execution_log_serialization(self):
        """Test execution log serialization."""
        log = ExecutionLog(
            task_id="task-1",
            task_type="test_task",
            status="completed",
            start_time=datetime.utcnow(),
        )

        log_dict = log.to_dict()
        assert log_dict["task_id"] == "task-1"
        assert "start_time" in log_dict

        log_restored = ExecutionLog.from_dict(log_dict)
        assert log_restored.task_id == log.task_id


class TestBaseAgent:
    """Test base agent functionality."""

    @pytest.mark.asyncio
    async def test_agent_initialization(self):
        """Test agent initialization."""
        agent = GSOAgent()

        assert agent.agent_type == AgentType.GSO
        assert agent.name == "GSO Agent"
        assert agent.state.status == AgentStatus.CREATED
        assert agent.agent_id is not None

    @pytest.mark.asyncio
    async def test_agent_lifecycle(self):
        """Test agent lifecycle."""
        agent = GSOAgent()

        # Initialize
        await agent.initialize()
        assert agent.state.status == AgentStatus.IDLE

        # Pause
        await agent.pause()
        assert agent.state.status == AgentStatus.PAUSED

        # Resume
        await agent.resume()
        assert agent.state.status == AgentStatus.IDLE

        # Shutdown
        await agent.shutdown()
        assert agent.state.status == AgentStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_agent_goal_assignment(self):
        """Test agent goal assignment."""
        agent = GSOAgent()

        agent.assign_goal("goal-1")
        assert "goal-1" in agent.state.assigned_goals

        agent.assign_goal("goal-2")
        assert len(agent.state.assigned_goals) == 2

        agent.unassign_goal("goal-1")
        assert "goal-1" not in agent.state.assigned_goals
        assert len(agent.state.assigned_goals) == 1

    @pytest.mark.asyncio
    async def test_agent_status(self):
        """Test agent status retrieval."""
        agent = GSOAgent()
        await agent.initialize()

        status = agent.get_status()
        assert status["agent_id"] == agent.agent_id
        assert status["agent_type"] == "gso"
        assert status["status"] == "idle"

    @pytest.mark.asyncio
    async def test_agent_performance_metrics(self):
        """Test agent performance metrics."""
        agent = GSOAgent()
        await agent.initialize()

        metrics = agent.get_performance_metrics()
        assert metrics["total_tasks"] == 0
        assert metrics["completed_tasks"] == 0
        assert metrics["success_rate"] == 0.0


class TestSpecializedAgents:
    """Test specialized agent implementations."""

    @pytest.mark.asyncio
    async def test_gso_agent_execution(self):
        """Test GSO agent task execution."""
        agent = GSOAgent()
        await agent.initialize()

        task = {
            "task_id": "task-1",
            "task_type": "analyze_serp",
            "goal_id": "goal-1",
            "keywords": ["python", "programming"],
        }

        result = await agent.execute_task(task)
        assert result["task_type"] == "analyze_serp"
        assert result["goal_id"] == "goal-1"
        assert len(result["actions_taken"]) > 0

    @pytest.mark.asyncio
    async def test_aso_agent_execution(self):
        """Test ASO agent task execution."""
        agent = ASOAgent()
        await agent.initialize()

        task = {
            "task_id": "task-1",
            "task_type": "optimize_listing",
            "goal_id": "goal-1",
            "app_id": "app-123",
        }

        result = await agent.execute_task(task)
        assert result["task_type"] == "optimize_listing"
        assert result["app_id"] == "app-123"

    @pytest.mark.asyncio
    async def test_nlp_agent_execution(self):
        """Test NLP agent task execution."""
        agent = NLPAgent()
        await agent.initialize()

        task = {
            "task_id": "task-1",
            "task_type": "analyze_semantics",
            "goal_id": "goal-1",
            "content": "This is test content for semantic analysis",
        }

        result = await agent.execute_task(task)
        assert result["task_type"] == "analyze_semantics"
        assert "metrics" in result

    @pytest.mark.asyncio
    async def test_llm_agent_execution(self):
        """Test LLM agent task execution."""
        agent = LLMAgent()
        await agent.initialize()

        task = {
            "task_id": "task-1",
            "task_type": "generate_content",
            "goal_id": "goal-1",
            "keywords": ["AI", "machine learning"],
        }

        result = await agent.execute_task(task)
        assert result["task_type"] == "generate_content"
        assert "metrics" in result

    @pytest.mark.asyncio
    async def test_all_agent_types(self):
        """Test all 10 agent types."""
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
            await agent.initialize()

            assert agent.agent_id is not None
            assert agent.state.status == AgentStatus.IDLE

            await agent.shutdown()
            assert agent.state.status == AgentStatus.COMPLETED


class TestAgentOrchestrator:
    """Test agent orchestrator."""

    @pytest.mark.asyncio
    async def test_orchestrator_initialization(self):
        """Test orchestrator initialization."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        assert len(orchestrator.agents) == 10
        assert "gso" in orchestrator.agents_by_type
        assert "aso" in orchestrator.agents_by_type

    @pytest.mark.asyncio
    async def test_goal_assignment(self):
        """Test goal assignment to agents."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        dimensions = [OptimizationDimension.GSO, OptimizationDimension.NLP]
        assigned_ids = await orchestrator.assign_goal("goal-1", dimensions)

        assert len(assigned_ids) == 2
        assert "goal-1" in orchestrator.goal_agents

    @pytest.mark.asyncio
    async def test_aio_dimension_assignment(self):
        """Test AIO dimension assigns all agents."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        dimensions = [OptimizationDimension.AIO]
        assigned_ids = await orchestrator.assign_goal("goal-1", dimensions)

        assert len(assigned_ids) == 10

    @pytest.mark.asyncio
    async def test_goal_unassignment(self):
        """Test goal unassignment."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        dimensions = [OptimizationDimension.GSO]
        await orchestrator.assign_goal("goal-1", dimensions)

        await orchestrator.unassign_goal("goal-1")
        assert "goal-1" not in orchestrator.goal_agents

    @pytest.mark.asyncio
    async def test_orchestrator_status(self):
        """Test orchestrator status."""
        orchestrator = AgentOrchestrator()
        await orchestrator.initialize()

        status = orchestrator.get_orchestrator_status()
        assert status["total_agents"] == 10
        assert status["is_running"] == False


class TestTaskScheduler:
    """Test task scheduler."""

    @pytest.mark.asyncio
    async def test_schedule_task(self):
        """Test task scheduling."""
        scheduler = TaskScheduler()

        execute_at = datetime.utcnow()
        task_id = await scheduler.schedule_task(
            task_id="task-1",
            goal_id="goal-1",
            task_type="test",
            parameters={},
            execute_at=execute_at,
        )

        assert task_id == "task-1"
        assert "task-1" in scheduler.scheduled_tasks

    @pytest.mark.asyncio
    async def test_schedule_recurring_task(self):
        """Test recurring task scheduling."""
        scheduler = TaskScheduler()

        task_id = await scheduler.schedule_recurring_task(
            task_id="recurring-1",
            goal_id="goal-1",
            task_type="test",
            parameters={},
            interval_seconds=60,
            max_executions=5,
        )

        assert task_id == "recurring-1"
        assert "recurring-1" in scheduler.recurring_tasks

    @pytest.mark.asyncio
    async def test_cancel_task(self):
        """Test task cancellation."""
        scheduler = TaskScheduler()

        await scheduler.schedule_task(
            task_id="task-1",
            goal_id="goal-1",
            task_type="test",
            parameters={},
            execute_at=datetime.utcnow(),
        )

        cancelled = await scheduler.cancel_task("task-1")
        assert cancelled is True
        assert "task-1" not in scheduler.scheduled_tasks


class TestCommunicationProtocol:
    """Test agent communication protocol."""

    def test_message_creation(self):
        """Test message creation."""
        message = AgentMessage(
            message_id="msg-1",
            message_type=MessageType.TASK_ASSIGNMENT,
            sender_id="agent-1",
            recipient_id="agent-2",
            goal_id="goal-1",
            payload={"task": "test"},
            timestamp=datetime.utcnow(),
        )

        assert message.message_id == "msg-1"
        assert message.message_type == MessageType.TASK_ASSIGNMENT

    def test_message_serialization(self):
        """Test message serialization."""
        message = AgentMessage(
            message_id="msg-1",
            message_type=MessageType.STATUS_UPDATE,
            sender_id="agent-1",
            recipient_id=None,
            goal_id="goal-1",
            payload={"status": "idle"},
            timestamp=datetime.utcnow(),
        )

        msg_dict = message.to_dict()
        assert msg_dict["message_id"] == "msg-1"
        assert msg_dict["message_type"] == "status_update"

        restored = AgentMessage.from_dict(msg_dict)
        assert restored.message_id == message.message_id

    def test_message_protocol_helpers(self):
        """Test message protocol helper methods."""
        msg = MessageProtocol.create_task_assignment(
            sender_id="agent-1",
            recipient_id="agent-2",
            goal_id="goal-1",
            task_id="task-1",
            task_type="test",
            parameters={},
        )

        assert msg.message_type == MessageType.TASK_ASSIGNMENT
        assert msg.payload["task_id"] == "task-1"


class TestEventBus:
    """Test event bus."""

    @pytest.mark.asyncio
    async def test_event_subscription(self):
        """Test event subscription."""
        event_bus = EventBus()
        callback_called = False

        def callback(message):
            nonlocal callback_called
            callback_called = True

        event_bus.subscribe("test_event", callback)
        assert "test_event" in event_bus.subscribers

    @pytest.mark.asyncio
    async def test_event_publishing(self):
        """Test event publishing."""
        event_bus = EventBus()
        received_messages = []

        async def callback(message):
            received_messages.append(message)

        event_bus.subscribe("status_update", callback)

        message = AgentMessage(
            message_id="msg-1",
            message_type=MessageType.STATUS_UPDATE,
            sender_id="agent-1",
            recipient_id=None,
            goal_id="goal-1",
            payload={},
            timestamp=datetime.utcnow(),
        )

        await event_bus.publish(message)
        await asyncio.sleep(0.1)  # Allow async callback to execute

        assert len(received_messages) > 0

    @pytest.mark.asyncio
    async def test_event_bus_status(self):
        """Test event bus status."""
        event_bus = EventBus()

        status = event_bus.get_event_bus_status()
        assert "message_queue_size" in status
        assert "message_history_size" in status


class TestHealthMonitor:
    """Test health monitor."""

    @pytest.mark.asyncio
    async def test_agent_registration(self):
        """Test agent registration."""
        monitor = HealthMonitor()
        agent = GSOAgent()
        await agent.initialize()

        monitor.register_agent(agent)
        assert agent.agent_id in monitor.agents

    @pytest.mark.asyncio
    async def test_health_status(self):
        """Test health status retrieval."""
        monitor = HealthMonitor()
        agent = GSOAgent()
        await agent.initialize()

        monitor.register_agent(agent)
        health = monitor._get_agent_health(agent)

        assert health["agent_id"] == agent.agent_id
        assert "is_healthy" in health
        assert "status" in health

    @pytest.mark.asyncio
    async def test_overall_health_status(self):
        """Test overall health status."""
        monitor = HealthMonitor()
        agent1 = GSOAgent()
        agent2 = ASOAgent()

        await agent1.initialize()
        await agent2.initialize()

        monitor.register_agent(agent1)
        monitor.register_agent(agent2)

        status = monitor.get_health_status()
        assert status["total_agents"] == 2
        assert "health_percentage" in status
