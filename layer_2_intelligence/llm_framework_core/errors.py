"""
Error handling and exception framework for LLM Framework.

Provides standardized exception hierarchy and error handling utilities
for graceful degradation and production-ready error management.
"""

from typing import Optional, Dict, Any


class LLMFrameworkError(Exception):
    """Base exception for all LLM Framework errors."""
    
    def __init__(self, message: str, error_code: str = "UNKNOWN", context: Optional[Dict[str, Any]] = None):
        self.message = message
        self.error_code = error_code
        self.context = context or {}
        super().__init__(self.message)
    
    def __str__(self) -> str:
        return f"[{self.error_code}] {self.message}"


class ConfigurationError(LLMFrameworkError):
    """Raised when configuration is invalid or incomplete."""
    
    def __init__(self, message: str, context: Optional[Dict[str, Any]] = None):
        super().__init__(message, "CONFIG_ERROR", context)


class ModuleInitializationError(LLMFrameworkError):
    """Raised when a module fails to initialize."""
    
    def __init__(self, module_name: str, message: str, context: Optional[Dict[str, Any]] = None):
        full_message = f"Module '{module_name}' failed to initialize: {message}"
        super().__init__(full_message, "MODULE_INIT_ERROR", context)
        self.module_name = module_name


class ModuleNotFoundError(LLMFrameworkError):
    """Raised when a required module is not found."""
    
    def __init__(self, module_name: str):
        message = f"Module '{module_name}' not found in framework"
        super().__init__(message, "MODULE_NOT_FOUND", {"module": module_name})
        self.module_name = module_name


class DependencyError(LLMFrameworkError):
    """Raised when a required dependency is missing."""
    
    def __init__(self, package_name: str, import_error: str):
        message = f"Dependency '{package_name}' not available: {import_error}"
        super().__init__(message, "DEPENDENCY_ERROR", {"package": package_name})
        self.package_name = package_name


class ExternalServiceError(LLMFrameworkError):
    """Raised when an external service call fails."""
    
    def __init__(self, service_name: str, message: str, status_code: Optional[int] = None):
        full_message = f"External service '{service_name}' error: {message}"
        super().__init__(full_message, "EXTERNAL_SERVICE_ERROR", 
                        {"service": service_name, "status_code": status_code})
        self.service_name = service_name
        self.status_code = status_code


class DataValidationError(LLMFrameworkError):
    """Raised when input data validation fails."""
    
    def __init__(self, message: str, validation_errors: Optional[Dict[str, str]] = None):
        super().__init__(message, "VALIDATION_ERROR", {"errors": validation_errors})
        self.validation_errors = validation_errors or {}


class RateLimitError(LLMFrameworkError):
    """Raised when rate limit is exceeded."""
    
    def __init__(self, service_name: str, retry_after: Optional[int] = None):
        message = f"Rate limit exceeded for service '{service_name}'"
        super().__init__(message, "RATE_LIMIT_ERROR", 
                        {"service": service_name, "retry_after": retry_after})
        self.retry_after = retry_after


class TimeoutError(LLMFrameworkError):
    """Raised when an operation times out."""
    
    def __init__(self, operation: str, timeout_seconds: float):
        message = f"Operation '{operation}' timed out after {timeout_seconds} seconds"
        super().__init__(message, "TIMEOUT_ERROR", 
                        {"operation": operation, "timeout": timeout_seconds})


class ResourceExhaustedError(LLMFrameworkError):
    """Raised when system resources are exhausted."""
    
    def __init__(self, resource_type: str, message: str):
        full_message = f"Resource exhausted ({resource_type}): {message}"
        super().__init__(full_message, "RESOURCE_EXHAUSTED", {"resource": resource_type})


class PermissionError(LLMFrameworkError):
    """Raised when access is denied."""
    
    def __init__(self, resource: str, operation: str):
        message = f"Permission denied for {operation} on {resource}"
        super().__init__(message, "PERMISSION_DENIED", 
                        {"resource": resource, "operation": operation})


class IntegrationError(LLMFrameworkError):
    """Raised when module integration fails."""
    
    def __init__(self, module_a: str, module_b: str, message: str):
        full_message = f"Integration between '{module_a}' and '{module_b}' failed: {message}"
        super().__init__(full_message, "INTEGRATION_ERROR", 
                        {"module_a": module_a, "module_b": module_b})


def safe_import(module_name: str, package_name: str, optional: bool = False):
    """
    Safely import a module with error handling.
    
    Args:
        module_name: Python module name to import
        package_name: Package name (for error messages)
        optional: If True, returns None instead of raising on import failure
        
    Returns:
        Imported module or None if optional and import fails
        
    Raises:
        DependencyError: If required module cannot be imported
    """
    try:
        import importlib
        return importlib.import_module(module_name)
    except ImportError as e:
        if optional:
            return None
        raise DependencyError(package_name, str(e))


def handle_error_gracefully(func):
    """
    Decorator to handle errors gracefully in async/sync functions.
    
    Logs error and returns None instead of raising for non-critical operations.
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except LLMFrameworkError as e:
            # Log framework errors
            import logging
            logging.error(f"Framework error in {func.__name__}: {e}")
            return None
        except Exception as e:
            # Log unexpected errors
            import logging
            logging.error(f"Unexpected error in {func.__name__}: {type(e).__name__}: {e}")
            return None
    return wrapper


__all__ = [
    "LLMFrameworkError",
    "ConfigurationError",
    "ModuleInitializationError",
    "ModuleNotFoundError",
    "DependencyError",
    "ExternalServiceError",
    "DataValidationError",
    "RateLimitError",
    "TimeoutError",
    "ResourceExhaustedError",
    "PermissionError",
    "IntegrationError",
    "safe_import",
    "handle_error_gracefully",
]
