"""
STS-001 Usage Examples
Comprehensive examples demonstrating all features.
"""

import time
from sts001 import (
    # Core
    EventBuilder,
    EventType,
    Latency,
    UserImpact,
    ImpactSeverity,
    BusinessImpact,
    ErrorClass,
    Context,
    Metadata,
    Payload,
    
    # Decision Path
    DecisionPathBuilder,
    DecisionPath,
    ExecutionMode,
    StepType,
    QuickPath,
    ModelInfo,
    ConfidenceFactor,
    ConfidenceFactorType,
    Uncertainty,
    UncertaintyType,
    Branching,
    BranchType,
    Branch,
    SelectionMethod,
    
    # Emission
    create_console_emitter,
    create_file_emitter,
    create_multi_emitter,
    ConsoleBackend,
    FileBackend,
    BatchCollector,
    
    # Integration
    TelemetryContext,
    TelemetryHelper,
    telemetry,
    track_api_request,
    track_workflow,
    
    # Validation
    STSValidator,
)


def example_1_minimal_event():
    """Example 1: Minimal valid event."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Minimal Valid Event")
    print("="*60)
    
    emitter = create_console_emitter()
    
    # Simplest possible event
    path = QuickPath.simple_classification(
        input_data="request",
        classification="success",
        confidence=1.0,
    )
    
    event = EventBuilder(EventType.API_REQUEST) \
        .with_confidence(1.0) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=50.0)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .build()
    
    emitter.emit(event)


def example_2_rich_event():
    """Example 2: Rich event with all optional fields."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Rich Event with All Fields")
    print("="*60)
    
    emitter = create_console_emitter()
    
    # Build detailed decision path
    path_builder = DecisionPathBuilder(ExecutionMode.PROBABILISTIC)
    
    path_builder.add_step(
        step_type=StepType.INPUT_ANALYSIS,
        reasoning="Validated input parameters and extracted user intent",
        confidence_after=0.85,
        confidence_factors=[
            ConfidenceFactor(
                factor_type=ConfidenceFactorType.INPUT_QUALITY,
                contribution=0.9,
                explanation="Well-formed JSON with all required fields",
            ),
        ],
    )
    
    path_builder.add_step(
        step_type=StepType.CLASSIFICATION,
        reasoning="Classified request as high-priority data retrieval",
        confidence_after=0.92,
        uncertainty=Uncertainty(
            uncertainty_type=UncertaintyType.EPISTEMIC,
            magnitude=0.08,
            alternatives_considered=3,
        ),
    )
    
    path = path_builder.build()
    
    # Build event with all optional fields
    event = EventBuilder(EventType.API_REQUEST) \
        .with_confidence(0.92) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(
            total_ms=145.3,
            processing_ms=120.1,
            wait_ms=25.2,
            breakdown={
                "validation": 15.5,
                "classification": 35.6,
                "retrieval": 69.0,
            }
        )) \
        .with_user_impact(UserImpact(
            severity=ImpactSeverity.NONE,
            affected_users=0,
        )) \
        .with_context(Context(
            session_id="sess_abc123",
            user_id="user_456",
            trace_id="trace_789",
            environment="production",
        )) \
        .with_metadata(Metadata(
            source_system="api-gateway",
            source_version="2.1.0",
            tags={"priority": "high", "region": "us-east-1"},
        )) \
        .with_payload(Payload(
            input={"query": "fetch user data", "user_id": "456"},
            output={"status": "success", "records": 42},
        )) \
        .build()
    
    emitter.emit(event)


def example_3_llm_inference():
    """Example 3: LLM inference tracking."""
    print("\n" + "="*60)
    print("EXAMPLE 3: LLM Inference Tracking")
    print("="*60)
    
    emitter = create_console_emitter()
    
    # Use QuickPath for LLM
    path = QuickPath.llm_inference(
        prompt="Summarize this article",
        model_id="gpt-4",
        response="Generated summary...",
        confidence=0.88,
        tokens_input=1500,
        tokens_output=420,
    )
    
    event = EventBuilder(EventType.INFERENCE_GENERATION) \
        .with_confidence(0.88) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=2350.5, processing_ms=2300.0, wait_ms=50.5)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .with_context(Context(
            session_id="sess_xyz789",
            user_id="user_123",
        )) \
        .with_metadata(Metadata(
            source_system="llm-service",
            tags={"model": "gpt-4", "task": "summarization"},
        )) \
        .build()
    
    emitter.emit(event)


