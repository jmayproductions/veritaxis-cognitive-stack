"""
System Telemetry Standard (STS-001)
Integration Utilities

Helper functions and decorators for easy STS-001 integration.
"""

from typing import Any, Callable, Dict, Optional, TypeVar, cast
from functools import wraps
from datetime import datetime
import time
import traceback

from .event_builder import (
    EventType,
    EventBuilder,
    Latency,
    UserImpact,
    ImpactSeverity,
    ErrorClass,
    Context,
    Metadata,
    Payload,
)
from .decision_path import QuickPath, DecisionPathBuilder, ExecutionMode, StepType
from .emitter import EventEmitter


F = TypeVar('F', bound=Callable[..., Any])


class TelemetryContext:
    """
    Context manager for tracking telemetry within a block.
    
    Usage:
        with TelemetryContext(emitter, EventType.WORKFLOW_START) as ctx:
            ctx.add_step("Input validation", confidence=0.95)
            result = process_data()
            ctx.add_step("Processing complete", confidence=0.92)
    """
    
    def __init__(
        self,
        emitter: EventEmitter,
        event_type: EventType,
        context: Optional[Context] = None,
        metadata: Optional[Metadata] = None,
    ):
        """
        Initialize telemetry context.
        
        Args:
            emitter: EventEmitter to use
            event_type: Event type
            context: Optional context information
            metadata: Optional metadata
        """
        self.emitter = emitter
        self.event_type = event_type
        self.context = context
        self.metadata = metadata
        self.start_time = None
        self.path_builder: Optional[DecisionPathBuilder] = None
        self.error: Optional[Exception] = None
        self.final_confidence = 0.0
    
    def __enter__(self) -> 'TelemetryContext':
        """Enter context."""
        self.start_time = time.time()
        self.path_builder = DecisionPathBuilder(ExecutionMode.HYBRID)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context and emit event."""
        # Calculate latency
        elapsed_ms = (time.time() - self.start_time) * 1000
        latency = Latency(total_ms=elapsed_ms)
        
        # Handle error
        error_class = ErrorClass.NONE
        user_impact = UserImpact(severity=ImpactSeverity.NONE, affected_users=0)
        payload = None
        
        if exc_val:
            self.error = exc_val
            error_class = ErrorClass.UNKNOWN_ERROR
            user_impact = UserImpact(severity=ImpactSeverity.MEDIUM, affected_users=1)
            
            # Add error details to payload
            payload = Payload(error_details={
                "error_type": exc_type.__name__,
                "error_message": str(exc_val),
                "traceback": traceback.format_exc(),
            })
            
            # Add error step
            if self.path_builder:
                self.path_builder.add_step(
                    step_type=StepType.FALLBACK_TRIGGER,
                    reasoning=f"Error occurred: {exc_type.__name__}",
                    confidence_after=0.0,
                )
        
        # Build decision path (add final step if none exist)
        if self.path_builder:
            if not self.path_builder._path.steps:
                self.path_builder.add_step(
                    step_type=StepType.OUTPUT_GENERATION,
                    reasoning="Context completed",
                    confidence_after=self.final_confidence,
                )
            decision_path = self.path_builder.build()
        else:
            # Fallback path
            decision_path = QuickPath.simple_classification(
                input_data="context",
                classification="completed",
                confidence=self.final_confidence,
            )
        
        # Build and emit event
        event = EventBuilder(self.event_type) \
            .with_confidence(self.final_confidence) \
            .with_decision_path(decision_path.to_dict()) \
            .with_latency(latency) \
            .with_error_class(error_class) \
            .with_user_impact(user_impact)
        
        if self.context:
            event = event.with_context(self.context)
        
        if self.metadata:
            event = event.with_metadata(self.metadata)
        
        if payload:
            event = event.with_payload(payload)
        
        try:
            self.emitter.emit(event.build())
        except Exception as e:
            print(f"Failed to emit telemetry event: {e}")
        
        # Don't suppress exceptions
        return False
    
    def add_step(
        self,
        reasoning: str,
        step_type: StepType = StepType.OUTPUT_GENERATION,
        confidence: float = 0.0,
    ) -> None:
        """Add decision step to path."""
        if self.path_builder:
            self.path_builder.add_step(
                step_type=step_type,
                reasoning=reasoning,
                confidence_after=confidence,
            )
            self.final_confidence = confidence
    
    def set_confidence(self, confidence: float) -> None:
        """Set final confidence level."""
        self.final_confidence = confidence


def telemetry(
    emitter: EventEmitter,
    event_type: EventType,
    extract_confidence: Optional[Callable[[Any], float]] = None,
    extract_context: Optional[Callable[[Any], Optional[Context]]] = None,
) -> Callable[[F], F]:
    """
    Decorator for automatic telemetry on function calls.
    
    Usage:
        @telemetry(emitter, EventType.INFERENCE_GENERATION)
        def generate_text(prompt: str) -> str:
            return model.generate(prompt)
    
    Args:
        emitter: EventEmitter to use
        event_type: Event type
        extract_confidence: Optional function to extract confidence from result
        extract_context: Optional function to extract context
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            error_class = ErrorClass.NONE
            user_impact = UserImpact(severity=ImpactSeverity.NONE, affected_users=0)
            payload = None
            result = None
            
            try:
                # Call function
                result = func(*args, **kwargs)
                
                # Extract confidence
                confidence = 0.0
                if extract_confidence and result is not None:
                    confidence = extract_confidence(result)
                
                # Build decision path
                decision_path = QuickPath.simple_classification(
                    input_data=f"{func.__name__}(*args, **kwargs)",
                    classification="success",
                    confidence=confidence,
                )
                
            except Exception as e:
                # Handle error
                error_class = ErrorClass.UNKNOWN_ERROR
                user_impact = UserImpact(severity=ImpactSeverity.MEDIUM, affected_users=1)
                payload = Payload(error_details={
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                })
                
                decision_path = QuickPath.simple_classification(
                    input_data=f"{func.__name__}(*args, **kwargs)",
                    classification="error",
                    confidence=0.0,
                )
                
                raise
            
            finally:
                # Calculate latency
                elapsed_ms = (time.time() - start_time) * 1000
                latency = Latency(total_ms=elapsed_ms)
                
                # Extract context
                context = None
                if extract_context and result is not None:
                    context = extract_context(result)
                
                # Build event
                event_builder = EventBuilder(event_type) \
                    .with_confidence(confidence if result else 0.0) \
                    .with_decision_path(decision_path.to_dict()) \
                    .with_latency(latency) \
                    .with_error_class(error_class) \
                    .with_user_impact(user_impact) \
                    .with_metadata(Metadata(
                        source_system=func.__module__,
                        custom_fields={"function": func.__name__},
                    ))
                
                if context:
                    event_builder = event_builder.with_context(context)
                
                if payload:
                    event_builder = event_builder.with_payload(payload)
                
                try:
                    emitter.emit(event_builder.build())
                except Exception as e:
                    print(f"Failed to emit telemetry event: {e}")
            
            return result
        
        return cast(F, wrapper)
    
    return decorator


