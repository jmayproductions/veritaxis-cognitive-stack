# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Execution Event
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import uuid
import asyncio


class EventType(str, Enum):
    """Execution event types."""
    EXECUTION_STARTED = "execution_started"
    EXECUTION_COMPLETED = "execution_completed"
    EXECUTION_FAILED = "execution_failed"
    STEP_STARTED = "step_started"
    STEP_COMPLETED = "step_completed"
    STEP_FAILED = "step_failed"
    CHECKPOINT_CREATED = "checkpoint_created"
    SNAPSHOT_CAPTURED = "snapshot_captured"
    ROLLBACK_INITIATED = "rollback_initiated"
    ROLLBACK_COMPLETED = "rollback_completed"
    STATE_CHANGED = "state_changed"
    ERROR_OCCURRED = "error_occurred"
    WARNING_RAISED = "warning_raised"


@dataclass
class ExecutionEvent:
    """Execution event."""
    event_id: str
    event_type: EventType
    timestamp: datetime
    execution_id: str
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    source: str = "system"


class EventBus:
    """
    Event bus for execution events.
    
    Provides:
    - Publish/subscribe
    - Event history
    - Async handlers
    - Event filtering
    """
    
    def __init__(self):
        self._handlers: Dict[EventType, List[Callable]] = {}
        self._global_handlers: List[Callable] = []
        self._history: List[ExecutionEvent] = []
        self._max_history = 1000
    
    def subscribe(
        self,
        event_type: EventType,
        handler: Callable[[ExecutionEvent], None],
    ) -> None:
        """Subscribe to an event type."""
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)
    
    def subscribe_all(
        self,
        handler: Callable[[ExecutionEvent], None],
    ) -> None:
        """Subscribe to all events."""
        self._global_handlers.append(handler)
    
    def unsubscribe(
        self,
        event_type: EventType,
        handler: Callable[[ExecutionEvent], None],
    ) -> bool:
        """Unsubscribe from an event type."""
        if event_type in self._handlers:
            try:
                self._handlers[event_type].remove(handler)
                return True
            except ValueError:
                pass
        return False
    
    async def publish(
        self,
        event_type: EventType,
        execution_id: str,
        data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        source: str = "system",
    ) -> ExecutionEvent:
        """Publish an event."""
        event = ExecutionEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            timestamp=datetime.now(),
            execution_id=execution_id,
            data=data or {},
            metadata=metadata or {},
            source=source,
        )
        
        # Add to history
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]
        
        # Call type-specific handlers
        handlers = self._handlers.get(event_type, [])
        for handler in handlers:
            await self._call_handler(handler, event)
        
        # Call global handlers
        for handler in self._global_handlers:
            await self._call_handler(handler, event)
        
        return event
    
    async def _call_handler(
        self,
        handler: Callable,
        event: ExecutionEvent,
    ) -> None:
        """Call a handler, handling both sync and async."""
        try:
            result = handler(event)
            if asyncio.iscoroutine(result):
                await result
        except Exception:
            pass  # Don't let handler errors break event flow
    
    def publish_sync(
        self,
        event_type: EventType,
        execution_id: str,
        data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        source: str = "system",
    ) -> ExecutionEvent:
        """Publish an event synchronously (no async handlers called)."""
        event = ExecutionEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            timestamp=datetime.now(),
            execution_id=execution_id,
            data=data or {},
            metadata=metadata or {},
            source=source,
        )
        
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history = self._history[-self._max_history:]
        
        return event
    
    def get_history(
        self,
        event_type: Optional[EventType] = None,
        execution_id: Optional[str] = None,
        limit: int = 100,
    ) -> List[ExecutionEvent]:
        """Get event history with optional filters."""
        events = self._history
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        if execution_id:
            events = [e for e in events if e.execution_id == execution_id]
        
        return events[-limit:]
    
    def get_events_since(
        self,
        timestamp: datetime,
        event_type: Optional[EventType] = None,
    ) -> List[ExecutionEvent]:
        """Get events since a timestamp."""
        events = [e for e in self._history if e.timestamp >= timestamp]
        
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        return events
    
    def get_latest(
        self,
        event_type: Optional[EventType] = None,
    ) -> Optional[ExecutionEvent]:
        """Get latest event."""
        if event_type:
            matching = [e for e in self._history if e.event_type == event_type]
            return matching[-1] if matching else None
        return self._history[-1] if self._history else None
    
    def clear_history(self) -> None:
        """Clear event history."""
        self._history.clear()
    
    def set_max_history(self, max_size: int) -> None:
        """Set maximum history size."""
        self._max_history = max_size
    
    def get_stats(self) -> Dict[str, Any]:
        """Get event bus statistics."""
        type_counts = {}
        for event in self._history:
            t = event.event_type.value
            type_counts[t] = type_counts.get(t, 0) + 1
        
        return {
            "total_events": len(self._history),
            "type_counts": type_counts,
            "handlers_count": sum(len(h) for h in self._handlers.values()),
            "global_handlers": len(self._global_handlers),
        }
