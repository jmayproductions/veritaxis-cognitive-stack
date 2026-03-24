# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Boundary Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Set
import uuid


class BoundaryType(str, Enum):
    """Types of boundaries."""
    HARD = "hard"          # Cannot be crossed under any circumstances
    SOFT = "soft"          # Can be crossed with approval
    ADVISORY = "advisory"  # Warning only
    DYNAMIC = "dynamic"    # Adjusts based on conditions


class BoundaryDomain(str, Enum):
    """Domains where boundaries apply."""
    PERFORMANCE = "performance"
    SAFETY = "safety"
    RESOURCES = "resources"
    BEHAVIOR = "behavior"
    AUTHORITY = "authority"
    SCOPE = "scope"


@dataclass
class Boundary:
    """A system boundary."""
    boundary_id: str
    name: str
    boundary_type: BoundaryType
    domain: BoundaryDomain
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    allowed_values: Optional[Set[str]] = None
    description: str = ""
    enabled: bool = True
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BoundaryViolation:
    """A boundary violation."""
    violation_id: str
    boundary_id: str
    boundary_name: str
    boundary_type: BoundaryType
    domain: BoundaryDomain
    actual_value: Any
    expected_range: str
    severity: float
    source: str
    timestamp: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    resolution: Optional[str] = None


@dataclass
class BoundaryCheck:
    """Result of a boundary check."""
    check_id: str
    boundary_id: str
    passed: bool
    value: Any
    violations: List[BoundaryViolation]
    timestamp: datetime = field(default_factory=datetime.now)


