"""
EscalationReport - Why a Human Was Needed
===========================================

Turns escalation from "system failed" into "system acted responsibly."
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class EscalationTrigger(Enum):
    """What triggered escalation."""
    CONFIDENCE_THRESHOLD = "confidence_threshold"
    POLICY_REQUIREMENT = "policy_requirement"
    ADVERSARIAL_FAILURE = "adversarial_failure"
    UNRESOLVED_DISAGREEMENT = "unresolved_disagreement"
    DOMAIN_RESTRICTION = "domain_restriction"
    HUMAN_OVERRIDE_PATTERN = "human_override_pattern"
    VULNERABILITY_DETECTED = "vulnerability_detected"
    ABSTENTION_TRIGGERED = "abstention_triggered"
    COST_LIMIT = "cost_limit"
    NOVELTY_DETECTED = "novelty_detected"


class EscalationUrgency(Enum):
    """Urgency of escalation."""
    LOW = "low"           # Can wait
    NORMAL = "normal"     # Handle when available
    HIGH = "high"         # Prioritize
    CRITICAL = "critical" # Immediate attention


@dataclass
class FailedThreshold:
    """A threshold that was not met."""
    threshold_name: str
    required_value: float
    actual_value: float
    gap: float
    impact: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "threshold": self.threshold_name,
            "required": round(self.required_value, 2),
            "actual": round(self.actual_value, 2),
            "gap": round(self.gap, 2),
        }
    
    def to_narrative(self) -> str:
        return f"{self.threshold_name}: needed {self.required_value:.0%}, achieved {self.actual_value:.0%} (gap: {self.gap:.0%})"


@dataclass
class UnresolvedConflict:
    """A conflict that couldn't be resolved."""
    conflict_id: str
    description: str
    parties: List[str]
    attempts: int = 0
    reason_unresolved: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "conflict": self.description,
            "parties": self.parties,
            "reason": self.reason_unresolved,
        }


@dataclass
class HumanFocusArea:
    """Area where human attention is needed."""
    area: str
    priority: int  # 1-5, higher = more important
    description: str
    audience: str = "general"  # "analyst", "executive", "technical", "general"
    suggested_questions: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """EXP-007: Validate audience appropriateness for escalation"""
        # Validate priority is in range
        if not 1 <= self.priority <= 5:
            from sys import path
            from pathlib import Path
            _core_path = Path(__file__).parent.parent / "core"
            if str(_core_path) not in path:
                path.insert(0, str(_core_path))
            from exceptions import RangeViolationError
            raise RangeViolationError(
                message=f"Focus area priority {self.priority} out of range [1-5]",
                error_code="PRIORITY_OUT_OF_RANGE",
            )
        
        # Validate audience is appropriate
        valid_audiences = {"analyst", "executive", "technical", "general", "legal", "medical"}
        if self.audience not in valid_audiences:
            from sys import path
            from pathlib import Path
            _core_path = Path(__file__).parent.parent / "core"
            if str(_core_path) not in path:
                path.insert(0, str(_core_path))
            from exceptions import InputValidationError
            raise InputValidationError(
                message=f"Invalid audience '{self.audience}'. Must be one of {valid_audiences}",
                error_code="INVALID_AUDIENCE",
            )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "area": self.area,
            "priority": self.priority,
            "audience": self.audience,
            "description": self.description,
            "questions": self.suggested_questions,
        }


