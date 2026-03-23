"""
Core Temporal Reasoning
========================

Central temporal event and relationship management.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import uuid


class EventType(Enum):
    """Types of temporal events"""
    INSTANT = "instant"  # Point event
    DURATION = "duration"  # Interval event
    RECURRING = "recurring"  # Repeating event
    STATE_CHANGE = "state_change"  # Transition event
    PROCESS = "process"  # Ongoing process
    ACTION = "action"  # Discrete action


class TemporalRelation(Enum):
    """Temporal relationships between events"""
    BEFORE = "before"  # A before B
    AFTER = "after"  # A after B
    DURING = "during"  # A during B
    OVERLAPS = "overlaps"  # A overlaps B
    MEETS = "meets"  # A meets B
    STARTS = "starts"  # A starts B
    FINISHES = "finishes"  # A finishes B
    EQUALS = "equals"  # A equals B
    CONCURRENT = "concurrent"  # A concurrent with B


@dataclass
class TimePoint:
    """Point in time"""
    timestamp: datetime
    
    # Precision
    precision: str = "second"  # second, minute, hour, day, etc.
    
    # Uncertainty
    uncertainty: Optional[timedelta] = None
    
    # Reference
    is_absolute: bool = True  # Absolute vs relative time
    reference_point: Optional[str] = None
    
    def __lt__(self, other: 'TimePoint') -> bool:
        return self.timestamp < other.timestamp
    
    def __le__(self, other: 'TimePoint') -> bool:
        return self.timestamp <= other.timestamp
    
    def __eq__(self, other: 'TimePoint') -> bool:
        return self.timestamp == other.timestamp
    
    def __str__(self) -> str:
        return self.timestamp.isoformat()


@dataclass
class TimeInterval:
    """Interval in time"""
    start: TimePoint
    end: TimePoint
    
    # Properties
    is_closed_start: bool = True  # [start or (start
    is_closed_end: bool = True  # end] or end)
    
    def duration(self) -> timedelta:
        """Get duration of interval"""
        return self.end.timestamp - self.start.timestamp
    
    def contains(self, point: TimePoint) -> bool:
        """Check if point is in interval"""
        if self.is_closed_start:
            start_ok = point.timestamp >= self.start.timestamp
        else:
            start_ok = point.timestamp > self.start.timestamp
        
        if self.is_closed_end:
            end_ok = point.timestamp <= self.end.timestamp
        else:
            end_ok = point.timestamp < self.end.timestamp
        
        return start_ok and end_ok
    
    def overlaps_with(self, other: 'TimeInterval') -> bool:
        """Check if intervals overlap"""
        return (
            self.start.timestamp <= other.end.timestamp and
            self.end.timestamp >= other.start.timestamp
        )
    
    def __str__(self) -> str:
        start_bracket = '[' if self.is_closed_start else '('
        end_bracket = ']' if self.is_closed_end else ')'
        return f"{start_bracket}{self.start}, {self.end}{end_bracket}"


@dataclass
class TemporalEvent:
    """Temporal event"""
    event_id: str
    name: str
    event_type: EventType
    
    # Time
    time_point: Optional[TimePoint] = None  # For instant events
    time_interval: Optional[TimeInterval] = None  # For duration events
    
    # Recurrence
    recurrence_pattern: Optional[str] = None  # For recurring events
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # State
    state_before: Optional[str] = None  # For state changes
    state_after: Optional[str] = None
    
    # Metadata
    description: str = ""
    confidence: float = 1.0
    source: str = "system"
    created_at: datetime = field(default_factory=datetime.now)
    
    def start_time(self) -> Optional[TimePoint]:
        """Get start time of event"""
        if self.time_point:
            return self.time_point
        elif self.time_interval:
            return self.time_interval.start
        return None
    
    def end_time(self) -> Optional[TimePoint]:
        """Get end time of event"""
        if self.time_point:
            return self.time_point
        elif self.time_interval:
            return self.time_interval.end
        return None


@dataclass
class TemporalConstraint:
    """Constraint on temporal relationships"""
    constraint_id: str
    event1: str  # Event ID
    event2: str  # Event ID
    relation: TemporalRelation
    
    # Bounds (for quantitative constraints)
    min_separation: Optional[timedelta] = None
    max_separation: Optional[timedelta] = None
    
    # Strength
    is_hard: bool = True  # Hard vs soft constraint
    weight: float = 1.0  # For soft constraints
    
    # Metadata
    description: str = ""
    source: str = "inferred"


class TemporalReasoningModule:
    """
    Temporal Reasoning Module
    
    Capabilities:
    - Temporal event management
    - Allen's interval algebra
    - Event sequencing
    - Timeline construction
    - Temporal logic
    - Duration analysis
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        # Events
        self.events: Dict[str, TemporalEvent] = {}
        
        # Constraints
        self.constraints: List[TemporalConstraint] = []
        
        # Relationships
        self.relationships: Dict[Tuple[str, str], TemporalRelation] = {}
        
        # Statistics
        self.stats = {
            'total_events': 0,
            'by_type': {},
            'total_constraints': 0,
            'total_relationships': 0
        }
    
    def add_event(self, event: TemporalEvent):
        """Add temporal event"""
        self.events[event.event_id] = event
        self._update_stats()
    
    def create_instant_event(
        self,
        name: str,
        timestamp: datetime,
        properties: Optional[Dict[str, Any]] = None
    ) -> TemporalEvent:
        """Create instant event"""
        event_id = f"EVT-{uuid.uuid4().hex[:8]}"
        
        event = TemporalEvent(
            event_id=event_id,
            name=name,
            event_type=EventType.INSTANT,
            time_point=TimePoint(timestamp=timestamp),
            properties=properties or {}
        )
        
        self.add_event(event)
        return event
    
    def create_duration_event(
        self,
        name: str,
        start: datetime,
        end: datetime,
        properties: Optional[Dict[str, Any]] = None
    ) -> TemporalEvent:
        """Create duration event"""
        event_id = f"EVT-{uuid.uuid4().hex[:8]}"
        
        event = TemporalEvent(
            event_id=event_id,
            name=name,
            event_type=EventType.DURATION,
            time_interval=TimeInterval(
                start=TimePoint(timestamp=start),
                end=TimePoint(timestamp=end)
            ),
            properties=properties or {}
        )
        
        self.add_event(event)
        return event
    
    def add_temporal_relation(
        self,
        event1_id: str,
        event2_id: str,
        relation: TemporalRelation
    ):
        """Add temporal relationship between events"""
        if event1_id not in self.events or event2_id not in self.events:
            return False
        
        self.relationships[(event1_id, event2_id)] = relation
        self._update_stats()
        
        return True
    
    def infer_relation(
        self,
        event1_id: str,
        event2_id: str
    ) -> Optional[TemporalRelation]:
        """Infer temporal relation from timestamps"""
        if event1_id not in self.events or event2_id not in self.events:
            return None
        
        event1 = self.events[event1_id]
        event2 = self.events[event2_id]
        
        start1 = event1.start_time()
        end1 = event1.end_time()
        start2 = event2.start_time()
        end2 = event2.end_time()
        
        if not all([start1, end1, start2, end2]):
            return None
        
        # Infer based on Allen's algebra
        if end1.timestamp < start2.timestamp:
            return TemporalRelation.BEFORE
        elif start1.timestamp > end2.timestamp:
            return TemporalRelation.AFTER
        elif start1.timestamp == start2.timestamp and end1.timestamp == end2.timestamp:
            return TemporalRelation.EQUALS
        elif start1.timestamp >= start2.timestamp and end1.timestamp <= end2.timestamp:
            return TemporalRelation.DURING
        elif start1.timestamp < start2.timestamp and end1.timestamp > end2.timestamp:
            return TemporalRelation.OVERLAPS
        elif end1.timestamp == start2.timestamp:
            return TemporalRelation.MEETS
        else:
            return TemporalRelation.CONCURRENT
    
    def add_constraint(
        self,
        event1_id: str,
        event2_id: str,
        relation: TemporalRelation,
        min_sep: Optional[timedelta] = None,
        max_sep: Optional[timedelta] = None
    ) -> TemporalConstraint:
        """Add temporal constraint"""
        constraint_id = f"CONST-{uuid.uuid4().hex[:8]}"
        
        constraint = TemporalConstraint(
            constraint_id=constraint_id,
            event1=event1_id,
            event2=event2_id,
            relation=relation,
            min_separation=min_sep,
            max_separation=max_sep
        )
        
        self.constraints.append(constraint)
        self._update_stats()
        
        return constraint
    
    def check_consistency(self) -> Dict[str, Any]:
        """
        Check temporal consistency
        
        Verify that all constraints can be satisfied
        """
        # Simple consistency check
        violations = []
        
        for constraint in self.constraints:
            event1_id = constraint.event1
            event2_id = constraint.event2
            
            # Infer actual relation
            actual_relation = self.infer_relation(event1_id, event2_id)
            
            # Check if matches constraint
            if actual_relation and actual_relation != constraint.relation:
                violations.append({
                    'constraint': constraint.constraint_id,
                    'expected': constraint.relation.value,
                    'actual': actual_relation.value,
                    'events': (event1_id, event2_id)
                })
        
        return {
            'consistent': len(violations) == 0,
            'violations': violations,
            'num_constraints': len(self.constraints),
            'num_violations': len(violations)
        }
    
    def get_events_in_range(
        self,
        start: datetime,
        end: datetime
    ) -> List[TemporalEvent]:
        """Get events within time range"""
        results = []
        
        for event in self.events.values():
            event_start = event.start_time()
            event_end = event.end_time()
            
            if not event_start or not event_end:
                continue
            
            # Check overlap
            if event_start.timestamp <= end and event_end.timestamp >= start:
                results.append(event)
        
        # Sort by start time
        results.sort(key=lambda e: e.start_time().timestamp)
        
        return results
    
    def get_concurrent_events(
        self,
        event_id: str
    ) -> List[TemporalEvent]:
        """Get events concurrent with given event"""
        if event_id not in self.events:
            return []
        
        target = self.events[event_id]
        target_start = target.start_time()
        target_end = target.end_time()
        
        if not target_start or not target_end:
            return []
        
        concurrent = []
        
        for other_id, other in self.events.items():
            if other_id == event_id:
                continue
            
            other_start = other.start_time()
            other_end = other.end_time()
            
            if not other_start or not other_end:
                continue
            
            # Check overlap
            if (other_start.timestamp <= target_end.timestamp and
                other_end.timestamp >= target_start.timestamp):
                concurrent.append(other)
        
        return concurrent
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get temporal reasoning statistics"""
        return self.stats.copy()
    
    def _update_stats(self):
        """Update internal statistics"""
        self.stats['total_events'] = len(self.events)
        
        # By type
        by_type = {}
        for event in self.events.values():
            etype = event.event_type.value
            by_type[etype] = by_type.get(etype, 0) + 1
        self.stats['by_type'] = by_type
        
        self.stats['total_constraints'] = len(self.constraints)
        self.stats['total_relationships'] = len(self.relationships)
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive temporal report"""
        # Find earliest and latest events
        events_with_time = [
            e for e in self.events.values()
            if e.start_time() is not None
        ]
        
        if events_with_time:
            earliest = min(events_with_time, key=lambda e: e.start_time().timestamp)
            latest = max(events_with_time, key=lambda e: e.end_time().timestamp)
            
            time_span = latest.end_time().timestamp - earliest.start_time().timestamp
        else:
            earliest = None
            latest = None
            time_span = timedelta(0)
        
        consistency = self.check_consistency()
        
        return {
            'total_events': len(self.events),
            'by_type': self.stats['by_type'],
            'total_constraints': len(self.constraints),
            'total_relationships': len(self.relationships),
            'earliest_event': earliest.name if earliest else None,
            'latest_event': latest.name if latest else None,
            'time_span': str(time_span),
            'is_consistent': consistency['consistent'],
            'num_violations': consistency['num_violations']
        }
