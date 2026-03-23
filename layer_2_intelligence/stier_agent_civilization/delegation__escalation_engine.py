# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Escalation Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class EscalationLevel(str, Enum):
    """Escalation levels."""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    EMERGENCY = "emergency"


class EscalationStatus(str, Enum):
    """Status of an escalation."""
    PENDING = "pending"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    EXPIRED = "expired"


@dataclass
class Escalation:
    """An escalation event."""
    escalation_id: str
    source_agent: str
    target_agent: str
    level: EscalationLevel
    reason: str
    context: Dict[str, Any]
    status: EscalationStatus = EscalationStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution: Optional[str] = None
    auto_escalate_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class EscalationEngine:
    """
    Engine for handling escalations.
    
    Provides:
    - Escalation creation
    - Level management
    - Auto-escalation
    """
    
    # Default timeouts by level (in minutes)
    DEFAULT_TIMEOUTS = {
        EscalationLevel.INFO: 60,
        EscalationLevel.LOW: 30,
        EscalationLevel.MEDIUM: 15,
        EscalationLevel.HIGH: 5,
        EscalationLevel.CRITICAL: 2,
        EscalationLevel.EMERGENCY: 1,
    }
    
    def __init__(self):
        self._escalations: Dict[str, Escalation] = {}
        self._by_target: Dict[str, List[str]] = {}
        self._chains: Dict[str, List[str]] = {}  # Level -> ordered targets
        self._handlers: Dict[EscalationLevel, Callable] = {}
        self._timeouts = self.DEFAULT_TIMEOUTS.copy()
    
    def set_escalation_chain(
        self,
        level: EscalationLevel,
        targets: List[str],
    ) -> None:
        """Set escalation chain for a level."""
        self._chains[level.value] = targets
    
    def register_handler(
        self,
        level: EscalationLevel,
        handler: Callable[[Escalation], None],
    ) -> None:
        """Register handler for escalation level."""
        self._handlers[level] = handler
    
    def escalate(
        self,
        source_agent: str,
        reason: str,
        level: EscalationLevel = EscalationLevel.MEDIUM,
        context: Optional[Dict[str, Any]] = None,
        target_agent: Optional[str] = None,
    ) -> Escalation:
        """Create an escalation."""
        # Determine target
        if not target_agent:
            chain = self._chains.get(level.value, [])
            target_agent = chain[0] if chain else "system"
        
        # Calculate auto-escalate time
        timeout = self._timeouts.get(level, 15)
        auto_escalate = datetime.now() + timedelta(minutes=timeout)
        
        escalation = Escalation(
            escalation_id=str(uuid.uuid4()),
            source_agent=source_agent,
            target_agent=target_agent,
            level=level,
            reason=reason,
            context=context or {},
            auto_escalate_at=auto_escalate,
        )
        
        self._escalations[escalation.escalation_id] = escalation
        
        if target_agent not in self._by_target:
            self._by_target[target_agent] = []
        self._by_target[target_agent].append(escalation.escalation_id)
        
        # Trigger handler
        if level in self._handlers:
            try:
                self._handlers[level](escalation)
            except Exception:
                pass
        
        return escalation
    
    def acknowledge(self, escalation_id: str, agent_id: str) -> bool:
        """Acknowledge an escalation."""
        if escalation_id not in self._escalations:
            return False
        
        escalation = self._escalations[escalation_id]
        if escalation.target_agent != agent_id:
            return False
        
        escalation.status = EscalationStatus.ACKNOWLEDGED
        escalation.acknowledged_at = datetime.now()
        
        return True
    
    def resolve(
        self,
        escalation_id: str,
        resolution: str,
    ) -> bool:
        """Resolve an escalation."""
        if escalation_id not in self._escalations:
            return False
        
        escalation = self._escalations[escalation_id]
        escalation.status = EscalationStatus.RESOLVED
        escalation.resolved_at = datetime.now()
        escalation.resolution = resolution
        
        return True
    
    def auto_escalate(self) -> List[Escalation]:
        """Process auto-escalations."""
        now = datetime.now()
        escalated = []
        
        for escalation in self._escalations.values():
            if escalation.status != EscalationStatus.PENDING:
                continue
            if not escalation.auto_escalate_at:
                continue
            if now < escalation.auto_escalate_at:
                continue
            
            # Find next target in chain
            chain = self._chains.get(escalation.level.value, [])
            if escalation.target_agent in chain:
                idx = chain.index(escalation.target_agent)
                if idx + 1 < len(chain):
                    # Escalate to next
                    escalation.target_agent = chain[idx + 1]
                    escalation.auto_escalate_at = now + timedelta(
                        minutes=self._timeouts.get(escalation.level, 15) // 2
                    )
                    escalated.append(escalation)
                else:
                    # End of chain - upgrade level
                    new_level = self._next_level(escalation.level)
                    if new_level:
                        escalation.level = new_level
                        new_chain = self._chains.get(new_level.value, [])
                        if new_chain:
                            escalation.target_agent = new_chain[0]
                        escalated.append(escalation)
        
        return escalated
    
    def _next_level(self, current: EscalationLevel) -> Optional[EscalationLevel]:
        """Get next escalation level."""
        levels = list(EscalationLevel)
        idx = levels.index(current)
        if idx + 1 < len(levels):
            return levels[idx + 1]
        return None
    
    def get_pending(self, agent_id: str) -> List[Escalation]:
        """Get pending escalations for an agent."""
        esc_ids = self._by_target.get(agent_id, [])
        return [
            self._escalations[eid]
            for eid in esc_ids
            if eid in self._escalations
            and self._escalations[eid].status == EscalationStatus.PENDING
        ]
    
    def get_by_level(self, level: EscalationLevel) -> List[Escalation]:
        """Get escalations by level."""
        return [e for e in self._escalations.values() if e.level == level]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get escalation statistics."""
        by_level = {}
        by_status = {}
        
        for e in self._escalations.values():
            by_level[e.level.value] = by_level.get(e.level.value, 0) + 1
            by_status[e.status.value] = by_status.get(e.status.value, 0) + 1
        
        return {
            "total_escalations": len(self._escalations),
            "by_level": by_level,
            "by_status": by_status,
            "chains_configured": len(self._chains),
        }
