"""
mayskull.core - Core Exceptions
=================================

Comprehensive exception hierarchy for the framework.

Design Philosophy:
- Clear exception hierarchy
- Rich error context
- Serializable for logging
- Error codes for API responses
- Actionable error messages

Exception Categories:
- Core: Framework-level errors
- Validation: Input/output validation failures
- Configuration: Setup and config errors
- Runtime: Execution errors
- Security: Security violations
- Provider: LLM provider errors
"""

from __future__ import annotations

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ErrorCode(Enum):
    """Standardized error codes for API responses."""
    
    # Core errors (1000-1999)
    UNKNOWN = 1000
    INTERNAL_ERROR = 1001
    NOT_IMPLEMENTED = 1002
    TIMEOUT = 1003
    CANCELLED = 1004
    
    # Validation errors (2000-2999)
    VALIDATION_ERROR = 2000
    SCHEMA_VIOLATION = 2001
    MISSING_REQUIRED = 2002
    INVALID_TYPE = 2003
    CONSTRAINT_VIOLATION = 2004
    CONTRACT_VIOLATION = 2005
    
    # Configuration errors (3000-3999)
    CONFIG_ERROR = 3000
    MISSING_CONFIG = 3001
    INVALID_CONFIG = 3002
    DEPENDENCY_ERROR = 3003
    
    # Runtime errors (4000-4999)
    RUNTIME_ERROR = 4000
    EXECUTION_FAILED = 4001
    RESOURCE_EXHAUSTED = 4002
    DEADLOCK = 4003
    DEPTH_EXCEEDED = 4004
    BUDGET_EXCEEDED = 4005
    
    # Provider errors (5000-5999)
    PROVIDER_ERROR = 5000
    PROVIDER_UNAVAILABLE = 5001
    RATE_LIMITED = 5002
    QUOTA_EXCEEDED = 5003
    MODEL_NOT_FOUND = 5004
    
    # Security errors (6000-6999)
    SECURITY_ERROR = 6000
    UNAUTHORIZED = 6001
    FORBIDDEN = 6002
    INJECTION_DETECTED = 6003
    PII_DETECTED = 6004
    POLICY_VIOLATION = 6005
    
    # Agent errors (7000-7999)
    AGENT_ERROR = 7000
    AGENT_TIMEOUT = 7001
    AGENT_LOOP = 7002
    TOOL_ERROR = 7003
    COORDINATION_ERROR = 7004
    
    # Memory errors (8000-8999)
    MEMORY_ERROR = 8000
    STORAGE_ERROR = 8001
    RETRIEVAL_ERROR = 8002
    EMBEDDING_ERROR = 8003


@dataclass
class ErrorContext:
    """Rich error context for debugging and logging."""
    
    timestamp: datetime = field(default_factory=datetime.now)
    request_id: Optional[str] = None
    trace_id: Optional[str] = None
    user_id: Optional[str] = None
    component: Optional[str] = None
    operation: Optional[str] = None
    input_data: Optional[Dict[str, Any]] = None
    stack_trace: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "request_id": self.request_id,
            "trace_id": self.trace_id,
            "user_id": self.user_id,
            "component": self.component,
            "operation": self.operation,
            "input_data": self.input_data,
            "stack_trace": self.stack_trace,
            "metadata": self.metadata,
        }


def create_error_context(**kwargs) -> ErrorContext:
    """
    Factory function to create ErrorContext.
    
    Args:
        **kwargs: Keyword arguments to pass to ErrorContext
    
    Returns:
        ErrorContext instance
    """
    return ErrorContext(**kwargs)


