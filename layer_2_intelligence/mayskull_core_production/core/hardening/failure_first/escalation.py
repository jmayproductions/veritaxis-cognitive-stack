"""
Escalation Policies
===================

Automatic escalation of failures to appropriate owners.
"""

from dataclasses import dataclass
from typing import Optional
from enum import Enum

from .taxonomy import TaxonomyEntry, Severity


class EscalationTrigger(Enum):
    """When to escalate."""
    IMMEDIATE = "immediate"
    AFTER_N_FAILURES = "after_n_failures"
    SUSTAINED_DURATION = "sustained_duration"
    NEVER = "never"


@dataclass
class EscalationResult:
    """Result of escalation evaluation."""
    should_escalate: bool
    reason: str
    owner: str
    severity: Severity


class EscalationPolicy:
    """Determines when failures should be escalated.
    
    Example:
        ```python
        policy = EscalationPolicy()
        
        result = policy.evaluate(taxonomy_entry, failure_count=5)
        
        if result.should_escalate:
            print(f"Escalate to: {result.owner}")
            print(f"Reason: {result.reason}")
        ```
    """
    
    def __init__(self):
        self.failure_counts: dict = {}
    
    def evaluate(
        self,
        entry: TaxonomyEntry,
        failure_count: int = 1
    ) -> EscalationResult:
        """Evaluate if failure should be escalated."""
        threshold = entry.escalation_threshold
        
        # Immediate escalation
        if threshold == "immediate":
            return EscalationResult(
                should_escalate=True,
                reason="Immediate escalation required",
                owner=entry.owner,
                severity=entry.severity
            )
        
        # Critical/Existential always escalate
        if entry.severity in (Severity.CRITICAL, Severity.EXISTENTIAL):
            return EscalationResult(
                should_escalate=True,
                reason=f"{entry.severity.value} severity",
                owner=entry.owner,
                severity=entry.severity
            )
        
        # Count-based escalation
        if threshold.startswith("after_") or threshold.endswith("_failures"):
            try:
                count_str = threshold.replace("after_", "").replace("_failures", "")
                required_count = int(count_str)
                
                if failure_count >= required_count:
                    return EscalationResult(
                        should_escalate=True,
                        reason=f"Failure count {failure_count} >= threshold {required_count}",
                        owner=entry.owner,
                        severity=entry.severity
                    )
            except ValueError:
                pass
        
        return EscalationResult(
            should_escalate=False,
            reason="Below escalation threshold",
            owner=entry.owner,
            severity=entry.severity
        )


__all__ = ['EscalationPolicy', 'EscalationTrigger', 'EscalationResult']
