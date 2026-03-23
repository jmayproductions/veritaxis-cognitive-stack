"""
Timeline Management
===================

Build and manage event timelines with partial/total orderings.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import heapq


@dataclass
class TimelineEvent:
    """Event in timeline"""
    event_id: str
    name: str
    timestamp: datetime
    
    # Event details
    event_type: str = "generic"
    description: str = ""
    
    # Properties
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Relationships
    caused_by: List[str] = field(default_factory=list)  # Event IDs
    enables: List[str] = field(default_factory=list)  # Event IDs
    
    # Metadata
    confidence: float = 1.0
    source: str = "user"
    
    def __lt__(self, other: 'TimelineEvent') -> bool:
        """Compare by timestamp"""
        return self.timestamp < other.timestamp
    
    def __eq__(self, other: 'TimelineEvent') -> bool:
        return self.timestamp == other.timestamp


class EventOrdering(Enum):
    """Types of event ordering"""
    TOTAL = "total"  # Complete ordering (all events comparable)
    PARTIAL = "partial"  # Partial ordering (some incomparable)
    WEAK = "weak"  # Allows ties (simultaneous events)


@dataclass
class PartialOrder:
    """
    Partial order over events
    
    Represents precedence constraints
    """
    # Precedence relations: event1 < event2
    precedences: Set[Tuple[str, str]] = field(default_factory=set)
    
    # Events
    events: Set[str] = field(default_factory=set)
    
    def add_event(self, event_id: str):
        """Add event to order"""
        self.events.add(event_id)
    
    def add_precedence(self, before: str, after: str):
        """Add precedence: before < after"""
        if before not in self.events:
            self.add_event(before)
        if after not in self.events:
            self.add_event(after)
        
        self.precedences.add((before, after))
    
    def is_before(self, event1: str, event2: str) -> bool:
        """Check if event1 < event2"""
        return (event1, event2) in self._transitive_closure()
    
    def is_comparable(self, event1: str, event2: str) -> bool:
        """Check if events are comparable"""
        closure = self._transitive_closure()
        return (
            (event1, event2) in closure or
            (event2, event1) in closure
        )
    
    def _transitive_closure(self) -> Set[Tuple[str, str]]:
        """Compute transitive closure of precedences"""
        closure = set(self.precedences)
        
        # Floyd-Warshall-like algorithm
        changed = True
        while changed:
            changed = False
            new_pairs = set()
            
            for e1, e2 in closure:
                for e2_prime, e3 in closure:
                    if e2 == e2_prime and (e1, e3) not in closure:
                        new_pairs.add((e1, e3))
                        changed = True
            
            closure.update(new_pairs)
        
        return closure
    
    def get_minimal_elements(self) -> Set[str]:
        """Get events with no predecessors"""
        has_predecessor = {after for _, after in self.precedences}
        return self.events - has_predecessor
    
    def get_maximal_elements(self) -> Set[str]:
        """Get events with no successors"""
        has_successor = {before for before, _ in self.precedences}
        return self.events - has_successor


class TotalOrder:
    """
    Total order over events
    
    All events are comparable
    """
    
    def __init__(self):
        self.events: List[str] = []  # Ordered list
    
    def add_event(self, event_id: str, position: Optional[int] = None):
        """Add event at position (or end)"""
        if position is None:
            self.events.append(event_id)
        else:
            self.events.insert(position, event_id)
    
    def get_position(self, event_id: str) -> int:
        """Get position of event"""
        return self.events.index(event_id)
    
    def is_before(self, event1: str, event2: str) -> bool:
        """Check if event1 < event2"""
        try:
            pos1 = self.get_position(event1)
            pos2 = self.get_position(event2)
            return pos1 < pos2
        except ValueError:
            return False
    
    def get_between(self, event1: str, event2: str) -> List[str]:
        """Get events between event1 and event2"""
        try:
            pos1 = self.get_position(event1)
            pos2 = self.get_position(event2)
            
            start = min(pos1, pos2) + 1
            end = max(pos1, pos2)
            
            return self.events[start:end]
        except ValueError:
            return []


class TimelineBuilder:
    """
    Build timeline from events
    
    Supports different ordering types
    """
    
    def __init__(self, ordering: EventOrdering = EventOrdering.TOTAL):
        self.ordering = ordering
        
        # Storage
        self.events: Dict[str, TimelineEvent] = {}
        
        # Ordering structures
        self.total_order: Optional[TotalOrder] = None
        self.partial_order: Optional[PartialOrder] = None
        
        if ordering == EventOrdering.TOTAL:
            self.total_order = TotalOrder()
        else:
            self.partial_order = PartialOrder()
    
    def add_event(self, event: TimelineEvent):
        """Add event to timeline"""
        self.events[event.event_id] = event
        
        if self.ordering == EventOrdering.TOTAL:
            # Find position by timestamp
            position = self._find_insert_position(event)
            self.total_order.add_event(event.event_id, position)
        else:
            # Add to partial order
            self.partial_order.add_event(event.event_id)
            
            # Add precedences from causal relationships
            for cause in event.caused_by:
                if cause in self.events:
                    self.partial_order.add_precedence(cause, event.event_id)
    
    def _find_insert_position(self, event: TimelineEvent) -> int:
        """Find insertion position for event"""
        # Binary search by timestamp
        for i, event_id in enumerate(self.total_order.events):
            other = self.events[event_id]
            if event.timestamp < other.timestamp:
                return i
        
        return len(self.total_order.events)
    
    def add_precedence(self, before: str, after: str):
        """Add precedence constraint"""
        if self.ordering != EventOrdering.TOTAL:
            self.partial_order.add_precedence(before, after)
    
    def get_ordered_events(self) -> List[TimelineEvent]:
        """Get events in order"""
        if self.ordering == EventOrdering.TOTAL:
            return [
                self.events[event_id]
                for event_id in self.total_order.events
            ]
        else:
            # Topological sort
            return self._topological_sort()
    
    def _topological_sort(self) -> List[TimelineEvent]:
        """Topological sort of partial order"""
        # Kahn's algorithm
        in_degree = {event_id: 0 for event_id in self.partial_order.events}
        
        for before, after in self.partial_order.precedences:
            in_degree[after] += 1
        
        # Queue of events with no predecessors
        queue = [
            event_id for event_id, degree in in_degree.items()
            if degree == 0
        ]
        
        result = []
        
        while queue:
            # Get event with no predecessors
            event_id = queue.pop(0)
            result.append(self.events[event_id])
            
            # Remove edges
            for before, after in self.partial_order.precedences:
                if before == event_id:
                    in_degree[after] -= 1
                    if in_degree[after] == 0:
                        queue.append(after)
        
        return result
    
    def to_timeline(self) -> 'Timeline':
        """Convert to Timeline object"""
        timeline = Timeline(f"timeline_{id(self)}")
        
        for event in self.get_ordered_events():
            timeline.add_event(event)
        
        return timeline


class Timeline:
    """
    Timeline of events
    
    Main timeline management class
    """
    
    def __init__(self, timeline_id: str):
        self.timeline_id = timeline_id
        
        # Events
        self.events: Dict[str, TimelineEvent] = {}
        
        # Ordering
        self.order = TotalOrder()
        
        # Time range
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        
        # Statistics
        self.stats = {
            'total_events': 0,
            'event_types': {},
            'time_span': None
        }
    
    def add_event(self, event: TimelineEvent):
        """Add event to timeline"""
        self.events[event.event_id] = event
        
        # Find position
        position = None
        for i, event_id in enumerate(self.order.events):
            if event.timestamp < self.events[event_id].timestamp:
                position = i
                break
        
        self.order.add_event(event.event_id, position)
        
        # Update time range
        if self.start_time is None or event.timestamp < self.start_time:
            self.start_time = event.timestamp
        
        if self.end_time is None or event.timestamp > self.end_time:
            self.end_time = event.timestamp
        
        # Update statistics
        self._update_stats()
    
    def get_events_in_range(
        self,
        start: datetime,
        end: datetime
    ) -> List[TimelineEvent]:
        """Get events in time range"""
        result = []
        
        for event_id in self.order.events:
            event = self.events[event_id]
            
            if start <= event.timestamp <= end:
                result.append(event)
            elif event.timestamp > end:
                break  # Ordered, so can stop
        
        return result
    
    def get_events_around(
        self,
        event_id: str,
        before: int = 5,
        after: int = 5
    ) -> Dict[str, List[TimelineEvent]]:
        """Get events before and after given event"""
        try:
            position = self.order.get_position(event_id)
            
            start = max(0, position - before)
            end = min(len(self.order.events), position + after + 1)
            
            before_events = [
                self.events[self.order.events[i]]
                for i in range(start, position)
            ]
            
            after_events = [
                self.events[self.order.events[i]]
                for i in range(position + 1, end)
            ]
            
            return {
                'before': before_events,
                'event': self.events[event_id],
                'after': after_events
            }
        except ValueError:
            return {'before': [], 'event': None, 'after': []}
    
    def find_events(
        self,
        event_type: Optional[str] = None,
        name_pattern: Optional[str] = None,
        min_confidence: float = 0.0
    ) -> List[TimelineEvent]:
        """Find events matching criteria"""
        results = []
        
        for event in self.events.values():
            # Type filter
            if event_type and event.event_type != event_type:
                continue
            
            # Name filter
            if name_pattern and name_pattern not in event.name:
                continue
            
            # Confidence filter
            if event.confidence < min_confidence:
                continue
            
            results.append(event)
        
        # Sort by timestamp
        results.sort(key=lambda e: e.timestamp)
        
        return results
    
    def get_causal_chain(
        self,
        event_id: str,
        direction: str = "backward"
    ) -> List[TimelineEvent]:
        """
        Get causal chain
        
        Args:
            direction: "backward" (causes) or "forward" (effects)
        """
        if event_id not in self.events:
            return []
        
        chain = []
        visited = set()
        queue = [event_id]
        
        while queue:
            current = queue.pop(0)
            
            if current in visited:
                continue
            
            visited.add(current)
            
            if current in self.events:
                chain.append(self.events[current])
                
                # Get related events
                if direction == "backward":
                    related = self.events[current].caused_by
                else:
                    related = self.events[current].enables
                
                queue.extend(related)
        
        # Sort by timestamp
        chain.sort(key=lambda e: e.timestamp)
        
        return chain
    
    def _update_stats(self):
        """Update statistics"""
        self.stats['total_events'] = len(self.events)
        
        # Count by type
        type_counts = {}
        for event in self.events.values():
            type_counts[event.event_type] = (
                type_counts.get(event.event_type, 0) + 1
            )
        
        self.stats['event_types'] = type_counts
        
        # Time span
        if self.start_time and self.end_time:
            self.stats['time_span'] = (
                self.end_time - self.start_time
            ).total_seconds()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get timeline statistics"""
        return {
            **self.stats,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None
        }
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate timeline report"""
        # Get first and last events
        first = (
            self.events[self.order.events[0]]
            if self.order.events else None
        )
        
        last = (
            self.events[self.order.events[-1]]
            if self.order.events else None
        )
        
        return {
            'timeline_id': self.timeline_id,
            'total_events': self.stats['total_events'],
            'time_span_seconds': self.stats.get('time_span'),
            'event_types': self.stats['event_types'],
            'first_event': {
                'event_id': first.event_id,
                'name': first.name,
                'timestamp': first.timestamp.isoformat()
            } if first else None,
            'last_event': {
                'event_id': last.event_id,
                'name': last.name,
                'timestamp': last.timestamp.isoformat()
            } if last else None
        }
