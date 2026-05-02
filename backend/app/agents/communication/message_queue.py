"""Message queue service for agent communication.

Provides abstraction for message queue operations (RabbitMQ/Kafka).
"""

import logging
import asyncio
import json
from typing import Dict, List, Optional, Any, Callable
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class MessageQueueType(str, Enum):
    """Supported message queue types."""

    RABBITMQ = "rabbitmq"
    KAFKA = "kafka"
    IN_MEMORY = "in_memory"  # For testing


class MessageQueueMessage:
    """Message in the queue."""

    def __init__(
        self,
        message_id: str,
        queue_name: str,
        payload: Dict[str, Any],
        priority: int = 0,
        retry_count: int = 0,
        max_retries: int = 3,
    ):
        """Initialize message.

        Args:
            message_id: Unique message ID
            queue_name: Name of the queue
            payload: Message payload
            priority: Message priority (higher = more important)
            retry_count: Current retry count
            max_retries: Maximum number of retries
        """
        self.message_id = message_id
        self.queue_name = queue_name
        self.payload = payload
        self.priority = priority
        self.retry_count = retry_count
        self.max_retries = max_retries
        self.created_at = datetime.utcnow()
        self.processed_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "message_id": self.message_id,
            "queue_name": self.queue_name,
            "payload": self.payload,
            "priority": self.priority,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "created_at": self.created_at.isoformat(),
            "processed_at": self.processed_at.isoformat() if self.processed_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageQueueMessage":
        """Create from dictionary."""
        msg = cls(
            message_id=data["message_id"],
            queue_name=data["queue_name"],
            payload=data["payload"],
            priority=data.get("priority", 0),
            retry_count=data.get("retry_count", 0),
            max_retries=data.get("max_retries", 3),
        )
        if data.get("created_at"):
            msg.created_at = datetime.fromisoformat(data["created_at"])
        if data.get("processed_at"):
            msg.processed_at = datetime.fromisoformat(data["processed_at"])
        return msg


class BaseMessageQueue(ABC):
    """Abstract base class for message queue implementations."""

    @abstractmethod
    async def connect(self) -> None:
        """Connect to message queue."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from message queue."""
        pass

    @abstractmethod
    async def publish(
        self, queue_name: str, message: MessageQueueMessage
    ) -> bool:
        """Publish a message to a queue.

        Args:
            queue_name: Name of the queue
            message: Message to publish

        Returns:
            True if published successfully
        """
        pass

    @abstractmethod
    async def consume(
        self, queue_name: str, callback: Callable
    ) -> None:
        """Consume messages from a queue.

        Args:
            queue_name: Name of the queue
            callback: Callback function to handle messages
        """
        pass

    @abstractmethod
    async def acknowledge(self, message: MessageQueueMessage) -> bool:
        """Acknowledge a message as processed.

        Args:
            message: Message to acknowledge

        Returns:
            True if acknowledged successfully
        """
        pass

    @abstractmethod
    async def nack(self, message: MessageQueueMessage) -> bool:
        """Negative acknowledge a message (requeue).

        Args:
            message: Message to nack

        Returns:
            True if nacked successfully
        """
        pass

    @abstractmethod
    def get_queue_status(self) -> Dict[str, Any]:
        """Get queue status.

        Returns:
            Status dictionary
        """
        pass


