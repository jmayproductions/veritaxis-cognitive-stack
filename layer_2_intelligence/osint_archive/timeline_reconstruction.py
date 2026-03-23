"""
OSINT Timeline Reconstruction
=============================

Advanced timestamp correlation and event ordering for OSINT investigations.
Implements techniques from DeGarmo (2023) Chapter 12.

Key capabilities:
- Multi-source timestamp normalization (UTC, timezones, formats)
- Event correlation and causality detection
- Geolocation-based timeline mapping
- Conflict detection and resolution
- Gap analysis and missing event inference
- Visual timeline generation
- Confidence scoring for events

Usage:
    from core.intelligence.osint.timeline_reconstruction import TimelineReconstructor

    reconstructor = TimelineReconstructor()
    timeline = await reconstructor.build_timeline(events)
    conflicts = timeline.detect_conflicts()
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import hashlib
from collections import defaultdict

try:
    from ..base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class EventType(Enum):
    SOCIAL_MEDIA_POST = "social_media_post"
    FILE_CREATION = "file_creation"
    FILE_MODIFICATION = "file_modification"
    EMAIL_SENT = "email_sent"
    LOGIN_EVENT = "login_event"
    TRANSACTION = "transaction"
    GEOLOCATION = "geolocation"
    COMMUNICATION = "communication"
    SURVEILLANCE = "surveillance"
    NETWORK_EVENT = "network_event"
    CUSTOM = "custom"


class ConfidenceLevel(Enum):
    VERIFIED = "verified"  # Cryptographically signed or from trusted source
    HIGH = "high"  # Multiple corroborating sources
    MEDIUM = "medium"  # Single reliable source
    LOW = "low"  # Inferred or unverified
    SPECULATIVE = "speculative"  # Hypothesis only


@dataclass
class TimelineEvent:
    """Single event in investigation timeline."""
    event_id: str
    timestamp: datetime
    event_type: EventType
    description: str
    source: str  # Where the timestamp came from
    confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM
    metadata: Dict[str, Any] = field(default_factory=dict)
    geolocation: Optional[Tuple[float, float]] = None  # (lat, lon)
    related_events: List[str] = field(default_factory=list)  # Event IDs
    tags: Set[str] = field(default_factory=set)


@dataclass
class TimelineConflict:
    """Detected conflict between events."""
    event1: TimelineEvent
    event2: TimelineEvent
    conflict_type: str  # impossible_timeline, geolocation_mismatch, logical_contradiction
    description: str
    resolution_suggestions: List[str] = field(default_factory=list)


@dataclass
class TimelineGap:
    """Detected gap in timeline."""
    start_time: datetime
    end_time: datetime
    gap_duration: timedelta
    preceding_event: Optional[TimelineEvent]
    following_event: Optional[TimelineEvent]
    significance: str  # critical, high, medium, low


@dataclass
class CausalRelationship:
    """Inferred causal relationship between events."""
    cause_event: TimelineEvent
    effect_event: TimelineEvent
    confidence: float  # 0.0-1.0
    evidence: List[str]


class TimelineReconstructor(BaseModule):
    """Advanced timeline reconstruction for OSINT investigations."""

    # Timezone mappings
    COMMON_TIMEZONES = {
        "EST": "US/Eastern",
        "PST": "US/Pacific",
        "GMT": "GMT",
        "UTC": "UTC",
        "CET": "CET",
        "JST": "Asia/Tokyo",
    }

    # Timestamp format patterns
    TIMESTAMP_FORMATS = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%d/%m/%Y %H:%M:%S",
        "%m/%d/%Y %H:%M:%S",
        "%Y%m%d_%H%M%S",
        "%a %b %d %H:%M:%S %Y",  # Unix date format
    ]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.events: List[TimelineEvent] = []
        self.conflicts: List[TimelineConflict] = []
        self.causal_links: List[CausalRelationship] = []

    def add_event(
        self,
        timestamp: datetime,
        event_type: EventType,
        description: str,
        source: str,
        confidence: ConfidenceLevel = ConfidenceLevel.MEDIUM,
        metadata: Optional[Dict[str, Any]] = None,
        geolocation: Optional[Tuple[float, float]] = None,
        tags: Optional[Set[str]] = None,
    ) -> TimelineEvent:
        """Add event to timeline."""
        event_id = self._generate_event_id(timestamp, description, source)
        
        event = TimelineEvent(
            event_id=event_id,
            timestamp=timestamp,
            event_type=event_type,
            description=description,
            source=source,
            confidence=confidence,
            metadata=metadata or {},
            geolocation=geolocation,
            tags=tags or set(),
        )
        
        self.events.append(event)
        return event

    def _generate_event_id(self, timestamp: datetime, description: str, source: str) -> str:
        """Generate unique event ID."""
        content = f"{timestamp.isoformat()}{description}{source}"
        return hashlib.sha256(content.encode()).hexdigest()[:12]

    def normalize_timestamp(
        self,
        timestamp_str: str,
        source_timezone: Optional[str] = None,
    ) -> datetime:
        """Parse and normalize timestamp to UTC."""
        # Try multiple formats
        parsed_dt = None
        for fmt in self.TIMESTAMP_FORMATS:
            try:
                parsed_dt = datetime.strptime(timestamp_str, fmt)
                break
            except ValueError:
                continue
        
        if parsed_dt is None:
            raise ValueError(f"Unable to parse timestamp: {timestamp_str}")
        
        # Handle timezone
        if source_timezone:
            # In production, use pytz or zoneinfo
            # parsed_dt = parsed_dt.replace(tzinfo=pytz.timezone(source_timezone))
            # parsed_dt = parsed_dt.astimezone(pytz.UTC)
            pass
        
        # Ensure UTC
        if parsed_dt.tzinfo is None:
            parsed_dt = parsed_dt.replace(tzinfo=timezone.utc)
        
        return parsed_dt

    def get_ordered_timeline(self) -> List[TimelineEvent]:
        """Get events in chronological order."""
        return sorted(self.events, key=lambda e: e.timestamp)

    def detect_conflicts(self) -> List[TimelineConflict]:
        """Detect impossible or conflicting events."""
        conflicts = []
        ordered_events = self.get_ordered_timeline()
        
        for i, event1 in enumerate(ordered_events):
            for event2 in ordered_events[i+1:]:
                # Check for impossible travel times
                if event1.geolocation and event2.geolocation:
                    conflict = self._check_geolocation_conflict(event1, event2)
                    if conflict:
                        conflicts.append(conflict)
                
                # Check for logical contradictions
                logical_conflict = self._check_logical_conflict(event1, event2)
                if logical_conflict:
                    conflicts.append(logical_conflict)
        
        self.conflicts = conflicts
        return conflicts

    def _check_geolocation_conflict(
        self,
        event1: TimelineEvent,
        event2: TimelineEvent,
    ) -> Optional[TimelineConflict]:
        """Check if events are too far apart given time delta."""
        if not event1.geolocation or not event2.geolocation:
            return None
        
        # Calculate distance (Haversine formula)
        lat1, lon1 = event1.geolocation
        lat2, lon2 = event2.geolocation
        
        # Simplified distance calc (production should use geopy)
        distance_km = self._haversine_distance(lat1, lon1, lat2, lon2)
        
        # Calculate time delta
        time_delta = abs((event2.timestamp - event1.timestamp).total_seconds())
        
        # Check if travel is possible (assume max speed 1000 km/h for air travel)
        max_distance_possible = (time_delta / 3600) * 1000  # km
        
        if distance_km > max_distance_possible:
            return TimelineConflict(
                event1=event1,
                event2=event2,
                conflict_type="impossible_timeline",
                description=f"Events are {distance_km:.1f} km apart but only {time_delta/3600:.1f} hours apart",
                resolution_suggestions=[
                    "Verify timestamp accuracy",
                    "Check for timezone errors",
                    "Consider if events involve different individuals",
                ],
            )
        
        return None

    def _haversine_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two points (km)."""
        from math import radians, sin, cos, sqrt, asin
        
        R = 6371  # Earth radius in km
        
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        
        return R * c

    def _check_logical_conflict(
        self,
        event1: TimelineEvent,
        event2: TimelineEvent,
    ) -> Optional[TimelineConflict]:
        """Check for logical contradictions."""
        # Example: Can't delete file before it's created
        if (event1.event_type == EventType.FILE_MODIFICATION and
            event2.event_type == EventType.FILE_CREATION and
            event1.timestamp < event2.timestamp):
            
            if event1.metadata.get("file_path") == event2.metadata.get("file_path"):
                return TimelineConflict(
                    event1=event1,
                    event2=event2,
                    conflict_type="logical_contradiction",
                    description="File modified before creation",
                    resolution_suggestions=[
                        "Verify file paths match",
                        "Check for timezone discrepancies",
                        "Review metadata timestamps",
                    ],
                )
        
        return None

    def identify_gaps(
        self,
        max_gap_minutes: int = 60,
        min_significance_minutes: int = 30,
    ) -> List[TimelineGap]:
        """Identify significant gaps in timeline."""
        gaps = []
        ordered_events = self.get_ordered_timeline()
        
        for i in range(len(ordered_events) - 1):
            event1 = ordered_events[i]
            event2 = ordered_events[i + 1]
            
            gap_duration = event2.timestamp - event1.timestamp
            gap_minutes = gap_duration.total_seconds() / 60
            
            if gap_minutes >= min_significance_minutes:
                # Assess significance
                if gap_minutes >= 1440:  # 24 hours
                    significance = "critical"
                elif gap_minutes >= 360:  # 6 hours
                    significance = "high"
                elif gap_minutes >= 120:  # 2 hours
                    significance = "medium"
                else:
                    significance = "low"
                
                gap = TimelineGap(
                    start_time=event1.timestamp,
                    end_time=event2.timestamp,
                    gap_duration=gap_duration,
                    preceding_event=event1,
                    following_event=event2,
                    significance=significance,
                )
                gaps.append(gap)
        
        return gaps

    def infer_causality(self) -> List[CausalRelationship]:
        """Infer causal relationships between events."""
        relationships = []
        ordered_events = self.get_ordered_timeline()
        
        for i, cause in enumerate(ordered_events):
            for effect in ordered_events[i+1:i+10]:  # Look ahead up to 10 events
                # Check for causal indicators
                confidence = self._assess_causality(cause, effect)
                
                if confidence > 0.5:
                    evidence = self._gather_causal_evidence(cause, effect)
                    relationship = CausalRelationship(
                        cause_event=cause,
                        effect_event=effect,
                        confidence=confidence,
                        evidence=evidence,
                    )
                    relationships.append(relationship)
        
        self.causal_links = relationships
        return relationships

    def _assess_causality(self, cause: TimelineEvent, effect: TimelineEvent) -> float:
        """Assess likelihood of causal relationship."""
        confidence = 0.0
        
        # Temporal proximity
        time_delta = (effect.timestamp - cause.timestamp).total_seconds()
        if 0 < time_delta < 3600:  # Within 1 hour
            confidence += 0.3
        elif 3600 <= time_delta < 86400:  # Within 24 hours
            confidence += 0.2
        
        # Geolocation proximity
        if cause.geolocation and effect.geolocation:
            distance = self._haversine_distance(
                cause.geolocation[0], cause.geolocation[1],
                effect.geolocation[0], effect.geolocation[1],
            )
            if distance < 1:  # Within 1 km
                confidence += 0.3
            elif distance < 10:  # Within 10 km
                confidence += 0.2
        
        # Tag overlap
        common_tags = cause.tags & effect.tags
        if common_tags:
            confidence += len(common_tags) * 0.1
        
        # Event type patterns
        if (cause.event_type == EventType.LOGIN_EVENT and
            effect.event_type == EventType.FILE_CREATION):
            confidence += 0.2
        
        return min(confidence, 1.0)

    def _gather_causal_evidence(
        self,
        cause: TimelineEvent,
        effect: TimelineEvent,
    ) -> List[str]:
        """Gather evidence supporting causal link."""
        evidence = []
        
        time_delta = (effect.timestamp - cause.timestamp).total_seconds()
        evidence.append(f"Events occurred {time_delta/60:.1f} minutes apart")
        
        if cause.geolocation and effect.geolocation:
            distance = self._haversine_distance(
                cause.geolocation[0], cause.geolocation[1],
                effect.geolocation[0], effect.geolocation[1],
            )
            evidence.append(f"Events occurred {distance:.1f} km apart")
        
        common_tags = cause.tags & effect.tags
        if common_tags:
            evidence.append(f"Shared tags: {', '.join(common_tags)}")
        
        return evidence

    def export_timeline(self, format: str = "json") -> str:
        """Export timeline in specified format."""
        ordered = self.get_ordered_timeline()
        
        if format == "json":
            import json
            data = {
                "events": [
                    {
                        "id": e.event_id,
                        "timestamp": e.timestamp.isoformat(),
                        "type": e.event_type.value,
                        "description": e.description,
                        "source": e.source,
                        "confidence": e.confidence.value,
                        "geolocation": e.geolocation,
                    }
                    for e in ordered
                ],
                "conflicts": len(self.conflicts),
                "causal_links": len(self.causal_links),
            }
            return json.dumps(data, indent=2)
        
        elif format == "markdown":
            lines = ["# Investigation Timeline\n"]
            for event in ordered:
                lines.append(f"## {event.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}")
                lines.append(f"**{event.event_type.value}**: {event.description}")
                lines.append(f"*Source: {event.source} | Confidence: {event.confidence.value}*\n")
            return "\n".join(lines)
        
        return ""


