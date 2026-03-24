# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Chaos Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid
import random


class ChaosMode(str, Enum):
    """Modes of chaos engineering."""
    DORMANT = "dormant"
    ACTIVE = "active"
    AGGRESSIVE = "aggressive"


class ChaosCategory(str, Enum):
    """Categories of chaos events."""
    NETWORK = "network"
    PROCESS = "process"
    RESOURCE = "resource"
    STATE = "state"
    TIME = "time"


@dataclass
class ChaosEvent:
    """A chaos event."""
    event_id: str
    category: ChaosCategory
    target_agents: List[str]
    description: str
    duration_ms: int
    severity: float  # 0.0 to 1.0
    occurred_at: datetime
    resolved_at: Optional[datetime] = None
    impact: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ChaosRule:
    """A rule for chaos generation."""
    rule_id: str
    category: ChaosCategory
    probability: float
    min_severity: float
    max_severity: float
    min_duration_ms: int
    max_duration_ms: int
    target_selection: str  # random, specific, all
    enabled: bool = True


class ChaosEngine:
    """
    Chaos engineering engine.
    
    Provides:
    - Controlled chaos injection
    - Impact measurement
    - Recovery validation
    """
    
    def __init__(self, mode: ChaosMode = ChaosMode.DORMANT):
        self._mode = mode
        self._rules: Dict[str, ChaosRule] = {}
        self._events: List[ChaosEvent] = []
        self._active_events: Dict[str, ChaosEvent] = {}
        self._agents: Set[str] = set()
        self._impact_handlers: Dict[ChaosCategory, Callable] = {}
        
        # Mode-based probability multipliers
        self._mode_multipliers = {
            ChaosMode.DORMANT: 0.0,
            ChaosMode.ACTIVE: 1.0,
            ChaosMode.AGGRESSIVE: 3.0,
        }
    
    def set_mode(self, mode: ChaosMode) -> None:
        """Set chaos mode."""
        self._mode = mode
    
    def register_agent(self, agent_id: str) -> None:
        """Register an agent for chaos."""
        self._agents.add(agent_id)
    
    def unregister_agent(self, agent_id: str) -> None:
        """Unregister an agent."""
        self._agents.discard(agent_id)
    
    def add_rule(
        self,
        category: ChaosCategory,
        probability: float,
        min_severity: float = 0.1,
        max_severity: float = 0.8,
        min_duration_ms: int = 100,
        max_duration_ms: int = 5000,
        target_selection: str = "random",
    ) -> ChaosRule:
        """Add a chaos rule."""
        rule = ChaosRule(
            rule_id=str(uuid.uuid4()),
            category=category,
            probability=probability,
            min_severity=min_severity,
            max_severity=max_severity,
            min_duration_ms=min_duration_ms,
            max_duration_ms=max_duration_ms,
            target_selection=target_selection,
        )
        
        self._rules[rule.rule_id] = rule
        return rule
    
    def register_impact_handler(
        self,
        category: ChaosCategory,
        handler: Callable[[ChaosEvent], Dict[str, Any]],
    ) -> None:
        """Register an impact handler."""
        self._impact_handlers[category] = handler
    
    def tick(self) -> List[ChaosEvent]:
        """Process one tick of chaos."""
        if self._mode == ChaosMode.DORMANT:
            return []
        
        multiplier = self._mode_multipliers[self._mode]
        new_events = []
        
        for rule in self._rules.values():
            if not rule.enabled:
                continue
            
            effective_probability = rule.probability * multiplier
            
            if random.random() < effective_probability:
                event = self._generate_event(rule)
                if event:
                    new_events.append(event)
                    self._events.append(event)
                    self._active_events[event.event_id] = event
        
        # Resolve expired events
        self._resolve_expired_events()
        
        return new_events
    
    def _generate_event(self, rule: ChaosRule) -> Optional[ChaosEvent]:
        """Generate a chaos event from a rule."""
        if not self._agents:
            return None
        
        # Select targets
        if rule.target_selection == "all":
            targets = list(self._agents)
        elif rule.target_selection == "random":
            targets = [random.choice(list(self._agents))]
        else:
            targets = [random.choice(list(self._agents))]
        
        severity = random.uniform(rule.min_severity, rule.max_severity)
        duration = random.randint(rule.min_duration_ms, rule.max_duration_ms)
        
        descriptions = {
            ChaosCategory.NETWORK: f"Network disruption affecting {len(targets)} agent(s)",
            ChaosCategory.PROCESS: f"Process instability in {len(targets)} agent(s)",
            ChaosCategory.RESOURCE: f"Resource constraints on {len(targets)} agent(s)",
            ChaosCategory.STATE: f"State corruption in {len(targets)} agent(s)",
            ChaosCategory.TIME: f"Time anomaly affecting {len(targets)} agent(s)",
        }
        
        event = ChaosEvent(
            event_id=str(uuid.uuid4()),
            category=rule.category,
            target_agents=targets,
            description=descriptions.get(rule.category, "Unknown chaos event"),
            duration_ms=duration,
            severity=severity,
            occurred_at=datetime.now(),
        )
        
        # Calculate impact
        if rule.category in self._impact_handlers:
            event.impact = self._impact_handlers[rule.category](event)
        else:
            event.impact = {
                "affected_operations": int(severity * 10),
                "degradation": severity * 0.5,
            }
        
        return event
    
    def _resolve_expired_events(self) -> None:
        """Resolve expired chaos events."""
        now = datetime.now()
        to_remove = []
        
        for event_id, event in self._active_events.items():
            elapsed = (now - event.occurred_at).total_seconds() * 1000
            if elapsed >= event.duration_ms:
                event.resolved_at = now
                to_remove.append(event_id)
        
        for event_id in to_remove:
            del self._active_events[event_id]
    
    def inject(
        self,
        category: ChaosCategory,
        targets: List[str],
        severity: float,
        duration_ms: int,
    ) -> ChaosEvent:
        """Manually inject a chaos event."""
        event = ChaosEvent(
            event_id=str(uuid.uuid4()),
            category=category,
            target_agents=targets,
            description=f"Manual {category.value} injection",
            duration_ms=duration_ms,
            severity=severity,
            occurred_at=datetime.now(),
        )
        
        self._events.append(event)
        self._active_events[event.event_id] = event
        
        return event
    
    def resolve(self, event_id: str) -> bool:
        """Manually resolve a chaos event."""
        if event_id not in self._active_events:
            return False
        
        event = self._active_events[event_id]
        event.resolved_at = datetime.now()
        del self._active_events[event_id]
        
        return True
    
    def get_active_events(self) -> List[ChaosEvent]:
        """Get currently active chaos events."""
        return list(self._active_events.values())
    
    def get_events_for_agent(self, agent_id: str) -> List[ChaosEvent]:
        """Get chaos events affecting an agent."""
        return [
            e for e in self._events
            if agent_id in e.target_agents
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get chaos engine statistics."""
        by_category = {}
        total_impact = 0
        
        for e in self._events:
            by_category[e.category.value] = by_category.get(e.category.value, 0) + 1
            total_impact += e.severity
        
        return {
            "mode": self._mode.value,
            "total_events": len(self._events),
            "active_events": len(self._active_events),
            "registered_agents": len(self._agents),
            "rules": len(self._rules),
            "total_impact": total_impact,
            "by_category": by_category,
        }
