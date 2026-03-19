"""
EventBus — In-process event system for event-driven agent invocation.

Closes Gap #4 from ARCHITECTURE_REFINEMENTS.md:
"40+ agents list invocation: event_driven with no event bus, schema, or publisher defined."

Architecture:
    Publisher → EventBus.publish(event) → subscribers notified synchronously
                                         → or queued for async dispatch

Events are typed dicts with a required `type` field (the event name) and
an optional `payload` dict. Subscribers register handlers by event type.

Usage:
    from layer_3_agents.event_bus import EventBus, Event

    bus = EventBus()

    @bus.on("reasoning.complete")
    def handle_reasoning(event: Event) -> None:
        print(f"Reasoning done: {event['payload']}")

    bus.publish(Event(type="reasoning.complete", payload={"confidence": 0.87}))

    # Or use the module-level singleton:
    from layer_3_agents.event_bus import get_bus
    bus = get_bus()
"""

from __future__ import annotations

import logging
import threading
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Event types
# ---------------------------------------------------------------------------

# Well-known system event names (non-exhaustive — agents may publish custom types)
class EventTypes:
    """Canonical event type constants to avoid magic strings."""

    # Pipeline lifecycle
    QUERY_RECEIVED         = "query.received"
    PIPELINE_START         = "pipeline.start"
    PIPELINE_COMPLETE      = "pipeline.complete"
    PIPELINE_ERROR         = "pipeline.error"

    # Stage completions
    STAGE_START            = "stage.start"
    STAGE_COMPLETE         = "stage.complete"
    STAGE_ERROR            = "stage.error"

    # Reasoning events
    REASONING_START        = "reasoning.start"
    REASONING_COMPLETE     = "reasoning.complete"
    CONTRADICTION_DETECTED = "reasoning.contradiction_detected"
    BELIEF_UPDATED         = "reasoning.belief_updated"

    # Decision events
    DECISION_MADE          = "decision.made"
    DECISION_CONFLICT      = "decision.conflict"
    DECISION_DEADLOCK      = "decision.deadlock"
    DECISION_ESCALATED     = "decision.escalated"

    # Agent lifecycle
    AGENT_INVOKED          = "agent.invoked"
    AGENT_COMPLETE         = "agent.complete"
    AGENT_ERROR            = "agent.error"

    # Confidence & calibration
    CONFIDENCE_LOW         = "confidence.low"
    CONFIDENCE_CALIBRATED  = "confidence.calibrated"

    # Memory events
    MEMORY_WRITTEN         = "memory.written"
    MEMORY_RETRIEVED       = "memory.retrieved"

    # Security / safety
    SAFETY_VIOLATION       = "safety.violation"
    ADVERSARIAL_DETECTED   = "security.adversarial_detected"
    REALITY_ANCHOR_FAILED  = "reality.anchor_failed"


@dataclass
class Event:
    """
    An event in the Veritaxis event system.

    Attributes:
        type:       Event type string (e.g. "reasoning.complete").
                    Use EventTypes constants to avoid magic strings.
        payload:    Arbitrary data dict. Consumers must validate the shape.
        source:     Agent ID or module name that published the event.
        event_id:   Auto-generated unique identifier.
        timestamp:  Auto-generated ISO 8601 timestamp.
        metadata:   Optional extra context (trace IDs, session info, etc.)
    """
    type: str
    payload: Dict[str, Any] = field(default_factory=dict)
    source: str = "unknown"
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __getitem__(self, key: str) -> Any:
        """Allow dict-style access: event['payload']"""
        return getattr(self, key)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "type": self.type,
            "source": self.source,
            "timestamp": self.timestamp,
            "payload": self.payload,
            "metadata": self.metadata,
        }


# Handler type: a callable that accepts an Event and returns nothing
Handler = Callable[[Event], None]


# ---------------------------------------------------------------------------
# Subscription
# ---------------------------------------------------------------------------