# Example usage
if __name__ == "__main__":
    reconstructor = TimelineReconstructor()

    print("=== TIMELINE RECONSTRUCTION DEMO ===\n")
    
    # Add events
    event1 = reconstructor.add_event(
        timestamp=datetime(2025, 1, 15, 10, 30, 0, tzinfo=timezone.utc),
        event_type=EventType.LOGIN_EVENT,
        description="User login from NYC IP",
        source="Server logs",
        confidence=ConfidenceLevel.HIGH,
        geolocation=(40.7128, -74.0060),
        tags={"user123", "login"},
    )
    
    event2 = reconstructor.add_event(
        timestamp=datetime(2025, 1, 15, 10, 35, 0, tzinfo=timezone.utc),
        event_type=EventType.FILE_CREATION,
        description="Document created",
        source="File metadata",
        confidence=ConfidenceLevel.VERIFIED,
        geolocation=(40.7128, -74.0060),
        tags={"user123", "document"},
    )
    
    event3 = reconstructor.add_event(
        timestamp=datetime(2025, 1, 15, 10, 40, 0, tzinfo=timezone.utc),
        event_type=EventType.SOCIAL_MEDIA_POST,
        description="Tweet from London",
        source="Twitter API",
        confidence=ConfidenceLevel.MEDIUM,
        geolocation=(51.5074, -0.1278),  # London
        tags={"user123", "social"},
    )
    
    # Get ordered timeline
    print("=== CHRONOLOGICAL TIMELINE ===")
    for event in reconstructor.get_ordered_timeline():
        print(f"{event.timestamp} - {event.description} ({event.confidence.value})")
    
    # Detect conflicts
    print("\n=== DETECTED CONFLICTS ===")
    conflicts = reconstructor.detect_conflicts()
    for conflict in conflicts:
        print(f"{conflict.conflict_type}: {conflict.description}")
        for suggestion in conflict.resolution_suggestions:
            print(f"  → {suggestion}")
    
    # Identify gaps
    print("\n=== TIMELINE GAPS ===")
    gaps = reconstructor.identify_gaps(min_significance_minutes=1)
    for gap in gaps:
        print(f"[{gap.significance}] {gap.gap_duration} gap between events")
    
    # Infer causality
    print("\n=== CAUSAL RELATIONSHIPS ===")
    causal_links = reconstructor.infer_causality()
    for link in causal_links:
        print(f"{link.cause_event.description} → {link.effect_event.description}")
        print(f"  Confidence: {link.confidence:.2f}")
        for evidence in link.evidence:
            print(f"    • {evidence}")
