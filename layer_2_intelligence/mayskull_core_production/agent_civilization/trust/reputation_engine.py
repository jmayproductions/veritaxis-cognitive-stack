# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Reputation Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class ReputationEventType(str, Enum):
    """Types of reputation events."""
    TASK_SUCCESS = "task_success"
    TASK_FAILURE = "task_failure"
    PEER_ENDORSEMENT = "peer_endorsement"
    PEER_COMPLAINT = "peer_complaint"
    POLICY_VIOLATION = "policy_violation"
    EXCEPTIONAL_PERFORMANCE = "exceptional_performance"
    COLLABORATION_SUCCESS = "collaboration_success"
    COLLABORATION_FAILURE = "collaboration_failure"


@dataclass
class ReputationEvent:
    """A reputation-affecting event."""
    event_id: str
    agent_id: str
    event_type: ReputationEventType
    magnitude: float  # Impact magnitude
    source_id: Optional[str] = None  # Who reported/caused this
    context: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ReputationProfile:
    """Reputation profile for an agent."""
    agent_id: str
    overall_score: float = 0.5
    task_score: float = 0.5
    collaboration_score: float = 0.5
    reliability_score: float = 0.5
    events_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    history: List[ReputationEvent] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ReputationEngine:
    """
    Engine for managing agent reputation.
    
    Provides:
    - Reputation tracking
    - Event processing
    - Score calculation
    """
    
    # Event impact weights
    EVENT_WEIGHTS = {
        ReputationEventType.TASK_SUCCESS: 0.1,
        ReputationEventType.TASK_FAILURE: -0.15,
        ReputationEventType.PEER_ENDORSEMENT: 0.05,
        ReputationEventType.PEER_COMPLAINT: -0.08,
        ReputationEventType.POLICY_VIOLATION: -0.25,
        ReputationEventType.EXCEPTIONAL_PERFORMANCE: 0.2,
        ReputationEventType.COLLABORATION_SUCCESS: 0.08,
        ReputationEventType.COLLABORATION_FAILURE: -0.1,
    }
    
    def __init__(
        self,
        decay_rate: float = 0.001,
        history_limit: int = 1000,
    ):
        self._profiles: Dict[str, ReputationProfile] = {}
        self._decay_rate = decay_rate
        self._history_limit = history_limit
    
    def get_profile(self, agent_id: str) -> ReputationProfile:
        """Get or create reputation profile."""
        if agent_id not in self._profiles:
            self._profiles[agent_id] = ReputationProfile(agent_id=agent_id)
        return self._profiles[agent_id]
    
    def record_event(
        self,
        agent_id: str,
        event_type: ReputationEventType,
        magnitude: float = 1.0,
        source_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> ReputationEvent:
        """Record a reputation event."""
        event = ReputationEvent(
            event_id=str(uuid.uuid4()),
            agent_id=agent_id,
            event_type=event_type,
            magnitude=magnitude,
            source_id=source_id,
            context=context or {},
        )
        
        profile = self.get_profile(agent_id)
        profile.history.append(event)
        profile.events_count += 1
        
        # Trim history
        if len(profile.history) > self._history_limit:
            profile.history = profile.history[-self._history_limit:]
        
        # Update scores
        self._update_scores(profile, event)
        
        return event
    
    def _update_scores(
        self,
        profile: ReputationProfile,
        event: ReputationEvent,
    ) -> None:
        """Update scores based on event."""
        base_impact = self.EVENT_WEIGHTS.get(event.event_type, 0) * event.magnitude
        
        # Update overall score
        profile.overall_score = self._apply_change(profile.overall_score, base_impact)
        
        # Update specific scores
        if event.event_type in (
            ReputationEventType.TASK_SUCCESS,
            ReputationEventType.TASK_FAILURE,
        ):
            profile.task_score = self._apply_change(profile.task_score, base_impact)
        
        if event.event_type in (
            ReputationEventType.COLLABORATION_SUCCESS,
            ReputationEventType.COLLABORATION_FAILURE,
        ):
            profile.collaboration_score = self._apply_change(
                profile.collaboration_score, base_impact
            )
        
        if event.event_type == ReputationEventType.POLICY_VIOLATION:
            profile.reliability_score = self._apply_change(
                profile.reliability_score, base_impact * 2
            )
        
        profile.last_updated = datetime.now()
    
    def _apply_change(self, current: float, delta: float) -> float:
        """Apply change with bounds."""
        return max(0.0, min(1.0, current + delta))
    
    def get_score(self, agent_id: str) -> float:
        """Get overall reputation score."""
        profile = self.get_profile(agent_id)
        return profile.overall_score
    
    def get_detailed_scores(self, agent_id: str) -> Dict[str, float]:
        """Get all reputation scores."""
        profile = self.get_profile(agent_id)
        return {
            "overall": profile.overall_score,
            "task": profile.task_score,
            "collaboration": profile.collaboration_score,
            "reliability": profile.reliability_score,
        }
    
    def compare_agents(
        self,
        agent_ids: List[str],
    ) -> List[tuple[str, float]]:
        """Compare agents by reputation."""
        scores = [(aid, self.get_score(aid)) for aid in agent_ids]
        return sorted(scores, key=lambda x: x[1], reverse=True)
    
    def get_top_agents(
        self,
        n: int = 10,
        min_events: int = 5,
    ) -> List[tuple[str, float]]:
        """Get top agents by reputation."""
        eligible = [
            (aid, p.overall_score)
            for aid, p in self._profiles.items()
            if p.events_count >= min_events
        ]
        return sorted(eligible, key=lambda x: x[1], reverse=True)[:n]
    
    def apply_decay(self) -> int:
        """Apply reputation decay toward neutral."""
        count = 0
        neutral = 0.5
        
        for profile in self._profiles.values():
            for attr in ("overall_score", "task_score", "collaboration_score", "reliability_score"):
                current = getattr(profile, attr)
                if current != neutral:
                    direction = -1 if current > neutral else 1
                    new_value = current + (direction * self._decay_rate)
                    # Don't cross neutral
                    if (current > neutral and new_value < neutral) or \
                       (current < neutral and new_value > neutral):
                        new_value = neutral
                    setattr(profile, attr, new_value)
                    count += 1
        
        return count
    
    def get_recent_events(
        self,
        agent_id: str,
        limit: int = 10,
    ) -> List[ReputationEvent]:
        """Get recent events for an agent."""
        profile = self.get_profile(agent_id)
        return profile.history[-limit:]
    
    def get_event_summary(
        self,
        agent_id: str,
    ) -> Dict[str, int]:
        """Get event type counts."""
        profile = self.get_profile(agent_id)
        summary = {}
        for event in profile.history:
            key = event.event_type.value
            summary[key] = summary.get(key, 0) + 1
        return summary
    
    def reset_profile(self, agent_id: str) -> bool:
        """Reset an agent's reputation."""
        if agent_id in self._profiles:
            self._profiles[agent_id] = ReputationProfile(agent_id=agent_id)
            return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get reputation engine statistics."""
        if not self._profiles:
            return {
                "total_profiles": 0,
                "total_events": 0,
                "avg_score": 0.5,
            }
        
        total_events = sum(p.events_count for p in self._profiles.values())
        avg_score = sum(p.overall_score for p in self._profiles.values()) / len(self._profiles)
        
        return {
            "total_profiles": len(self._profiles),
            "total_events": total_events,
            "avg_score": avg_score,
            "decay_rate": self._decay_rate,
        }
