"""
Example: Using Taxonomy-Aware Component
Demonstrates how to use the failure taxonomy system with FFAP components.
"""

from ffap import (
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
    get_taxonomy,
    FailureClassifier,
    FailureRouter,
)
from ffap.audit import AuditLogger, EscalationManager
from typing import Dict, Any


class TaxonomyAwareService(FailureFirstComponent):
    """
    Service that uses taxonomy for automatic failure classification and routing.
    """

    def __init__(self):
        # Define basic contract
        contract = FailureContract(
            module_name="taxonomy_aware_service",
            version="1.0.0",
            owner="engineering_team",
            dependencies=["taxonomy_system"],
            known_failure_modes=[
                FailureMode(
                    name="generic_failure",
                    probability=Probability.OCCASIONAL,
                    impact=Impact.MEDIUM,
                    triggering_conditions=["Any unexpected error"],
                    affected_operations=["all"],
                )
            ],
            detection_signals=[
                DetectionSignal(
                    name="exception_thrown",
                    signal_type="exception",
                    threshold={"operator": ">", "value": 0},
                    detection_latency="immediate",
                )
            ],
            recovery_strategies=[
                RecoveryStrategy(
                    name="classify_and_route",
                    applies_to_failures=["generic_failure"],
                    recovery_type=RecoveryType.FALLBACK,
                    parameters={},
                    max_attempts=1,
                    timeout="10s",
                    success_criteria={},
                )
            ],
            escalation_conditions=[
                EscalationCondition(
                    name="classification_failed",
                    trigger={},
                    escalation_level=EscalationLevel.WARNING,
                    recipient="engineering_team",
                    context_included=["error_details"],
                    suggested_actions=["Add to taxonomy"],
                )
            ],
            rollback_capability=RollbackCapability(
                supported=True, mechanism="none", rollback_duration="0s", data_loss_risk="none", validation_required=False
            ),
        )

        super().__init__("taxonomy_aware_service", contract)

        # Initialize taxonomy system
        self.taxonomy_loader = get_taxonomy()
        self.classifier = FailureClassifier(self.taxonomy_loader)
        self.audit_logger = AuditLogger("taxonomy_audit.jsonl")
        self.router = FailureRouter(self.taxonomy_loader, self.audit_logger)
        self.escalation_mgr = EscalationManager(self.audit_logger)

    def health_check(self) -> Dict[str, Any]:
        return {"status": "healthy", "taxonomy_loaded": len(self.taxonomy_loader.get_all_failures())}

    def handle_error_with_taxonomy(self, error: Exception, context: Dict[str, Any]) -> None:
        """
        Handle error using taxonomy-based classification and routing.
        """
        self.logger.info("Handling error with taxonomy classification")

        # Step 1: Classify the failure
        taxonomy_entry = self.classifier.classify(error, context)

        if taxonomy_entry is None:
            # Unknown failure - escalate for taxonomy addition
            self.logger.warning(f"Unclassified failure: {type(error).__name__}")
            self.escalate(
                "unclassified_failure",
                context={
                    "error_type": type(error).__name__,
                    "error_message": str(error),
                    "context": context,
                    "suggestion": "Add this failure to taxonomy",
                },
            )
            return

        self.logger.info(f"Classified as: {taxonomy_entry.failure_class.value}.{taxonomy_entry.name}")

        # Step 2: Transition to appropriate state
        if taxonomy_entry.severity.value in ["critical", "existential"]:
            self.state_machine.transition_to(
                self.state_machine.FAILED,
                reason=f"Critical failure: {taxonomy_entry.name}",
                triggered_by="taxonomy_classifier",
                context={"taxonomy_entry": taxonomy_entry.to_dict()},
            )
        else:
            self.state_machine.transition_to(
                self.state_machine.DEGRADED,
                reason=f"Degraded due to: {taxonomy_entry.name}",
                triggered_by="taxonomy_classifier",
                context={"taxonomy_entry": taxonomy_entry.to_dict()},
            )

        # Step 3: Route to appropriate team
        routing = self.router.route(taxonomy_entry, self.state_machine.current_state, context)

        self.logger.info(
            f"Routing decision: {routing.primary_team}",
            extra={"routing": routing.to_dict()},
        )

        # Step 4: Create escalation payload
        payload = self.router.create_escalation_payload(
            failure_entry=taxonomy_entry,
            routing=routing,
            component_name=self.component_name,
            current_state=self.state_machine.current_state,
            recovery_attempts=[{"strategy": "attempted_recovery", "attempt": 1, "success": False}],
            state_snapshot=self.get_status(),
        )

        # Step 5: Escalate if needed
        if routing.use_pagerduty or taxonomy_entry.severity.value in ["critical", "existential"]:
            self.logger.critical("Escalating to humans", extra={"payload": payload.to_dict()})
            self.escalation_mgr.escalate(payload)

            # Print escalation for demo
            print("\n" + "=" * 80)
            print("ESCALATION TRIGGERED")
            print("=" * 80)
            print(payload.to_markdown())
            print("=" * 80 + "\n")


def demo_taxonomy_system():
    """Demonstrate taxonomy-based failure handling."""
    print("Initializing Taxonomy-Aware Service...")
    service = TaxonomyAwareService()

    print(f"Taxonomy loaded: {len(service.taxonomy_loader.get_all_failures())} failure types\n")

    # Demo 1: Handle a known failure (MemoryError -> memory_leak)
    print("=" * 80)
    print("Demo 1: Memory Leak Detection")
    print("=" * 80)

    try:
        raise MemoryError("Out of memory")
    except MemoryError as e:
        service.handle_error_with_taxonomy(e, context={"memory_usage": 95, "process_id": 12345})

    # Demo 2: Handle timeout (TimeoutError -> api_timeout)
    print("\n" + "=" * 80)
    print("Demo 2: API Timeout")
    print("=" * 80)

    try:
        raise TimeoutError("Request timeout after 30s")
    except TimeoutError as e:
        service.handle_error_with_taxonomy(e, context={"endpoint": "/api/users", "timeout_ms": 30000})

    # Demo 3: Handle unknown failure
    print("\n" + "=" * 80)
    print("Demo 3: Unknown Failure (not in taxonomy)")
    print("=" * 80)

    try:
        raise RuntimeError("Mysterious runtime error")
    except RuntimeError as e:
        service.handle_error_with_taxonomy(e, context={"operation": "mysterious_operation"})

    # Demo 4: Query taxonomy
    print("\n" + "=" * 80)
    print("Demo 4: Query Taxonomy")
    print("=" * 80)

    print("\nAgent-specific failures:")
    agent_failures = [f for f in service.taxonomy_loader.get_all_failures() if f.failure_class.value == "agent"]
    for failure in agent_failures:
        print(f"  - {failure.name} (severity: {failure.severity.value}, owner: {failure.owner})")

    print("\nHigh severity failures:")
    high_severity = service.taxonomy_loader.find_failures_by_severity(service.classifier.loader.taxonomy_loader.Severity.HIGH)
    for failure in high_severity[:5]:  # Show first 5
        print(f"  - {failure.name} (class: {failure.failure_class.value})")

    print("\nPlatform team responsibilities:")
    platform_failures = service.taxonomy_loader.find_failures_by_owner("platform_team")
    print(f"  Total: {len(platform_failures)} failure types")
    for failure in platform_failures:
        print(f"  - {failure.name}")


if __name__ == "__main__":
    demo_taxonomy_system()
