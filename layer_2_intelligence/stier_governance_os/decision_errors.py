"""
DecisionOS Error Hierarchy
===========================

Typed errors with explicit failure modes.

DESIGN PRINCIPLES:
- No swallowed exceptions
- Recoverable vs Fatal distinction
- Full context in error messages
- No "best effort" defaults

All errors inherit from DecisionOSError for clean catching.
"""

from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from enum import Enum


class ErrorSeverity(Enum):
    """Severity classification for errors."""
    
    # Recoverable - can continue with degraded functionality
    WARNING = "warning"
    RECOVERABLE = "recoverable"
    
    # Fatal - cannot continue
    FATAL = "fatal"
    CRITICAL = "critical"


# ============================================================================
# BASE ERROR
# ============================================================================

class DecisionOSError(Exception):
    """
    Base exception for all DecisionOS errors.
    
    GUARANTEE: This will NEVER be raised directly.
    Always use a specific subclass.
    """
    
    def __init__(
        self,
        message: str,
        severity: ErrorSeverity = ErrorSeverity.FATAL,
        context: Optional[Dict[str, Any]] = None,
        recoverable: bool = False,
    ):
        super().__init__(message)
        self.message = message
        self.severity = severity
        self.context = context or {}
        self.recoverable = recoverable
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize error for logging/transmission."""
        return {
            'error_type': self.__class__.__name__,
            'message': self.message,
            'severity': self.severity.value,
            'recoverable': self.recoverable,
            'context': self.context,
        }


# ============================================================================
# CONFIGURATION ERRORS
# ============================================================================

class ConfigurationError(DecisionOSError):
    """
    Invalid configuration.
    
    WHEN RAISED: During engine initialization or config validation.
    RECOVERABLE: No - must fix config.
    """
    
    def __init__(self, message: str, invalid_fields: Optional[List[str]] = None):
        context = {'invalid_fields': invalid_fields} if invalid_fields else {}
        super().__init__(
            message=message,
            severity=ErrorSeverity.FATAL,
            context=context,
            recoverable=False,
        )


class MissingDependencyError(ConfigurationError):
    """
    Required dependency not provided.
    
    WHEN RAISED: When a required module/config is missing.
    RECOVERABLE: No - must provide dependency.
    """
    
    def __init__(self, dependency_name: str, required_by: str):
        super().__init__(
            message=f"Missing required dependency: {dependency_name} (required by {required_by})",
            invalid_fields=[dependency_name]
        )


# ============================================================================
# VALIDATION ERRORS
# ============================================================================

class ValidationError(DecisionOSError):
    """
    Input validation failed.
    
    WHEN RAISED: When input data doesn't meet requirements.
    RECOVERABLE: Maybe - depends on severity.
    """
    
    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        value: Optional[Any] = None,
        expected: Optional[str] = None,
        recoverable: bool = False,
    ):
        context = {
            'field': field,
            'value': str(value) if value else None,
            'expected': expected,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.RECOVERABLE if recoverable else ErrorSeverity.FATAL,
            context=context,
            recoverable=recoverable,
        )


class ConflictValidationError(ValidationError):
    """Conflict data is invalid."""
    pass


class WeightValidationError(ValidationError):
    """Weight data is invalid."""
    pass


# ============================================================================
# DEADLOCK ERRORS
# ============================================================================

class DeadlockError(DecisionOSError):
    """
    System reached deadlock state.
    
    WHEN RAISED: When no progress can be made.
    RECOVERABLE: Maybe - via escalation or manual intervention.
    """
    
    def __init__(
        self,
        message: str,
        deadlock_type: str,
        proof: Optional[Dict[str, Any]] = None,
        escalation_recommended: bool = True,
    ):
        context = {
            'deadlock_type': deadlock_type,
            'proof': proof,
            'escalation_recommended': escalation_recommended,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.FATAL,
            context=context,
            recoverable=escalation_recommended,
        )


# ============================================================================
# ESCALATION ERRORS
# ============================================================================

class EscalationError(DecisionOSError):
    """
    Escalation system failure.
    
    WHEN RAISED: When escalation pathway fails.
    RECOVERABLE: Maybe - try alternative escalation.
    """
    
    def __init__(
        self,
        message: str,
        escalation_class: Optional[str] = None,
        authority_level: Optional[str] = None,
    ):
        context = {
            'escalation_class': escalation_class,
            'authority_level': authority_level,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.FATAL,
            context=context,
            recoverable=False,
        )


class InsufficientAuthorityError(EscalationError):
    """No authority level can handle this escalation."""
    pass


# ============================================================================
# RESOLUTION ERRORS
# ============================================================================

class ResolutionError(DecisionOSError):
    """
    Resolution strategy failure.
    
    WHEN RAISED: When no strategy can resolve conflict.
    RECOVERABLE: Maybe - via escalation or different strategy.
    """
    
    def __init__(
        self,
        message: str,
        attempted_strategies: Optional[List[str]] = None,
        conflict_id: Optional[str] = None,
    ):
        context = {
            'attempted_strategies': attempted_strategies,
            'conflict_id': conflict_id,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.FATAL,
            context=context,
            recoverable=True,  # Can try escalation
        )


# ============================================================================
# AUDIT ERRORS
# ============================================================================

class AuditError(DecisionOSError):
    """
    Audit trail integrity failure.
    
    WHEN RAISED: When audit verification fails.
    RECOVERABLE: No - this is CRITICAL.
    """
    
    def __init__(
        self,
        message: str,
        audit_id: Optional[str] = None,
        hash_mismatch: bool = False,
    ):
        context = {
            'audit_id': audit_id,
            'hash_mismatch': hash_mismatch,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.CRITICAL,
            context=context,
            recoverable=False,
        )


class ReplayError(AuditError):
    """Replay produced different result than original."""
    pass


# ============================================================================
# LEARNING ERRORS
# ============================================================================

class LearningError(DecisionOSError):
    """
    Learning system failure.
    
    WHEN RAISED: When learning suggestion generation fails.
    RECOVERABLE: Yes - learning is optional.
    """
    
    def __init__(
        self,
        message: str,
        learning_event_id: Optional[str] = None,
        hook_type: Optional[str] = None,
    ):
        context = {
            'learning_event_id': learning_event_id,
            'hook_type': hook_type,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.RECOVERABLE,
            context=context,
            recoverable=True,
        )


class OutcomeMemoryError(LearningError):
    """Outcome memory integrity failure."""
    
    def __init__(self, message: str, memory_id: Optional[str] = None):
        super().__init__(
            message=message,
            learning_event_id=memory_id,
        )
        self.severity = ErrorSeverity.CRITICAL  # Memory corruption is critical


# ============================================================================
# ADVERSARIAL ERRORS
# ============================================================================

class AdversarialError(DecisionOSError):
    """
    Adversarial defense failure.
    
    WHEN RAISED: When attack detection/mitigation fails.
    RECOVERABLE: Yes - system can continue.
    """
    
    def __init__(
        self,
        message: str,
        threat_type: Optional[str] = None,
        source_id: Optional[str] = None,
    ):
        context = {
            'threat_type': threat_type,
            'source_id': source_id,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.WARNING,
            context=context,
            recoverable=True,
        )


class TrustScoringError(AdversarialError):
    """Trust score computation failed."""
    pass


# ============================================================================
# GOVERNANCE ERRORS
# ============================================================================

class GovernanceError(DecisionOSError):
    """
    Human governance system failure.
    
    WHEN RAISED: When approval workflow fails.
    RECOVERABLE: Maybe - depends on issue.
    """
    
    def __init__(
        self,
        message: str,
        request_id: Optional[str] = None,
        reviewer_id: Optional[str] = None,
    ):
        context = {
            'request_id': request_id,
            'reviewer_id': reviewer_id,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.FATAL,
            context=context,
            recoverable=False,
        )


class UnauthorizedApprovalError(GovernanceError):
    """Reviewer not authorized for this action."""
    pass


class VersionIntegrityError(GovernanceError):
    """Version graph integrity check failed."""
    
    def __init__(self, message: str, version_id: Optional[str] = None):
        super().__init__(message=message)
        self.severity = ErrorSeverity.CRITICAL
        self.context['version_id'] = version_id


# ============================================================================
# DETERMINISM ERRORS
# ============================================================================

class DeterminismViolationError(DecisionOSError):
    """
    Non-deterministic behavior detected.
    
    WHEN RAISED: When replay produces different result.
    RECOVERABLE: No - this violates core guarantee.
    
    THIS IS THE WORST ERROR. If you see this, something is fundamentally broken.
    """
    
    def __init__(
        self,
        message: str,
        original_hash: Optional[str] = None,
        replay_hash: Optional[str] = None,
    ):
        context = {
            'original_hash': original_hash,
            'replay_hash': replay_hash,
            'divergence_detected': True,
        }
        super().__init__(
            message=message,
            severity=ErrorSeverity.CRITICAL,
            context=context,
            recoverable=False,
        )


# ============================================================================
# ERROR UTILITIES
# ============================================================================

def is_recoverable(error: Exception) -> bool:
    """Check if an error is recoverable."""
    if isinstance(error, DecisionOSError):
        return error.recoverable
    return False


def get_severity(error: Exception) -> ErrorSeverity:
    """Get error severity."""
    if isinstance(error, DecisionOSError):
        return error.severity
    return ErrorSeverity.FATAL


def format_error_report(error: Exception) -> str:
    """Format error for human-readable report."""
    if isinstance(error, DecisionOSError):
        lines = [
            f"ERROR: {error.__class__.__name__}",
            f"Severity: {error.severity.value.upper()}",
            f"Recoverable: {'Yes' if error.recoverable else 'No'}",
            f"Message: {error.message}",
        ]
        
        if error.context:
            lines.append("Context:")
            for key, value in error.context.items():
                lines.append(f"  {key}: {value}")
        
        return "\n".join(lines)
    else:
        return f"ERROR: {error.__class__.__name__}\n{str(error)}"
