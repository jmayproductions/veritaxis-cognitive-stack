"""
Simple Quick Start Examples for STS-001
"""

from sts001 import (
    EventBuilder,
    EventType,
    Latency,
    UserImpact,
    ImpactSeverity,
    QuickPath,
    create_console_emitter,
)


def quickstart_1():
    """Minimal example - just the basics."""
    print("=== Quick Start Example 1: Minimal Event ===\n")
    
    # 1. Create emitter
    emitter = create_console_emitter()
    
    # 2. Create decision path
    path = QuickPath.simple_classification(
        input_data="user request",
        classification="success",
        confidence=0.95
    )
    
    # 3. Build event
    event = EventBuilder(EventType.API_REQUEST) \
        .with_confidence(0.95) \
        .with_decision_path(path.to_dict()) \
        .with_latency(Latency(total_ms=125.0)) \
        .with_user_impact(UserImpact(severity=ImpactSeverity.NONE, affected_users=0)) \
        .build()
    
    # 4. Emit!
    emitter.emit(event)
    
    print("\n✅ Event emitted successfully!\n")


def quickstart_2():
    """Using the decorator for automatic tracking."""
    print("=== Quick Start Example 2: Decorator ===\n")
    
    from sts001 import telemetry
    
    emitter = create_console_emitter()
    
    # Just decorate your function!
    @telemetry(emitter, EventType.INFERENCE_GENERATION)
    def my_ai_function(prompt: str) -> str:
        # Your code here
        return f"AI response to: {prompt}"
    
    # Telemetry automatically tracked
    result = my_ai_function("Hello!")
    print(f"\nResult: {result}")
    print("\n✅ Telemetry automatically emitted!\n")


def quickstart_3():
    """Using context manager for workflows."""
    print("=== Quick Start Example 3: Context Manager ===\n")
    
    from sts001 import TelemetryContext, StepType
    
    emitter = create_console_emitter()
    
    # Track a multi-step process
    with TelemetryContext(emitter, EventType.WORKFLOW_START) as ctx:
        ctx.add_step("Load data", StepType.INPUT_ANALYSIS, confidence=1.0)
        # ... do work ...
        
        ctx.add_step("Process data", StepType.OUTPUT_GENERATION, confidence=0.92)
        # ... do more work ...
        
        ctx.set_confidence(0.92)
    
    print("\n✅ Workflow telemetry emitted!\n")


if __name__ == "__main__":
    quickstart_1()
    quickstart_2()
    quickstart_3()