@dataclass
class EscalationReport:
    """
    Complete escalation report.
    
    Makes escalation feel responsible, not broken.
    """
    report_id: str
    request_id: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Why escalated
    trigger_reason: EscalationTrigger = EscalationTrigger.CONFIDENCE_THRESHOLD
    trigger_explanation: str = ""
    
    # Urgency
    urgency: EscalationUrgency = EscalationUrgency.NORMAL
    urgency_reason: str = ""
    
    # What failed
    failed_thresholds: List[FailedThreshold] = field(default_factory=list)
    
    # Unresolved conflicts
    unresolved_conflicts: List[UnresolvedConflict] = field(default_factory=list)
    
    # Where human should focus
    recommended_focus: List[HumanFocusArea] = field(default_factory=list)
    
    # What the system was able to determine
    partial_conclusion: str = ""
    partial_confidence: float = 0.0
    
    # What the system could not determine
    open_questions: List[str] = field(default_factory=list)
    
    # Summary
    summary: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "trigger": self.trigger_reason.value,
            "urgency": self.urgency.value,
            "failed_thresholds": [t.to_dict() for t in self.failed_thresholds],
            "unresolved_conflicts": [c.to_dict() for c in self.unresolved_conflicts],
            "recommended_focus": [f.to_dict() for f in self.recommended_focus],
            "partial_conclusion": self.partial_conclusion[:100] if self.partial_conclusion else "",
            "open_questions": self.open_questions,
        }
    
    def to_human_brief(self) -> str:
        """Generate human-readable escalation brief."""
        lines = []
        
        lines.append("=" * 50)
        lines.append("ESCALATION REPORT")
        lines.append("=" * 50)
        
        # Why
        lines.append(f"\n**Why Escalated:** {self.trigger_explanation or self.trigger_reason.value}")
        lines.append(f"**Urgency:** {self.urgency.value.upper()}")
        
        # What we know
        if self.partial_conclusion:
            lines.append(f"\n**Partial Assessment:**")
            lines.append(f"{self.partial_conclusion}")
            lines.append(f"Confidence: {self.partial_confidence:.0%}")
        
        # What failed
        if self.failed_thresholds:
            lines.append(f"\n**Thresholds Not Met:**")
            for thresh in self.failed_thresholds[:3]:
                lines.append(f"  • {thresh.to_narrative()}")
        
        # Conflicts
        if self.unresolved_conflicts:
            lines.append(f"\n**Unresolved Conflicts:**")
            for conflict in self.unresolved_conflicts[:3]:
                lines.append(f"  • {conflict.description}")
        
        # Where to focus
        if self.recommended_focus:
            lines.append(f"\n**Recommended Focus:**")
            for focus in sorted(self.recommended_focus, key=lambda f: f.priority, reverse=True)[:3]:
                lines.append(f"  {focus.priority}. {focus.area}: {focus.description}")
                for q in focus.suggested_questions[:2]:
                    lines.append(f"      → {q}")
        
        # Open questions
        if self.open_questions:
            lines.append(f"\n**Open Questions:**")
            for q in self.open_questions[:3]:
                lines.append(f"  • {q}")
        
        lines.append("\n" + "=" * 50)
        
        return "\n".join(lines)


