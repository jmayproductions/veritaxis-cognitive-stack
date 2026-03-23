# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Degradation Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set
from enum import Enum
import uuid


class DegradationLevel(str, Enum):
    """Degradation levels."""
    FULL = "full"           # All features available
    REDUCED = "reduced"     # Some features disabled
    MINIMAL = "minimal"     # Only core features
    EMERGENCY = "emergency" # Survival mode only


@dataclass
class Feature:
    """A system feature that can be degraded."""
    feature_id: str
    name: str
    required_level: DegradationLevel
    enabled: bool = True
    degraded_handler: Optional[Callable] = None


@dataclass
class DegradationEvent:
    """Record of degradation event."""
    event_id: str
    from_level: DegradationLevel
    to_level: DegradationLevel
    reason: str
    timestamp: datetime
    affected_features: List[str]


class DegradationEngine:
    """
    Manages graceful degradation for fault tolerance.
    
    Provides:
    - Feature-level degradation
    - Automatic degradation on failures
    - Recovery path
    """
    
    def __init__(
        self,
        initial_level: DegradationLevel = DegradationLevel.FULL,
    ):
        self._level = initial_level
        self._features: Dict[str, Feature] = {}
        self._events: List[DegradationEvent] = []
        self._failure_counts: Dict[str, int] = {}
        self._thresholds: Dict[DegradationLevel, int] = {
            DegradationLevel.FULL: 0,
            DegradationLevel.REDUCED: 3,
            DegradationLevel.MINIMAL: 7,
            DegradationLevel.EMERGENCY: 15,
        }
    
    @property
    def level(self) -> DegradationLevel:
        return self._level
    
    def register_feature(
        self,
        name: str,
        required_level: DegradationLevel = DegradationLevel.FULL,
        degraded_handler: Optional[Callable] = None,
    ) -> Feature:
        """Register a feature with degradation support."""
        feature = Feature(
            feature_id=str(uuid.uuid4()),
            name=name,
            required_level=required_level,
            degraded_handler=degraded_handler,
        )
        self._features[name] = feature
        self._update_feature_states()
        return feature
    
    def is_available(self, feature_name: str) -> bool:
        """Check if a feature is available at current degradation level."""
        if feature_name not in self._features:
            return True  # Unknown features are available
        
        feature = self._features[feature_name]
        return self._is_level_available(feature.required_level)
    
    def _is_level_available(self, required: DegradationLevel) -> bool:
        """Check if required level is available at current level."""
        levels = list(DegradationLevel)
        current_idx = levels.index(self._level)
        required_idx = levels.index(required)
        return current_idx <= required_idx
    
    def set_level(self, level: DegradationLevel, reason: str = "") -> None:
        """Set degradation level."""
        if level == self._level:
            return
        
        affected = self._get_affected_features(self._level, level)
        
        event = DegradationEvent(
            event_id=str(uuid.uuid4()),
            from_level=self._level,
            to_level=level,
            reason=reason,
            timestamp=datetime.now(),
            affected_features=affected,
        )
        self._events.append(event)
        
        self._level = level
        self._update_feature_states()
    
    def _get_affected_features(
        self,
        from_level: DegradationLevel,
        to_level: DegradationLevel,
    ) -> List[str]:
        """Get features affected by level change."""
        affected = []
        for name, feature in self._features.items():
            from_available = self._is_level_at(from_level, feature.required_level)
            to_available = self._is_level_at(to_level, feature.required_level)
            if from_available != to_available:
                affected.append(name)
        return affected
    
    def _is_level_at(
        self,
        current: DegradationLevel,
        required: DegradationLevel,
    ) -> bool:
        """Check availability at a specific level."""
        levels = list(DegradationLevel)
        return levels.index(current) <= levels.index(required)
    
    def _update_feature_states(self) -> None:
        """Update feature enabled states based on current level."""
        for feature in self._features.values():
            feature.enabled = self._is_level_available(feature.required_level)
    
    def record_failure(
        self,
        component: str,
        auto_degrade: bool = True,
    ) -> None:
        """Record a component failure."""
        self._failure_counts[component] = self._failure_counts.get(component, 0) + 1
        
        if auto_degrade:
            total_failures = sum(self._failure_counts.values())
            new_level = self._determine_level(total_failures)
            if new_level != self._level:
                self.set_level(
                    new_level,
                    reason=f"Auto-degradation: {total_failures} total failures",
                )
    
    def _determine_level(self, failures: int) -> DegradationLevel:
        """Determine appropriate level based on failures."""
        for level in reversed(list(DegradationLevel)):
            if failures >= self._thresholds[level]:
                return level
        return DegradationLevel.FULL
    
    def record_recovery(self, component: str) -> None:
        """Record a component recovery."""
        if component in self._failure_counts:
            self._failure_counts[component] = max(0, self._failure_counts[component] - 1)
    
    def recover(self) -> bool:
        """Attempt to recover to a better degradation level."""
        levels = list(DegradationLevel)
        current_idx = levels.index(self._level)
        
        if current_idx > 0:
            better_level = levels[current_idx - 1]
            self.set_level(better_level, reason="Manual recovery attempt")
            return True
        return False
    
    def reset_failures(self) -> None:
        """Reset failure counts."""
        self._failure_counts.clear()
    
    def get_feature(
        self,
        name: str,
        fallback: Optional[Callable] = None,
    ) -> Optional[Callable]:
        """Get feature handler or fallback."""
        if name not in self._features:
            return fallback
        
        feature = self._features[name]
        if feature.enabled:
            return None  # Use primary handler
        return feature.degraded_handler or fallback
    
    def set_threshold(self, level: DegradationLevel, threshold: int) -> None:
        """Set failure threshold for a level."""
        self._thresholds[level] = threshold
    
    def get_events(
        self,
        limit: int = 100,
    ) -> List[DegradationEvent]:
        """Get degradation events."""
        return self._events[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get degradation statistics."""
        return {
            "current_level": self._level.value,
            "total_features": len(self._features),
            "enabled_features": sum(1 for f in self._features.values() if f.enabled),
            "disabled_features": sum(1 for f in self._features.values() if not f.enabled),
            "total_failures": sum(self._failure_counts.values()),
            "events_count": len(self._events),
        }
