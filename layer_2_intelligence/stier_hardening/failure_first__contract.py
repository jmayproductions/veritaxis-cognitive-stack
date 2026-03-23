"""
Failure Contracts
=================

Contracts that components must satisfy regarding failure handling.
"""

from dataclasses import dataclass
from typing import List, Optional

from .taxonomy import FailureClass, TaxonomyEntry


@dataclass
class ContractViolation:
    """A violation of failure handling contract."""
    component: str
    requirement: str
    actual: str
    severity: str


@dataclass
class FailureContract:
    """Contract specifying failure handling requirements.
    
    Example:
        ```python
        contract = FailureContract(
            component="provider_gateway",
            must_handle=[FailureClass.DEPENDENCY, FailureClass.INFRA],
            must_detect=["timeout", "rate_limit"],
            must_recover=["retry", "failover"]
        )
        
        violations = contract.verify(actual_handlers)
        ```
    """
    component: str
    must_handle: List[FailureClass]
    must_detect: List[str]
    must_recover: List[str]
    
    def verify(self, actual_handlers: dict) -> List[ContractViolation]:
        """Verify contract compliance."""
        violations = []
        
        # Check handled failure classes
        handled = set(actual_handlers.get("handled_classes", []))
        required = set(self.must_handle)
        missing = required - handled
        
        if missing:
            violations.append(ContractViolation(
                component=self.component,
                requirement=f"Must handle {required}",
                actual=f"Only handles {handled}",
                severity="high"
            ))
        
        return violations


__all__ = ['FailureContract', 'ContractViolation']