@dataclass
class Subscription:
    """Represents a single event handler registration."""
    event_type: str
    handler: Handler
    subscription_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    subscriber_id: str = "unknown"
    once: bool = False  # If True, auto-unsubscribe after first call
    _call_count: int = field(default=0, repr=False)

    def matches(self, event_type: str) -> bool:
        """
        Check if this subscription matches an event type.
        Supports wildcard suffix: "reasoning.*" matches "reasoning.complete".
        """
        if self.event_type == event_type:
            return True
        if self.event_type.endswith(".*"):
            prefix = self.event_type[:-2]
            return event_type.startswith(prefix + ".")
        if self.event_type == "*":
            return True
        return False


# ---------------------------------------------------------------------------
# EventBus
# ---------------------------------------------------------------------------

class EventBus:
    """
    Thread-safe in-process event bus.

    Supports:
    - Synchronous dispatch (default): handlers called immediately in publisher's thread
    - Event history: last N events stored for replay/debugging
    - Wildcard subscriptions: subscribe to "reasoning.*" to catch all reasoning events
    - Once subscriptions: auto-unsubscribe after first delivery
    - Error isolation: handler exceptions logged but do not propagate to publisher
    """

    def __init__(self, history_size: int = 500):
        self._subscriptions: List[Subscription] = []
        self._history: List[Event] = []
        self._history_size = history_size
        self._lock = threading.RLock()
        self._stats: Dict[str, int] = defaultdict(int)

    # ------------------------------------------------------------------
    # Subscription management
    # ------------------------------------------------------------------

    def subscribe(
        self,
        event_type: str,
        handler: Handler,
        subscriber_id: str = "unknown",
        once: bool = False,
    ) -> str:
        """
        Register a handler for an event type.

        Args:
            event_type:    Event type string or wildcard (e.g. "reasoning.*", "*").
            handler:       Callable(Event) -> None.
            subscriber_id: Human-readable label (agent ID, module name).
            once:          If True, auto-unsubscribe after first delivery.

        Returns:
            subscription_id (use to unsubscribe later)
        """
        sub = Subscription(
            event_type=event_type,
            handler=handler,
            subscriber_id=subscriber_id,
            once=once,
        )
        with self._lock:
            self._subscriptions.append(sub)
        logger.debug(
            "EventBus: %s subscribed to '%s' (sub_id=%s)",
            subscriber_id, event_type, sub.subscription_id,
        )
        return sub.subscription_id

    def unsubscribe(self, subscription_id: str) -> bool:
        """
        Remove a subscription by ID.

        Returns True if found and removed, False if not found.
        """
        with self._lock:
            before = len(self._subscriptions)
            self._subscriptions = [
                s for s in self._subscriptions
                if s.subscription_id != subscription_id
            ]
            return len(self._subscriptions) < before

    def unsubscribe_all(self, subscriber_id: str) -> int:
        """Remove all subscriptions for a given subscriber_id. Returns count removed."""
        with self._lock:
            before = len(self._subscriptions)
            self._subscriptions = [
                s for s in self._subscriptions
                if s.subscriber_id != subscriber_id
            ]
            return before - len(self._subscriptions)

    def on(
        self,
        event_type: str,
        subscriber_id: str = "unknown",
        once: bool = False,
    ) -> Callable[[Handler], Handler]:
        """
        Decorator form of subscribe.

        Usage:
            @bus.on("reasoning.complete", subscriber_id="my_agent")
            def handle(event: Event) -> None:
                ...
        """
        def decorator(func: Handler) -> Handler:
            self.subscribe(event_type, func, subscriber_id=subscriber_id, once=once)
            return func
        return decorator

    # ------------------------------------------------------------------
    # Publishing
    # ------------------------------------------------------------------

    def publish(self, event: Event) -> int:
        """
        Dispatch an event to all matching subscribers synchronously.

        Handler exceptions are caught and logged — they do NOT propagate
        to the publisher. This ensures one bad handler cannot break the pipeline.

        Returns:
            Number of handlers that received the event.
        """
        with self._lock:
            # Store in history
            self._history.append(event)
            if len(self._history) > self._history_size:
                self._history.pop(0)

            # Collect matching subscriptions (snapshot to handle .once removals)
            matching = [s for s in self._subscriptions if s.matches(event.type)]

        delivered = 0
        to_remove: List[str] = []

        for sub in matching:
            try:
                sub.handler(event)
                sub._call_count += 1
                delivered += 1
                if sub.once:
                    to_remove.append(sub.subscription_id)
            except Exception as exc:
                logger.error(
                    "EventBus: handler '%s' raised exception for event '%s': %s",
                    sub.subscriber_id, event.type, exc,
                    exc_info=True,
                )
                self._stats["handler_errors"] += 1

        # Clean up once-subscriptions
        for sid in to_remove:
            self.unsubscribe(sid)

        self._stats[f"published.{event.type}"] = (
            self._stats.get(f"published.{event.type}", 0) + 1
        )
        self._stats["total_published"] = self._stats.get("total_published", 0) + 1

        logger.debug(
            "EventBus: published '%s' from '%s' → %d handlers",
            event.type, event.source, delivered,
        )
        return delivered

    def emit(
        self,
        event_type: str,
        payload: Optional[Dict[str, Any]] = None,
        source: str = "unknown",
        **metadata: Any,
    ) -> int:
        """
        Convenience form of publish — creates Event inline.

        Usage:
            bus.emit("reasoning.complete", payload={"confidence": 0.9}, source="critical_reasoning")
        """
        event = Event(
            type=event_type,
            payload=payload or {},
            source=source,
            metadata=metadata,
        )
        return self.publish(event)

    # ------------------------------------------------------------------
    # History / debugging
    # ------------------------------------------------------------------

    def get_history(
        self,
        event_type: Optional[str] = None,
        source: Optional[str] = None,
        limit: int = 50,
    ) -> List[Event]:
        """
        Return recent events, optionally filtered by type and/or source.

        Args:
            event_type: Filter to events matching this type (supports wildcards).
            source:     Filter to events from this source agent.
            limit:      Maximum number of events to return (most recent first).
        """
        with self._lock:
            history = list(reversed(self._history))

        if event_type:
            dummy_sub = Subscription(event_type=event_type, handler=lambda e: None)
            history = [e for e in history if dummy_sub.matches(e.type)]
        if source:
            history = [e for e in history if e.source == source]

        return history[:limit]

    def stats(self) -> Dict[str, Any]:
        """Return publish/error statistics."""
        return {
            "total_published": self._stats.get("total_published", 0),
            "handler_errors": self._stats.get("handler_errors", 0),
            "subscriptions": len(self._subscriptions),
            "history_size": len(self._history),
        }

    def clear_history(self) -> None:
        """Clear event history."""
        with self._lock:
            self._history.clear()

    def reset(self) -> None:
        """Remove all subscriptions and clear history."""
        with self._lock:
            self._subscriptions.clear()
            self._history.clear()
            self._stats.clear()

    def __repr__(self) -> str:
        return (
            f"EventBus("
            f"subs={len(self._subscriptions)}, "
            f"history={len(self._history)}/{self._history_size})"
        )


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

_default_bus: Optional[EventBus] = None
_bus_lock = threading.Lock()


def get_bus() -> EventBus:
    """Return the module-level default EventBus (created on first call)."""
    global _default_bus
    with _bus_lock:
        if _default_bus is None:
            _default_bus = EventBus()
    return _default_bus


def reset_bus() -> None:
    """Reset the module-level default EventBus (useful in tests)."""
    global _default_bus
    with _bus_lock:
        if _default_bus is not None:
            _default_bus.reset()
        _default_bus = None
