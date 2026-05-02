# Task 2.3: AI Agent Framework Implementation Guide

## Overview

Task 2.3 implements a comprehensive AI Agent Framework that orchestrates 10 specialized AI agents for different SEO optimization dimensions. The framework provides autonomous strategy execution, agent communication, concurrent task management, and health monitoring.

## Architecture

### Core Components

#### 1. Base Agent Class (`base_agent.py`)
The foundation for all specialized agents with:
- **Lifecycle Management**: Created → Idle → Executing → Paused/Error → Completed
- **Task Queue**: Asynchronous task execution with queue management
- **State Persistence**: Tracks agent status, assigned goals, and execution history
- **Error Handling**: Automatic error logging and recovery mechanisms
- **Performance Metrics**: Tracks success rates, execution times, and task counts
- **Callback System**: Extensible callback mechanism for task completion events

**Key Methods:**
- `initialize()`: Initialize agent and set to idle state
- `start()`: Start the agent execution loop
- `submit_task()`: Submit a task for execution
- `execute_task()`: Abstract method for agent-specific task execution
- `assign_goal()`: Assign a goal to the agent
- `get_status()`: Get current agent status
- `get_performance_metrics()`: Get performance statistics

#### 2. Agent State Management (`agent_state.py`)
Manages agent state and execution history:
- **AgentStatus**: Enum for agent states (created, idle, executing, paused, error, completed)
- **ExecutionLog**: Records task execution with actions, results, and errors
- **AgentConfig**: Configuration for agent behavior and limits
- **AgentState**: Current state including assigned goals and execution history

#### 3. Specialized Agents (10 agents)

**GSO Agent** (Google Search Optimization)
- Optimizes for Google search rankings
- Analyzes SERP and ranking factors
- Monitors SERP changes
- Optimizes for Google-specific ranking signals

**ASO Agent** (App Store Optimization)
- Optimizes app store visibility
- Manages app store listings
- Tracks app store rankings
- Analyzes competitor apps

**NLP Agent** (Natural Language Processing)
- Analyzes content semantics
- Optimizes for semantic relevance
- Identifies entity relationships
- Improves semantic understanding

**LLM Agent** (Large Language Model)
- Generates optimized content
- Creates content variations
- Analyzes content quality
- Maintains brand voice

**AEO Agent** (Answer Engine Optimization)
- Optimizes for AI search engines
- Tracks AI Overview appearances
- Optimizes for featured snippets
- Monitors AI search visibility

**GEO Agent** (Geographic Optimization)
- Optimizes for local search
- Manages location-based content
- Tracks local rankings
- Optimizes Google Business Profile

**SXO Agent** (Search Experience Optimization)
- Optimizes page experience signals
- Improves Core Web Vitals
- Enhances user experience
- Optimizes page loading speed

**LEO Agent** (Linguistic Entity Optimization)
- Optimizes linguistic entities
- Manages entity relationships
- Improves semantic understanding
- Enhances entity prominence

**AIO Agent** (All-in-One Orchestration)
- Coordinates all other agents
- Manages cross-agent communication
- Aggregates results from all agents
- Provides comprehensive optimization

**Quantum Agent** (Advanced Algorithmic Optimization)
- Applies quantum-inspired algorithms
- Discovers non-obvious opportunities
- Optimizes multi-dimensional factors
- Provides advanced recommendations

#### 4. Agent Orchestrator (`orchestration/orchestrator.py`)
Central orchestration service:
- **Agent Provisioning**: Creates and manages all 10 agent instances
- **Goal Assignment**: Assigns goals to appropriate agents based on optimization dimensions
- **Task Submission**: Distributes tasks to assigned agents
- **Agent Coordination**: Manages agent lifecycle and status
- **Health Monitoring**: Tracks agent health and status

**Key Methods:**
- `initialize()`: Create and initialize all agents
- `assign_goal()`: Assign goal to agents for specific dimensions
- `submit_task()`: Submit task to all agents for a goal
- `get_orchestrator_status()`: Get overall orchestrator status
- `get_goal_status()`: Get status of agents for a specific goal
- `pause_goal()`: Pause all agents for a goal
- `resume_goal()`: Resume all agents for a goal

#### 5. Task Scheduler (`orchestration/task_scheduler.py`)
Manages task scheduling and execution:
- **One-Time Tasks**: Schedule tasks for specific execution times
- **Recurring Tasks**: Schedule tasks with intervals and max executions
- **Task Cancellation**: Cancel scheduled or recurring tasks
- **Pending Task Retrieval**: Get tasks ready for execution

**Key Methods:**
- `schedule_task()`: Schedule a one-time task
- `schedule_recurring_task()`: Schedule a recurring task
- `cancel_task()`: Cancel a scheduled task
- `get_pending_tasks()`: Get tasks ready for execution
- `mark_task_executed()`: Mark task as executed