def track_api_request(
    emitter: EventEmitter,
    endpoint: str,
    method: str = "GET",
) -> Callable[[F], F]:
    """
    Decorator for tracking API requests.
    
    Usage:
        @track_api_request(emitter, endpoint="/api/data", method="POST")
        def handle_request(request):
            return process(request)
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            # Create decision path
            path_builder = DecisionPathBuilder(ExecutionMode.DETERMINISTIC)
            path_builder.add_step(
                step_type=StepType.INPUT_ANALYSIS,
                reasoning=f"Received {method} request to {endpoint}",
                confidence_after=1.0,
            )
            
            error_class = ErrorClass.NONE
            user_impact = UserImpact(severity=ImpactSeverity.NONE, affected_users=0)
            payload = None
            
            try:
                result = func(*args, **kwargs)
                
                path_builder.add_step(
                    step_type=StepType.OUTPUT_GENERATION,
                    reasoning="Request processed successfully",
                    confidence_after=1.0,
                )
                
            except Exception as e:
                error_class = ErrorClass.DEPENDENCY_FAILURE
                user_impact = UserImpact(severity=ImpactSeverity.HIGH, affected_users=1)
                payload = Payload(error_details={
                    "error_type": type(e).__name__,
                    "error_message": str(e),
                })
                
                path_builder.add_step(
                    step_type=StepType.FALLBACK_TRIGGER,
                    reasoning=f"Request failed: {type(e).__name__}",
                    confidence_after=0.0,
                )
                
                raise
            
            finally:
                elapsed_ms = (time.time() - start_time) * 1000
                
                event_builder = EventBuilder(EventType.API_REQUEST) \
                    .with_confidence(1.0 if error_class == ErrorClass.NONE else 0.0) \
                    .with_decision_path(path_builder.build().to_dict()) \
                    .with_latency(Latency(total_ms=elapsed_ms)) \
                    .with_error_class(error_class) \
                    .with_user_impact(user_impact) \
                    .with_metadata(Metadata(
                        custom_fields={
                            "endpoint": endpoint,
                            "method": method,
                        }
                    ))
                
                if payload:
                    event_builder = event_builder.with_payload(payload)
                
                try:
                    emitter.emit(event_builder.build())
                except Exception as e:
                    print(f"Failed to emit telemetry: {e}")
            
            return result
        
        return cast(F, wrapper)
    
    return decorator


def track_workflow(
    emitter: EventEmitter,
    workflow_name: str,
) -> Callable[[F], F]:
    """
    Decorator for tracking complete workflows.
    
    Usage:
        @track_workflow(emitter, "data_processing_pipeline")
        def process_pipeline(data):
            return process(data)
    """
    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Emit workflow start
            start_event = EventBuilder(EventType.WORKFLOW_START) \
                .with_confidence(1.0) \
                .with_decision_path(
                    QuickPath.simple_classification(
                        input_data=workflow_name,
                        classification="started",
                        confidence=1.0,
                    ).to_dict()
                ) \
                .with_latency(Latency(total_ms=0.0)) \
                .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
                .with_metadata(Metadata(custom_fields={"workflow": workflow_name})) \
                .build()
            
            emitter.emit(start_event)
            
            start_time = time.time()
            error_class = ErrorClass.NONE
            event_type = EventType.WORKFLOW_COMPLETE
            
            try:
                result = func(*args, **kwargs)
            except Exception as e:
                error_class = ErrorClass.UNKNOWN_ERROR
                event_type = EventType.WORKFLOW_ABORT
                raise
            finally:
                elapsed_ms = (time.time() - start_time) * 1000
                
                # Emit workflow complete/abort
                end_event = EventBuilder(event_type) \
                    .with_confidence(1.0 if error_class == ErrorClass.NONE else 0.0) \
                    .with_decision_path(
                        QuickPath.simple_classification(
                            input_data=workflow_name,
                            classification="completed" if error_class == ErrorClass.NONE else "aborted",
                            confidence=1.0 if error_class == ErrorClass.NONE else 0.0,
                        ).to_dict()
                    ) \
                    .with_latency(Latency(total_ms=elapsed_ms)) \
                    .with_error_class(error_class) \
                    .with_user_impact(
                        UserImpact(
                            severity=ImpactSeverity.NONE if error_class == ErrorClass.NONE else ImpactSeverity.HIGH,
                            affected_users=0 if error_class == ErrorClass.NONE else 1,
                        )
                    ) \
                    .with_metadata(Metadata(custom_fields={"workflow": workflow_name})) \
                    .build()
                
                emitter.emit(end_event)
            
            return result
        
        return cast(F, wrapper)
    
    return decorator


class TelemetryHelper:
    """
    Helper class for common telemetry patterns.
    """
    
    def __init__(self, emitter: EventEmitter):
        """Initialize with emitter."""
        self.emitter = emitter
    
    def emit_decision(
        self,
        classification: str,
        confidence: float,
        reasoning: str,
        latency_ms: float = 0.0,
    ) -> None:
        """Emit a decision event."""
        decision_path = QuickPath.simple_classification(
            input_data="decision",
            classification=classification,
            confidence=confidence,
        )
        
        event = EventBuilder(EventType.DECISION_CLASSIFICATION) \
            .with_confidence(confidence) \
            .with_decision_path(decision_path.to_dict()) \
            .with_latency(Latency(total_ms=latency_ms)) \
            .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
            .with_payload(Payload(output={"reasoning": reasoning})) \
            .build()
        
        self.emitter.emit(event)
    
    def emit_inference(
        self,
        model_id: str,
        confidence: float,
        latency_ms: float,
        tokens_input: int,
        tokens_output: int,
    ) -> None:
        """Emit an inference event."""
        decision_path = QuickPath.llm_inference(
            prompt="inference",
            model_id=model_id,
            response="result",
            confidence=confidence,
            tokens_input=tokens_input,
            tokens_output=tokens_output,
        )
        
        event = EventBuilder(EventType.INFERENCE_GENERATION) \
            .with_confidence(confidence) \
            .with_decision_path(decision_path.to_dict()) \
            .with_latency(Latency(total_ms=latency_ms)) \
            .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
            .build()
        
        self.emitter.emit(event)
    
    def emit_fallback(
        self,
        primary_service: str,
        fallback_service: str,
        reason: str,
        latency_ms: float,
    ) -> None:
        """Emit a fallback event."""
        decision_path = QuickPath.fallback_chain(
            primary_service=primary_service,
            fallback_service=fallback_service,
            reason=reason,
        )
        
        event = EventBuilder(EventType.FALLBACK_SERVICE) \
            .with_confidence(0.75) \
            .with_decision_path(decision_path.to_dict()) \
            .with_latency(Latency(total_ms=latency_ms)) \
            .with_error_class(ErrorClass.TRANSIENT) \
            .with_user_impact(UserImpact(severity=ImpactSeverity.LOW, affected_users=1)) \
            .with_payload(Payload(error_details={"reason": reason})) \
            .build()
        
        self.emitter.emit(event)
    
    def emit_error(
        self,
        error_type: str,
        error_message: str,
        severity: ImpactSeverity,
        affected_users: int = 1,
    ) -> None:
        """Emit an error event."""
        decision_path = QuickPath.simple_classification(
            input_data="error",
            classification=error_type,
            confidence=0.0,
        )
        
        event = EventBuilder(EventType.FAILURE_HARD) \
            .with_confidence(0.0) \
            .with_decision_path(decision_path.to_dict()) \
            .with_latency(Latency(total_ms=0.0)) \
            .with_error_class(ErrorClass.PERMANENT) \
            .with_user_impact(UserImpact(severity=severity, affected_users=affected_users)) \
            .with_payload(Payload(error_details={
                "error_type": error_type,
                "error_message": error_message,
            })) \
            .build()
        
        self.emitter.emit(event)


if __name__ == "__main__":
    from emitter import create_console_emitter
    
    # Create emitter
    emitter = create_console_emitter()
    
    # Example 1: Context manager
    print("=== Context Manager Example ===")
    with TelemetryContext(emitter, EventType.WORKFLOW_START) as ctx:
        ctx.add_step("Step 1: Input validation", StepType.INPUT_ANALYSIS, confidence=0.95)
        time.sleep(0.1)
        ctx.add_step("Step 2: Processing", StepType.OUTPUT_GENERATION, confidence=0.92)
    
    # Example 2: Decorator
    print("\n=== Decorator Example ===")
    
    @telemetry(emitter, EventType.INFERENCE_GENERATION)
    def generate_text(prompt: str) -> str:
        time.sleep(0.05)
        return f"Generated text for: {prompt}"
    
    result = generate_text("Hello world")
    print(f"Result: {result}")
    
    # Example 3: Helper
    print("\n=== Helper Example ===")
    helper = TelemetryHelper(emitter)
    helper.emit_decision(
        classification="approved",
        confidence=0.98,
        reasoning="All criteria met",
        latency_ms=25.5,
    )
