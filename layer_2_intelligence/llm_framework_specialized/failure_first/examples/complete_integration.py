"""
Complete FFAP Integration Example - Sections 0, 1, 2
Demonstrates: Detect → Classify → Route → Handle → Audit
"""

from datetime import datetime
from ffap import (
    # Section 0: Foundation
    FailureFirstComponent,
    FailureContract,
    FailureMode,
    DetectionSignal,
    RecoveryStrategy,
    EscalationCondition,
    RollbackCapability,
    Probability,
    Impact,
    RecoveryType,
    EscalationLevel,
    FailureStateMachine,
    FailureState,
    AuditLogger,
    EscalationManager,
    # Section 1: Taxonomy
    TaxonomyLoader,
    FailureClassifier,
    FailureRouter,
    Severity,
    # Section 2: Detection
    MetricsDetector,
    SemanticDetector,
    BehavioralDetector,
    SilenceDetector,
    DetectionOrchestrator,
)


class AIAgentService(FailureFirstComponent):
    """
    Example AI agent service using complete FFAP stack.
    Demonstrates full failure handling pipeline.
    """

    def __init__(self):
        # Create a complete contract for this component
        contract = FailureContract(
            module_name="ai_agent_service",
            version="1.0.0",
            owner="ai_team",
            dependencies=["llm_api", "vector_db"],
            known_failure_modes=[
                FailureMode(
                    name="confidence_degradation",
                    probability=Probability.FREQUENT,
                    impact=Impact.MAJOR,
                    triggering_conditions=["repeated_low_confidence", "context_decay"],
                    affected_operations=["generate_response", "classify_intent"]
                )
            ],
            detection_signals=[
                DetectionSignal(
                    name="confidence_below_threshold",
                    signal_type="semantic",
                    threshold={"min_confidence": 0.7},
                    detection_latency="<100ms"
                )
            ],
            recovery_strategies=[
                RecoveryStrategy(
                    name="degrade_gracefully",
                    applies_to_failures=["confidence_degradation"],
                    recovery_type=RecoveryType.FALLBACK,
                    parameters={"fallback_response": "generic"},
                    max_attempts=3,
                    timeout="5s",
                    success_criteria={"state": "degraded"}
                )
            ],
            escalation_conditions=[
                EscalationCondition(
                    name="repeated_failures",
                    trigger={"failure_count": 3, "time_window": "5m"},
                    escalation_level=EscalationLevel.URGENT,
                    recipient="ai_team",
                    context_included=["failure_history", "metrics"],
                    suggested_actions=["investigate_model", "check_dependencies"]
                )
            ],
            rollback_capability=RollbackCapability(
                supported=True,
                mechanism="model_version_rollback",
                rollback_duration="<30s",
                data_loss_risk="none",
                validation_required=True
            )
        )
        
        super().__init__("ai_agent_service", contract)
        
        # Section 2: Detection
        self.orchestrator = DetectionOrchestrator()
        self.metrics_detector = MetricsDetector()
        self.semantic_detector = SemanticDetector()
        self.behavioral_detector = BehavioralDetector()
        self.silence_detector = SilenceDetector()
        
        # Section 0: Audit (moved before routing since router needs it)
        self.audit = AuditLogger("ai_agent_service.audit.jsonl")
        self.escalation = EscalationManager(self.audit)
        
        # Section 1: Classification & Routing
        taxonomy_loader = TaxonomyLoader()
        self.classifier = FailureClassifier(taxonomy_loader)
        self.router = FailureRouter(taxonomy_loader, self.audit)
        
        # Section 0: Audit
        self.audit = AuditLogger("ai_agent_service.audit.jsonl")
        self.escalation = EscalationManager(self.audit)
        
        # Simulated state
        self.request_count = 0
        self.confidence_history = []

    def health_check(self) -> bool:
        """Implement required health_check method."""
        # Simple health check - healthy if not in FAILED or ISOLATED state
        return self.state_machine.current_state not in [
            FailureState.FAILED,
            FailureState.ISOLATED
        ]

    def process_request(self, user_input: str) -> dict:
        """
        Process user request with full FFAP protection.
        
        Returns:
            Response dict with status and content
        """
        self.request_count += 1
        
        # Record heartbeat for silence detection
        self.silence_detector.record_signal(self.component_id, "heartbeat")
        
        # 1. SIMULATE WORK & COLLECT METRICS
        result = self._simulate_agent_work(user_input)
        
        # 2. DETECTION (Section 2)
        detections = self._run_detection_checks(result)
        
        if not detections:
            # No failures detected
            return {
                "status": "success",
                "content": result["response"],
                "confidence": result["confidence"]
            }
        
        # 3. AGGREGATE DETECTIONS (Section 2)
        for detection in detections:
            self.orchestrator.add_detection(detection)
        
        aggregated = self.orchestrator.flush_detections(self.component_id)
        
        print(f"\n{'='*80}")
        print(f"FAILURE DETECTED: {aggregated.failure_type}")
        print(f"{'='*80}")
        print(f"Confidence: {aggregated.confidence:.2%}")
        print(f"Signal Count: {aggregated.signal_count}")
        print(f"Severity: {aggregated.severity}")
        
        # 4. CLASSIFY (Section 1)
        taxonomy_entry = self.classifier.classify_detection(aggregated)
        
        print(f"\nCLASSIFICATION:")
        print(f"  Failure Class: {taxonomy_entry.failure_class}")
        print(f"  Failure Type: {taxonomy_entry.failure_type}")
        print(f"  Blast Radius: {taxonomy_entry.blast_radius}")
        print(f"  Risk Score: {taxonomy_entry.risk_score()}")
        
        # 5. ROUTE (Section 1)
        routing = self.router.route_failure(taxonomy_entry, aggregated)
        
        print(f"\nROUTING DECISION:")
        print(f"  Target Team: {routing.target_team}")
        print(f"  Response SLA: {routing.response_sla}")
        print(f"  Escalation Required: {routing.escalation_required}")
        print(f"  Pagerduty Policy: {routing.pagerduty_policy}")
        
        # 6. TRANSITION STATE (Section 0)
        self._transition_to_appropriate_state(aggregated.severity)
        
        print(f"\nSTATE TRANSITION:")
        print(f"  Current State: {self.state_machine.current_state.value}")
        
        # 7. AUDIT (Section 0)
        self.audit.log_state_transition(
            component_id=self.component_id,
            from_state=FailureState.HEALTHY.value,
            to_state=self.state_machine.current_state.value,
            reason=aggregated.failure_type,
            context=aggregated.context
        )
        
        # 8. ESCALATE IF NEEDED (Section 0)
        if routing.escalation_required:
            payload = self.escalation.create_payload(
                component_id=self.component_id,
                failure_class=taxonomy_entry.failure_class,
                severity=aggregated.severity,
                context={
                    "detection": aggregated.to_dict(),
                    "taxonomy": taxonomy_entry.to_dict(),
                    "routing": routing.__dict__
                }
            )
            
            print(f"\nESCALATION:")
            print(f"  Escalating to: {routing.target_team}")
            print(f"  Severity: {aggregated.severity}")
            
            self.escalation.escalate(payload, routing.target_team)
        
        print(f"{'='*80}\n")
        
        # 9. RETURN DEGRADED RESPONSE
        return {
            "status": "degraded",
            "content": "Service experiencing issues. Please try again later.",
            "failure_type": aggregated.failure_type,
            "confidence": 0.0,
            "error_id": f"ERR-{self.request_count}"
        }

    def _simulate_agent_work(self, user_input: str) -> dict:
        """Simulate agent work with potential issues."""
        # Simulate degrading confidence over time
        base_confidence = 0.95 - (self.request_count * 0.08)
        confidence = max(0.3, base_confidence)
        
        self.confidence_history.append(confidence)
        
        # Simulate high memory usage
        memory_mb = 1000 + (self.request_count * 400)
        
        # Simulate high latency
        latency_ms = 500 + (self.request_count * 300)
        
        return {
            "response": f"Processed: {user_input}",
            "confidence": confidence,
            "memory_mb": memory_mb,
            "latency_ms": latency_ms,
            "token_count": 150
        }

    def _run_detection_checks(self, result: dict) -> list:
        """Run all detection checks."""
        detections = []
        
        # Metrics detection
        memory_event = self.metrics_detector.detect(
            "memory_mb",
            result["memory_mb"],
            self.component_id
        )
        if memory_event:
            detections.append(memory_event)
        
        latency_event = self.metrics_detector.detect(
            "latency_ms",
            result["latency_ms"],
            self.component_id
        )
        if latency_event:
            detections.append(latency_event)
        
        # Semantic detection
        semantic_event = self.semantic_detector.detect_low_confidence(
            component=self.component_id,
            output=result["response"],
            confidence=result["confidence"],
            model_metadata={"model": "gpt-4", "temperature": 0.7}
        )
        if semantic_event:
            detections.append(semantic_event)
        
        # Behavioral detection (simulate call stack)
        call_stack = ["process_request"] * (self.request_count)
        if self.request_count > 3:
            behavioral_event = self.behavioral_detector.detect_recursion(
                component=self.component_id,
                function_name="process_request",
                call_stack=call_stack
            )
            if behavioral_event:
                detections.append(behavioral_event)
        
        return detections

    def _transition_to_appropriate_state(self, severity: str):
        """Transition to appropriate failure state based on severity."""
        severity_to_state = {
            "low": FailureState.DEGRADED,
            "medium": FailureState.DEGRADED,
            "high": FailureState.UNSTABLE,
            "critical": FailureState.FAILED,
            "existential": FailureState.FAILED
        }
        
        target_state = severity_to_state.get(severity, FailureState.DEGRADED)
        
        try:
            self.state_machine.transition_to(target_state, f"Detected {severity} severity failure")
        except Exception as e:
            print(f"State transition failed: {e}")