#### 6. Communication Protocol (`communication/protocol.py`)
Standardized message format for agent communication:
- **Message Types**: Task assignment, status update, result notification, error report, learning feedback
- **Message Structure**: Sender, recipient, goal ID, payload, timestamp, version
- **Protocol Helpers**: Factory methods for creating different message types

**Message Types:**
- `TASK_ASSIGNMENT`: Assign task to agent
- `STATUS_UPDATE`: Update agent status
- `RESULT_NOTIFICATION`: Notify of task completion
- `ERROR_REPORT`: Report task error
- `COORDINATION_REQUEST`: Request coordination
- `LEARNING_FEEDBACK`: Provide learning feedback
- `BROADCAST`: Broadcast message to all agents

#### 7. Event Bus (`communication/event_bus.py`)
Handles message routing and event subscriptions:
- **Event Subscription**: Subscribe to specific event types
- **Message Publishing**: Publish messages to subscribers
- **Message Queue**: Queue for message processing
- **Message History**: Maintain history of messages
- **Goal-Specific Events**: Subscribe to events for specific goals

**Key Methods:**
- `subscribe()`: Subscribe to event type
- `publish()`: Publish message to event bus
- `get_message()`: Get next message from queue
- `get_message_history()`: Get message history

#### 8. Health Monitor (`monitoring/health_monitor.py`)
Monitors agent health and triggers recovery:
- **Agent Registration**: Register agents for monitoring
- **Health Checks**: Periodic health checks of all agents
- **Health History**: Maintain health check history
- **Recovery Triggers**: Trigger recovery for unhealthy agents
- **Health Reporting**: Report overall and per-agent health

**Key Methods:**
- `register_agent()`: Register agent for monitoring
- `start_monitoring()`: Start health monitoring loop
- `get_health_status()`: Get overall health status
- `get_agent_health_history()`: Get health history for agent
- `trigger_recovery()`: Trigger recovery for unhealthy agent

### API Endpoints

#### Agent Management Endpoints

**GET /api/v1/agents/status**
- Get orchestrator status
- Returns: Total agents, agents by type, total goals, agent statuses

**GET /api/v1/agents/{agent_id}/status**
- Get status of specific agent
- Returns: Agent status, assigned goals, current task, health status

**POST /api/v1/agents/goals/assign**
- Assign goal to agents
- Request: goal_id, dimensions (list of optimization dimensions)
- Returns: Assigned agent IDs and count

**POST /api/v1/agents/tasks/submit**
- Submit task to agents
- Request: goal_id, task_type, parameters
- Returns: Task assignments (agent_id → task_id mapping)

**GET /api/v1/agents/goals/{goal_id}/status**
- Get status of all agents for a goal
- Returns: Assigned agents count and their statuses

**POST /api/v1/agents/goals/{goal_id}/pause**
- Pause all agents for a goal
- Returns: Success message

**POST /api/v1/agents/goals/{goal_id}/resume**
- Resume all agents for a goal
- Returns: Success message

**GET /api/v1/agents/health**
- Get health status of all agents
- Returns: Total agents, healthy/unhealthy counts, health percentage, per-agent health

**GET /api/v1/agents/{agent_id}/health**
- Get health status of specific agent
- Returns: Agent health status with timestamp

## Usage Examples

### Initialize Orchestrator

```python
from app.agents.orchestration.orchestrator import AgentOrchestrator
from app.agents.monitoring.health_monitor import HealthMonitor

# Create orchestrator and health monitor
orchestrator = AgentOrchestrator()
health_monitor = HealthMonitor()

# Initialize
await orchestrator.initialize()

# Register agents with health monitor
for agent in orchestrator.agents.values():
    health_monitor.register_agent(agent)

# Start health monitoring
asyncio.create_task(health_monitor.start_monitoring())
```

### Assign Goal and Submit Task

```python
from app.agents.agent_types import OptimizationDimension

# Assign goal to agents for specific dimensions
dimensions = [
    OptimizationDimension.GSO,
    OptimizationDimension.NLP,
    OptimizationDimension.LLM,
]
assigned_agent_ids = await orchestrator.assign_goal("goal-123", dimensions)

# Submit task to assigned agents
task_assignments = await orchestrator.submit_task(
    goal_id="goal-123",
    task_type="analyze_serp",
    parameters={
        "keywords": ["python", "programming"],
        "locations": ["US"],
    }
)

# task_assignments: {"agent-id-1": "task-id-1", "agent-id-2": "task-id-2", ...}
```

### Use AIO Dimension for All-in-One Optimization

```python
# Assign all agents to goal using AIO dimension
dimensions = [OptimizationDimension.AIO]
assigned_agent_ids = await orchestrator.assign_goal("goal-456", dimensions)

# All 10 agents are now assigned to this goal
assert len(assigned_agent_ids) == 10
```

### Monitor Agent Health

```python
# Get overall health status
health_status = health_monitor.get_health_status()
print(f"Healthy agents: {health_status['healthy_agents']}/{health_status['total_agents']}")

# Get health history for specific agent
history = health_monitor.get_agent_health_history("agent-id-1", limit=50)

# Trigger recovery for unhealthy agent
await health_monitor.trigger_recovery("agent-id-1")
```