def example_4_fallback_chain():
    """Example 4: Fallback chain tracking."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Fallback Chain Tracking")
    print("="*60)
    
    emitter = create_console_emitter()
    
    # Use QuickPath for fallback
    path = QuickPath.fallback_chain(
        primary_service="premium-model-api",
        fallback_service="standard-model-api",
        reason="Primary service timeout after 5000ms",
    )
    
    event = EventBuilder(EventType.FALLBACK_SERVICE) \
        .with_confidence(0.70) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=5200.0)) \
        .with_error_class(ErrorClass.TRANSIENT) \
        .with_user_impact(UserImpact(
            severity=ImpactSeverity.LOW,
            affected_users=1,
            business_impact=BusinessImpact.SERVICE_DEGRADATION,
        )) \
        .with_payload(Payload(
            error_details={
                "primary_service": "premium-model-api",
                "error": "timeout",
                "fallback": "standard-model-api",
            }
        )) \
        .build()
    
    emitter.emit(event)


def example_5_error_event():
    """Example 5: Error event tracking."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Error Event Tracking")
    print("="*60)
    
    emitter = create_console_emitter()
    
    path_builder = DecisionPathBuilder(ExecutionMode.DETERMINISTIC)
    path_builder.add_step(
        step_type=StepType.INPUT_ANALYSIS,
        reasoning="Attempted to validate input",
        confidence_after=1.0,
    )
    path_builder.add_step(
        step_type=StepType.VALIDATION,
        reasoning="Schema validation failed: missing required field 'user_id'",
        confidence_after=0.0,
    )
    path = path_builder.build()
    
    event = EventBuilder(EventType.FAILURE_VALIDATION) \
        .with_confidence(0.0) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=5.2)) \
        .with_error_class(ErrorClass.VALIDATION_ERROR) \
        .with_user_impact(UserImpact(
            severity=ImpactSeverity.MEDIUM,
            affected_users=1,
        )) \
        .with_payload(Payload(
            error_details={
                "error_type": "ValidationError",
                "error_message": "Missing required field 'user_id'",
                "field": "user_id",
            }
        )) \
        .build()
    
    emitter.emit(event)