class BoundaryEngine:
    """
    Engine for enforcing system boundaries.
    
    Prevents unbounded evolution by:
    - Defining hard limits
    - Enforcing constraints
    - Detecting violations
    - Blocking unauthorized changes
    """
    
    def __init__(self):
        self._boundaries: Dict[str, Boundary] = {}
        self._violations: List[BoundaryViolation] = []
        self._checks: List[BoundaryCheck] = []
        self._violation_handlers: Dict[BoundaryType, Callable] = {}
        self._blocked_changes = 0
    
    def define_boundary(
        self,
        name: str,
        boundary_type: BoundaryType,
        domain: BoundaryDomain,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
        allowed_values: Optional[Set[str]] = None,
        description: str = "",
    ) -> Boundary:
        """Define a new boundary."""
        boundary = Boundary(
            boundary_id=str(uuid.uuid4()),
            name=name,
            boundary_type=boundary_type,
            domain=domain,
            min_value=min_value,
            max_value=max_value,
            allowed_values=allowed_values,
            description=description,
        )
        
        self._boundaries[boundary.boundary_id] = boundary
        return boundary
    
    def check_boundary(
        self,
        boundary_id: str,
        value: Any,
        source: str = "unknown",
    ) -> BoundaryCheck:
        """Check if a value violates a boundary."""
        if boundary_id not in self._boundaries:
            return BoundaryCheck(
                check_id=str(uuid.uuid4()),
                boundary_id=boundary_id,
                passed=True,
                value=value,
                violations=[],
            )
        
        boundary = self._boundaries[boundary_id]
        violations = []
        passed = True
        
        if not boundary.enabled:
            return BoundaryCheck(
                check_id=str(uuid.uuid4()),
                boundary_id=boundary_id,
                passed=True,
                value=value,
                violations=[],
            )
        
        # Check numeric range
        if isinstance(value, (int, float)):
            if boundary.min_value is not None and value < boundary.min_value:
                violation = self._create_violation(
                    boundary, value, source,
                    f"[{boundary.min_value}, {boundary.max_value or 'inf'}]",
                )
                violations.append(violation)
                passed = False
            
            if boundary.max_value is not None and value > boundary.max_value:
                violation = self._create_violation(
                    boundary, value, source,
                    f"[{boundary.min_value or '-inf'}, {boundary.max_value}]",
                )
                violations.append(violation)
                passed = False
        
        # Check allowed values
        if boundary.allowed_values is not None:
            if str(value) not in boundary.allowed_values:
                violation = self._create_violation(
                    boundary, value, source,
                    f"one of {boundary.allowed_values}",
                )
                violations.append(violation)
                passed = False
        
        # Record violations
        self._violations.extend(violations)
        
        # Handle violations
        for violation in violations:
            self._handle_violation(boundary, violation)
        
        check = BoundaryCheck(
            check_id=str(uuid.uuid4()),
            boundary_id=boundary_id,
            passed=passed,
            value=value,
            violations=violations,
        )
        
        self._checks.append(check)
        return check
    
    def _create_violation(
        self,
        boundary: Boundary,
        value: Any,
        source: str,
        expected_range: str,
    ) -> BoundaryViolation:
        """Create a violation record."""
        # Calculate severity based on boundary type
        severity = {
            BoundaryType.HARD: 1.0,
            BoundaryType.SOFT: 0.7,
            BoundaryType.ADVISORY: 0.3,
            BoundaryType.DYNAMIC: 0.5,
        }.get(boundary.boundary_type, 0.5)
        
        return BoundaryViolation(
            violation_id=str(uuid.uuid4()),
            boundary_id=boundary.boundary_id,
            boundary_name=boundary.name,
            boundary_type=boundary.boundary_type,
            domain=boundary.domain,
            actual_value=value,
            expected_range=expected_range,
            severity=severity,
            source=source,
        )
    
    def _handle_violation(
        self,
        boundary: Boundary,
        violation: BoundaryViolation,
    ) -> None:
        """Handle a boundary violation."""
        if boundary.boundary_type == BoundaryType.HARD:
            self._blocked_changes += 1
        
        if boundary.boundary_type in self._violation_handlers:
            handler = self._violation_handlers[boundary.boundary_type]
            handler(violation)
    
    def check_all_boundaries(
        self,
        values: Dict[str, Any],
        source: str = "unknown",
    ) -> List[BoundaryCheck]:
        """Check multiple values against relevant boundaries."""
        checks = []
        
        for boundary in self._boundaries.values():
            if boundary.name in values:
                check = self.check_boundary(
                    boundary.boundary_id,
                    values[boundary.name],
                    source,
                )
                checks.append(check)
        
        return checks
    
    def allows_change(
        self,
        change: Dict[str, Any],
        source: str = "unknown",
    ) -> bool:
        """Check if a proposed change is allowed."""
        checks = self.check_all_boundaries(change, source)
        
        # Check for hard boundary violations
        for check in checks:
            for violation in check.violations:
                if violation.boundary_type == BoundaryType.HARD:
                    return False
        
        return True
    
    def resolve_violation(
        self,
        violation_id: str,
        resolution: str,
    ) -> bool:
        """Mark a violation as resolved."""
        for violation in self._violations:
            if violation.violation_id == violation_id:
                violation.resolved = True
                violation.resolution = resolution
                return True
        return False
    
    def enable_boundary(self, boundary_id: str) -> bool:
        """Enable a boundary."""
        if boundary_id in self._boundaries:
            self._boundaries[boundary_id].enabled = True
            return True
        return False
    
    def disable_boundary(self, boundary_id: str) -> bool:
        """Disable a boundary."""
        if boundary_id in self._boundaries:
            self._boundaries[boundary_id].enabled = False
            return True
        return False
    
    def register_violation_handler(
        self,
        boundary_type: BoundaryType,
        handler: Callable[[BoundaryViolation], None],
    ) -> None:
        """Register a handler for violation type."""
        self._violation_handlers[boundary_type] = handler
    
    def get_boundaries_by_domain(
        self,
        domain: BoundaryDomain,
    ) -> List[Boundary]:
        """Get boundaries for a domain."""
        return [b for b in self._boundaries.values() if b.domain == domain]
    
    def get_active_violations(self) -> List[BoundaryViolation]:
        """Get unresolved violations."""
        return [v for v in self._violations if not v.resolved]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get boundary statistics."""
        by_type = {}
        by_domain = {}
        
        for b in self._boundaries.values():
            by_type[b.boundary_type.value] = by_type.get(b.boundary_type.value, 0) + 1
            by_domain[b.domain.value] = by_domain.get(b.domain.value, 0) + 1
        
        return {
            "total_boundaries": len(self._boundaries),
            "enabled_boundaries": sum(1 for b in self._boundaries.values() if b.enabled),
            "total_violations": len(self._violations),
            "unresolved_violations": len(self.get_active_violations()),
            "blocked_changes": self._blocked_changes,
            "total_checks": len(self._checks),
            "by_type": by_type,
            "by_domain": by_domain,
        }