### Schedule Tasks

```python
from app.agents.orchestration.task_scheduler import TaskScheduler
from datetime import datetime, timedelta

scheduler = TaskScheduler()

# Schedule one-time task
execute_at = datetime.utcnow() + timedelta(minutes=5)
task_id = await scheduler.schedule_task(
    task_id="scheduled-task-1",
    goal_id="goal-123",
    task_type="optimize_for_ranking",
    parameters={"keywords": ["seo"]},
    execute_at=execute_at,
)

# Schedule recurring task
recurring_id = await scheduler.schedule_recurring_task(
    task_id="recurring-task-1",
    goal_id="goal-123",
    task_type="monitor_serp_changes",
    parameters={"keywords": ["seo"]},
    interval_seconds=3600,  # Every hour
    max_executions=24,  # Run 24 times
)

# Get pending tasks
pending = await scheduler.get_pending_tasks()
```

### Use Event Bus for Communication

```python
from app.agents.communication.event_bus import EventBus
from app.agents.communication.protocol import MessageProtocol

event_bus = EventBus()

# Subscribe to status updates
async def on_status_update(message):
    print(f"Status update from {message.sender_id}: {message.payload}")

event_bus.subscribe("status_update", on_status_update)

# Publish status update
message = MessageProtocol.create_status_update(
    sender_id="agent-1",
    goal_id="goal-123",
    status="idle",
    details={"assigned_goals": 1},
)
await event_bus.publish(message)
```

## Concurrent Execution

The framework supports concurrent execution of multiple agents:

1. **Agent Isolation**: Each agent runs in its own asyncio task
2. **Task Queue**: Each agent has its own task queue for sequential processing
3. **Parallel Execution**: Multiple agents execute tasks in parallel
4. **Synchronization**: Event bus and message queue for coordination
5. **Resource Management**: Configurable limits on concurrent tasks per agent

Example:
```python
# 10 agents executing tasks concurrently
# Each agent processes its task queue sequentially
# But all agents run in parallel

# Start all agents
tasks = [agent.start() for agent in orchestrator.agents.values()]
await asyncio.gather(*tasks)

# Submit tasks to all agents
await orchestrator.submit_task(
    goal_id="goal-123",
    task_type="analyze_serp",
    parameters={"keywords": ["python"]},
)

# All agents execute their tasks concurrently
```

## Performance Characteristics

- **Agent Startup Time**: <1 second per agent
- **Task Execution Time**: <30 seconds (typical)
- **Message Latency**: <100ms
- **Concurrent Agents**: Support 10+ agents simultaneously
- **Throughput**: 100+ tasks per minute

## Testing

Comprehensive test suite with 30 tests covering:

1. **Agent State Management**: Status, execution logs, configuration
2. **Base Agent**: Initialization, lifecycle, goal assignment, status
3. **Specialized Agents**: All 10 agent types and their task execution
4. **Orchestrator**: Goal assignment, task submission, status retrieval
5. **Task Scheduler**: One-time and recurring task scheduling
6. **Communication Protocol**: Message creation and serialization
7. **Event Bus**: Subscription, publishing, message history
8. **Health Monitor**: Agent registration, health checks, recovery

Run tests:
```bash
pytest tests/unit/test_agents.py -v
```

## Integration with FastAPI

The agent framework is integrated with FastAPI through:

1. **Startup Event**: Initialize orchestrator and health monitor on app startup
2. **Shutdown Event**: Gracefully shutdown agents on app shutdown
3. **API Endpoints**: RESTful endpoints for agent management
4. **Background Tasks**: Health monitoring runs as background task

## Future Enhancements

1. **Message Queue Integration**: RabbitMQ/Kafka for distributed messaging
2. **Persistent State**: Database persistence for agent state and execution logs
3. **Advanced Learning**: Machine learning models for agent optimization
4. **Distributed Agents**: Support for agents running on different servers
5. **Agent Clustering**: Group agents by type for load balancing
6. **Advanced Monitoring**: Prometheus metrics and Grafana dashboards
7. **Agent Plugins**: Plugin system for custom agent types

## Troubleshooting

### Agent Not Responding
- Check agent health status: `GET /api/v1/agents/{agent_id}/health`
- Trigger recovery: `POST /api/v1/agents/{agent_id}/recover`
- Check agent logs for errors

### Task Not Executing
- Verify goal is assigned: `GET /api/v1/agents/goals/{goal_id}/status`
- Check task queue status
- Verify agent is running and healthy

### High Message Latency
- Check event bus queue size
- Monitor network latency
- Check agent CPU/memory usage

## References

- **Requirements**: Requirement 2 (AI Agent Orchestration), Requirement 3 (Multi-Dimensional SEO Optimization), Requirement 30 (Continuous Learning)
- **Design Document**: See design.md for architecture details
- **API Documentation**: See Swagger UI at `/docs`
