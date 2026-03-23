# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Trust Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum
import uuid


class TrustLevel(str, Enum):
    """Trust levels."""
    UNTRUSTED = "untrusted"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    FULL = "full"


class TrustEventType(str, Enum):
    """Types of trust events."""
    SUCCESS = "success"
    FAILURE = "failure"
    VIOLATION = "violation"
    ENDORSEMENT = "endorsement"
    DECAY = "decay"
    RESET = "reset"


@dataclass
class TrustEvent:
    """A trust modification event."""
    event_id: str
    agent_id: str
    event_type: TrustEventType
    delta: float
    old_score: float
    new_score: float
    reason: str
    timestamp: datetime


@dataclass
class TrustProfile:
    """Trust profile for an agent."""
    agent_id: str
    score: float = 0.5
    level: TrustLevel = TrustLevel.MEDIUM
    success_count: int = 0
    failure_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)
    frozen: bool = False


class TrustEngine:
    """
    Manages trust scores and levels for agents.
    
    Provides:
    - Trust scoring
    - Trust updates
    - Trust decay
    - Trust thresholds
    """
    
    def __init__(self):
        self._profiles: Dict[str, TrustProfile] = {}
        self._events: List[TrustEvent] = []
        self._level_thresholds = {
            TrustLevel.UNTRUSTED: 0.0,
            TrustLevel.LOW: 0.2,
            TrustLevel.MEDIUM: 0.4,
            TrustLevel.HIGH: 0.7,
            TrustLevel.FULL: 0.9,
        }
        self._decay_rate = 0.01  # Per day
        self._success_bonus = 0.05
        self._failure_penalty = 0.1
        self._violation_penalty = 0.3
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Profile Management
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_or_create_profile(self, agent_id: str) -> TrustProfile:
        """Get or create a trust profile."""
        if agent_id not in self._profiles:
            self._profiles[agent_id] = TrustProfile(agent_id=agent_id)
        return self._profiles[agent_id]
    
    def get_profile(self, agent_id: str) -> Optional[TrustProfile]:
        """Get a trust profile."""
        return self._profiles.get(agent_id)
    
    def get_score(self, agent_id: str) -> float:
        """Get trust score for an agent."""
        profile = self._profiles.get(agent_id)
        return profile.score if profile else 0.5
    
    def get_level(self, agent_id: str) -> TrustLevel:
        """Get trust level for an agent."""
        profile = self._profiles.get(agent_id)
        return profile.level if profile else TrustLevel.MEDIUM
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Trust Updates
    # ═══════════════════════════════════════════════════════════════════════════
    
    def update_trust(
        self,
        agent_id: str,
        delta: float,
        event_type: TrustEventType,
        reason: str,
    ) -> TrustEvent:
        """Update trust score for an agent."""
        profile = self.get_or_create_profile(agent_id)
        
        if profile.frozen:
            return None
        
        old_score = profile.score
        profile.score = max(0.0, min(1.0, profile.score + delta))
        profile.level = self._score_to_level(profile.score)
        profile.last_updated = datetime.now()
        
        event = TrustEvent(
            event_id=str(uuid.uuid4()),
            agent_id=agent_id,
            event_type=event_type,
            delta=delta,
            old_score=old_score,
            new_score=profile.score,
            reason=reason,
            timestamp=datetime.now(),
        )
        
        self._events.append(event)
        return event
    
    def record_success(
        self,
        agent_id: str,
        reason: str = "Task completed successfully",
    ) -> TrustEvent:
        """Record a successful action."""
        profile = self.get_or_create_profile(agent_id)
        profile.success_count += 1
        
        return self.update_trust(
            agent_id,
            self._success_bonus,
            TrustEventType.SUCCESS,
            reason,
        )
    
    def record_failure(
        self,
        agent_id: str,
        reason: str = "Task failed",
    ) -> TrustEvent:
        """Record a failed action."""
        profile = self.get_or_create_profile(agent_id)
        profile.failure_count += 1
        
        return self.update_trust(
            agent_id,
            -self._failure_penalty,
            TrustEventType.FAILURE,
            reason,
        )
    
    def record_violation(
        self,
        agent_id: str,
        reason: str = "Policy violation",
    ) -> TrustEvent:
        """Record a policy violation."""
        return self.update_trust(
            agent_id,
            -self._violation_penalty,
            TrustEventType.VIOLATION,
            reason,
        )
    
    def record_endorsement(
        self,
        agent_id: str,
        endorser_id: str,
        weight: float = 0.1,
    ) -> TrustEvent:
        """Record an endorsement from another agent."""
        endorser_trust = self.get_score(endorser_id)
        delta = weight * endorser_trust
        
        return self.update_trust(
            agent_id,
            delta,
            TrustEventType.ENDORSEMENT,
            f"Endorsed by {endorser_id}",
        )
    
    def reset_trust(
        self,
        agent_id: str,
        new_score: float = 0.5,
        reason: str = "Trust reset",
    ) -> TrustEvent:
        """Reset trust score."""
        profile = self.get_or_create_profile(agent_id)
        old_score = profile.score
        
        profile.score = max(0.0, min(1.0, new_score))
        profile.level = self._score_to_level(profile.score)
        profile.last_updated = datetime.now()
        
        event = TrustEvent(
            event_id=str(uuid.uuid4()),
            agent_id=agent_id,
            event_type=TrustEventType.RESET,
            delta=profile.score - old_score,
            old_score=old_score,
            new_score=profile.score,
            reason=reason,
            timestamp=datetime.now(),
        )
        
        self._events.append(event)
        return event
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Trust Decay
    # ═══════════════════════════════════════════════════════════════════════════
    
    def apply_decay(self) -> List[TrustEvent]:
        """Apply trust decay to all agents."""
        events = []
        
        for agent_id, profile in self._profiles.items():
            if profile.frozen:
                continue
            
            # Calculate days since last update
            days = (datetime.now() - profile.last_updated).days
            if days > 0:
                decay = self._decay_rate * days
                event = self.update_trust(
                    agent_id,
                    -decay,
                    TrustEventType.DECAY,
                    f"Decay after {days} days of inactivity",
                )
                if event:
                    events.append(event)
        
        return events
    
    def freeze_trust(self, agent_id: str) -> bool:
        """Freeze trust score (prevent changes)."""
        profile = self._profiles.get(agent_id)
        if profile:
            profile.frozen = True
            return True
        return False
    
    def unfreeze_trust(self, agent_id: str) -> bool:
        """Unfreeze trust score."""
        profile = self._profiles.get(agent_id)
        if profile:
            profile.frozen = False
            return True
        return False
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Helpers
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _score_to_level(self, score: float) -> TrustLevel:
        """Convert score to trust level."""
        for level in reversed(list(TrustLevel)):
            if score >= self._level_thresholds[level]:
                return level
        return TrustLevel.UNTRUSTED
    
    def meets_threshold(
        self,
        agent_id: str,
        required_level: TrustLevel,
    ) -> bool:
        """Check if agent meets trust threshold."""
        level = self.get_level(agent_id)
        required_score = self._level_thresholds[required_level]
        agent_score = self.get_score(agent_id)
        return agent_score >= required_score
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Configuration
    # ═══════════════════════════════════════════════════════════════════════════
    
    def set_decay_rate(self, rate: float) -> None:
        """Set decay rate per day."""
        self._decay_rate = max(0.0, rate)
    
    def set_success_bonus(self, bonus: float) -> None:
        """Set success bonus."""
        self._success_bonus = bonus
    
    def set_failure_penalty(self, penalty: float) -> None:
        """Set failure penalty."""
        self._failure_penalty = abs(penalty)
    
    def set_level_threshold(self, level: TrustLevel, threshold: float) -> None:
        """Set threshold for a trust level."""
        self._level_thresholds[level] = max(0.0, min(1.0, threshold))
    
    # ═══════════════════════════════════════════════════════════════════════════
    # Queries
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_events(
        self,
        agent_id: Optional[str] = None,
        event_type: Optional[TrustEventType] = None,
        limit: int = 100,
    ) -> List[TrustEvent]:
        """Get trust events."""
        events = self._events
        
        if agent_id:
            events = [e for e in events if e.agent_id == agent_id]
        if event_type:
            events = [e for e in events if e.event_type == event_type]
        
        return events[-limit:]
    
    def get_top_trusted(self, limit: int = 10) -> List[Tuple[str, float]]:
        """Get top trusted agents."""
        sorted_profiles = sorted(
            self._profiles.items(),
            key=lambda x: x[1].score,
            reverse=True
        )
        return [(p[0], p[1].score) for p in sorted_profiles[:limit]]
    
    def get_untrusted(self, threshold: float = 0.2) -> List[str]:
        """Get agents below trust threshold."""
        return [
            aid for aid, profile in self._profiles.items()
            if profile.score < threshold
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get trust engine statistics."""
        level_counts = {}
        for profile in self._profiles.values():
            l = profile.level.value
            level_counts[l] = level_counts.get(l, 0) + 1
        
        scores = [p.score for p in self._profiles.values()]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        return {
            "total_profiles": len(self._profiles),
            "average_score": avg_score,
            "level_distribution": level_counts,
            "total_events": len(self._events),
            "frozen_count": sum(1 for p in self._profiles.values() if p.frozen),
        }
