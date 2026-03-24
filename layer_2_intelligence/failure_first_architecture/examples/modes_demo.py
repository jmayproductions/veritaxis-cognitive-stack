"""
Failure Modes Demo - Section 3 in action.
Shows deterministic failure response selection.
"""

from ffap import (
    FailureMode,
    ModeSelector,
    FailureModeHandler,
    PermissionManager,
    EscalationGuardrails,
)


def demo_mode_selection():
    """Demonstrate decision matrix evaluation."""
    print("=" * 80)
    print("DEMO 1: Mode Selection (Decision Matrix)")
    print("=" * 80)
    print()

    selector = ModeSelector()

    scenarios = [
        {
            "name": "API Timeout (Low Severity)",
            "failure_class": "dependency",
            "failure_type": "api_timeout",
            "severity": "medium",
            "reversibility": True,
            "blast_radius": "user",
            "confidence": 0.75,
        },
        {
            "name": "Data Corruption (High Severity)",
            "failure_class": "data",
            "failure_type": "corrupt_payload",
            "severity": "critical",
            "reversibility": False,
            "blast_radius": "system",
            "confidence": 0.9,
        },
        {
            "name": "Agent Hallucination (Medium Severity)",
            "failure_class": "agent",
            "failure_type": "hallucination",
            "severity": "medium",
            "reversibility": True,
            "blast_radius": "user",
            "confidence": 0.8,
        },
        {
            "name": "Security Breach (Existential)",
            "failure_class": "security",
            "failure_type": "auth_breach",
            "severity": "existential",
            "reversibility": False,
            "blast_radius": "organization",
            "confidence": 0.95,
        },
        {
            "name": "Runaway Recursion",
            "failure_class": "agent",
            "failure_type": "runaway_recursion",
            "severity": "high",
            "reversibility": True,
            "blast_radius": "service",
            "confidence": 0.9,
        },
    ]

    for scenario in scenarios:
        name = scenario.pop("name")  # Remove name before passing to select_mode
        print(f"Scenario: {name}")
        print(f"  Class: {scenario['failure_class']}")
        print(f"  Severity: {scenario['severity']}")
        print(f"  Reversible: {scenario['reversibility']}")
        print(f"  Blast Radius: {scenario['blast_radius']}")
        print(f"  Confidence: {scenario['confidence']}")

        decision = selector.select_mode(**scenario)

        print(f"\n  → DECISION: {decision.mode.value.upper()}")
        print(f"     Rule: {decision.rule_id}")
        print(f"     Rationale: {decision.rationale}")
        print(f"     Override Allowed: {decision.override_allowed}")
        print()

    print()


def demo_soft_fail_permissions():
    """Demonstrate permission stripping in soft fail."""
    print("=" * 80)
    print("DEMO 2: Soft Fail Permission Stripping")
    print("=" * 80)
    print()

    perm_mgr = PermissionManager()

    print("Initial Permissions:")
    granted = perm_mgr.get_granted_permissions()
    print(f"  Granted: {', '.join(granted)}")
    print()

    # Enter soft fail
    print("Entering Soft Fail Mode...")
    revoked = perm_mgr.enter_soft_fail()
    print(f"  Revoked: {', '.join(revoked)}")
    print()

    print("Remaining Permissions:")
    granted = perm_mgr.get_granted_permissions()
    print(f"  Granted: {', '.join(granted)}")
    print()

    # Try dangerous operation
    print("Permission Checks:")
    print(f"  Can write? {perm_mgr.check_permission('write_access')}")
    print(f"  Can read? {perm_mgr.check_permission('read_access')}")
    print(f"  Can call external services? {perm_mgr.check_permission('external_calls')}")
    print()

    # Exit soft fail
    print("Exiting Soft Fail Mode...")
    restored = perm_mgr.exit_soft_fail()
    print(f"  Restored: {', '.join(restored)}")
    print()

    print("Final Permissions:")
    granted = perm_mgr.get_granted_permissions()
    print(f"  Granted: {', '.join(granted)}")
    print()


def demo_escalation_guardrails():
    """Demonstrate escalation rate limiting."""
    print("=" * 80)
    print("DEMO 3: Escalation Guardrails (Rate Limiting)")
    print("=" * 80)
    print()

    guardrails = EscalationGuardrails(max_escalations_per_hour=3)

    # Try multiple escalations
    failures = [
        ("security_breach", 0.95),
        ("data_leak", 0.90),
        ("auth_failure", 0.85),
        ("security_breach", 0.95),  # Duplicate
        ("financial_loss", 0.92),  # 4th escalation
    ]

    for i, (failure_type, confidence) in enumerate(failures, 1):
        print(f"Escalation Attempt {i}: {failure_type} (confidence={confidence})")

        allowed, reason = guardrails.can_escalate(failure_type, confidence)

        if allowed:
            guardrails.record_escalation(failure_type)
            print(f"  ✓ ALLOWED - Escalation triggered")
        else:
            print(f"  ✗ BLOCKED - {reason}")

        print()

    print()


