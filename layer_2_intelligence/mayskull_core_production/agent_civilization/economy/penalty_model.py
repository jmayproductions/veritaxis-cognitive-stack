# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Penalty Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class PenaltyType(str, Enum):
    """Types of penalties."""
    POINT_DEDUCTION = "point_deduction"
    ACCESS_RESTRICTION = "access_restriction"
    CAPABILITY_REDUCTION = "capability_reduction"
    PRIORITY_REDUCTION = "priority_reduction"
    PROBATION = "probation"
    SUSPENSION = "suspension"


class PenaltySeverity(str, Enum):
    """Severity of penalties."""
    MINOR = "minor"
    MODERATE = "moderate"
    MAJOR = "major"
    SEVERE = "severe"
    CRITICAL = "critical"


@dataclass
class Penalty:
    """A penalty applied to an agent."""
    penalty_id: str
    agent_id: str
    penalty_type: PenaltyType
    severity: PenaltySeverity
    points_deducted: float
    reason: str
    applied_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    is_active: bool = True
    appealed: bool = False
    appeal_result: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Violation:
    """A violation record."""
    violation_id: str
    agent_id: str
    violation_type: str
    description: str
    detected_at: datetime
    penalty_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class PenaltyModel:
    """
    Penalty management model.
    
    Provides:
    - Violation tracking
    - Penalty application
    - Appeal management
    """
    
    def __init__(self):
        self._penalties: Dict[str, Penalty] = {}
        self._violations: Dict[str, Violation] = {}
        self._agent_violations: Dict[str, List[str]] = {}
        self._agent_points_deducted: Dict[str, float] = {}
        
        # Severity to point deduction mapping
        self._severity_deductions = {
            PenaltySeverity.MINOR: 5,
            PenaltySeverity.MODERATE: 20,
            PenaltySeverity.MAJOR: 50,
            PenaltySeverity.SEVERE: 100,
            PenaltySeverity.CRITICAL: 500,
        }
    
    def set_severity_deduction(
        self,
        severity: PenaltySeverity,
        deduction: float,
    ) -> None:
        """Set point deduction for severity level."""
        self._severity_deductions[severity] = deduction
    
    def record_violation(
        self,
        agent_id: str,
        violation_type: str,
        description: str,
    ) -> Violation:
        """Record a violation."""
        violation = Violation(
            violation_id=str(uuid.uuid4()),
            agent_id=agent_id,
            violation_type=violation_type,
            description=description,
            detected_at=datetime.now(),
        )
        
        self._violations[violation.violation_id] = violation
        
        if agent_id not in self._agent_violations:
            self._agent_violations[agent_id] = []
        self._agent_violations[agent_id].append(violation.violation_id)
        
        return violation
    
    def apply_penalty(
        self,
        agent_id: str,
        penalty_type: PenaltyType,
        severity: PenaltySeverity,
        reason: str,
        violation_id: Optional[str] = None,
        points_override: Optional[float] = None,
        duration_hours: Optional[int] = None,
    ) -> Penalty:
        """Apply a penalty to an agent."""
        points = points_override or self._severity_deductions.get(severity, 10)
        
        expires_at = None
        if duration_hours:
            from datetime import timedelta
            expires_at = datetime.now() + timedelta(hours=duration_hours)
        
        penalty = Penalty(
            penalty_id=str(uuid.uuid4()),
            agent_id=agent_id,
            penalty_type=penalty_type,
            severity=severity,
            points_deducted=points,
            reason=reason,
            expires_at=expires_at,
        )
        
        self._penalties[penalty.penalty_id] = penalty
        
        # Link to violation
        if violation_id and violation_id in self._violations:
            self._violations[violation_id].penalty_id = penalty.penalty_id
        
        # Update agent points
        if agent_id not in self._agent_points_deducted:
            self._agent_points_deducted[agent_id] = 0
        self._agent_points_deducted[agent_id] += points
        
        return penalty
    
    def appeal_penalty(
        self,
        penalty_id: str,
        appeal_reason: str,
    ) -> bool:
        """Appeal a penalty."""
        if penalty_id not in self._penalties:
            return False
        
        penalty = self._penalties[penalty_id]
        penalty.appealed = True
        penalty.metadata["appeal_reason"] = appeal_reason
        penalty.metadata["appeal_date"] = datetime.now().isoformat()
        
        return True
    
    def resolve_appeal(
        self,
        penalty_id: str,
        upheld: bool,
        explanation: str,
    ) -> bool:
        """Resolve a penalty appeal."""
        if penalty_id not in self._penalties:
            return False
        
        penalty = self._penalties[penalty_id]
        
        if not penalty.appealed:
            return False
        
        penalty.appeal_result = "upheld" if upheld else "overturned"
        penalty.metadata["appeal_explanation"] = explanation
        
        if not upheld:
            # Overturn penalty
            penalty.is_active = False
            
            # Refund points
            agent_id = penalty.agent_id
            if agent_id in self._agent_points_deducted:
                self._agent_points_deducted[agent_id] -= penalty.points_deducted
        
        return True
    
    def expire_penalties(self) -> List[str]:
        """Expire penalties past their expiration."""
        expired = []
        now = datetime.now()
        
        for penalty in self._penalties.values():
            if penalty.is_active and penalty.expires_at and now > penalty.expires_at:
                penalty.is_active = False
                expired.append(penalty.penalty_id)
        
        return expired
    
    def get_active_penalties(self, agent_id: str) -> List[Penalty]:
        """Get active penalties for an agent."""
        return [
            p for p in self._penalties.values()
            if p.agent_id == agent_id and p.is_active
        ]
    
    def get_violation_count(self, agent_id: str) -> int:
        """Get violation count for an agent."""
        return len(self._agent_violations.get(agent_id, []))
    
    def get_total_deductions(self, agent_id: str) -> float:
        """Get total points deducted for an agent."""
        return self._agent_points_deducted.get(agent_id, 0)
    
    def is_on_probation(self, agent_id: str) -> bool:
        """Check if agent is on probation."""
        for p in self.get_active_penalties(agent_id):
            if p.penalty_type == PenaltyType.PROBATION:
                return True
        return False
    
    def is_suspended(self, agent_id: str) -> bool:
        """Check if agent is suspended."""
        for p in self.get_active_penalties(agent_id):
            if p.penalty_type == PenaltyType.SUSPENSION:
                return True
        return False
    
    def get_stats(self) -> Dict[str, Any]:
        """Get penalty model statistics."""
        by_type = {}
        by_severity = {}
        
        for p in self._penalties.values():
            by_type[p.penalty_type.value] = by_type.get(p.penalty_type.value, 0) + 1
            by_severity[p.severity.value] = by_severity.get(p.severity.value, 0) + 1
        
        return {
            "total_penalties": len(self._penalties),
            "active": sum(1 for p in self._penalties.values() if p.is_active),
            "total_violations": len(self._violations),
            "appeals_pending": sum(1 for p in self._penalties.values() if p.appealed and not p.appeal_result),
            "total_points_deducted": sum(self._agent_points_deducted.values()),
            "by_type": by_type,
            "by_severity": by_severity,
        }
