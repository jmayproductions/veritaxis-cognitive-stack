"""
Full FFAP Integration Example
Demonstrates: Detect → Classify → Route → Escalate (End-to-End)

Shows all three sections working together:
- Section 0: State machine and contracts
- Section 1: Taxonomy classification and routing
- Section 2: Multi-signal detection
"""

import time
from datetime import datetime
from ffap import (
    # Section 0: Core
    FailureStateMachine,
    FailureState,
    AuditLogger,
    EscalationManager,
    # Section 1: Taxonomy & Routing
    TaxonomyLoader,
    FailureClassifier,
    FailureRouter,
    # Section 2: Detection
    MetricsDetector,
    SemanticDetector,
    BehavioralDetector,
    DetectionOrchestrator,
)


def simulate_ai_agent_failure():
    """
    Simulate a real-world AI agent failure scenario.
    The agent gradually degrades, triggering multiple detection signals.
    """
    print("=" * 80)
    print("SCENARIO: AI Recommendation Agent Degradation")
    print("=" * 80)
    print("\nThe agent is experiencing multiple symptoms:")
    print("  - Declining confidence in outputs")
    print("  - Increasing latency")
    print("  - Excessive API calls to underlying services")
    print("\n" + "-" * 80 + "\n")

    # Initialize components
    state_machine = FailureStateMachine(component_name="recommendation_agent")
    audit_logger = AuditLogger(log_path="./audit_logs/integration_demo.jsonl")
    escalation_mgr = EscalationManager(audit_logger=audit_logger)
    
    taxonomy_loader = TaxonomyLoader()
    classifier = FailureClassifier(taxonomy_loader)
    router = FailureRouter(taxonomy_loader, audit_logger)
    
    orchestrator = DetectionOrchestrator()
    metrics_detector = MetricsDetector()
    semantic_detector = SemanticDetector()
    behavioral_detector = BehavioralDetector()

    # Step 1: Detection Phase - Collect signals
    print("PHASE 1: DETECTION")
    print("-" * 80)
    
    # Signal 1: Semantic - confidence decay
    print("\n[Semantic Detector] Analyzing AI outputs...")
    confidences = [0.85, 0.78, 0.70, 0.63]
    for i, conf in enumerate(confidences):
        event = semantic_detector.detect_low_confidence(
            component="recommendation_agent",
            output=f"Product recommendation {i}",
            confidence=conf,
            model_metadata={"model": "gpt-4", "temperature": 0.7}
        )
        if event:
            print(f"  ✓ Detected: {event.failure_type} (confidence={conf})")
            orchestrator.add_detection(event)
            break
    
    # Signal 2: Metrics - high latency
    print("\n[Metrics Detector] Monitoring performance...")
    event = metrics_detector.detect("latency_ms", 1800, "recommendation_agent")
    if event:
        print(f"  ✓ Detected: {event.failure_type} (latency=1800ms)")
        orchestrator.add_detection(event)
    
    # Signal 3: Behavioral - API call spike
    print("\n[Behavioral Detector] Analyzing patterns...")
    event = behavioral_detector.detect_event_rate_anomaly(
        "recommendation_agent", "api_calls", 140
    )
    if event:
        print(f"  ✓ Detected: {event.failure_type} (rate=140/min)")
        orchestrator.add_detection(event)
    
    print("\n" + "-" * 80)
    
    # Step 2: Aggregation - Combine signals
    print("\nPHASE 2: SIGNAL AGGREGATION")
    print("-" * 80)
    
    aggregated_detection = orchestrator.flush_detections("recommendation_agent")
    
    if aggregated_detection:
        print(f"\n✓ Aggregated Detection Created:")
        print(f"  Failure Type: {aggregated_detection.failure_type}")
        print(f"  Severity: {aggregated_detection.severity}")
        print(f"  Confidence: {aggregated_detection.confidence:.2%}")
        print(f"  Signal Count: {aggregated_detection.signal_count}")
        print(f"  Signal Agreement: {aggregated_detection.signal_agreement:.2%}")
    
    print("\n" + "-" * 80)
    
    # Step 3: Classification - Map to taxonomy
    print("\nPHASE 3: TAXONOMY CLASSIFICATION")
    print("-" * 80)
    
    # Use classifier to get agent failure entry
    taxonomy_entry = classifier.classify_by_name("agent", "low_confidence_output")
    
    if not taxonomy_entry:
        # Fallback: Get from taxonomy directly
        taxonomy_entry = taxonomy_loader.get_failure("agent", "low_confidence_output")
    
    if taxonomy_entry:
        print(f"\n✓ Classified to Taxonomy:")
        print(f"  Class: {taxonomy_entry.failure_class.value}")
        print(f"  Type: {taxonomy_entry.failure_type}")
        print(f"  Severity: {taxonomy_entry.severity.value}")
        print(f"  Blast Radius: {taxonomy_entry.blast_radius.value}")
        print(f"  Detectability: {taxonomy_entry.detectability.value}")
        print(f"  Default Response: {taxonomy_entry.default_response}")
        print(f"  Risk Score: {taxonomy_entry.risk_score():.1f}/10")
    else:
        print("\n⚠ Could not find taxonomy entry")
    
    print("\n" + "-" * 80)
    
    # Step 4: State Transition
    print("\nPHASE 4: STATE MACHINE TRANSITION")
    print("-" * 80)
    
    print(f"\nCurrent State: {state_machine.current_state.value}")
    
    # Transition through states based on severity
    state_machine.transition_to(FailureState.DEGRADED, "Low confidence detected")
    print(f"→ Transitioned to: {state_machine.current_state.value}")
    
    time.sleep(0.1)
    
    state_machine.transition_to(FailureState.UNSTABLE, "Multiple signals confirm degradation")
    print(f"→ Transitioned to: {state_machine.current_state.value}")
    
    print("\n" + "-" * 80)
    
    # Step 5: Routing - Determine ownership
    print("\nPHASE 5: FAILURE ROUTING")
    print("-" * 80)
    
    if not taxonomy_entry:
        print("\n⚠ No taxonomy entry found, skipping routing")
    else:
        routing_decision = router.route(taxonomy_entry)
        
        print(f"\n✓ Routing Decision:")
        print(f"  Target Team: {routing_decision.target_team}")
        print(f"  Priority: {routing_decision.priority}")
        print(f"  Response SLA: {routing_decision.response_sla_minutes} minutes")
        print(f"  Escalation Required: {routing_decision.escalation_required}")
        print(f"  Escalation Path: {' → '.join(routing_decision.escalation_path)}")
    
    print("\n" + "-" * 80)
    
    # Step 6: Escalation
    print("\nPHASE 6: ESCALATION")
    print("-" * 80)
    
    if not taxonomy_entry:
        print("\n⚠ No taxonomy entry, skipping escalation")
    elif routing_decision.escalation_required:
        payload = router.create_escalation_payload(
            taxonomy_entry=taxonomy_entry,
            routing_decision=routing_decision,
            detection_event=aggregated_detection,
            additional_context={
                "agent_name": "recommendation_agent",
                "environment": "production",
                "user_impact": "Users receiving low-quality recommendations",
                "detection_time": datetime.utcnow().isoformat(),
            }
        )
        
        print("\n✓ Escalation Payload Created:")
        print(f"  Level: {payload.level.value}")
        print(f"  Component: {payload.component_id}")
        print(f"  Severity: {payload.severity}")
        print(f"  Affected Systems: {', '.join(payload.affected_systems)}")
        
        # Escalate
        escalation_mgr.escalate(payload)
        print(f"\n✓ Escalation sent to: {routing_decision.target_team}")
        print(f"  Contact: {routing_decision.contact}")
        print(f"  Slack Channel: {routing_decision.slack_channel}")
    
    print("\n" + "=" * 80)
    print("END-TO-END PIPELINE COMPLETE")
    print("=" * 80)
    print("\nSummary:")
    print("  ✓ 3 detection signals collected")
    print("  ✓ Signals aggregated with confidence scoring")
    print("  ✓ Failure classified to agent class")
    print("  ✓ State machine transitioned to UNSTABLE")
    print("  ✓ Routed to AI Engineering team")
    print("  ✓ Escalation payload created and sent")
    print("\n✓ Failure detected, classified, and escalated automatically!")
    print()


