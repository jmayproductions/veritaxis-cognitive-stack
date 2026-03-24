"""
Exception hierarchy and error handling for Meta Framework.
"""

from typing import Optional


class MetaFrameworkException(Exception):
    """Base exception for all Meta Framework errors."""
    pass


class ConfigurationError(MetaFrameworkException):
    """Raised when configuration is invalid."""
    pass


class ProjectNotFoundError(MetaFrameworkException):
    """Raised when project path doesn't exist."""
    pass


class AuditError(MetaFrameworkException):
    """Raised when audit fails unexpectedly."""
    pass


class ValidationError(MetaFrameworkException):
    """Raised when data validation fails."""
    pass


class ExportError(MetaFrameworkException):
    """Raised when report export fails."""
    pass


class InvalidInputError(MetaFrameworkException):
    """Raised when user input is invalid."""
    pass


def handle_audit_error(error: Exception, context: Optional[str] = None) -> str:
    """
    Handle audit errors and return user-friendly message.
    
    Args:
        error: The exception that occurred
        context: Additional context about what was being done
        
    Returns:
        User-friendly error message
    """
    error_msg = str(error)
    
    if isinstance(error, ProjectNotFoundError):
        return f"Project not found: {error_msg}"
    elif isinstance(error, ConfigurationError):
        return f"Configuration error: {error_msg}"
    elif isinstance(error, ValidationError):
        return f"Validation error: {error_msg}"
    elif isinstance(error, ExportError):
        return f"Failed to export report: {error_msg}"
    elif isinstance(error, AuditError):
        return f"Audit failed: {error_msg}"
    else:
        context_str = f" while {context}" if context else ""
        return f"Unexpected error{context_str}: {error_msg}"