class CoreException(Exception):
    """
    Base exception for all framework errors.
    
    All custom exceptions inherit from this class.
    Provides rich error context and serialization.
    
    Attributes:
        message: Human-readable error message
        code: Standardized error code
        context: Rich error context for debugging
        recoverable: Whether the error is recoverable
        suggestions: Suggestions for resolution
    """
    
    def __init__(
        self,
        message: str,
        code: ErrorCode = ErrorCode.UNKNOWN,
        context: Optional[ErrorContext] = None,
        recoverable: bool = False,
        suggestions: Optional[List[str]] = None,
        cause: Optional[Exception] = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.context = context or ErrorContext()
        self.recoverable = recoverable
        self.suggestions = suggestions or []
        self.cause = cause
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary for logging/API response."""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "code": self.code.value,
            "code_name": self.code.name,
            "recoverable": self.recoverable,
            "suggestions": self.suggestions,
            "context": self.context.to_dict(),
            "cause": str(self.cause) if self.cause else None,
        }
    
    def __str__(self) -> str:
        return f"[{self.code.name}] {self.message}"
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(message={self.message!r}, code={self.code})"


# ═══════════════════════════════════════════════════════════════════════════════
# MODULE EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class ModuleError(CoreException):
    """Base exception for module-related errors."""
    
    def __init__(self, message: str, module_name: Optional[str] = None, **kwargs):
        super().__init__(message, code=ErrorCode.RUNTIME_ERROR, **kwargs)
        self.module_name = module_name


class ModuleNotInitializedError(ModuleError):
    """Raised when attempting to use an uninitialized module."""
    
    def __init__(self, module_name: str, **kwargs):
        super().__init__(
            f"Module '{module_name}' not initialized",
            module_name=module_name,
            **kwargs
        )


class ModuleAlreadyInitializedError(ModuleError):
    """Raised when attempting to initialize an already initialized module."""
    
    def __init__(self, module_name: str, **kwargs):
        super().__init__(
            f"Module '{module_name}' already initialized",
            module_name=module_name,
            **kwargs
        )


class ModuleShutdownError(ModuleError):
    """Raised when module shutdown fails."""
    
    def __init__(self, module_name: str, reason: Optional[str] = None, **kwargs):
        message = f"Module '{module_name}' shutdown failed"
        if reason:
            message += f": {reason}"
        super().__init__(message, module_name=module_name, **kwargs)


# ═══════════════════════════════════════════════════════════════════════════════
# VALIDATION EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class ValidationError(CoreException):
    """
    Raised when input or output validation fails.
    
    Contains details about what failed validation
    and how to fix it.
    """
    
    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
        expected: Optional[str] = None,
        actual: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(
            message=message,
            code=ErrorCode.VALIDATION_ERROR,
            **kwargs,
        )
        self.field = field
        self.expected = expected
        self.actual = actual
    
    def to_dict(self) -> Dict[str, Any]:
        result = super().to_dict()
        result.update({
            "field": self.field,
            "expected": self.expected,
            "actual": self.actual,
        })
        return result


class SchemaViolation(ValidationError):
    """Raised when data violates a JSON schema."""
    
    def __init__(
        self,
        message: str,
        schema: Optional[Dict[str, Any]] = None,
        path: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.SCHEMA_VIOLATION
        self.schema = schema
        self.path = path


class ContractViolation(ValidationError):
    """Raised when a contract between components is violated."""
    
    def __init__(
        self,
        message: str,
        contract_name: Optional[str] = None,
        provider: Optional[str] = None,
        consumer: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.CONTRACT_VIOLATION
        self.contract_name = contract_name
        self.provider = provider
        self.consumer = consumer


# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class ConfigurationError(CoreException):
    """Raised when configuration is invalid or missing."""
    
    def __init__(
        self,
        message: str,
        config_key: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(
            message=message,
            code=ErrorCode.CONFIG_ERROR,
            **kwargs,
        )
        self.config_key = config_key


class MissingCapabilityError(ConfigurationError):
    """
    Raised when a required capability is missing.
    
    Provides installation instructions.
    """
    
    def __init__(
        self,
        capability: str,
        install_command: Optional[str] = None,
        **kwargs,
    ):
        message = f"Missing required capability: {capability}"
        if install_command:
            message += f". Install with: {install_command}"
        
        super().__init__(
            message=message,
            code=ErrorCode.DEPENDENCY_ERROR,
            suggestions=[install_command] if install_command else [],
            **kwargs,
        )
        self.capability = capability
        self.install_command = install_command


# ═══════════════════════════════════════════════════════════════════════════════
# RUNTIME EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class RuntimeError(CoreException):
    """Raised during execution."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(
            message=message,
            code=ErrorCode.RUNTIME_ERROR,
            **kwargs,
        )


