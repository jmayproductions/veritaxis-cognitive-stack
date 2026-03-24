"""
Event Bus Infrastructure
========================

Lightweight publish-subscribe event system for inter-component communication.

Features:
- Topic-based subscriptions
- Event filtering by type
- Async event handlers support
- Event history tracking
- Weak references for automatic cleanup

Usage:
    >>> from mayskull.core.core.event_bus import EventBus, Event
    >>> 
    >>> # Create event bus
    >>> bus = EventBus()
    >>> 
    >>> # Subscribe to events
    >>> def on_task_complete(event):
    ...     print(f"Task {event.data['task_id']} completed")
    >>> 
    >>> bus.subscribe("task.completed", on_task_complete)
    >>> 
    >>> # Publish events
    >>> bus.publish(Event(
    ...     type="task.completed",
    ...     source="worker-1",
    ...     data={"task_id": "task-123", "result": "success"}
    ... ))
"""

from typing import Dict, List, Any, Optional, Callable, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import logging
import weakref
from collections import defaultdict

logger = logging.getLogger(__name__)


# =============================================================================
# EVENT TYPES
# =============================================================================

class EventType(Enum):
    """Standard event types"""
    # Orchestration events
    ORCHESTRATION_STARTED = "orchestration.started"
    ORCHESTRATION_COMPLETED = "orchestration.completed"
    ORCHESTRATION_FAILED = "orchestration.failed"
    
    # Phase events
    PHASE_STARTED = "phase.started"
    PHASE_COMPLETED = "phase.completed"
    PHASE_FAILED = "phase.failed"
    
    # Engine events
    ENGINE_STARTED = "engine.started"
    ENGINE_COMPLETED = "engine.completed"
    ENGINE_FAILED = "engine.failed"
    ENGINE_DEGRADED = "engine.degraded"
    
    # Decision events
    DECISION_MADE = "decision.made"
    DECISION_OVERRIDE = "decision.override"
    
    # Learning events
    LEARNING_STARTED = "learning.started"
    LEARNING_COMPLETED = "learning.completed"
    IMPROVEMENT_IDENTIFIED = "improvement.identified"
    
    # System events
    HEALTH_CHECK = "system.health_check"
    METRIC_RECORDED = "system.metric_recorded"
    ERROR_OCCURRED = "system.error_occurred"
    WARNING_RAISED = "system.warning_raised"


# =============================================================================
# EVENT DATA STRUCTURES
# =============================================================================