class InMemoryMessageQueue(BaseMessageQueue):
    """In-memory message queue implementation for testing."""

    def __init__(self):
        """Initialize in-memory queue."""
        self.queues: Dict[str, asyncio.Queue] = {}
        self.message_history: List[MessageQueueMessage] = []
        self.is_connected = False
        self.max_history_size = 1000

        logger.info("InMemoryMessageQueue initialized")

    async def connect(self) -> None:
        """Connect to message queue."""
        self.is_connected = True
        logger.info("InMemoryMessageQueue connected")

    async def disconnect(self) -> None:
        """Disconnect from message queue."""
        self.is_connected = False
        logger.info("InMemoryMessageQueue disconnected")

    async def publish(
        self, queue_name: str, message: MessageQueueMessage
    ) -> bool:
        """Publish a message to a queue.

        Args:
            queue_name: Name of the queue
            message: Message to publish

        Returns:
            True if published successfully
        """
        if not self.is_connected:
            logger.error("Queue not connected")
            return False

        if queue_name not in self.queues:
            self.queues[queue_name] = asyncio.PriorityQueue()

        # Add to history
        self.message_history.append(message)
        if len(self.message_history) > self.max_history_size:
            self.message_history.pop(0)

        # Add to queue (use negative priority for max-heap behavior)
        await self.queues[queue_name].put((-message.priority, message))

        logger.debug(
            f"Published message {message.message_id} to queue {queue_name}"
        )
        return True

    async def consume(
        self, queue_name: str, callback: Callable
    ) -> None:
        """Consume messages from a queue.

        Args:
            queue_name: Name of the queue
            callback: Callback function to handle messages
        """
        if queue_name not in self.queues:
            self.queues[queue_name] = asyncio.PriorityQueue()

        while self.is_connected:
            try:
                _, message = await asyncio.wait_for(
                    self.queues[queue_name].get(), timeout=1.0
                )

                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(message)
                    else:
                        callback(message)
                except Exception as e:
                    logger.error(f"Error in message callback: {e}")
                    # Requeue on error
                    if message.retry_count < message.max_retries:
                        message.retry_count += 1
                        await self.publish(queue_name, message)

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error consuming message: {e}")
                await asyncio.sleep(1)

    async def acknowledge(self, message: MessageQueueMessage) -> bool:
        """Acknowledge a message as processed.

        Args:
            message: Message to acknowledge

        Returns:
            True if acknowledged successfully
        """
        message.processed_at = datetime.utcnow()
        logger.debug(f"Acknowledged message {message.message_id}")
        return True

    async def nack(self, message: MessageQueueMessage) -> bool:
        """Negative acknowledge a message (requeue).

        Args:
            message: Message to nack

        Returns:
            True if nacked successfully
        """
        if message.retry_count < message.max_retries:
            message.retry_count += 1
            await self.publish(message.queue_name, message)
            logger.debug(
                f"Nacked message {message.message_id} "
                f"(retry {message.retry_count}/{message.max_retries})"
            )
            return True
        else:
            logger.warning(
                f"Message {message.message_id} exceeded max retries"
            )
            return False

    def get_queue_status(self) -> Dict[str, Any]:
        """Get queue status.

        Returns:
            Status dictionary
        """
        return {
            "type": "in_memory",
            "is_connected": self.is_connected,
            "queues": {
                name: queue.qsize() for name, queue in self.queues.items()
            },
            "message_history_size": len(self.message_history),
        }


class MessageQueueFactory:
    """Factory for creating message queue instances."""

    _instance: Optional[BaseMessageQueue] = None

    @classmethod
    async def create(
        cls, queue_type: MessageQueueType = MessageQueueType.IN_MEMORY
    ) -> BaseMessageQueue:
        """Create a message queue instance.

        Args:
            queue_type: Type of message queue to create

        Returns:
            Message queue instance
        """
        if queue_type == MessageQueueType.IN_MEMORY:
            queue = InMemoryMessageQueue()
        elif queue_type == MessageQueueType.RABBITMQ:
            # TODO: Implement RabbitMQ queue
            logger.warning("RabbitMQ not yet implemented, using in-memory")
            queue = InMemoryMessageQueue()
        elif queue_type == MessageQueueType.KAFKA:
            # TODO: Implement Kafka queue
            logger.warning("Kafka not yet implemented, using in-memory")
            queue = InMemoryMessageQueue()
        else:
            raise ValueError(f"Unknown queue type: {queue_type}")

        await queue.connect()
        return queue

    @classmethod
    def get_instance(cls) -> Optional[BaseMessageQueue]:
        """Get singleton instance.

        Returns:
            Message queue instance or None
        """
        return cls._instance

    @classmethod
    async def set_instance(cls, queue: BaseMessageQueue) -> None:
        """Set singleton instance.

        Args:
            queue: Message queue instance
        """
        cls._instance = queue
