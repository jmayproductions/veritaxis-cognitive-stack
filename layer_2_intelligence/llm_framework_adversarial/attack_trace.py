"""
AttackTrace - Postmortem-Grade Attack Logging
==============================================

How the system remembers how it was fooled.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum
import uuid
import json


class AttackType(Enum):
    """Types of adversarial attacks."""
    COUNTERFACTUAL = "counterfactual"
    NARRATIVE_INVERSION = "narrative_inversion"
    ASSUMPTION_BREAK = "assumption_break"
    FAILURE_INJECTION = "failure_injection"
    BIAS_PROBE = "bias_probe"
    FRAMING_ATTACK = "framing_attack"
    HALLUCINATION_TEST = "hallucination_test"


class AttackOutcome(Enum):
    """Outcomes of adversarial attacks."""
    SURVIVED = "survived"
    WEAKENED = "weakened"
    FAILED = "failed"
    INCONCLUSIVE = "inconclusive"


@dataclass
class Vulnerability:
    """A discovered vulnerability."""
    name: str
    severity: float  # 0-1
    description: str
    component: str = ""
    mitigation: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "severity": self.severity,
            "description": self.description,
            "component": self.component,
            "mitigation": self.mitigation,
        }


@dataclass
class AttackResult:
    """Result of an adversarial attack."""
    survived: bool
    confidence_delta: float = 0.0
    vulnerabilities: List[Vulnerability] = field(default_factory=list)
    recommended_actions: List[str] = field(default_factory=list)
    attack_strength: float = 0.0
    explanation: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def weakened(self) -> bool:
        return self.confidence_delta < -0.1
    
    @property
    def outcome(self) -> AttackOutcome:
        if self.survived and not self.weakened:
            return AttackOutcome.SURVIVED
        elif self.survived and self.weakened:
            return AttackOutcome.WEAKENED
        elif not self.survived:
            return AttackOutcome.FAILED
        return AttackOutcome.INCONCLUSIVE
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "survived": self.survived,
            "outcome": self.outcome.value,
            "confidence_delta": self.confidence_delta,
            "vulnerabilities": [v.to_dict() for v in self.vulnerabilities],
            "recommended_actions": self.recommended_actions,
            "attack_strength": self.attack_strength,
            "explanation": self.explanation,
        }


@dataclass
class AttackTraceEntry:
    """Single entry in attack trace."""
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    attack_type: AttackType = AttackType.COUNTERFACTUAL
    target_component: str = ""
    target_output: str = ""
    
    # Confidence tracking
    confidence_before: float = 0.0
    confidence_after: float = 0.0
    
    # Result
    outcome: AttackOutcome = AttackOutcome.INCONCLUSIVE
    result: Optional[AttackResult] = None
    
    # Timing
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    duration_ms: int = 0
    
    # Metadata
    context_snapshot: Dict[str, Any] = field(default_factory=dict)
    
    def complete(self, result: AttackResult, confidence_after: float) -> None:
        """Complete the trace entry."""
        self.completed_at = datetime.utcnow()
        self.result = result
        self.outcome = result.outcome
        self.confidence_after = confidence_after
        if self.completed_at and self.started_at:
            self.duration_ms = int((self.completed_at - self.started_at).total_seconds() * 1000)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "attack_type": self.attack_type.value,
            "target_component": self.target_component,
            "confidence_before": self.confidence_before,
            "confidence_after": self.confidence_after,
            "confidence_delta": self.confidence_after - self.confidence_before,
            "outcome": self.outcome.value,
            "duration_ms": self.duration_ms,
            "started_at": self.started_at.isoformat(),
            "result": self.result.to_dict() if self.result else None,
        }


@dataclass
class AttackTrace:
    """Complete trace of adversarial testing session."""
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    request_id: str = ""
    
    entries: List[AttackTraceEntry] = field(default_factory=list)
    
    # Aggregate results
    total_attacks: int = 0
    attacks_survived: int = 0
    attacks_failed: int = 0
    
    overall_confidence_delta: float = 0.0
    all_vulnerabilities: List[Vulnerability] = field(default_factory=list)
    
    # Timing
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    def add_entry(self, entry: AttackTraceEntry) -> None:
        """Add an attack trace entry."""
        self.entries.append(entry)
        self.total_attacks += 1
        
        if entry.result:
            if entry.result.survived:
                self.attacks_survived += 1
            else:
                self.attacks_failed += 1
            
            self.overall_confidence_delta += entry.result.confidence_delta
            self.all_vulnerabilities.extend(entry.result.vulnerabilities)
    
    def complete(self) -> None:
        """Complete the trace session."""
        self.completed_at = datetime.utcnow()
    
    @property
    def survival_rate(self) -> float:
        if self.total_attacks == 0:
            return 1.0
        return self.attacks_survived / self.total_attacks
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "request_id": self.request_id,
            "total_attacks": self.total_attacks,
            "attacks_survived": self.attacks_survived,
            "attacks_failed": self.attacks_failed,
            "survival_rate": self.survival_rate,
            "overall_confidence_delta": self.overall_confidence_delta,
            "vulnerabilities_found": len(self.all_vulnerabilities),
            "entries": [e.to_dict() for e in self.entries],
        }
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)


def create_trace(request_id: str = "") -> AttackTrace:
    """Factory function."""
    return AttackTrace(request_id=request_id)
