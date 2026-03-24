"""
OverrideLog - Human Corrections
================================

Human judgment is treated as signal, correction, calibration data.
Not as embarrassment.

Human overrides are sacred.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum


class OverrideType(Enum):
    """Type of human override."""
    CORRECTION = "correction"          # Human corrected the output
    REJECTION = "rejection"            # Human rejected the output entirely
    MODIFICATION = "modification"      # Human modified the output
    ESCALATION_OVERRIDE = "escalation_override"  # Human overrode escalation decision
    CONFIDENCE_ADJUSTMENT = "confidence_adjustment"  # Human adjusted confidence
    ROUTING_OVERRIDE = "routing_override"  # Human changed routing decision
    POLICY_OVERRIDE = "policy_override"   # Human overrode policy
    ABSTENTION_OVERRIDE = "abstention_override"  # Human overrode abstention


class OverrideSeverity(Enum):
    """Severity of the override."""
    MINOR = "minor"           # Small adjustment
    MODERATE = "moderate"     # Significant change
    MAJOR = "major"           # Fundamental change
    CRITICAL = "critical"     # System was dangerously wrong


@dataclass
class OverrideRecord:
    """A record of a human override."""
    override_id: str
    decision_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Who overrode
    human_id: str = ""
    human_role: str = ""
    
    # What was overridden
    override_type: OverrideType = OverrideType.CORRECTION
    severity: OverrideSeverity = OverrideSeverity.MODERATE
    
    # Before/after
    original_output: str = ""
    corrected_output: str = ""
    confidence_before: float = 0.0
    confidence_after: float = 0.0
    
    # Rationale
    rationale: str = ""
    rationale_category: str = ""  # "factual_error", "reasoning_flaw", "tone", etc.
    
    # Context
    domain: str = ""
    mode: str = "default"
    
    # MEM-003: Add causality tracking
    previous_decision: str = ""  # What system decided before the override
    trigger_reason: str = ""     # Why the override was needed (root cause)
    system_state: Dict[str, Any] = field(default_factory=dict)  # System context at time of override
    
    # Learning signal
    should_learn: bool = True
    learning_priority: int = 1  # 1-5, higher = more important
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "override_id": self.override_id,
            "decision_id": self.decision_id,
            "timestamp": self.timestamp.isoformat(),
            "override_type": self.override_type.value,
            "severity": self.severity.value,
            "confidence_before": self.confidence_before,
            "confidence_after": self.confidence_after,
            "rationale": self.rationale,
            "domain": self.domain,
            "previous_decision": self.previous_decision,
            "trigger_reason": self.trigger_reason,
        }
    
    @property
    def confidence_delta(self) -> float:
        return self.confidence_after - self.confidence_before
    
    @property
    def was_overconfident(self) -> bool:
        """System was more confident than it should have been."""
        return self.confidence_before > 0.6 and self.severity in (
            OverrideSeverity.MAJOR, OverrideSeverity.CRITICAL
        )


class OverrideLog:
    """
    Stores human overrides as first-class learning data.
    
    Human judgment is:
    - Signal for improvement
    - Correction data
    - Calibration input
    """
    
    def __init__(self, max_records: int = 50000):
        self.max_records = max_records
        self._records: Dict[str, OverrideRecord] = {}
        self._by_decision: Dict[str, List[str]] = {}
        self._by_type: Dict[OverrideType, List[str]] = {}
        self._by_domain: Dict[str, List[str]] = {}
        self._by_human: Dict[str, List[str]] = {}
        self._override_counter = 0
    
    def _next_id(self) -> str:
        self._override_counter += 1
        return f"OVR_{self._override_counter:08d}"
    
    def record(
        self,
        decision_id: str,
        override_type: OverrideType,
        rationale: str,
        human_id: str = "",
        severity: OverrideSeverity = OverrideSeverity.MODERATE,
        original_output: str = "",
        corrected_output: str = "",
        confidence_before: float = 0.0,
        confidence_after: float = 0.0,
        domain: str = "",
        mode: str = "default",
        rationale_category: str = "",
        previous_decision: str = "",
        trigger_reason: str = "",
        system_state: Optional[Dict[str, Any]] = None,
    ) -> OverrideRecord:
        """Record a human override."""
        override_id = self._next_id()
        
        record = OverrideRecord(
            override_id=override_id,
            decision_id=decision_id,
            override_type=override_type,
            severity=severity,
            human_id=human_id,
            original_output=original_output,
            corrected_output=corrected_output,
            confidence_before=confidence_before,
            confidence_after=confidence_after,
            rationale=rationale,
            rationale_category=rationale_category,
            domain=domain,
            mode=mode,
            previous_decision=previous_decision,  # MEM-003: Track previous decision
            trigger_reason=trigger_reason,         # MEM-003: Track what triggered override
            system_state=system_state or {},       # MEM-003: Store system context
            learning_priority=self._compute_priority(severity, override_type),
        )
        
        self._records[override_id] = record
        
        # Index
        if decision_id not in self._by_decision:
            self._by_decision[decision_id] = []
        self._by_decision[decision_id].append(override_id)
        
        if override_type not in self._by_type:
            self._by_type[override_type] = []
        self._by_type[override_type].append(override_id)
        
        if domain:
            if domain not in self._by_domain:
                self._by_domain[domain] = []
            self._by_domain[domain].append(override_id)
        
        if human_id:
            if human_id not in self._by_human:
                self._by_human[human_id] = []
            self._by_human[human_id].append(override_id)
        
        return record
    
    def get(self, override_id: str) -> Optional[OverrideRecord]:
        return self._records.get(override_id)
    
    def get_by_decision(self, decision_id: str) -> List[OverrideRecord]:
        ids = self._by_decision.get(decision_id, [])
        return [self._records[oid] for oid in ids if oid in self._records]
    
    def get_by_type(self, override_type: OverrideType, limit: int = 100) -> List[OverrideRecord]:
        ids = self._by_type.get(override_type, [])[-limit:]
        return [self._records[oid] for oid in ids if oid in self._records]
    
    def get_by_domain(self, domain: str, limit: int = 100) -> List[OverrideRecord]:
        ids = self._by_domain.get(domain, [])[-limit:]
        return [self._records[oid] for oid in ids if oid in self._records]
    
    def get_critical(self, limit: int = 100) -> List[OverrideRecord]:
        """Get critical overrides."""
        critical = [
            r for r in self._records.values()
            if r.severity == OverrideSeverity.CRITICAL
        ]
        return sorted(critical, key=lambda x: x.timestamp, reverse=True)[:limit]
    
    def get_high_priority_learning(self, limit: int = 50) -> List[OverrideRecord]:
        """Get overrides with highest learning priority."""
        learnable = [r for r in self._records.values() if r.should_learn]
        return sorted(learnable, key=lambda x: x.learning_priority, reverse=True)[:limit]
    
    def override_rate(self, domain: str, days: int = 30) -> float:
        """Calculate override rate for a domain."""
        cutoff = datetime.utcnow().timestamp() - (days * 86400)
        overrides = self.get_by_domain(domain, limit=1000)
        recent = [o for o in overrides if o.timestamp.timestamp() > cutoff]
        return len(recent) / max(days, 1)
    
    def overconfidence_pattern(self, domain: str) -> Dict[str, Any]:
        """Analyze overconfidence pattern for domain."""
        overrides = self.get_by_domain(domain, limit=500)
        overconfident = [o for o in overrides if o.was_overconfident]
        
        avg_confidence = 0.0
        if overconfident:
            avg_confidence = sum(o.confidence_before for o in overconfident) / len(overconfident)
        
        return {
            "total_overrides": len(overrides),
            "overconfident_count": len(overconfident),
            "overconfidence_rate": len(overconfident) / len(overrides) if overrides else 0.0,
            "avg_overconfident_confidence": avg_confidence,
        }
    
    def count(self) -> int:
        return len(self._records)
    
    def _compute_priority(self, severity: OverrideSeverity, override_type: OverrideType) -> int:
        base = {
            OverrideSeverity.MINOR: 1,
            OverrideSeverity.MODERATE: 2,
            OverrideSeverity.MAJOR: 4,
            OverrideSeverity.CRITICAL: 5,
        }.get(severity, 2)
        
        type_boost = {
            OverrideType.REJECTION: 1,
            OverrideType.ESCALATION_OVERRIDE: 1,
        }.get(override_type, 0)
        
        return min(base + type_boost, 5)


def create_override_log(max_records: int = 50000) -> OverrideLog:
    """Factory function."""
    return OverrideLog(max_records=max_records)
