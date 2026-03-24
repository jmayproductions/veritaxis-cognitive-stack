#!/usr/bin/env python3
"""
MemoryCore - Episodic Memory
============================

Timeline-ordered, event-based memory with contextual retrieval.
"""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import bisect

from .schemas import (
    MemoryEntry,
    MemoryMetadata,
    MemoryType,
    MemoryScope,
    EpisodicEvent,
    MemoryQuery,
    MemoryQueryResult,
)


class EpisodicMemory:
    """
    Episodic memory implementation.
    
    Features:
    - Event-based storage
    - Timeline ordering
    - Contextual associations
    - Event chains/sequences
    - Temporal queries
    """
    
    def __init__(self, max_events: int = 50000):
        """Initialize episodic memory."""
        self.max_events = max_events
        
        # Timeline storage (sorted by timestamp)
        self._events: List[EpisodicEvent] = []
        self._event_index: Dict[str, EpisodicEvent] = {}
        
        # Context indexes
        self._actor_index: Dict[str, List[str]] = defaultdict(list)
        self._type_index: Dict[str, List[str]] = defaultdict(list)
        self._tag_index: Dict[str, List[str]] = defaultdict(list)
        
        # Event chains
        self._chains: Dict[str, List[str]] = {}  # Chain ID -> Event IDs
    
    async def store_event(
        self,
        event_type: str,
        description: str,
        context: Optional[Dict] = None,
        actors: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        duration_ms: Optional[float] = None,
        data: any = None,
        chain_id: Optional[str] = None,
    ) -> EpisodicEvent:
        """Store an episodic event."""
        event = EpisodicEvent(
            event_type=event_type,
            description=description,
            context=context or {},
            actors=actors or [],
            tags=tags or [],
            duration_ms=duration_ms,
            data=data,
        )
        
        # Insert into timeline (maintain sorted order)
        bisect.insort(self._events, event, key=lambda e: e.timestamp)
        self._event_index[event.event_id] = event
        
        # Update indexes
        for actor in event.actors:
            self._actor_index[actor].append(event.event_id)
        
        self._type_index[event_type].append(event.event_id)
        
        for tag in event.tags:
            self._tag_index[tag].append(event.event_id)
        
        # Chain tracking
        if chain_id:
            if chain_id not in self._chains:
                self._chains[chain_id] = []
            self._chains[chain_id].append(event.event_id)
            
            # Link to previous event in chain
            if len(self._chains[chain_id]) > 1:
                prev_event_id = self._chains[chain_id][-2]
                prev_event = self._event_index[prev_event_id]
                prev_event.next_event_id = event.event_id
                event.previous_event_id = prev_event_id
        
        # Prune if needed
        if len(self._events) > self.max_events:
            await self._prune_oldest()
        
        return event
    
    async def get_event(self, event_id: str) -> Optional[EpisodicEvent]:
        """Retrieve event by ID."""
        return self._event_index.get(event_id)
    
    async def get_timeline(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        event_types: Optional[List[str]] = None,
        actors: Optional[List[str]] = None,
        limit: int = 100,
    ) -> List[EpisodicEvent]:
        """
        Get events within time range.
        
        Args:
            start_time: Start of range
            end_time: End of range
            event_types: Filter by event types
            actors: Filter by actors
            limit: Maximum results
            
        Returns:
            List of events in chronological order
        """
        results = []
        
        for event in self._events:
            # Time range check
            if start_time and event.timestamp < start_time:
                continue
            if end_time and event.timestamp > end_time:
                break
            
            # Type filter
            if event_types and event.event_type not in event_types:
                continue
            
            # Actor filter
            if actors and not any(a in event.actors for a in actors):
                continue
            
            results.append(event)
            
            if len(results) >= limit:
                break
        
        return results
    
    async def get_chain(self, chain_id: str) -> List[EpisodicEvent]:
        """Get all events in a chain."""
        if chain_id not in self._chains:
            return []
        
        event_ids = self._chains[chain_id]
        return [self._event_index[eid] for eid in event_ids if eid in self._event_index]
    
    async def get_context_window(
        self,
        event_id: str,
        before_count: int = 5,
        after_count: int = 5,
    ) -> List[EpisodicEvent]:
        """
        Get events before and after target event.
        
        Args:
            event_id: Target event ID
            before_count: Events before target
            after_count: Events after target
            
        Returns:
            Context window of events
        """
        event = self._event_index.get(event_id)
        if not event:
            return []
        
        # Find position in timeline
        idx = self._events.index(event)
        
        # Get window
        start = max(0, idx - before_count)
        end = min(len(self._events), idx + after_count + 1)
        
        return self._events[start:end]
    
    async def find_similar_events(
        self,
        event_id: str,
        limit: int = 10,
    ) -> List[EpisodicEvent]:
        """Find events similar to target event."""
        event = self._event_index.get(event_id)
        if not event:
            return []
        
        similar = []
        
        for other in self._events:
            if other.event_id == event_id:
                continue
            
            # Similarity score
            score = 0.0
            
            # Same type
            if other.event_type == event.event_type:
                score += 0.5
            
            # Common actors
            common_actors = set(event.actors) & set(other.actors)
            if common_actors:
                score += 0.3 * (len(common_actors) / max(len(event.actors), 1))
            
            # Common tags
            common_tags = set(event.tags) & set(other.tags)
            if common_tags:
                score += 0.2 * (len(common_tags) / max(len(event.tags), 1))
            
            if score > 0.3:  # Threshold
                similar.append((score, other))
        
        # Sort by score
        similar.sort(key=lambda x: x[0], reverse=True)
        
        return [e for _, e in similar[:limit]]
    
    def get_statistics(self) -> Dict:
        """Get episodic memory statistics."""
        if not self._events:
            return {
                "total_events": 0,
                "unique_actors": 0,
                "unique_types": 0,
                "timeline_span_seconds": 0,
            }
        
        return {
            "total_events": len(self._events),
            "unique_actors": len(self._actor_index),
            "unique_types": len(self._type_index),
            "timeline_span_seconds": (
                self._events[-1].timestamp - self._events[0].timestamp
            ).total_seconds(),
            "chains": len(self._chains),
        }
    
    async def _prune_oldest(self):
        """Prune oldest events."""
        if not self._events:
            return
        
        oldest = self._events[0]
        self._events.pop(0)
        
        # Remove from indexes
        del self._event_index[oldest.event_id]
        
        for actor in oldest.actors:
            if oldest.event_id in self._actor_index[actor]:
                self._actor_index[actor].remove(oldest.event_id)
        
        if oldest.event_id in self._type_index[oldest.event_type]:
            self._type_index[oldest.event_type].remove(oldest.event_id)
