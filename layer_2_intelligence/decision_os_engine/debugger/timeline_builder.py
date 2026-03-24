"""
DecisionOS Timeline Builder
===========================

Builds decision timeline visualizations from audit artifacts.

DESIGN PRINCIPLES:
    1. READ-ONLY: Consumes audit data, produces visualizations
    2. DETERMINISTIC: Same events → same timeline
    3. TRACEABLE: Every event links to source
    4. TIME-TRAVEL: Supports replay at any state

TIMELINE FEATURES:
    - Ordered events by sequence number
    - State hashes at each step
    - Deadlock/escalation markers
    - Branch and fork detection
    - Replay session management

Author: DecisionOS Debugger Team
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

from .debugger_models import (
    DecisionTimelineView,
    ReplaySession,
    ReplayState,
    TimelineEvent,
    TimelineEventType,
    ViewType,
    VisualizationMetadata,
    compute_visualization_hash,
    create_metadata,
)
from .graph_builder import AuditSource


# =============================================================================
# TIMELINE BUILDER CONFIGURATION
# =============================================================================

@dataclass(frozen=True)
class TimelineBuilderConfig:
    """Configuration for timeline building."""
    
    max_events: int = 10000
    """Maximum events to include."""
    
    include_internal: bool = False
    """Whether to include internal system events."""
    
    compute_state_hashes: bool = True
    """Whether to compute cumulative state hashes."""
    
    detect_forks: bool = True
    """Whether to detect timeline forks."""
    
    group_by_phase: bool = False
    """Whether to group events by decision phase."""


DEFAULT_TIMELINE_CONFIG = TimelineBuilderConfig()


# =============================================================================
# STATE HASH COMPUTER
# =============================================================================

class StateHashComputer:
    """
    Computes cumulative state hashes for timeline events.
    
    Each event's hash depends on:
    1. The previous event's hash
    2. The current event's content
    
    This creates a hash chain for tamper detection.
    """
    
    def __init__(self, algorithm: str = "sha256"):
        self._algorithm = algorithm
    
    def compute_chain(
        self,
        events: List[TimelineEvent],
    ) -> List[str]:
        """
        Compute a chain of state hashes for events.
        
        Returns:
            List of hashes, one per event.
        """
        hashes = []
        prev_hash = "genesis"
        
        for event in events:
            event_data = {
                "sequence": event.sequence_number,
                "type": event.event_type.name,
                "entity_id": event.entity_id,
                "prev_hash": prev_hash,
            }
            
            if event.event_data:
                event_data["data_hash"] = hashlib.sha256(
                    json.dumps(event.event_data, sort_keys=True).encode()
                ).hexdigest()
            
            current_hash = hashlib.sha256(
                json.dumps(event_data, sort_keys=True).encode()
            ).hexdigest()
            
            hashes.append(current_hash)
            prev_hash = current_hash
        
        return hashes
    
    def verify_chain(
        self,
        events: List[TimelineEvent],
        expected_hashes: List[str],
    ) -> Tuple[bool, List[int]]:
        """
        Verify a hash chain matches expected hashes.
        
        Returns:
            Tuple of (is_valid, list of mismatched indices)
        """
        actual_hashes = self.compute_chain(events)
        
        if len(actual_hashes) != len(expected_hashes):
            return False, list(range(len(actual_hashes)))
        
        mismatches = []
        for i, (actual, expected) in enumerate(zip(actual_hashes, expected_hashes)):
            if actual != expected:
                mismatches.append(i)
        
        return len(mismatches) == 0, mismatches


# =============================================================================
# TIMELINE BUILDER
# =============================================================================

class TimelineBuilder:
    """
    Builds decision timeline visualizations from audit data.
    
    Creates ordered, hash-linked event timelines for debugging.
    """
    
    def __init__(
        self,
        audit_source: AuditSource,
        config: TimelineBuilderConfig = DEFAULT_TIMELINE_CONFIG,
    ):
        self._audit_source = audit_source
        self._config = config
        self._hash_computer = StateHashComputer()
    
    def build(
        self,
        decision_id: str,
        time_range: Optional[Tuple[str, str]] = None,
    ) -> DecisionTimelineView:
        """
        Build a decision timeline visualization.
        
        Args:
            decision_id: Decision to build timeline for
            time_range: Optional time range filter
            
        Returns:
            DecisionTimelineView with ordered events
        """
        events: List[TimelineEvent] = []
        source_audit_ids: Set[str] = set()
        
        # Gather all events from different sources
        raw_events = list(self._gather_events(decision_id))
        
        # Sort by sequence number (deterministic ordering)
        raw_events.sort(key=lambda e: (e.get("sequence_number", 0), e.get("timestamp", "")))
        
        # Convert to timeline events
        for i, raw_event in enumerate(raw_events):
            if len(events) >= self._config.max_events:
                break
            
            event = self._convert_event(raw_event, i)
            events.append(event)
            
            if raw_event.get("audit_id"):
                source_audit_ids.add(raw_event["audit_id"])
        
        # Compute state hashes if enabled
        state_hashes = []
        if self._config.compute_state_hashes:
            state_hashes = self._hash_computer.compute_chain(events)
            
            # Update events with hashes
            updated_events = []
            for event, state_hash in zip(events, state_hashes):
                updated_events.append(TimelineEvent(
                    event_id=event.event_id,
                    event_type=event.event_type,
                    timestamp=event.timestamp,
                    sequence_number=event.sequence_number,
                    entity_id=event.entity_id,
                    entity_type=event.entity_type,
                    source_audit_id=event.source_audit_id,
                    state_hash=state_hash,
                    parent_event_id=event.parent_event_id,
                    decision_phase=event.decision_phase,
                    is_milestone=event.is_milestone,
                    event_data=event.event_data,
                ))
            events = updated_events
        
        # Detect forks (branching points)
        forks = []
        if self._config.detect_forks:
            forks = self._detect_forks(events)
        
        # Count special markers
        deadlock_count = sum(1 for e in events if e.event_type == TimelineEventType.DEADLOCK_DETECTED)
        escalation_count = sum(1 for e in events if e.event_type == TimelineEventType.ESCALATION_TRIGGERED)
        
        # Find first and last timestamps
        start_time = events[0].timestamp if events else ""
        end_time = events[-1].timestamp if events else ""
        
        # Identify milestones
        milestones = [e for e in events if e.is_milestone]
        
        # Create metadata
        metadata = create_metadata(
            view_type=ViewType.DECISION_TIMELINE,
            source_audit_ids=tuple(sorted(source_audit_ids)),
            decision_id=decision_id,
            time_range=(start_time, end_time) if start_time and end_time else None,
            is_partial=len(events) >= self._config.max_events,
        )
        
        return DecisionTimelineView(
            metadata=metadata,
            decision_id=decision_id,
            events=tuple(events),
            start_time=start_time,
            end_time=end_time,
            total_events=len(events),
            milestones=tuple(milestones),
            deadlock_markers=tuple(e.event_id for e in events if e.event_type == TimelineEventType.DEADLOCK_DETECTED),
            escalation_markers=tuple(e.event_id for e in events if e.event_type == TimelineEventType.ESCALATION_TRIGGERED),
            resolution_markers=tuple(e.event_id for e in events if e.event_type == TimelineEventType.RESOLUTION_APPLIED),
            state_hashes=tuple(state_hashes),
            is_complete=not (len(events) >= self._config.max_events),
            final_state_hash=state_hashes[-1] if state_hashes else "",
        )
    
    def _gather_events(self, decision_id: str) -> Iterator[Dict[str, Any]]:
        """Gather all events for a decision from various sources."""
        # Get conflicts as events
        for conflict in self._audit_source.get_conflicts(decision_id):
            yield {
                "event_type": "CONFLICT_DETECTED",
                "entity_id": conflict.get("id"),
                "entity_type": "CONFLICT",
                "audit_id": conflict.get("audit_id"),
                "timestamp": conflict.get("detected_at", conflict.get("timestamp", "")),
                "sequence_number": conflict.get("sequence_number", 0),
                "data": conflict,
            }
        
        # Get resolutions as events
        for resolution in self._audit_source.get_resolutions(decision_id):
            yield {
                "event_type": "RESOLUTION_APPLIED",
                "entity_id": resolution.get("id"),
                "entity_type": "RESOLUTION",
                "audit_id": resolution.get("audit_id"),
                "timestamp": resolution.get("applied_at", resolution.get("timestamp", "")),
                "sequence_number": resolution.get("sequence_number", 0),
                "data": resolution,
                "is_milestone": True,
            }
        
        # Get deadlocks as events
        for deadlock in self._audit_source.get_deadlocks(decision_id):
            yield {
                "event_type": "DEADLOCK_DETECTED",
                "entity_id": deadlock.get("id"),
                "entity_type": "DEADLOCK",
                "audit_id": deadlock.get("audit_id"),
                "timestamp": deadlock.get("detected_at", deadlock.get("timestamp", "")),
                "sequence_number": deadlock.get("sequence_number", 0),
                "data": deadlock,
                "is_milestone": True,
            }
        
        # Get escalations as events
        for escalation in self._audit_source.get_escalations(decision_id):
            yield {
                "event_type": "ESCALATION_TRIGGERED",
                "entity_id": escalation.get("id"),
                "entity_type": "ESCALATION",
                "audit_id": escalation.get("audit_id"),
                "timestamp": escalation.get("triggered_at", escalation.get("timestamp", "")),
                "sequence_number": escalation.get("sequence_number", 0),
                "data": escalation,
                "is_milestone": True,
            }
    
    def _convert_event(self, raw_event: Dict[str, Any], index: int) -> TimelineEvent:
        """Convert a raw event dict to a TimelineEvent."""
        event_type_str = raw_event.get("event_type", "UNKNOWN").upper()
        event_type = TimelineEventType.STATE_CHANGE
        
        type_mapping = {
            "DECISION_START": TimelineEventType.DECISION_START,
            "DECISION_END": TimelineEventType.DECISION_END,
            "SIGNAL_RECEIVED": TimelineEventType.SIGNAL_RECEIVED,
            "CONFLICT_DETECTED": TimelineEventType.CONFLICT_DETECTED,
            "CONFLICT_RESOLVED": TimelineEventType.CONFLICT_RESOLVED,
            "WEIGHT_UPDATED": TimelineEventType.WEIGHT_UPDATED,
            "DEADLOCK_DETECTED": TimelineEventType.DEADLOCK_DETECTED,
            "ESCALATION_TRIGGERED": TimelineEventType.ESCALATION_TRIGGERED,
            "RESOLUTION_APPLIED": TimelineEventType.RESOLUTION_APPLIED,
            "POLICY_ACTIVATED": TimelineEventType.POLICY_ACTIVATED,
            "ROLLBACK_TRIGGERED": TimelineEventType.ROLLBACK_TRIGGERED,
        }
        
        if event_type_str in type_mapping:
            event_type = type_mapping[event_type_str]
        
        return TimelineEvent(
            event_id=raw_event.get("id", f"event-{index}"),
            event_type=event_type,
            timestamp=raw_event.get("timestamp", ""),
            sequence_number=raw_event.get("sequence_number", index),
            entity_id=raw_event.get("entity_id", ""),
            entity_type=raw_event.get("entity_type", ""),
            source_audit_id=raw_event.get("audit_id"),
            state_hash="",  # Will be computed later
            parent_event_id=raw_event.get("parent_event_id"),
            decision_phase=raw_event.get("decision_phase", "PROCESSING"),
            is_milestone=raw_event.get("is_milestone", False),
            event_data=raw_event.get("data", {}),
        )
    
    def _detect_forks(self, events: List[TimelineEvent]) -> List[Tuple[str, List[str]]]:
        """Detect forks (events with same parent but different outcomes)."""
        # Group events by parent
        by_parent: Dict[str, List[TimelineEvent]] = {}
        for event in events:
            if event.parent_event_id:
                if event.parent_event_id not in by_parent:
                    by_parent[event.parent_event_id] = []
                by_parent[event.parent_event_id].append(event)
        
        # Find forks (parents with multiple children)
        forks = []
        for parent_id, children in by_parent.items():
            if len(children) > 1:
                forks.append((parent_id, [c.event_id for c in children]))
        
        return forks


# =============================================================================
# REPLAY SESSION BUILDER
# =============================================================================

class ReplaySessionBuilder:
    """
    Builds replay sessions for time-travel debugging.
    
    Allows stepping through timeline events and inspecting state
    at any point.
    """
    
    def __init__(self, timeline: DecisionTimelineView):
        self._timeline = timeline
        self._states: Dict[int, ReplayState] = {}
        self._build_states()
    
    def _build_states(self) -> None:
        """Pre-build all replay states."""
        cumulative_events: List[TimelineEvent] = []
        
        for i, event in enumerate(self._timeline.events):
            cumulative_events.append(event)
            
            # Compute state at this step
            self._states[i] = ReplayState(
                step_index=i,
                event_at_step=event,
                cumulative_state_hash=event.state_hash or "",
                active_conflicts=self._get_active_conflicts_at(cumulative_events),
                pending_resolutions=self._get_pending_resolutions_at(cumulative_events),
                current_weights=self._get_weights_at(cumulative_events),
                is_deadlocked=self._is_deadlocked_at(cumulative_events),
                is_escalated=self._is_escalated_at(cumulative_events),
            )
    
    def _get_active_conflicts_at(self, events: List[TimelineEvent]) -> Tuple[str, ...]:
        """Get list of active (unresolved) conflicts at this point."""
        conflicts: Set[str] = set()
        resolved: Set[str] = set()
        
        for event in events:
            if event.event_type == TimelineEventType.CONFLICT_DETECTED:
                conflicts.add(event.entity_id)
            elif event.event_type == TimelineEventType.CONFLICT_RESOLVED:
                resolved.add(event.entity_id)
        
        return tuple(sorted(conflicts - resolved))
    
    def _get_pending_resolutions_at(self, events: List[TimelineEvent]) -> Tuple[str, ...]:
        """Get list of pending resolutions at this point."""
        # In a real implementation, this would track resolution proposals
        return tuple()
    
    def _get_weights_at(self, events: List[TimelineEvent]) -> Dict[str, float]:
        """Get entity weights at this point."""
        weights: Dict[str, float] = {}
        
        for event in events:
            if event.event_type == TimelineEventType.WEIGHT_UPDATED:
                if event.event_data and "weight" in event.event_data:
                    weights[event.entity_id] = event.event_data["weight"]
        
        return weights
    
    def _is_deadlocked_at(self, events: List[TimelineEvent]) -> bool:
        """Check if system is deadlocked at this point."""
        deadlock_count = sum(1 for e in events if e.event_type == TimelineEventType.DEADLOCK_DETECTED)
        resolution_count = sum(1 for e in events if e.event_type == TimelineEventType.RESOLUTION_APPLIED)
        return deadlock_count > resolution_count
    
    def _is_escalated_at(self, events: List[TimelineEvent]) -> bool:
        """Check if decision is in escalated state at this point."""
        for event in reversed(events):
            if event.event_type == TimelineEventType.ESCALATION_TRIGGERED:
                return True
            if event.event_type == TimelineEventType.RESOLUTION_APPLIED:
                return False
        return False
    
    def build_session(self, session_id: Optional[str] = None) -> ReplaySession:
        """Build a replay session for the timeline."""
        if session_id is None:
            session_id = f"session-{hashlib.sha256(self._timeline.decision_id.encode()).hexdigest()[:8]}"
        
        total_steps = len(self._timeline.events)
        
        return ReplaySession(
            session_id=session_id,
            decision_id=self._timeline.decision_id,
            total_steps=total_steps,
            current_step=0,
            current_state=self._states.get(0) if total_steps > 0 else None,
            first_event_time=self._timeline.start_time,
            last_event_time=self._timeline.end_time,
            can_step_forward=total_steps > 1,
            can_step_backward=False,
        )
    
    def step_forward(self, session: ReplaySession) -> ReplaySession:
        """Step forward in the timeline."""
        if not session.can_step_forward:
            return session
        
        new_step = session.current_step + 1
        return ReplaySession(
            session_id=session.session_id,
            decision_id=session.decision_id,
            total_steps=session.total_steps,
            current_step=new_step,
            current_state=self._states.get(new_step),
            first_event_time=session.first_event_time,
            last_event_time=session.last_event_time,
            can_step_forward=new_step < session.total_steps - 1,
            can_step_backward=True,
        )
    
    def step_backward(self, session: ReplaySession) -> ReplaySession:
        """Step backward in the timeline."""
        if not session.can_step_backward:
            return session
        
        new_step = session.current_step - 1
        return ReplaySession(
            session_id=session.session_id,
            decision_id=session.decision_id,
            total_steps=session.total_steps,
            current_step=new_step,
            current_state=self._states.get(new_step),
            first_event_time=session.first_event_time,
            last_event_time=session.last_event_time,
            can_step_forward=True,
            can_step_backward=new_step > 0,
        )
    
    def jump_to_step(self, session: ReplaySession, step: int) -> ReplaySession:
        """Jump to a specific step in the timeline."""
        if step < 0 or step >= session.total_steps:
            return session
        
        return ReplaySession(
            session_id=session.session_id,
            decision_id=session.decision_id,
            total_steps=session.total_steps,
            current_step=step,
            current_state=self._states.get(step),
            first_event_time=session.first_event_time,
            last_event_time=session.last_event_time,
            can_step_forward=step < session.total_steps - 1,
            can_step_backward=step > 0,
        )
    
    def jump_to_milestone(
        self,
        session: ReplaySession,
        direction: str = "forward",
    ) -> ReplaySession:
        """Jump to next/previous milestone event."""
        milestones = [
            i for i, e in enumerate(self._timeline.events)
            if e.is_milestone
        ]
        
        if not milestones:
            return session
        
        current = session.current_step
        
        if direction == "forward":
            for m in milestones:
                if m > current:
                    return self.jump_to_step(session, m)
        else:
            for m in reversed(milestones):
                if m < current:
                    return self.jump_to_step(session, m)
        
        return session


# =============================================================================
# TIMELINE RENDERERS
# =============================================================================

class TimelineRenderer:
    """
    Renders timelines to various output formats.
    """
    
    @staticmethod
    def to_ascii(timeline: DecisionTimelineView) -> str:
        """Render timeline to ASCII art."""
        lines = []
        lines.append("=" * 80)
        lines.append(f"DECISION TIMELINE: {timeline.decision_id}")
        lines.append("=" * 80)
        lines.append("")
        lines.append(f"Start: {timeline.start_time}")
        lines.append(f"End:   {timeline.end_time}")
        lines.append(f"Events: {timeline.total_events}")
        lines.append(f"Complete: {timeline.is_complete}")
        lines.append("")
        lines.append("-" * 80)
        
        for event in timeline.events:
            marker = "◆" if event.is_milestone else "○"
            special = ""
            
            if event.event_type == TimelineEventType.DEADLOCK_DETECTED:
                special = " [DEADLOCK]"
                marker = "✗"
            elif event.event_type == TimelineEventType.ESCALATION_TRIGGERED:
                special = " [ESCALATED]"
                marker = "↑"
            elif event.event_type == TimelineEventType.RESOLUTION_APPLIED:
                special = " [RESOLVED]"
                marker = "✓"
            
            hash_preview = event.state_hash[:8] if event.state_hash else "--------"
            
            lines.append(
                f"{marker} [{event.sequence_number:04d}] "
                f"{event.event_type.name:25s} "
                f"| {hash_preview} "
                f"| {event.entity_type:12s} {event.entity_id}{special}"
            )
        
        lines.append("-" * 80)
        lines.append(f"Final hash: {timeline.final_state_hash}")
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    @staticmethod
    def to_mermaid(timeline: DecisionTimelineView) -> str:
        """Render timeline to Mermaid diagram."""
        lines = ["timeline"]
        lines.append(f"    title Decision Timeline: {timeline.decision_id}")
        
        current_section = ""
        for event in timeline.events:
            section = event.decision_phase
            if section != current_section:
                lines.append(f"    section {section}")
                current_section = section
            
            marker = ""
            if event.event_type == TimelineEventType.DEADLOCK_DETECTED:
                marker = " (DEADLOCK)"
            elif event.event_type == TimelineEventType.ESCALATION_TRIGGERED:
                marker = " (ESCALATED)"
            elif event.event_type == TimelineEventType.RESOLUTION_APPLIED:
                marker = " (RESOLVED)"
            
            lines.append(f"        {event.event_type.name}{marker} : {event.entity_id}")
        
        return "\n".join(lines)
    
    @staticmethod
    def to_markdown(timeline: DecisionTimelineView) -> str:
        """Render timeline to Markdown."""
        lines = []
        lines.append(f"# Decision Timeline: {timeline.decision_id}")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Start**: {timeline.start_time}")
        lines.append(f"- **End**: {timeline.end_time}")
        lines.append(f"- **Total Events**: {timeline.total_events}")
        lines.append(f"- **Deadlocks**: {len(timeline.deadlock_markers)}")
        lines.append(f"- **Escalations**: {len(timeline.escalation_markers)}")
        lines.append(f"- **Resolutions**: {len(timeline.resolution_markers)}")
        lines.append("")
        lines.append("## Events")
        lines.append("")
        lines.append("| Seq | Type | Entity | State Hash |")
        lines.append("|-----|------|--------|------------|")
        
        for event in timeline.events:
            hash_preview = event.state_hash[:8] if event.state_hash else "N/A"
            lines.append(
                f"| {event.sequence_number} | {event.event_type.name} | "
                f"{event.entity_id} | `{hash_preview}` |"
            )
        
        lines.append("")
        lines.append("## Milestones")
        lines.append("")
        for milestone in timeline.milestones:
            lines.append(f"- [{milestone.sequence_number}] {milestone.event_type.name}: {milestone.entity_id}")
        
        return "\n".join(lines)
