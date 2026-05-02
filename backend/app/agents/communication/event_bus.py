"""Event bus for agent communication."""

import logging
import asyncio
from typing import Dict, List, Callable, Optional, Any
from collections import defaultdict

from app.agents.communication.protocol import AgentMessage, MessageType

logger = logging.getLogger(__name__)


class EventBus:
    """Event bus for agent communication.

    Handles message routing, event subscriptions, and broadcast
    communication between agents.
    """

    def __init__(self):
        """Initialize the event bus."""
        self.subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self.message_queue: asyncio.Queue = asyncio.Queue()
        self.message_history: List[AgentMessage] = []
        self.max_history_size = 1000

        logger.info("EventBus initialized")

    def subscribe(
        self, event_type: str, callback: Callable
    ) -> None:
        """Subscribe to an event type.

        Args:
            event_type: Type of event to subscribe to
            callback: Callback function to call when event occurs
        """
        self.subscribers[event_type].append(callback)
        logger.debug(f"Subscribed to event type: {event_type}")

    def unsubscribe(
        self, event_type: str, callback: Callable
    ) -> None:
        """Unsubscribe from an event type.

        Args:
            event_type: Type of event to unsubscribe from
            callback: Callback function to remove
        """
        if event_type in self.subscribers:
            self.subscribers[event_type].remove(callback)
            logger.debug(f"Unsubscribed from event type: {event_type}")

    async def publish(self, message: AgentMessage) -> None:
        """Publish a message to the event bus.

        Args:
            message: Message to publish
        """
        # Add to history
        self.message_history.append(message)
        if len(self.message_history) > self.max_history_size:
            self.message_history.pop(0)

        # Add to queue
        await self.message_queue.put(message)

        # Call subscribers
        event_type = message.message_type.value
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(message)
                    else:
                        callback(message)
                except Exception as e:
                    logger.error(f"Error in event callback: {e}")

        # Also call goal-specific subscribers
        goal_event_type = f"goal:{message.goal_id}:{event_type}"
        if goal_event_type in self.subscribers:
            for callback in self.subscribers[goal_event_type]:
                try:
                    if asyncio.iscoroutinefunction(callback):
                        await callback(message)
                    else:
                        callback(message)
                except Exception as e:
                    logger.error(f"Error in goal event callback: {e}")

        logger.debug(
            f"Published message {message.message_id} "
            f"({message.message_type.value})"
        )

    async def get_message(self, timeout: Optional[float] = None) -> Optional[AgentMessage]:
        """Get next message from queue.

        Args:
            timeout: Timeout in seconds

        Returns:
            Message or None if timeout
        """
        try:
            if timeout:
                message = await asyncio.wait_for(
                    self.message_queue.get(), timeout=timeout
                )
            else:
                message = await self.message_queue.get()
            return message
        except asyncio.TimeoutError:
            return None

    def get_message_history(
        self, goal_id: Optional[str] = None, limit: int = 100
    ) -> List[AgentMessage]:
        """Get message history.

        Args:
            goal_id: Optional goal ID to filter by
            limit: Maximum number of messages to return

        Returns:
            List of messages
        """
        if goal_id:
            messages = [m for m in self.message_history if m.goal_id == goal_id]
        else:
            messages = self.message_history

        return messages[-limit:]

    def get_event_bus_status(self) -> Dict[str, Any]:
        """Get event bus status.

        Returns:
            Status dictionary
        """
        return {
            "message_queue_size": self.message_queue.qsize(),
            "message_history_size": len(self.message_history),
            "subscriber_count": sum(len(v) for v in self.subscribers.values()),
            "event_types": list(self.subscribers.keys()),
        }
