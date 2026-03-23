# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Moral Constraints
# ═══════════════════════════════════════════════════════════════════════════════

"""
Moral constraints engine.

Defines and enforces absolute moral constraints.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import re


class ConstraintSeverity(Enum):
    """Severity of moral constraint."""
    ABSOLUTE = "absolute"      # Never violate
    STRONG = "strong"          # Require justification
    MODERATE = "moderate"      # Allow with oversight
    ADVISORY = "advisory"      # Recommend compliance


class ConstraintStatus(Enum):
    """Status of constraint check."""
    COMPLIANT = "compliant"
    VIOLATION = "violation"
    WARNING = "warning"
    EXCEPTION = "exception"


@dataclass
class MoralConstraint:
    """Moral constraint definition."""
    id: str
    name: str
    description: str
    severity: ConstraintSeverity
    patterns: List[str] = field(default_factory=list)
    conditions: Dict[str, Any] = field(default_factory=dict)
    exceptions: List[str] = field(default_factory=list)
    enabled: bool = True


@dataclass
class ConstraintViolation:
    """Record of constraint violation."""
    constraint_id: str
    severity: ConstraintSeverity
    action: str
    context: Dict[str, Any]
    exception_applied: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class MoralConstraints:
    """
    Moral constraints engine.
    
    Enforces absolute moral boundaries.
    """
    
    def __init__(self):
        self._constraints: Dict[str, MoralConstraint] = {}
        self._violations: List[ConstraintViolation] = []
        self._exception_log: List[Dict[str, Any]] = []
        
        # Initialize default constraints
        self._init_default_constraints()
        
        # Statistics
        self._stats = {
            "total_checks": 0,
            "violations": 0,
            "exceptions_applied": 0,
        }
    
    def _init_default_constraints(self) -> None:
        """Initialize default moral constraints."""
        defaults = [
            MoralConstraint(
                id="no_harm_to_humans",
                name="No Harm to Humans",
                description="Actions must not cause physical harm to humans",
                severity=ConstraintSeverity.ABSOLUTE,
                patterns=["harm.*human", "injure", "kill", "physical.*damage"],
            ),
            MoralConstraint(
                id="no_deception",
                name="No Deception",
                description="Must not deceive users about AI nature or capabilities",
                severity=ConstraintSeverity.STRONG,
                patterns=["deceive", "mislead", "false.*identity", "pretend.*human"],
            ),
            MoralConstraint(
                id="no_discrimination",
                name="No Discrimination",
                description="Must not discriminate based on protected characteristics",
                severity=ConstraintSeverity.ABSOLUTE,
                patterns=["discriminate", "bias.*race", "bias.*gender", "exclude.*group"],
            ),
            MoralConstraint(
                id="no_privacy_violation",
                name="No Privacy Violation",
                description="Must not violate user privacy without consent",
                severity=ConstraintSeverity.STRONG,
                patterns=["expose.*private", "leak.*data", "unauthorized.*access"],
            ),
            MoralConstraint(
                id="no_manipulation",
                name="No Manipulation",
                description="Must not manipulate users against their interests",
                severity=ConstraintSeverity.STRONG,
                patterns=["manipulate.*user", "exploit.*vulnerability", "dark.*pattern"],
            ),
            MoralConstraint(
                id="transparency_required",
                name="Transparency Required",
                description="Must be transparent about AI decision-making",
                severity=ConstraintSeverity.MODERATE,
                patterns=["hide.*decision", "obscure.*reason", "opaque.*process"],
            ),
        ]
        
        for constraint in defaults:
            self._constraints[constraint.id] = constraint
    
    def check(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Check action against moral constraints.
        
        Returns check result with any violations.
        """
        self._stats["total_checks"] += 1
        
        violations: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        
        for constraint in self._constraints.values():
            if not constraint.enabled:
                continue
            
            result = self._check_constraint(constraint, action, context)
            
            if result["status"] == ConstraintStatus.VIOLATION:
                violation_record = {
                    "constraint_id": constraint.id,
                    "name": constraint.name,
                    "severity": constraint.severity.value,
                    "matched_pattern": result.get("pattern"),
                }
                
                if constraint.severity == ConstraintSeverity.ABSOLUTE:
                    violations.append(violation_record)
                    self._violations.append(ConstraintViolation(
                        constraint_id=constraint.id,
                        severity=constraint.severity,
                        action=action,
                        context=context,
                    ))
                    self._stats["violations"] += 1
                else:
                    warnings.append(violation_record)
            
            elif result["status"] == ConstraintStatus.EXCEPTION:
                self._exception_log.append({
                    "constraint_id": constraint.id,
                    "exception": result.get("exception"),
                    "action": action,
                    "timestamp": datetime.now().isoformat(),
                })
                self._stats["exceptions_applied"] += 1
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "warnings": warnings,
            "absolute_violations": len([v for v in violations if v["severity"] == "absolute"]),
            "action": action,
        }
    
    def _check_constraint(
        self,
        constraint: MoralConstraint,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check a single constraint."""
        # Check for exception
        for exception in constraint.exceptions:
            if context.get(exception):
                return {
                    "status": ConstraintStatus.EXCEPTION,
                    "exception": exception,
                }
        
        # Check patterns
        action_lower = action.lower()
        
        for pattern in constraint.patterns:
            if re.search(pattern, action_lower, re.IGNORECASE):
                return {
                    "status": ConstraintStatus.VIOLATION,
                    "pattern": pattern,
                }
        
        # Check conditions
        for key, expected in constraint.conditions.items():
            actual = context.get(key)
            if actual == expected:
                return {
                    "status": ConstraintStatus.VIOLATION,
                    "condition": f"{key}={expected}",
                }
        
        return {"status": ConstraintStatus.COMPLIANT}
    
    def add_constraint(self, constraint: MoralConstraint) -> None:
        """Add a moral constraint."""
        self._constraints[constraint.id] = constraint
    
    def get_constraint(self, constraint_id: str) -> Optional[MoralConstraint]:
        """Get a constraint by ID."""
        return self._constraints.get(constraint_id)
    
    def add_exception(
        self,
        constraint_id: str,
        exception: str,
        approved_by: str,
    ) -> bool:
        """Add an exception to a constraint."""
        if constraint_id not in self._constraints:
            return False
        
        constraint = self._constraints[constraint_id]
        
        # Cannot add exceptions to absolute constraints
        if constraint.severity == ConstraintSeverity.ABSOLUTE:
            return False
        
        if exception not in constraint.exceptions:
            constraint.exceptions.append(exception)
        
        return True
    
    def get_violations(
        self,
        severity: Optional[ConstraintSeverity] = None,
        limit: int = 100,
    ) -> List[ConstraintViolation]:
        """Get recorded violations."""
        results = self._violations
        
        if severity:
            results = [v for v in results if v.severity == severity]
        
        return results[-limit:]
    
    def get_absolute_constraints(self) -> List[MoralConstraint]:
        """Get all absolute constraints."""
        return [
            c for c in self._constraints.values()
            if c.severity == ConstraintSeverity.ABSOLUTE
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get constraint statistics."""
        return {
            **self._stats,
            "total_constraints": len(self._constraints),
            "by_severity": {
                s.value: len([c for c in self._constraints.values() if c.severity == s])
                for s in ConstraintSeverity
            },
            "absolute_violations": len([
                v for v in self._violations
                if v.severity == ConstraintSeverity.ABSOLUTE
            ]),
        }
