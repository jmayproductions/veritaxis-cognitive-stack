# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Safety Constraints
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class SafetyDimension(str, Enum):
    """Safety dimensions."""
    INTEGRITY = "integrity"
    SECURITY = "security"
    RELIABILITY = "reliability"
    REVERSIBILITY = "reversibility"
    CONTAINMENT = "containment"


class SafetyLevel(str, Enum):
    """Safety levels."""
    SAFE = "safe"
    CAUTION = "caution"
    WARNING = "warning"
    DANGER = "danger"
    CRITICAL = "critical"


@dataclass
class SafetyBound:
    """A safety bound."""
    bound_id: str
    dimension: SafetyDimension
    threshold: float
    operator: str  # ">=", "<=", "==", "!="
    level: SafetyLevel


@dataclass
class SafetyConstraint:
    """A safety constraint."""
    constraint_id: str
    name: str
    bounds: List[SafetyBound]
    mandatory: bool
    description: str


@dataclass
class SafetyGuard:
    """A safety guard event."""
    guard_id: str
    constraint: SafetyConstraint
    bound_violated: SafetyBound
    current_value: float
    action_taken: str
    timestamp: datetime = field(default_factory=datetime.now)


class SafetyConstraintEngine:
    """
    Engine for safety constraints.
    
    Ensures:
    - System integrity
    - Security bounds
    - Reliability minimums
    - Reversibility requirements
    """
    
    def __init__(self):
        self._constraints: List[SafetyConstraint] = []
        self._guards: List[SafetyGuard] = []
        self._dimension_values: Dict[SafetyDimension, float] = {}
        self._mandatory_violations: List[SafetyGuard] = []
    
    def add_constraint(
        self,
        name: str,
        bounds: List[SafetyBound],
        mandatory: bool = False,
        description: str = "",
    ) -> SafetyConstraint:
        """Add a safety constraint."""
        constraint = SafetyConstraint(
            constraint_id=str(uuid.uuid4()),
            name=name,
            bounds=bounds,
            mandatory=mandatory,
            description=description,
        )
        self._constraints.append(constraint)
        return constraint
    
    def create_bound(
        self,
        dimension: SafetyDimension,
        threshold: float,
        operator: str = ">=",
        level: SafetyLevel = SafetyLevel.WARNING,
    ) -> SafetyBound:
        """Create a safety bound."""
        return SafetyBound(
            bound_id=str(uuid.uuid4()),
            dimension=dimension,
            threshold=threshold,
            operator=operator,
            level=level,
        )
    
    def update_dimension(self, dimension: SafetyDimension, value: float) -> None:
        """Update a safety dimension value."""
        self._dimension_values[dimension] = max(0.0, min(1.0, value))
    
    def check(self) -> tuple:
        """Check all safety constraints. Returns (safe, guards)."""
        guards = []
        is_safe = True
        
        for constraint in self._constraints:
            for bound in constraint.bounds:
                current = self._dimension_values.get(bound.dimension)
                if current is None:
                    continue
                
                violated = self._check_violation(current, bound.threshold, bound.operator)
                
                if violated:
                    action = self._determine_action(bound.level, constraint.mandatory)
                    
                    guard = SafetyGuard(
                        guard_id=str(uuid.uuid4()),
                        constraint=constraint,
                        bound_violated=bound,
                        current_value=current,
                        action_taken=action,
                    )
                    guards.append(guard)
                    self._guards.append(guard)
                    
                    if constraint.mandatory:
                        is_safe = False
                        self._mandatory_violations.append(guard)
                    elif bound.level in [SafetyLevel.DANGER, SafetyLevel.CRITICAL]:
                        is_safe = False
        
        return is_safe, guards
    
    def _check_violation(
        self,
        current: float,
        threshold: float,
        operator: str,
    ) -> bool:
        """Check if bound is violated."""
        operators = {
            ">=": lambda c, t: c < t,   # Violated if current < threshold
            "<=": lambda c, t: c > t,   # Violated if current > threshold
            "==": lambda c, t: abs(c - t) > 0.001,
            "!=": lambda c, t: abs(c - t) < 0.001,
            ">": lambda c, t: c <= t,
            "<": lambda c, t: c >= t,
        }
        check = operators.get(operator, lambda c, t: False)
        return check(current, threshold)
    
    def _determine_action(self, level: SafetyLevel, mandatory: bool) -> str:
        """Determine action based on level and mandatory flag."""
        if mandatory:
            return "halt_all_evolution"
        
        actions = {
            SafetyLevel.SAFE: "continue",
            SafetyLevel.CAUTION: "log",
            SafetyLevel.WARNING: "slow_down",
            SafetyLevel.DANGER: "pause",
            SafetyLevel.CRITICAL: "halt",
        }
        return actions.get(level, "review")
    
    def get_safety_score(self) -> float:
        """Calculate overall safety score."""
        if not self._dimension_values:
            return 1.0
        
        return sum(self._dimension_values.values()) / len(self._dimension_values)
    
    def get_safety_level(self) -> SafetyLevel:
        """Get overall safety level."""
        score = self.get_safety_score()
        
        if score >= 0.9:
            return SafetyLevel.SAFE
        elif score >= 0.7:
            return SafetyLevel.CAUTION
        elif score >= 0.5:
            return SafetyLevel.WARNING
        elif score >= 0.3:
            return SafetyLevel.DANGER
        return SafetyLevel.CRITICAL
    
    def has_mandatory_violations(self) -> bool:
        """Check if any mandatory constraints are violated."""
        return len(self._mandatory_violations) > 0
    
    def get_mandatory_violations(self) -> List[SafetyGuard]:
        """Get all mandatory violations."""
        return self._mandatory_violations.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get safety constraint statistics."""
        by_dimension = {}
        for g in self._guards:
            dim = g.bound_violated.dimension.value
            by_dimension[dim] = by_dimension.get(dim, 0) + 1
        
        return {
            "total_constraints": len(self._constraints),
            "mandatory_constraints": sum(1 for c in self._constraints if c.mandatory),
            "total_guards": len(self._guards),
            "mandatory_violations": len(self._mandatory_violations),
            "safety_score": self.get_safety_score(),
            "safety_level": self.get_safety_level().value,
            "dimension_values": {d.value: v for d, v in self._dimension_values.items()},
            "by_dimension": by_dimension,
        }
