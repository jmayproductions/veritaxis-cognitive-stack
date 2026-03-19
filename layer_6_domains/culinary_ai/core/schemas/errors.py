"""
YES_CHEF Core Schemas - Failure Modes & Error Handling
Data structures for error handling and failure classification.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any


class FailureSeverity(Enum):
    """Severity levels for system failures."""
    SOFT = "soft"        # Recoverable with adjustment
    HARD = "hard"        # Output blocked until resolved
    TERMINAL = "terminal"  # Request invalidated


class ErrorCategory(Enum):
    """Categories of errors in the system."""
    INPUT_FAILURES = "input_failures"
    CANON_CONFLICT_FAILURES = "canon_conflict_failures"
    OPERATIONAL_FAILURES = "operational_failures"
    PASTRY_STRUCTURAL_FAILURES = "pastry_structural_failures"
    VALIDATION_FAILURES = "validation_failures"
    SYSTEM_FAILURES = "system_failures"


@dataclass
class ErrorCode:
    """Structured error code with metadata."""
    code: str
    category: ErrorCategory
    severity: FailureSeverity
    message: str
    recovery_actions: List[str] = field(default_factory=list)


@dataclass
class ValidationError(Exception):
    """A validation failure with context."""
    error_code: str
    field_name: Optional[str] = None
    message: str = ""
    severity: FailureSeverity = FailureSeverity.HARD
    suggested_fix: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    
    def __str__(self):
        return f"{self.error_code}: {self.message}"


@dataclass
class CanonViolation:
    """A violation of culinary canon rules."""
    cuisine: str
    tenet_id: str
    violation_type: str
    description: str
    severity: FailureSeverity
    alternative: Optional[str] = None
    explanation: str = ""


@dataclass
class OperationalIssue:
    """An operational constraint violation."""
    issue_type: str  # "staffing", "equipment", "station", "prep_time", "service_time"
    severity: FailureSeverity
    description: str
    affected_items: List[str] = field(default_factory=list)
    resolution_options: List[str] = field(default_factory=list)


@dataclass
class SystemError:
    """A system-level error response."""
    error_code: str
    message: str
    severity: FailureSeverity
    details: Dict[str, Any] = field(default_factory=dict)
    recoverable: bool = True
    recovery_suggestions: List[str] = field(default_factory=list)
    timestamp: Optional[str] = None
    request_id: Optional[str] = None


# Standard error codes as constants
class ErrorCodes:
    """Standard error codes used across the system."""
    
    # Input failures (IF-)
    MISSING_REQUIRED_FIELD = "IF-001"
    INVALID_CUISINE_ANCHOR = "IF-002"
    TASTE_VECTOR_OUT_OF_BOUNDS = "IF-003"
    CONTRADICTORY_SYMPTOMS = "IF-004"
    INVALID_RECIPE_SCHEMA = "IF-005"
    CONSTRAINT_CONFLICT = "IF-006"
    UNRECOGNIZED_INGREDIENT = "IF-007"
    PALATE_PROFILE_INCOMPLETE = "IF-008"
    
    # Canon conflict failures (CC-)
    CANON_VIOLATION = "CC-001"
    FUSION_WITHOUT_JUSTIFICATION = "CC-002"
    TECHNIQUE_MISMATCH = "CC-003"
    BALANCE_METHOD_VIOLATION = "CC-004"
    INGREDIENT_CREEP = "CC-005"
    SEASONING_FIRST_FIX = "CC-006"
    TENET_OVERRIDE_FORBIDDEN = "CC-007"
    
    # Operational failures (OF-)
    STAFFING_SKILL_GAP = "OF-001"
    EQUIPMENT_CAPACITY_EXCEEDED = "OF-002"
    STATION_BOTTLENECK_CRITICAL = "OF-003"
    PREP_BUDGET_EXCEEDED = "OF-004"
    SERVICE_CONTEXT_MISMATCH = "OF-005"
    TICKET_TIME_IMPOSSIBLE = "OF-006"
    MENU_NOT_RESILIENT = "OF-007"
    
    # Pastry structural failures (PS-)
    RATIO_VIOLATION = "PS-001"
    TEMPERATURE_GATE_FAILED = "PS-002"
    STRUCTURAL_FAILURE = "PS-003"
    TEXTURE_COLLAPSE = "PS-004"