class EscalationReporter:
    """Generates escalation reports."""
    
    def __init__(self):
        self._report_counter = 0
    
    def create_report(
        self,
        request_id: str,
        trigger: EscalationTrigger,
        trigger_explanation: str = "",
        urgency: EscalationUrgency = EscalationUrgency.NORMAL,
        partial_conclusion: str = "",
        partial_confidence: float = 0.0,
    ) -> EscalationReport:
        """Create an escalation report."""
        self._report_counter += 1
        
        return EscalationReport(
            report_id=f"ESC_{self._report_counter:08d}",
            request_id=request_id,
            trigger_reason=trigger,
            trigger_explanation=trigger_explanation or self._default_explanation(trigger),
            urgency=urgency,
            urgency_reason=self._urgency_reason(urgency),
            partial_conclusion=partial_conclusion,
            partial_confidence=partial_confidence,
            summary=self._build_summary(trigger, urgency),
        )
    
    def add_failed_threshold(
        self,
        report: EscalationReport,
        name: str,
        required: float,
        actual: float,
        impact: str = ""
    ):
        """Add a failed threshold to report."""
        report.failed_thresholds.append(FailedThreshold(
            threshold_name=name,
            required_value=required,
            actual_value=actual,
            gap=required - actual,
            impact=impact,
        ))
    
    def add_conflict(
        self,
        report: EscalationReport,
        description: str,
        parties: List[str],
        reason_unresolved: str = ""
    ):
        """Add an unresolved conflict."""
        report.unresolved_conflicts.append(UnresolvedConflict(
            conflict_id=f"CON_{len(report.unresolved_conflicts) + 1}",
            description=description,
            parties=parties,
            reason_unresolved=reason_unresolved,
        ))
    
    def add_focus_area(
        self,
        report: EscalationReport,
        area: str,
        description: str,
        priority: int = 3,
        questions: Optional[List[str]] = None
    ):
        """Add a recommended focus area."""
        report.recommended_focus.append(HumanFocusArea(
            area=area,
            priority=priority,
            description=description,
            suggested_questions=questions or [],
        ))
    
    def from_abstention(
        self,
        request_id: str,
        reason: str,
        partial_info: Optional[Dict[str, Any]] = None,
    ) -> EscalationReport:
        """Create report from abstention."""
        report = self.create_report(
            request_id=request_id,
            trigger=EscalationTrigger.ABSTENTION_TRIGGERED,
            trigger_explanation=f"System abstained: {reason}",
            urgency=EscalationUrgency.HIGH,
            partial_conclusion=partial_info.get("conclusion", "") if partial_info else "",
            partial_confidence=partial_info.get("confidence", 0.0) if partial_info else 0.0,
        )
        
        report.open_questions.append("What additional information is needed?")
        report.open_questions.append("Should this be answered with available information?")
        
        self.add_focus_area(
            report,
            area="Evidence Gap",
            description="System could not gather sufficient evidence",
            priority=5,
            questions=["What sources should be consulted?", "Is this question answerable?"]
        )
        
        return report
    
    def from_adversarial_failure(
        self,
        request_id: str,
        attack_summary: Any,
        conclusion: str = "",
        confidence: float = 0.0,
    ) -> EscalationReport:
        """Create report from adversarial failure."""
        report = self.create_report(
            request_id=request_id,
            trigger=EscalationTrigger.ADVERSARIAL_FAILURE,
            trigger_explanation="Conclusion did not survive adversarial testing",
            urgency=EscalationUrgency.HIGH,
            partial_conclusion=conclusion,
            partial_confidence=confidence,
        )
        
        # Add vulnerabilities as focus areas
        vulnerabilities = getattr(attack_summary, 'vulnerabilities', [])
        for i, vuln in enumerate(vulnerabilities[:3]):
            self.add_focus_area(
                report,
                area=f"Vulnerability {i+1}",
                description=getattr(vuln, 'description', str(vuln)),
                priority=4,
            )
        
        report.open_questions.append("Are the identified vulnerabilities acceptable?")
        report.open_questions.append("Should the conclusion be modified?")
        
        return report
    
    def _default_explanation(self, trigger: EscalationTrigger) -> str:
        """Get default explanation for trigger."""
        explanations = {
            EscalationTrigger.CONFIDENCE_THRESHOLD: "Confidence below required threshold",
            EscalationTrigger.POLICY_REQUIREMENT: "Domain policy requires human review",
            EscalationTrigger.ADVERSARIAL_FAILURE: "Assessment vulnerable to challenge",
            EscalationTrigger.UNRESOLVED_DISAGREEMENT: "Components could not reach agreement",
            EscalationTrigger.DOMAIN_RESTRICTION: "Domain requires human authorization",
            EscalationTrigger.HUMAN_OVERRIDE_PATTERN: "Pattern of human corrections detected",
            EscalationTrigger.VULNERABILITY_DETECTED: "Known vulnerability applies",
            EscalationTrigger.ABSTENTION_TRIGGERED: "System cannot make reliable assessment",
            EscalationTrigger.COST_LIMIT: "Cost limit reached before completion",
            EscalationTrigger.NOVELTY_DETECTED: "Situation outside training distribution",
        }
        return explanations.get(trigger, "Human review required")
    
    def _urgency_reason(self, urgency: EscalationUrgency) -> str:
        """Get reason for urgency level."""
        reasons = {
            EscalationUrgency.LOW: "Non-time-sensitive matter",
            EscalationUrgency.NORMAL: "Standard escalation",
            EscalationUrgency.HIGH: "Time-sensitive or high-stakes matter",
            EscalationUrgency.CRITICAL: "Immediate attention required",
        }
        return reasons.get(urgency, "")
    
    def _build_summary(self, trigger: EscalationTrigger, urgency: EscalationUrgency) -> str:
        """Build summary text."""
        return f"Escalated due to {trigger.value}. Urgency: {urgency.value}."


def create_escalation_reporter() -> EscalationReporter:
    """Factory function."""
    return EscalationReporter()
