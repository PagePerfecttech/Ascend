"""Agent communication protocol."""

from enum import Enum
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, Any, Optional
from uuid import uuid4


class MessageType(str, Enum):
    """Types of messages agents can send."""

    TASK_ASSIGNMENT = "task_assignment"
    STATUS_UPDATE = "status_update"
    RESULT_NOTIFICATION = "result_notification"
    ERROR_REPORT = "error_report"
    COORDINATION_REQUEST = "coordination_request"
    LEARNING_FEEDBACK = "learning_feedback"
    BROADCAST = "broadcast"


@dataclass
class AgentMessage:
    """Message sent between agents."""

    message_id: str
    message_type: MessageType
    sender_id: str
    recipient_id: Optional[str]  # None for broadcast
    goal_id: str
    payload: Dict[str, Any]
    timestamp: datetime
    version: str = "1.0"

    def __post_init__(self):
        """Validate message."""
        if not self.message_id:
            self.message_id = str(uuid4())
        if not self.timestamp:
            self.timestamp = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data["message_type"] = self.message_type.value
        data["timestamp"] = self.timestamp.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AgentMessage":
        """Create from dictionary."""
        data = data.copy()
        data["message_type"] = MessageType(data["message_type"])
        data["timestamp"] = datetime.fromisoformat(data["timestamp"])
        return cls(**data)

    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<AgentMessage "
            f"id={self.message_id} "
            f"type={self.message_type.value} "
            f"from={self.sender_id} "
            f"to={self.recipient_id}>"
        )


class MessageProtocol:
    """Protocol for agent communication."""

    @staticmethod
    def create_task_assignment(
        sender_id: str,
        recipient_id: str,
        goal_id: str,
        task_id: str,
        task_type: str,
        parameters: Dict[str, Any],
    ) -> AgentMessage:
        """Create a task assignment message.

        Args:
            sender_id: Sender agent ID
            recipient_id: Recipient agent ID
            goal_id: Goal ID
            task_id: Task ID
            task_type: Type of task
            parameters: Task parameters

        Returns:
            AgentMessage
        """
        return AgentMessage(
            message_id=str(uuid4()),
            message_type=MessageType.TASK_ASSIGNMENT,
            sender_id=sender_id,
            recipient_id=recipient_id,
            goal_id=goal_id,
            payload={
                "task_id": task_id,
                "task_type": task_type,
                "parameters": parameters,
            },
            timestamp=datetime.utcnow(),
        )

    @staticmethod
    def create_status_update(
        sender_id: str,
        goal_id: str,
        status: str,
        details: Dict[str, Any],
    ) -> AgentMessage:
        """Create a status update message.

        Args:
            sender_id: Sender agent ID
            goal_id: Goal ID
            status: Current status
            details: Status details

        Returns:
            AgentMessage
        """
        return AgentMessage(
            message_id=str(uuid4()),
            message_type=MessageType.STATUS_UPDATE,
            sender_id=sender_id,
            recipient_id=None,  # Broadcast
            goal_id=goal_id,
            payload={
                "status": status,
                "details": details,
            },
            timestamp=datetime.utcnow(),
        )

    @staticmethod
    def create_result_notification(
        sender_id: str,
        goal_id: str,
        task_id: str,
        result: Dict[str, Any],
    ) -> AgentMessage:
        """Create a result notification message.

        Args:
            sender_id: Sender agent ID
            goal_id: Goal ID
            task_id: Task ID
            result: Task result

        Returns:
            AgentMessage
        """
        return AgentMessage(
            message_id=str(uuid4()),
            message_type=MessageType.RESULT_NOTIFICATION,
            sender_id=sender_id,
            recipient_id=None,  # Broadcast
            goal_id=goal_id,
            payload={
                "task_id": task_id,
                "result": result,
            },
            timestamp=datetime.utcnow(),
        )

    @staticmethod
    def create_error_report(
        sender_id: str,
        goal_id: str,
        task_id: str,
        error: str,
        error_details: Dict[str, Any],
    ) -> AgentMessage:
        """Create an error report message.

        Args:
            sender_id: Sender agent ID
            goal_id: Goal ID
            task_id: Task ID
            error: Error message
            error_details: Error details

        Returns:
            AgentMessage
        """
        return AgentMessage(
            message_id=str(uuid4()),
            message_type=MessageType.ERROR_REPORT,
            sender_id=sender_id,
            recipient_id=None,  # Broadcast
            goal_id=goal_id,
            payload={
                "task_id": task_id,
                "error": error,
                "error_details": error_details,
            },
            timestamp=datetime.utcnow(),
        )

    @staticmethod
    def create_learning_feedback(
        sender_id: str,
        goal_id: str,
        feedback_type: str,
        feedback_data: Dict[str, Any],
    ) -> AgentMessage:
        """Create a learning feedback message.

        Args:
            sender_id: Sender agent ID
            goal_id: Goal ID
            feedback_type: Type of feedback
            feedback_data: Feedback data

        Returns:
            AgentMessage
        """
        return AgentMessage(
            message_id=str(uuid4()),
            message_type=MessageType.LEARNING_FEEDBACK,
            sender_id=sender_id,
            recipient_id=None,  # Broadcast
            goal_id=goal_id,
            payload={
                "feedback_type": feedback_type,
                "feedback_data": feedback_data,
            },
            timestamp=datetime.utcnow(),
        )
