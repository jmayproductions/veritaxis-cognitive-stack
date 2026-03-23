# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Timeline Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import uuid


class TimelineEventType(str, Enum):
    """Types of timeline events."""
    EXECUTION_START = "execution_start"
    EXECUTION_END = "execution_end"
    SNAPSHOT = "snapshot"
    CHECKPOINT = "checkpoint"
    FORK = "fork"
    MERGE = "merge"
    ROLLBACK = "rollback"
    ERROR = "error"


@dataclass
class TimelineEvent:
    """Event in the execution timeline."""
    event_id: str
    event_type: TimelineEventType
    timestamp: datetime
    execution_id: str
    snapshot_hash: Optional[str] = None
    parent_event: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Timeline:
    """Execution timeline."""
    timeline_id: str
    created_at: datetime
    events: List[TimelineEvent] = field(default_factory=list)
    current_head: Optional[str] = None
    branches: Dict[str, str] = field(default_factory=dict)  # branch_name -> event_id


class TimelineEngine:
    """
    Tracks execution history as a timeline.
    
    Enables:
    - Time-travel debugging
    - Execution history
    - Branch and fork tracking
    - Event causality
    """
    
    def __init__(self):
        self._timelines: Dict[str, Timeline] = {}
        self._active_timeline: Optional[str] = None
        self._event_index: Dict[str, TimelineEvent] = {}
    
    def create_timeline(self, name: str = "main") -> Timeline:
        """Create a new timeline."""
        timeline_id = str(uuid.uuid4())
        
        timeline = Timeline(
            timeline_id=timeline_id,
            created_at=datetime.now(),
        )
        
        self._timelines[timeline_id] = timeline
        
        if not self._active_timeline:
            self._active_timeline = timeline_id
        
        return timeline
    
    async def record(
        self,
        event_data: Dict[str, Any],
    ) -> TimelineEvent:
        """Record an event in the timeline."""
        # Ensure we have an active timeline
        if not self._active_timeline:
            self.create_timeline()
        
        timeline = self._timelines[self._active_timeline]
        
        # Determine event type
        if event_data.get("success") is True:
            event_type = TimelineEventType.EXECUTION_END
        elif event_data.get("success") is False:
            event_type = TimelineEventType.ERROR
        elif "snapshot_hash" in event_data:
            event_type = TimelineEventType.SNAPSHOT
        else:
            event_type = TimelineEventType.EXECUTION_START
        
        # Create event
        event = TimelineEvent(
            event_id=str(uuid.uuid4()),
            event_type=event_type,
            timestamp=datetime.now(),
            execution_id=event_data.get("execution_id", ""),
            snapshot_hash=event_data.get("snapshot_hash"),
            parent_event=timeline.current_head,
            data=event_data,
        )
        
        # Add to timeline
        timeline.events.append(event)
        timeline.current_head = event.event_id
        self._event_index[event.event_id] = event
        
        return event
    
    def record_checkpoint(
        self,
        execution_id: str,
        snapshot_hash: str,
        name: Optional[str] = None,
    ) -> TimelineEvent:
        """Record a checkpoint event."""
        if not self._active_timeline:
            self.create_timeline()
        
        timeline = self._timelines[self._active_timeline]
        
        event = TimelineEvent(
            event_id=str(uuid.uuid4()),
            event_type=TimelineEventType.CHECKPOINT,
            timestamp=datetime.now(),
            execution_id=execution_id,
            snapshot_hash=snapshot_hash,
            parent_event=timeline.current_head,
            data={"checkpoint_name": name or f"checkpoint_{len(timeline.events)}"},
        )
        
        timeline.events.append(event)
        timeline.current_head = event.event_id
        self._event_index[event.event_id] = event
        
        return event
    
    def fork(
        self,
        branch_name: str,
        from_event: Optional[str] = None,
    ) -> Timeline:
        """Fork timeline at a specific point."""
        if not self._active_timeline:
            raise RuntimeError("No active timeline")
        
        source = self._timelines[self._active_timeline]
        
        # Determine fork point
        fork_point = from_event or source.current_head
        
        # Create new timeline
        new_timeline = Timeline(
            timeline_id=str(uuid.uuid4()),
            created_at=datetime.now(),
            current_head=fork_point,
        )
        
        # Copy events up to fork point
        for event in source.events:
            new_timeline.events.append(event)
            if event.event_id == fork_point:
                break
        
        # Record fork event
        fork_event = TimelineEvent(
            event_id=str(uuid.uuid4()),
            event_type=TimelineEventType.FORK,
            timestamp=datetime.now(),
            execution_id="",
            parent_event=fork_point,
            data={"source_timeline": source.timeline_id, "branch_name": branch_name},
        )
        new_timeline.events.append(fork_event)
        new_timeline.current_head = fork_event.event_id
        
        # Store branch reference
        source.branches[branch_name] = new_timeline.timeline_id
        
        self._timelines[new_timeline.timeline_id] = new_timeline
        
        return new_timeline
    
    def switch_timeline(self, timeline_id: str) -> bool:
        """Switch to a different timeline."""
        if timeline_id in self._timelines:
            self._active_timeline = timeline_id
            return True
        return False
    
    def get_event(self, event_id: str) -> Optional[TimelineEvent]:
        """Get an event by ID."""
        return self._event_index.get(event_id)
    
    def get_events_since(
        self,
        event_id: str,
        limit: int = 100,
    ) -> List[TimelineEvent]:
        """Get events since a specific event."""
        if not self._active_timeline:
            return []
        
        timeline = self._timelines[self._active_timeline]
        events = []
        found = False
        
        for event in timeline.events:
            if event.event_id == event_id:
                found = True
                continue
            if found:
                events.append(event)
                if len(events) >= limit:
                    break
        
        return events
    
    def get_event_chain(
        self,
        event_id: str,
        depth: int = 50,
    ) -> List[TimelineEvent]:
        """Get chain of events leading to an event."""
        chain = []
        current_id = event_id
        
        while current_id and len(chain) < depth:
            event = self._event_index.get(current_id)
            if not event:
                break
            chain.append(event)
            current_id = event.parent_event
        
        chain.reverse()
        return chain
    
    def get_active_timeline(self) -> Optional[Timeline]:
        """Get the active timeline."""
        if self._active_timeline:
            return self._timelines.get(self._active_timeline)
        return None
    
    def get_timeline(self, timeline_id: str) -> Optional[Timeline]:
        """Get a timeline by ID."""
        return self._timelines.get(timeline_id)
    
    def list_timelines(self) -> List[Timeline]:
        """List all timelines."""
        return list(self._timelines.values())
    
    def get_stats(self) -> Dict[str, Any]:
        """Get timeline statistics."""
        total_events = sum(len(t.events) for t in self._timelines.values())
        
        return {
            "total_timelines": len(self._timelines),
            "total_events": total_events,
            "active_timeline": self._active_timeline,
        }