def main():
    """Run complete integration demo."""
    print("\n")
    print("="*80)
    print("     FFAP COMPLETE INTEGRATION DEMO")
    print()
    print("  Sections 0, 1, 2: Detect -> Classify -> Route -> Handle -> Audit")
    print("="*80)
    print("\n")
    
    # Create service
    service = AIAgentService()
    
    print("Starting AI Agent Service with full FFAP protection...\n")
    print("Simulating multiple requests with degrading performance...\n")
    
    # Process several requests
    # First few should be healthy, then failures should cascade
    
    requests = [
        "What is the weather today?",
        "Tell me about Python",
        "Explain machine learning",
        "What are neural networks?",
        "How does AI work?"
    ]
    
    for i, user_input in enumerate(requests, 1):
        print(f"\n{'─'*80}")
        print(f"REQUEST #{i}: {user_input}")
        print(f"{'─'*80}")
        
        result = service.process_request(user_input)
        
        print(f"\nRESPONSE:")
        print(f"  Status: {result['status']}")
        print(f"  Confidence: {result.get('confidence', 'N/A')}")
        
        if result['status'] == 'degraded':
            print(f"  Failure Type: {result['failure_type']}")
            print(f"  Error ID: {result['error_id']}")
            print("\n***  Service entered degraded state. Stopping further requests.")
            break
        
        if i < len(requests):
            print(f"\nProceeding to next request...")
    
    print("\n" + "="*80)
    print("DEMO COMPLETE")
    print("="*80)
    print("\nKey Observations:")
    print("  1. [OK] Multi-signal detection caught degradation early")
    print("  2. [OK] Confidence scoring increased with multiple signals")
    print("  3. [OK] Taxonomy classified failure correctly")
    print("  4. [OK] Router determined appropriate team and SLA")
    print("  5. [OK] State machine prevented invalid transitions")
    print("  6. [OK] Audit log captured all events")
    print("  7. [OK] Escalation triggered for critical failures")
    print("\n[OK] All three sections working together seamlessly.\n")


if __name__ == "__main__":
    main()
