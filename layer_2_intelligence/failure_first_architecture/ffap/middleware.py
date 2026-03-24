"""
Middleware for FFAP enforcement at execution time.

Provides base classes and decorators for integrating FFAP into HTTP servers,
job queues, agent runtimes, and other execution contexts.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple

from .config import FFAPConfig, FFAPMode, FailureMode
from .state import FailureState, FailureStateMachine
from .detection import DetectionEvent, SignalType
from .modes import ModeSelector
from .recovery import RecoveryEngine, RecoveryResult
from .escalation import EscalationEngine


class MiddlewareAction(Enum):
    """Middleware enforcement actions."""
    ALLOW = "allow"
    BLOCK = "block"
    WARN = "warn"


@dataclass
class MiddlewareContext:
    """Context for middleware execution."""
    request_id: str
    timestamp: datetime
    operation: str
    system_state: str
    config: FFAPConfig


@dataclass
class ValidationResult:
    """Result of middleware validation."""
    action: MiddlewareAction
    reason: Optional[str] = None
    details: Dict[str, Any] = None


@dataclass
class AuditEvent:
    """Audit event emitted by middleware."""
    event_id: str
    timestamp: datetime
    event_type: str
    operation: str
    system_state: str
    action_taken: str
    details: Dict[str, Any]


class MiddlewareGuardrailViolation(Exception):
    """Guardrail violation detected."""
    pass


class FFAPMiddleware(ABC):
    """
    Base class for FFAP middleware.
    
    Enforces FFAP policies at execution time:
    - Validates failure contracts
    - Activates detection hooks
    - Gates side effects
    - Invokes recovery
    - Emits audit events
    """
    
    def __init__(self, config: FFAPConfig):
        """
        Initialize middleware.
        
        Args:
            config: FFAP configuration
        """
        self.config = config
        self.state_machine = FailureStateMachine("middleware")
        self.mode_selector = ModeSelector()
        self.recovery_engine = RecoveryEngine()
        self.escalation_engine = EscalationEngine()
        self.audit_log: List[AuditEvent] = []
    
    def process_request(self, operation: str, request_data: Any) -> Tuple[Any, List[AuditEvent]]:
        """
        Process request through middleware flow.
        
        Canonical flow:
        1. Validate state
        2. Activate detection hooks
        3. Execute operation
        4. Post-execute validation
        5. Handle failures
        6. Return response
        
        Args:
            operation: Operation being performed
            request_data: Request payload
        
        Returns:
            (response_data, audit_events)
        """
        context = MiddlewareContext(
            request_id=self._generate_request_id(),
            timestamp=datetime.now(timezone.utc),
            operation=operation,
            system_state=self.state_machine.current_state.name.lower(),
            config=self.config
        )
        
        audit_events = []
        
        try:
            # Step 1: Validate state
            validation = self.validate_state(context)
            if validation.action == MiddlewareAction.BLOCK:
                audit_events.append(self._create_audit_event(
                    context, "validation_failed", validation.reason, validation.details
                ))
                raise MiddlewareGuardrailViolation(validation.reason)
            
            # Step 2: Activate detection hooks
            self.activate_detection(context)
            
            # Step 3: Execute operation
            response = self.execute_operation(operation, request_data, context)
            
            # Step 4: Post-execute validation
            post_validation = self.post_execute_validation(response, context)
            if post_validation.action == MiddlewareAction.BLOCK:
                audit_events.append(self._create_audit_event(
                    context, "post_validation_failed", post_validation.reason, post_validation.details
                ))
                # Attempt recovery
                recovery_result = self.handle_failure(context, post_validation.reason)
                if recovery_result and recovery_result.success:
                    response = recovery_result.recovery_data
                else:
                    raise MiddlewareGuardrailViolation(post_validation.reason)
            
            # Step 5: Emit success audit event
            audit_events.append(self._create_audit_event(
                context, "operation_success", None, {"response": response}
            ))
            
            return response, audit_events
        
        except Exception as e:
            # Step 6: Handle failure
            audit_events.append(self._create_audit_event(
                context, "operation_failed", str(e), {"exception": type(e).__name__}
            ))
            
            # Attempt recovery
            recovery_result = self.handle_failure(context, str(e))
            if recovery_result and recovery_result.success:
                return recovery_result.recovery_data, audit_events
            else:
                # Re-raise if recovery failed
                raise
    
    def validate_state(self, context: MiddlewareContext) -> ValidationResult:
        """
        Validate system state before operation.
        
        Args:
            context: Middleware context
        
        Returns:
            ValidationResult
        """
        current_state = self.state_machine.current_state.name.lower()
        
        # Check if middleware is enabled
        if not self.config.enabled:
            return ValidationResult(
                action=MiddlewareAction.BLOCK,
                reason="FFAP middleware disabled - unsafe mode",
                details={"current_state": current_state}
            )
        
        # Check state-based permissions
        operation_type = self._classify_operation(context.operation)
        allowed = self._check_permissions(operation_type, current_state)
        
        if not allowed:
            return ValidationResult(
                action=MiddlewareAction.BLOCK,
                reason=f"Operation '{operation_type}' forbidden in state '{current_state}'",
                details={"operation": context.operation, "state": current_state}
            )
        
        return ValidationResult(action=MiddlewareAction.ALLOW)
    
    def _classify_operation(self, operation: str) -> str:
        """
        Classify operation type (read, write, tool_use).
        
        Args:
            operation: Operation name
        
        Returns:
            Operation type
        """
        # Simple heuristic - can be overridden
        if any(word in operation.lower() for word in ['get', 'read', 'fetch', 'list']):
            return 'read'
        elif any(word in operation.lower() for word in ['post', 'put', 'delete', 'update', 'write', 'create']):
            return 'write'
        elif any(word in operation.lower() for word in ['execute', 'run', 'call', 'invoke']):
            return 'tool_use'
        else:
            return 'unknown'
    
    def _check_permissions(self, operation_type: str, system_state: str) -> bool:
        """
        Check if operation is allowed in current state.
        
        Args:
            operation_type: Type of operation (read, write, tool_use)
            system_state: Current system state
        
        Returns:
            allowed: bool
        """
        permissions = self.config.agent_policy.permissions.get(system_state, {})
        
        if system_state == "healthy":
            return True  # All operations allowed
        elif system_state == "degraded":
            if operation_type == 'write':
                return False  # Writes forbidden
            return True  # Reads and limited tool_use allowed
        elif system_state == "hard_stop":
            return operation_type == 'emit_report'  # Only reporting allowed
        else:
            return False
    
    def activate_detection(self, context: MiddlewareContext):
        """
        Activate detection hooks before operation.
        
        Args:
            context: Middleware context
        """
        # Detection hooks are activated
        # In a real implementation, this would register metric collectors,
        # semantic validators, etc.
        pass
    
    @abstractmethod
    def execute_operation(self, operation: str, request_data: Any, context: MiddlewareContext) -> Any:
        """
        Execute the actual operation (must be implemented by subclass).
        
        Args:
            operation: Operation to execute
            request_data: Request payload
            context: Middleware context
        
        Returns:
            Operation response
        """
        pass
    
    def post_execute_validation(self, response: Any, context: MiddlewareContext) -> ValidationResult:
        """
        Validate response after execution.
        
        Args:
            response: Operation response
            context: Middleware context
        
        Returns:
            ValidationResult
        """
        # In a real implementation, this would run semantic checks,
        # validate invariants, check for silent failures, etc.
        return ValidationResult(action=MiddlewareAction.ALLOW)
    
    def handle_failure(self, context: MiddlewareContext, reason: str) -> Optional[RecoveryResult]:
        """
        Handle failure through recovery engine.
        
        Args:
            context: Middleware context
            reason: Failure reason
        
        Returns:
            RecoveryResult if recovery attempted, None otherwise
        """
        if not self.config.recovery.enabled:
            return None
        
        # For demo purposes, simplified recovery
        # In production, this would use full RecoveryEngine API
        return None
    
    def gate_side_effect(self, mutation: Dict[str, Any], context: MiddlewareContext) -> ValidationResult:
        """
        Gate state mutation before execution.
        
        Args:
            mutation: Description of state change
            context: Middleware context
        
        Returns:
            ValidationResult
        """
        current_state = self.state_manager.get_state()
        
        # Block writes in degraded or hard_stop states
        if current_state in ["degraded", "hard_stop"]:
            return ValidationResult(
                action=MiddlewareAction.BLOCK,
                reason=f"State mutation forbidden in {current_state}",
                details={"mutation": mutation, "state": current_state}
            )
        
        # Require logging
        if not self.config.observability.audit_enabled:
            return ValidationResult(
                action=MiddlewareAction.BLOCK,
                reason="Audit logging required for state mutations",
                details={"mutation": mutation}
            )
        
        return ValidationResult(action=MiddlewareAction.ALLOW)
    
    def emit_audit_event(self, event: AuditEvent):
        """
        Emit audit event to immutable log.
        
        Args:
            event: Audit event
        """
        if self.config.observability.audit_enabled:
            self.audit_log.append(event)
    
    def _create_audit_event(
        self,
        context: MiddlewareContext,
        event_type: str,
        reason: Optional[str],
        details: Optional[Dict[str, Any]]
    ) -> AuditEvent:
        """
        Create audit event.
        
        Args:
            context: Middleware context
            event_type: Type of event
            reason: Event reason
            details: Event details
        
        Returns:
            AuditEvent
        """
        return AuditEvent(
            event_id=f"{context.request_id}-{event_type}",
            timestamp=datetime.now(timezone.utc),
            event_type=event_type,
            operation=context.operation,
            system_state=context.system_state,
            action_taken=event_type,
            details=details or {}
        )
    
    def _generate_request_id(self) -> str:
        """Generate unique request ID."""
        import uuid
        return str(uuid.uuid4())


def middleware_decorator(config: FFAPConfig):
    """
    Decorator for wrapping functions with FFAP middleware.
    
    Args:
        config: FFAP configuration
    
    Returns:
        Decorator function
    """
    def decorator(func: Callable) -> Callable:
        """Wrap function with middleware."""
        
        class FunctionMiddleware(FFAPMiddleware):
            """Middleware for function execution."""
            
            def execute_operation(self, operation: str, request_data: Any, context: MiddlewareContext) -> Any:
                """Execute wrapped function."""
                return func(*request_data['args'], **request_data['kwargs'])
        
        middleware = FunctionMiddleware(config)
        
        def wrapper(*args, **kwargs):
            """Wrapper function."""
            request_data = {'args': args, 'kwargs': kwargs}
            response, audit_events = middleware.process_request(func.__name__, request_data)
            
            # Emit audit events
            for event in audit_events:
                middleware.emit_audit_event(event)
            
            return response
        
        return wrapper
    
    return decorator


class HTTPMiddleware(FFAPMiddleware):
    """
    Middleware for HTTP request/response.
    
    Example usage with Flask:
        middleware = HTTPMiddleware(config)
        
        @app.before_request
        def before_request():
            middleware.activate_detection(context)
        
        @app.after_request
        def after_request(response):
            middleware.post_execute_validation(response, context)
            return response
    """
    
    def execute_operation(self, operation: str, request_data: Any, context: MiddlewareContext) -> Any:
        """
        Execute HTTP operation.
        
        Args:
            operation: HTTP method + path
            request_data: Request object
            context: Middleware context
        
        Returns:
            Response object
        """
        # In a real implementation, this would call the HTTP handler
        # For now, return a placeholder
        return {"status": "success", "operation": operation}


class JobMiddleware(FFAPMiddleware):
    """
    Middleware for job/task execution.
    
    Example usage with Celery:
        middleware = JobMiddleware(config)
        
        @app.task
        def process_job(job_data):
            return middleware.process_request('process_job', job_data)
    """
    
    def execute_operation(self, operation: str, request_data: Any, context: MiddlewareContext) -> Any:
        """
        Execute job operation.
        
        Args:
            operation: Job name
            request_data: Job payload
            context: Middleware context
        
        Returns:
            Job result
        """
        # In a real implementation, this would execute the job
        return {"status": "completed", "operation": operation}


class AgentMiddleware(FFAPMiddleware):
    """
    Middleware for AI agent action execution.
    
    Example usage with LangChain:
        middleware = AgentMiddleware(config)
        
        def agent_action(action_request):
            return middleware.process_request('agent_action', action_request)
    """
    
    def execute_operation(self, operation: str, request_data: Any, context: MiddlewareContext) -> Any:
        """
        Execute agent action with policy enforcement.
        
        Args:
            operation: Action name
            request_data: Action parameters
            context: Middleware context
        
        Returns:
            Action result
        """
        # Check agent policy compliance
        self._enforce_agent_policy(request_data, context)
        
        # Execute action
        # In a real implementation, this would call the agent action handler
        return {"status": "executed", "operation": operation}
    
    def _enforce_agent_policy(self, request_data: Any, context: MiddlewareContext):
        """
        Enforce agent policy requirements.
        
        Args:
            request_data: Agent request
            context: Middleware context
        
        Raises:
            MiddlewareGuardrailViolation: If policy violated
        """
        # Check failure awareness
        if self.config.agent_policy.failure_awareness_required:
            if 'failure_mode' not in request_data:
                raise MiddlewareGuardrailViolation(
                    "Agent must be failure-aware (missing failure_mode)"
                )
        
        # Check self-reporting
        if self.config.agent_policy.self_reporting_required:
            if 'confidence_score' not in request_data:
                raise MiddlewareGuardrailViolation(
                    "Agent must report confidence (missing confidence_score)"
                )