def demo_full_response_pipeline():
    """Demonstrate complete failure mode handling."""
    print("=" * 80)
    print("DEMO 4: Full Response Pipeline")
    print("=" * 80)
    print()

    handler = FailureModeHandler()

    scenarios = [
        {
            "name": "Agent Low Confidence",
            "failure_class": "agent",
            "failure_type": "low_confidence_output",
            "severity": "medium",
            "reversibility": True,
            "blast_radius": "user",
            "confidence": 0.75,
        },
        {
            "name": "Data Integrity Violation",
            "failure_class": "data",
            "failure_type": "data_corruption",
            "severity": "critical",
            "reversibility": False,
            "blast_radius": "system",
            "confidence": 0.9,
        },
        {
            "name": "Security Incident",
            "failure_class": "security",
            "failure_type": "auth_breach",
            "severity": "existential",
            "reversibility": False,
            "blast_radius": "organization",
            "confidence": 0.95,
        },
    ]

    for scenario in scenarios:
        name = scenario.pop("name")  # Remove name before passing to handle_failure
        print(f"Failure: {name}")
        print(f"  Severity: {scenario['severity']}")
        print(f"  Blast Radius: {scenario['blast_radius']}")

        response = handler.handle_failure(**scenario)

        print(f"\n  Mode Selected: {response.mode.value.upper()}")
        print(f"  State Change: current → {response.state_change_requested}")
        print(f"  Escalation: {'YES' if response.escalation_triggered else 'NO'}")

        print(f"\n  Actions Taken:")
        for action in response.actions_taken[:5]:  # Show first 5
            print(f"    - {action}")

        if response.permissions_changed:
            print(f"\n  Permissions Changed:")
            for perm in response.permissions_changed[:3]:  # Show first 3
                print(f"    - {perm}")

        print("\n" + "-" * 80 + "\n")


def demo_mode_transitions():
    """Demonstrate mode transition logic."""
    print("=" * 80)
    print("DEMO 5: Mode Transitions (State Discipline)")
    print("=" * 80)
    print()

    transitions = [
        {
            "from": "healthy",
            "to": "degraded",
            "mode": "soft_fail",
            "allowed": True,
            "reason": "Soft fail activated"
        },
        {
            "from": "degraded",
            "to": "failed",
            "mode": "hard_stop",
            "allowed": True,
            "reason": "Degradation timeout (15 min)"
        },
        {
            "from": "failed",
            "to": "isolated",
            "mode": "immediate_escalation",
            "allowed": True,
            "reason": "Forensics required"
        },
        {
            "from": "isolated",
            "to": "degraded",
            "mode": None,
            "allowed": False,
            "reason": "Cannot auto-recover from isolation"
        },
        {
            "from": "failed",
            "to": "healthy",
            "mode": None,
            "allowed": False,
            "reason": "Must verify integrity first"
        },
    ]

    print("Valid and Invalid Transitions:\n")

    for trans in transitions:
        status = "✓ ALLOWED" if trans["allowed"] else "✗ FORBIDDEN"
        print(f"{trans['from']} → {trans['to']}: {status}")

        if trans["mode"]:
            print(f"  Mode: {trans['mode']}")

        print(f"  Reason: {trans['reason']}")
        print()

    print()


if __name__ == "__main__":
    print("\n")
    print("=" * 80)
    print("  FFAP SECTION 3: FAILURE MODES DEMO")
    print("  Deterministic Failure Response System")
    print("=" * 80)
    print("\n")

    demo_mode_selection()
    demo_soft_fail_permissions()
    demo_escalation_guardrails()
    demo_full_response_pipeline()
    demo_mode_transitions()

    print("=" * 80)
    print("All demos complete!")
    print("=" * 80)
    print("\nKey Takeaways:")
    print("  1. Every failure gets EXACTLY ONE mode (no ambiguity)")
    print("  2. Decision matrix is machine-evaluated (deterministic)")
    print("  3. Soft fail strips permissions (survival mode)")
    print("  4. Hard stop freezes state (controlled quarantine)")
    print("  5. Escalation has guardrails (prevents alert storms)")
    print("  6. Mode transitions follow state discipline")
    print("\n✓ Section 3 complete. Failures handled deliberately, not emotionally.\n")
