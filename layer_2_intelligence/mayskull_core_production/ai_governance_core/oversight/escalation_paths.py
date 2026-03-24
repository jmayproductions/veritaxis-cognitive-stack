# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Escalation Paths
# ═══════════════════════════════════════════════════════════════════════════════

"""
Escalation paths management.

Defines and manages escalation routes for governance.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List, Optional, Callable


class EscalationTrigger(Enum):
    """Triggers for escalation."""
    TIMEOUT = "timeout"
    THRESHOLD = "threshold"
    REQUEST = "request"
    AUTOMATIC = "automatic"
    CONFLICT = "conflict"
    EMERGENCY = "emergency"


class EscalationStatus(Enum):
    """Status of escalation."""
    ACTIVE = "active"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


@dataclass
class EscalationLevel:
    """Level in escalation path."""
    level: int
    name: str
    responders: List[str]
    timeout_hours: int
    authority: str


@dataclass
class EscalationPath:
    """Escalation path definition."""
    id: str
    name: str
    description: str
    levels: List[EscalationLevel]
    triggers: List[EscalationTrigger]
    auto_escalate: bool = True


@dataclass
class ActiveEscalation:
    """Active escalation instance."""
    id: str
    path_id: str
    current_level: int
    trigger: EscalationTrigger
    status: EscalationStatus
    context: Dict[str, Any]
    started: datetime
    updated: datetime
    resolved_by: Optional[str] = None
    resolution: Optional[str] = None


class EscalationPaths:
    """
    Escalation paths management.
    
    Manages escalation routes and active escalations.
    """
    
    def __init__(self):
        self._paths: Dict[str, EscalationPath] = {}
        self._escalations: Dict[str, ActiveEscalation] = {}
        self._escalation_counter = 0
        
        # Callbacks
        self._on_escalate: List[Callable] = []
        self._on_resolve: List[Callable] = []
        
        # Initialize default paths
        self._init_default_paths()
        
        # Statistics
        self._stats = {
            "total_escalations": 0,
            "active": 0,
            "resolved": 0,
            "avg_levels": 0,
        }
    
    def _init_default_paths(self) -> None:
        """Initialize default escalation paths."""
        # Operational escalation
        self.add_path(EscalationPath(
            id="operational",
            name="Operational Escalation",
            description="Standard operational escalation path",
            levels=[
                EscalationLevel(1, "Team Lead", ["team_lead"], 2, "team"),
                EscalationLevel(2, "Manager", ["manager"], 4, "department"),
                EscalationLevel(3, "Director", ["director"], 8, "division"),
                EscalationLevel(4, "Executive", ["cto", "coo"], 24, "executive"),
            ],
            triggers=[EscalationTrigger.TIMEOUT, EscalationTrigger.REQUEST],
        ))
        
        # Ethics escalation
        self.add_path(EscalationPath(
            id="ethics",
            name="Ethics Escalation",
            description="Ethics concern escalation path",
            levels=[
                EscalationLevel(1, "Ethics Officer", ["ethics_officer"], 4, "ethics"),
                EscalationLevel(2, "Ethics Committee", ["ethics_committee"], 24, "committee"),
                EscalationLevel(3, "Board Ethics", ["board_ethics"], 48, "board"),
            ],
            triggers=[EscalationTrigger.THRESHOLD, EscalationTrigger.REQUEST],
        ))
        
        # Emergency escalation
        self.add_path(EscalationPath(
            id="emergency",
            name="Emergency Escalation",
            description="Emergency response escalation",
            levels=[
                EscalationLevel(1, "Incident Response", ["incident_team"], 1, "incident"),
                EscalationLevel(2, "Crisis Management", ["crisis_team"], 2, "crisis"),
                EscalationLevel(3, "Executive Crisis", ["ceo", "cto"], 4, "executive"),
            ],
            triggers=[EscalationTrigger.EMERGENCY, EscalationTrigger.AUTOMATIC],
            auto_escalate=True,
        ))
    
    def escalate(
        self,
        path_id: str,
        trigger: EscalationTrigger,
        context: Dict[str, Any],
    ) -> Optional[ActiveEscalation]:
        """Start a new escalation."""
        if path_id not in self._paths:
            return None
        
        path = self._paths[path_id]
        
        if trigger not in path.triggers:
            return None
        
        self._escalation_counter += 1
        self._stats["total_escalations"] += 1
        self._stats["active"] += 1
        
        now = datetime.now()
        
        escalation = ActiveEscalation(
            id=f"ESC-{self._escalation_counter:06d}",
            path_id=path_id,
            current_level=1,
            trigger=trigger,
            status=EscalationStatus.ACTIVE,
            context=context,
            started=now,
            updated=now,
        )
        
        self._escalations[escalation.id] = escalation
        
        # Notify callbacks
        for callback in self._on_escalate:
            try:
                callback(escalation, path.levels[0])
            except Exception:
                pass
        
        return escalation
    
    def advance_escalation(
        self,
        escalation_id: str,
        reason: Optional[str] = None,
    ) -> Optional[ActiveEscalation]:
        """Advance escalation to next level."""
        if escalation_id not in self._escalations:
            return None
        
        escalation = self._escalations[escalation_id]
        
        if escalation.status != EscalationStatus.ACTIVE:
            return escalation
        
        path = self._paths[escalation.path_id]
        
        if escalation.current_level >= len(path.levels):
            return escalation  # Already at highest level
        
        escalation.current_level += 1
        escalation.updated = datetime.now()
        
        # Notify callbacks
        level = path.levels[escalation.current_level - 1]
        for callback in self._on_escalate:
            try:
                callback(escalation, level)
            except Exception:
                pass
        
        return escalation
    
    def resolve(
        self,
        escalation_id: str,
        resolved_by: str,
        resolution: str,
    ) -> Optional[ActiveEscalation]:
        """Resolve an escalation."""
        if escalation_id not in self._escalations:
            return None
        
        escalation = self._escalations[escalation_id]
        
        if escalation.status != EscalationStatus.ACTIVE:
            return escalation
        
        escalation.status = EscalationStatus.RESOLVED
        escalation.resolved_by = resolved_by
        escalation.resolution = resolution
        escalation.updated = datetime.now()
        
        self._stats["active"] -= 1
        self._stats["resolved"] += 1
        
        # Update average levels
        total_resolved = self._stats["resolved"]
        current_avg = self._stats["avg_levels"]
        self._stats["avg_levels"] = (
            (current_avg * (total_resolved - 1) + escalation.current_level) / total_resolved
        )
        
        # Notify callbacks
        for callback in self._on_resolve:
            try:
                callback(escalation)
            except Exception:
                pass
        
        return escalation
    
    def check_timeouts(self) -> List[ActiveEscalation]:
        """Check for escalations that should advance due to timeout."""
        advanced = []
        now = datetime.now()
        
        for escalation in self._escalations.values():
            if escalation.status != EscalationStatus.ACTIVE:
                continue
            
            path = self._paths.get(escalation.path_id)
            if not path or not path.auto_escalate:
                continue
            
            if escalation.current_level >= len(path.levels):
                continue
            
            level = path.levels[escalation.current_level - 1]
            timeout = timedelta(hours=level.timeout_hours)
            
            if now - escalation.updated > timeout:
                self.advance_escalation(escalation.id, "timeout")
                advanced.append(escalation)
        
        return advanced
    
    def add_path(self, path: EscalationPath) -> None:
        """Add an escalation path."""
        self._paths[path.id] = path
    
    def get_path(self, path_id: str) -> Optional[EscalationPath]:
        """Get an escalation path."""
        return self._paths.get(path_id)
    
    def on_escalate(self, callback: Callable) -> None:
        """Register callback for escalation events."""
        self._on_escalate.append(callback)
    
    def on_resolve(self, callback: Callable) -> None:
        """Register callback for resolution events."""
        self._on_resolve.append(callback)
    
    def get_active(self) -> List[ActiveEscalation]:
        """Get all active escalations."""
        return [
            e for e in self._escalations.values()
            if e.status == EscalationStatus.ACTIVE
        ]
    
    def get_escalation(self, escalation_id: str) -> Optional[ActiveEscalation]:
        """Get an escalation by ID."""
        return self._escalations.get(escalation_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get escalation statistics."""
        return {
            **self._stats,
            "paths": len(self._paths),
            "by_trigger": {
                t.value: len([
                    e for e in self._escalations.values()
                    if e.trigger == t
                ])
                for t in EscalationTrigger
            },
        }