class ExecutionError(RuntimeError):
    """Raised when execution fails."""
    
    def __init__(
        self,
        message: str,
        node_id: Optional[str] = None,
        step: Optional[int] = None,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.EXECUTION_FAILED
        self.node_id = node_id
        self.step = step


class TimeoutError(RuntimeError):
    """Raised when an operation times out."""
    
    def __init__(
        self,
        message: str,
        timeout_seconds: Optional[float] = None,
        **kwargs,
    ):
        super().__init__(message=message, recoverable=True, **kwargs)
        self.code = ErrorCode.TIMEOUT
        self.timeout_seconds = timeout_seconds


class BudgetExceededError(RuntimeError):
    """Raised when budget limits are exceeded."""
    
    def __init__(
        self,
        message: str,
        budget_type: str = "cost",  # cost, tokens, time
        limit: Optional[float] = None,
        used: Optional[float] = None,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.BUDGET_EXCEEDED
        self.budget_type = budget_type
        self.limit = limit
        self.used = used


class DepthExceededError(RuntimeError):
    """Raised when execution depth is exceeded (infinite loop prevention)."""
    
    def __init__(
        self,
        message: str,
        max_depth: int,
        current_depth: int,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.DEPTH_EXCEEDED
        self.max_depth = max_depth
        self.current_depth = current_depth


# ═══════════════════════════════════════════════════════════════════════════════
# PROVIDER EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class ProviderError(CoreException):
    """Raised when an LLM provider fails."""
    
    def __init__(
        self,
        message: str,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(
            message=message,
            code=ErrorCode.PROVIDER_ERROR,
            **kwargs,
        )
        self.provider = provider
        self.model = model


class ProviderUnavailableError(ProviderError):
    """Raised when a provider is unavailable."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message=message, recoverable=True, **kwargs)
        self.code = ErrorCode.PROVIDER_UNAVAILABLE


class ProviderRateLimitError(ProviderError):
    """Raised when rate limited by provider."""
    
    def __init__(
        self,
        message: str,
        retry_after: Optional[float] = None,
        **kwargs,
    ):
        super().__init__(message=message, recoverable=True, **kwargs)
        self.code = ErrorCode.RATE_LIMITED
        self.retry_after = retry_after


class ProviderTimeoutError(ProviderError):
    """Raised when provider request times out."""
    
    def __init__(self, message: str, timeout_seconds: Optional[float] = None, **kwargs):
        super().__init__(message=message, recoverable=True, **kwargs)
        self.code = ErrorCode.TIMEOUT
        self.timeout_seconds = timeout_seconds


class ProviderAuthenticationError(ProviderError):
    """Raised when provider authentication fails."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message=message, recoverable=False, **kwargs)
        self.code = ErrorCode.UNAUTHORIZED


class RateLimitedError(ProviderError):
    """Raised when rate limited by provider. (Deprecated: use ProviderRateLimitError)"""
    
    def __init__(
        self,
        message: str,
        retry_after: Optional[float] = None,
        **kwargs,
    ):
        super().__init__(message=message, recoverable=True, **kwargs)
        self.code = ErrorCode.RATE_LIMITED
        self.retry_after = retry_after


# ═══════════════════════════════════════════════════════════════════════════════
# SECURITY EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class SecurityError(CoreException):
    """Base class for security-related errors."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(
            message=message,
            code=ErrorCode.SECURITY_ERROR,
            **kwargs,
        )


class InjectionDetectedError(SecurityError):
    """Raised when prompt injection is detected."""
    
    def __init__(
        self,
        message: str,
        threat_level: str = "unknown",
        patterns: Optional[List[str]] = None,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.INJECTION_DETECTED
        self.threat_level = threat_level
        self.patterns = patterns or []


class PolicyViolationError(SecurityError):
    """Raised when a security policy is violated."""
    
    def __init__(
        self,
        message: str,
        policy: Optional[str] = None,
        action: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.POLICY_VIOLATION
        self.policy = policy
        self.action = action


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class AgentError(CoreException):
    """Base class for agent-related errors."""
    
    def __init__(
        self,
        message: str,
        agent_id: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(
            message=message,
            code=ErrorCode.AGENT_ERROR,
            **kwargs,
        )
        self.agent_id = agent_id


class AgentExecutionError(AgentError):
    """Raised when agent execution fails."""
    
    def __init__(self, message: str, agent_id: Optional[str] = None, **kwargs):
        super().__init__(message=message, agent_id=agent_id, **kwargs)
        self.code = ErrorCode.EXECUTION_FAILED


class AgentTimeoutError(AgentError):
    """Raised when agent execution times out."""
    
    def __init__(self, message: str, agent_id: Optional[str] = None, timeout_seconds: Optional[float] = None, **kwargs):
        super().__init__(message=message, agent_id=agent_id, **kwargs)
        self.code = ErrorCode.AGENT_TIMEOUT
        self.timeout_seconds = timeout_seconds


class ToolError(AgentError):
    """Base class for tool-related errors."""
    
    def __init__(self, message: str, tool_name: Optional[str] = None, **kwargs):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.TOOL_ERROR
        self.tool_name = tool_name


class ToolExecutionError(ToolError):
    """Raised when a tool execution fails."""
    
    def __init__(
        self,
        message: str,
        tool_name: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        **kwargs,
    ):
        super().__init__(message=message, tool_name=tool_name, **kwargs)
        self.parameters = parameters


class ToolValidationError(ToolError):
    """Raised when tool input validation fails."""
    
    def __init__(self, message: str, tool_name: Optional[str] = None, **kwargs):
        super().__init__(message=message, tool_name=tool_name, **kwargs)


class ToolTimeoutError(ToolError):
    """Raised when tool execution times out."""
    
    def __init__(
        self,
        message: str,
        tool_name: Optional[str] = None,
        timeout_seconds: Optional[float] = None,
        **kwargs,
    ):
        super().__init__(message=message, tool_name=tool_name, **kwargs)
        self.code = ErrorCode.TIMEOUT
        self.timeout_seconds = timeout_seconds


# ═══════════════════════════════════════════════════════════════════════════════
# PIPELINE EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class PipelineError(CoreException):
    """Base class for pipeline-related errors."""
    
    def __init__(self, message: str, pipeline_name: Optional[str] = None, **kwargs):
        super().__init__(message, code=ErrorCode.RUNTIME_ERROR, **kwargs)
        self.pipeline_name = pipeline_name


class PipelineStageError(PipelineError):
    """Raised when a pipeline stage fails."""
    
    def __init__(
        self,
        message: str,
        stage_name: Optional[str] = None,
        pipeline_name: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(message=message, pipeline_name=pipeline_name, **kwargs)
        self.code = ErrorCode.EXECUTION_FAILED
        self.stage_name = stage_name


# ═══════════════════════════════════════════════════════════════════════════════
# MEMORY EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class MemoryError(CoreException):
    """Base class for memory-related errors."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(
            message=message,
            code=ErrorCode.MEMORY_ERROR,
            **kwargs,
        )


class StorageError(MemoryError):
    """Raised when storage operations fail."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.STORAGE_ERROR


class RetrievalError(MemoryError):
    """Raised when retrieval operations fail."""
    
    def __init__(self, message: str, **kwargs):
        super().__init__(message=message, **kwargs)
        self.code = ErrorCode.RETRIEVAL_ERROR


# Aliases for backward compatibility
MemoryStorageError = StorageError
VectorStoreError = StorageError
MemoryRetrievalError = RetrievalError
CoreAgentError = AgentError
CoreToolError = ToolError
CorePipelineError = PipelineError
CoreValidationError = ValidationError
CoreConfigurationError = ConfigurationError
CoreSecurityError = SecurityError
CoreProviderError = ProviderError


# ═══════════════════════════════════════════════════════════════════════════════
# SCHEMA VALIDATION EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class SchemaValidationError(ValidationError):
    """Raised when schema validation fails."""
    
    def __init__(
        self,
        message: str,
        schema_name: Optional[str] = None,
        field_name: Optional[str] = None,
        expected_type: Optional[str] = None,
        actual_value: Optional[Any] = None,
        **kwargs
    ):
        super().__init__(message, **kwargs)
        self.schema_name = schema_name
        self.field_name = field_name
        self.expected_type = expected_type
        self.actual_value = actual_value


class ContractViolationError(CoreException):
    """Raised when a contract/invariant is violated."""
    
    def __init__(
        self,
        message: str,
        contract_name: Optional[str] = None,
        expected: Optional[Any] = None,
        actual: Optional[Any] = None,
        **kwargs
    ):
        super().__init__(message, code=ErrorCode.VALIDATION_ERROR, **kwargs)
        self.contract_name = contract_name
        self.expected = expected
        self.actual = actual