def simulate_infrastructure_cascade():
    """
    Simulate cascading infrastructure failure.
    Shows how early detection prevents cascade.
    """
    print("\n" + "=" * 80)
    print("SCENARIO: Infrastructure Cascade (Early Detection)")
    print("=" * 80)
    print("\nA memory leak is slowly exhausting resources.")
    print("Rate-of-change detection catches it before cascade.\n")
    print("-" * 80 + "\n")

    metrics_detector = MetricsDetector()
    orchestrator = DetectionOrchestrator()
    taxonomy_loader = TaxonomyLoader()
    classifier = FailureClassifier(taxonomy_loader)
    audit_logger = AuditLogger()
    router = FailureRouter(taxonomy_loader, audit_logger)

    print("MEMORY USAGE TREND:")
    # Simulate gradual memory increase
    memory_values = [1000, 1200, 1450, 1750, 2100, 2500]
    
    for i, memory_mb in enumerate(memory_values):
        print(f"  Time {i*10}s: {memory_mb}MB", end="")
        
        event = metrics_detector.detect("memory_mb", memory_mb, "api_server")
        
        if event:
            print(f" → ⚠️ DETECTED!")
            print(f"\n✓ Rate-of-change detection triggered BEFORE threshold breach")
            print(f"  Detection Type: {event.context['detection_type']}")
            print(f"  Slope: {event.context.get('slope', 0):.2f}")
            print(f"  Severity: {event.severity}")
            print(f"\n✓ Early detection allows graceful degradation")
            print("  - Can still serve traffic")
            print("  - Can scale resources proactively")
            print("  - Prevents cascade to downstream services")
            break
        else:
            print(" ✓")
        
        time.sleep(0.1)
    
    print("\n" + "=" * 80)
    print("Key Insight: Rate-of-change detection > Static thresholds")
    print("=" * 80)
    print()


if __name__ == "__main__":
    print("\n")
    print("=" * 80)
    print("  FFAP: FULL INTEGRATION DEMO")
    print("  Section 0 (Foundation) + Section 1 (Taxonomy) + Section 2 (Detection)")
    print("=" * 80)
    print("\n")
    
    simulate_ai_agent_failure()
    simulate_infrastructure_cascade()
    
    print("=" * 80)
    print("FFAP: Complete Production-Grade Failure Handling")
    print("=" * 80)
    print("\nWhat we demonstrated:")
    print("  1. Multi-signal detection (metrics + semantic + behavioral)")
    print("  2. Confidence-scored aggregation")
    print("  3. Automatic taxonomy classification")
    print("  4. State machine transitions")
    print("  5. Intelligent routing to owning team")
    print("  6. Context-rich escalation")
    print("  7. Rate-of-change early warning")
    print("\n✓ Failure-first architecture: Working as designed.")
    print()