def example_6_decorator():
    """Example 6: Using @telemetry decorator."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Telemetry Decorator")
    print("="*60)
    
    emitter = create_console_emitter()
    
    @telemetry(emitter, EventType.DATA_TRANSFORMATION)
    def transform_data(data: dict) -> dict:
        """Transform input data."""
        time.sleep(0.05)  # Simulate work
        return {
            "transformed": True,
            "count": len(data),
        }
    
    result = transform_data({"items": [1, 2, 3]})
    print(f"\nFunction result: {result}")


def example_7_context_manager():
    """Example 7: Using context manager."""
    print("\n" + "="*60)
    print("EXAMPLE 7: Context Manager")
    print("="*60)
    
    emitter = create_console_emitter()
    
    with TelemetryContext(emitter, EventType.WORKFLOW_START) as ctx:
        ctx.add_step("Step 1: Load data", StepType.INPUT_ANALYSIS, confidence=1.0)
        time.sleep(0.02)
        
        ctx.add_step("Step 2: Validate", StepType.VALIDATION, confidence=0.95)
        time.sleep(0.02)
        
        ctx.add_step("Step 3: Transform", StepType.OUTPUT_GENERATION, confidence=0.92)
        time.sleep(0.02)
        
        ctx.set_confidence(0.92)


def example_8_batch_collection():
    """Example 8: Batch collection."""
    print("\n" + "="*60)
    print("EXAMPLE 8: Batch Collection")
    print("="*60)
    
    emitter = create_console_emitter()
    
    print("\nCollecting 5 events (batch size = 3)...")
    
    with BatchCollector(emitter, batch_size=3) as collector:
        for i in range(5):
            path = QuickPath.simple_classification(
                input_data=f"item_{i}",
                classification="processed",
                confidence=0.9,
            )
            
            event = EventBuilder(EventType.DATA_INGESTION) \
                .with_confidence(0.9) \
                .with_decision_path(path.to_dict()) \
                .with_latency(Latency(total_ms=10.0)) \
                .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
                .build()
            
            collector.collect(event)
            print(f"  Collected event {i+1}")


def example_9_multiple_backends():
    """Example 9: Multiple backends."""
    print("\n" + "="*60)
    print("EXAMPLE 9: Multiple Backends")
    print("="*60)
    
    emitter = create_multi_emitter(
        ConsoleBackend(pretty=True),
        FileBackend("telemetry-example.log", pretty=False),
    )
    
    path = QuickPath.simple_classification(
        input_data="multi-backend test",
        classification="success",
        confidence=1.0,
    )
    
    event = EventBuilder(EventType.API_REQUEST) \
        .with_confidence(1.0) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=25.0)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .build()
    
    emitter.emit(event)
    print("\nEvent emitted to console AND file (telemetry-example.log)")


def example_10_validation():
    """Example 10: Event validation."""
    print("\n" + "="*60)
    print("EXAMPLE 10: Event Validation")
    print("="*60)
    
    validator = STSValidator()
    
    # Valid event
    valid_event = {
        "sts_version": "1.0.0",
        "timestamp": "2024-01-15T10:30:00Z",
        "event_id": "evt_abc123def456",
        "event_type": "api.request",
        "confidence": 0.95,
        "decision_path": {
            "path_id": "dp_xyz789abc123",
            "execution_mode": "deterministic",
            "steps": [
                {
                    "step_id": "s001",
                    "step_type": "input_analysis",
                    "reasoning": "Validated input",
                    "confidence_before": 0.0,
                    "confidence_after": 0.95,
                }
            ],
            "confidence_trajectory": [0.95],
            "redaction_applied": False,
        },
        "latency": {"total_ms": 125.5},
        "error_class": "none",
        "user_impact": {"severity": "none", "affected_users": 0},
    }
    
    result = validator.validate_event(valid_event)
    print(f"\nValid event: {result.is_valid}")
    
    # Invalid event (missing required field)
    invalid_event = {
        "sts_version": "1.0.0",
        "timestamp": "2024-01-15T10:30:00Z",
        # Missing event_id!
        "event_type": "api.request",
        "confidence": 0.95,
    }
    
    result = validator.validate_event(invalid_event)
    print(f"\nInvalid event: {result.is_valid}")
    print(f"Errors: {result.error_count}")
    for error in result.errors:
        print(f"  - {error}")


def example_11_helper():
    """Example 11: TelemetryHelper convenience methods."""
    print("\n" + "="*60)
    print("EXAMPLE 11: TelemetryHelper")
    print("="*60)
    
    emitter = create_console_emitter()
    helper = TelemetryHelper(emitter)
    
    print("\n1. Emit decision event:")
    helper.emit_decision(
        classification="approved",
        confidence=0.98,
        reasoning="All approval criteria met",
        latency_ms=15.2,
    )
    
    print("\n2. Emit inference event:")
    helper.emit_inference(
        model_id="gpt-4",
        confidence=0.92,
        latency_ms=1850.0,
        tokens_input=200,
        tokens_output=500,
    )
    
    print("\n3. Emit fallback event:")
    helper.emit_fallback(
        primary_service="primary-api",
        fallback_service="cache",
        reason="Primary timeout",
        latency_ms=5100.0,
    )


def example_12_workflow_decorator():
    """Example 12: Workflow tracking decorator."""
    print("\n" + "="*60)
    print("EXAMPLE 12: Workflow Decorator")
    print("="*60)
    
    emitter = create_console_emitter()
    
    @track_workflow(emitter, "data_processing_pipeline")
    def process_data(data: list) -> dict:
        """Process data through pipeline."""
        time.sleep(0.05)
        return {"processed": len(data), "status": "complete"}
    
    result = process_data([1, 2, 3, 4, 5])
    print(f"\nPipeline result: {result}")
    print("(Note: workflow.start and workflow.complete events emitted)")


def example_13_branching_decisions():
    """Example 13: Complex branching decision path."""
    print("\n" + "="*60)
    print("EXAMPLE 13: Branching Decision Path")
    print("="*60)
    
    emitter = create_console_emitter()
    
    path_builder = DecisionPathBuilder(ExecutionMode.HYBRID)
    
    path_builder.add_step(
        step_type=StepType.INPUT_ANALYSIS,
        reasoning="Analyzed input and determined routing strategy",
        confidence_after=0.9,
    )
    
    path_builder.add_step(
        step_type=StepType.BRANCHING,
        reasoning="Selected high-priority branch based on confidence threshold",
        confidence_after=0.92,
        branching=Branching(
            branch_type=BranchType.CONDITIONAL,
            branches_available=[
                Branch(
                    branch_id="branch_high_priority",
                    condition="confidence > 0.85",
                    was_taken=True,
                ),
                Branch(
                    branch_id="branch_medium_priority",
                    condition="confidence > 0.70",
                    was_taken=False,
                ),
                Branch(
                    branch_id="branch_low_priority",
                    condition="default",
                    was_taken=False,
                ),
            ],
            selection_method=SelectionMethod.CONFIDENCE_THRESHOLD,
            selected_branch_id="branch_high_priority",
        ),
    )
    
    path = path_builder.build()
    
    event = EventBuilder(EventType.DECISION_ROUTING) \
        .with_confidence(0.92) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=45.3)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .build()
    
    emitter.emit(event)


def run_all_examples():
    """Run all examples."""
    print("\n" + "="*70)
    print(" " * 15 + "STS-001 COMPREHENSIVE EXAMPLES")
    print("="*70)
    
    example_1_minimal_event()
    example_2_rich_event()
    example_3_llm_inference()
    example_4_fallback_chain()
    example_5_error_event()
    example_6_decorator()
    example_7_context_manager()
    example_8_batch_collection()
    example_9_multiple_backends()
    example_10_validation()
    example_11_helper()
    example_12_workflow_decorator()
    example_13_branching_decisions()
    
    print("\n" + "="*70)
    print(" " * 20 + "ALL EXAMPLES COMPLETE!")
    print("="*70)


if __name__ == "__main__":
    run_all_examples()