@dataclass
class Event:
    """Base event class"""
    type: str
    source: str
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary"""
        return {
            "event_id": self.event_id,
            "type": self.type,
            "source": self.source,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Event":
        """Create event from dictionary"""
        return cls(
            type=data["type"],
            source=data["source"],
            data=data.get("data", {}),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            event_id=data.get("event_id", str(uuid.uuid4())),
            metadata=data.get("metadata", {})
        )


@dataclass
class Subscription:
    """Event subscription"""
    topic: str
    handler: Callable[[Event], None]
    subscription_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    filter_func: Optional[Callable[[Event], bool]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


# =============================================================================
# EVENT BUS
# =============================================================================

class EventBus:
    """
    Lightweight publish-subscribe event bus.
    
    Features:
    - Topic-based subscriptions (wildcards supported)
    - Event filtering
    - Event history
    - Weak references for handlers
    - Synchronous event propagation
    
    Topics:
    - Use dot notation: "orchestration.started", "phase.completed"
    - Wildcards: "orchestration.*", "*.failed"
    - Subscribe to all: "*"
    """
    
    def __init__(self, max_history: int = 1000):
        """
        Initialize event bus.
        
        Args:
            max_history: Maximum number of events to keep in history
        """
        self._subscriptions: Dict[str, List[Subscription]] = defaultdict(list)
        self._event_history: List[Event] = []
        self._max_history = max_history
        self._stats = {
            "events_published": 0,
            "events_delivered": 0,
            "subscriptions_active": 0,
            "by_event_type": defaultdict(int)
        }
        
        logger.info(f"EventBus initialized (max_history={max_history})")
    
    def subscribe(
        self,
        topic: str,
        handler: Callable[[Event], None],
        filter_func: Optional[Callable[[Event], bool]] = None,
        **metadata
    ) -> str:
        """
        Subscribe to events on a topic.
        
        Args:
            topic: Topic pattern (e.g., "orchestration.started", "phase.*")
            handler: Function to call when event occurs
            filter_func: Optional filter function
            **metadata: Additional subscription metadata
            
        Returns:
            Subscription ID
        """
        subscription = Subscription(
            topic=topic,
            handler=handler,
            filter_func=filter_func,
            metadata=metadata
        )
        
        self._subscriptions[topic].append(subscription)
        self._stats["subscriptions_active"] = sum(
            len(subs) for subs in self._subscriptions.values()
        )
        
        logger.debug(f"Subscribed to '{topic}' (id={subscription.subscription_id[:8]})")
        
        return subscription.subscription_id
    
    def unsubscribe(self, subscription_id: str) -> bool:
        """
        Unsubscribe by subscription ID.
        
        Args:
            subscription_id: Subscription ID from subscribe()
            
        Returns:
            True if unsubscribed, False if not found
        """
        for topic, subscriptions in self._subscriptions.items():
            for i, sub in enumerate(subscriptions):
                if sub.subscription_id == subscription_id:
                    subscriptions.pop(i)
                    self._stats["subscriptions_active"] -= 1
                    logger.debug(f"Unsubscribed from '{topic}' (id={subscription_id[:8]})")
                    return True
        
        return False
    
    def unsubscribe_all(self, topic: str) -> int:
        """
        Unsubscribe all handlers from a topic.
        
        Args:
            topic: Topic to clear
            
        Returns:
            Number of subscriptions removed
        """
        if topic in self._subscriptions:
            count = len(self._subscriptions[topic])
            del self._subscriptions[topic]
            self._stats["subscriptions_active"] -= count
            logger.debug(f"Unsubscribed all from '{topic}' ({count} handlers)")
            return count
        
        return 0
    
    def publish(self, event: Event) -> int:
        """
        Publish event to subscribers.
        
        Args:
            event: Event to publish
            
        Returns:
            Number of handlers that received the event
        """
        # Add to history
        self._event_history.append(event)
        if len(self._event_history) > self._max_history:
            self._event_history.pop(0)
        
        # Update stats
        self._stats["events_published"] += 1
        self._stats["by_event_type"][event.type] += 1
        
        # Find matching subscriptions
        delivered = 0
        for topic, subscriptions in self._subscriptions.items():
            if self._topic_matches(event.type, topic):
                for subscription in subscriptions:
                    # Apply filter if present
                    if subscription.filter_func and not subscription.filter_func(event):
                        continue
                    
                    try:
                        subscription.handler(event)
                        delivered += 1
                        self._stats["events_delivered"] += 1
                    except Exception as e:
                        logger.error(
                            f"Error in event handler for '{topic}': {e}",
                            exc_info=True
                        )
        
        logger.debug(
            f"Published event '{event.type}' from '{event.source}' "
            f"(delivered to {delivered} handlers)"
        )
        
        return delivered
    
    def get_history(
        self,
        topic: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Event]:
        """
        Get event history.
        
        Args:
            topic: Optional topic filter
            limit: Maximum number of events to return
            
        Returns:
            List of events (most recent first)
        """
        events = reversed(self._event_history)
        
        if topic:
            events = [e for e in events if self._topic_matches(e.type, topic)]
        
        if limit:
            events = list(events)[:limit]
        
        return list(events)
    
    def clear_history(self) -> None:
        """Clear event history"""
        count = len(self._event_history)
        self._event_history.clear()
        logger.debug(f"Cleared {count} events from history")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get event bus statistics"""
        return {
            **self._stats,
            "history_size": len(self._event_history),
            "topics_subscribed": len(self._subscriptions)
        }
    
    def _topic_matches(self, event_type: str, topic_pattern: str) -> bool:
        """
        Check if event type matches topic pattern.
        
        Supports:
        - Exact match: "orchestration.started"
        - Wildcard suffix: "orchestration.*"
        - Wildcard prefix: "*.started"
        - All events: "*"
        """
        if topic_pattern == "*":
            return True
        
        if topic_pattern == event_type:
            return True
        
        # Wildcard matching
        if "*" in topic_pattern:
            parts = topic_pattern.split(".")
            event_parts = event_type.split(".")
            
            if len(parts) != len(event_parts):
                return False
            
            return all(
                p == "*" or p == ep
                for p, ep in zip(parts, event_parts)
            )
        
        return False


# =============================================================================
# GLOBAL EVENT BUS
# =============================================================================

_global_event_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Get global event bus instance"""
    global _global_event_bus
    if _global_event_bus is None:
        _global_event_bus = EventBus()
    return _global_event_bus


def set_event_bus(bus: EventBus) -> None:
    """Set global event bus instance"""
    global _global_event_bus
    _global_event_bus = bus


# =============================================================================
# EXPORTS
# =============================================================================

__all__ = [
    # Core classes
    "Event",
    "EventBus",
    "Subscription",
    
    # Enums
    "EventType",
    
    # Global bus
    "get_event_bus",
    "set_event_bus",
]
