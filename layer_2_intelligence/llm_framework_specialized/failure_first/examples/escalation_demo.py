"""
SECTION 5 — HUMAN ESCALATION & INCIDENT CONTEXT
Demo: "Wake Humans Only When It Matters — and Arm Them Properly"

This demo shows:
1. Escalation eligibility checking (4 triggers, confidence threshold)
2. Escalation confidence scoring (weighted factors)
3. Channel selection (low/medium/high based on severity)
4. Pre-diagnosis engine (hypothesis generation)
5. Escalation rate limiting (burnout prevention)
6. Human override tracking (audit trail)
7. Complete escalation payload building (decision-grade context)
"""

from ffap.escalation import (
    EscalationEligibility,
    EscalationConfidence,
    PreDiagnosisEngine,
    EscalationRateLimiter,
    EscalationEngine,
    SystemState,
    RecoveryAction,
    OperatorIdentity,
    HumanOverride,
    OverrideType,
    OverrideOutcome,
    EscalationChannel,
    SafetyLevel,
)
from datetime import datetime


def demo_1_escalation_eligibility():
    """Demo 1: Escalation Eligibility - Who Gets Paged and When"""
    print("=" * 80)
    print("DEMO 1: ESCALATION ELIGIBILITY")
    print("=" * 80)
    print("\nCore Law: Escalation is a failure of automation — not a success")
    print("\nEligibility requires:")
    print("  1. Confidence >= 0.8")
    print("  2. At least one trigger:")
    print("     - hard_stop_activated")
    print("     - immediate_escalation_mode")
    print("     - recovery_exhausted")
    print("     - legal_or_financial_risk_detected")
    
    # Test 1: Hard stop with high confidence → eligible
    print("\n" + "-" * 80)
    print("Test 1: Hard stop activated, confidence 0.92")
    eligible, reason = EscalationEligibility.is_eligible(
        failure_mode="hard_stop",
        recovery_exhausted=False,
        legal_or_financial_risk=False,
        confidence_score=0.92
    )
    print(f"  Eligible: {eligible}")
    if not eligible:
        print(f"  Reason: {reason}")
    
    # Test 2: Recovery exhausted → eligible
    print("\n" + "-" * 80)
    print("Test 2: Recovery exhausted (retry→fallback→rollback all failed), confidence 0.85")
    eligible, reason = EscalationEligibility.is_eligible(
        failure_mode="soft_fail",
        recovery_exhausted=True,
        legal_or_financial_risk=False,
        confidence_score=0.85
    )
    print(f"  Eligible: {eligible}")
    
    # Test 3: Immediate escalation (security breach) → eligible
    print("\n" + "-" * 80)
    print("Test 3: Authentication breach (immediate_escalation_mode), confidence 0.98")
    eligible, reason = EscalationEligibility.is_eligible(
        failure_mode="immediate_escalation",
        recovery_exhausted=False,
        legal_or_financial_risk=True,
        confidence_score=0.98
    )
    print(f"  Eligible: {eligible}")
    
    # Test 4: Low confidence → blocked
    print("\n" + "-" * 80)
    print("Test 4: Hard stop but LOW confidence (0.65) → BLOCKED")
    eligible, reason = EscalationEligibility.is_eligible(
        failure_mode="hard_stop",
        recovery_exhausted=False,
        legal_or_financial_risk=False,
        confidence_score=0.65
    )
    print(f"  Eligible: {eligible}")
    if not eligible:
        print(f"  Reason: {reason}")
    
    # Test 5: No trigger → blocked
    print("\n" + "-" * 80)
    print("Test 5: Soft fail, no triggers, confidence 0.90 → BLOCKED")
    eligible, reason = EscalationEligibility.is_eligible(
        failure_mode="soft_fail",
        recovery_exhausted=False,
        legal_or_financial_risk=False,
        confidence_score=0.90
    )
    print(f"  Eligible: {eligible}")
    if not eligible:
        print(f"  Reason: {reason}")
    
    # Channel selection
    print("\n" + "-" * 80)
    print("Channel Selection Examples:")
    
    # High severity + global blast radius → HIGH (PagerDuty)
    channel = EscalationEligibility.select_channel(
        severity="critical",
        blast_radius="global",
        failure_mode="hard_stop"
    )
    print(f"\n  Severity: critical, Blast Radius: global, Mode: hard_stop")
    print(f"  → Channel: {channel.value.upper()} (PagerDuty, 5 min SLA)")
    
    # Medium severity + user_specific → MEDIUM (Slack)
    channel = EscalationEligibility.select_channel(
        severity="medium",
        blast_radius="user_specific",
        failure_mode="soft_fail"
    )
    print(f"\n  Severity: medium, Blast Radius: user_specific, Mode: soft_fail")
    print(f"  → Channel: {channel.value.upper()} (Slack, 30 min SLA)")
    
    # Low severity + isolated → LOW (Email)
    channel = EscalationEligibility.select_channel(
        severity="low",
        blast_radius="isolated",
        failure_mode="soft_fail"
    )
    print(f"\n  Severity: low, Blast Radius: isolated, Mode: soft_fail")
    print(f"  → Channel: {channel.value.upper()} (Email, 4 hour SLA)")


def demo_2_confidence_scoring():
    """Demo 2: Escalation Confidence Scoring - Prevent False Alarms"""
    print("\n\n" + "=" * 80)
    print("DEMO 2: ESCALATION CONFIDENCE SCORING")
    print("=" * 80)
    print("\nFormula: weighted_sum(signal_agreement*0.3, severity*0.25, blast_radius*0.25, historical_match*0.2)")
    print("Minimum: 0.8 (below 0.8 → stay automated, wait for clarity)")
    
    # Test 1: High confidence scenario
    print("\n" + "-" * 80)
    print("Test 1: High Confidence Scenario")
    print("  - Signal agreement: 1.0 (3/3 signals agree on 'api_timeout')")
    print("  - Severity: critical (1.0)")
    print("  - Blast radius: global (1.0)")
    print("  - Historical match: 0.87 (87% similar to INC-2024-1203)")
    
    score = EscalationConfidence.calculate_score(
        signal_agreement=1.0,
        severity_level="critical",
        blast_radius="global",
        historical_match=0.87
    )
    print(f"\n  Calculated Score: {score}")
    print(f"  Threshold: 0.8")
    print(f"  Decision: {'ESCALATE ✓' if score >= 0.8 else 'BLOCK ✗'}")
    
    # Test 2: Medium confidence scenario
    print("\n" + "-" * 80)
    print("Test 2: Medium Confidence Scenario")
    print("  - Signal agreement: 0.67 (2/3 signals agree)")
    print("  - Severity: high (0.8)")
    print("  - Blast radius: regional (0.75)")
    print("  - Historical match: 0.5 (somewhat similar pattern)")
    
    score = EscalationConfidence.calculate_score(
        signal_agreement=0.67,
        severity_level="high",
        blast_radius="regional",
        historical_match=0.5
    )
    print(f"\n  Calculated Score: {score}")
    print(f"  Threshold: 0.8")
    print(f"  Decision: {'ESCALATE ✓' if score >= 0.8 else 'BLOCK ✗'}")
    
    # Test 3: Low confidence scenario (novel failure)
    print("\n" + "-" * 80)
    print("Test 3: Low Confidence Scenario (Novel Failure)")
    print("  - Signal agreement: 0.33 (1/3 signals, others uncertain)")
    print("  - Severity: medium (0.6)")
    print("  - Blast radius: isolated (0.25)")
    print("  - Historical match: 0.0 (never seen before)")
    
    score = EscalationConfidence.calculate_score(
        signal_agreement=0.33,
        severity_level="medium",
        blast_radius="isolated",
        historical_match=0.0
    )
    print(f"\n  Calculated Score: {score}")
    print(f"  Threshold: 0.8")
    print(f"  Decision: {'ESCALATE ✓' if score >= 0.8 else 'BLOCK ✗ (stay automated, monitor)'}")


def demo_3_pre_diagnosis():
    """Demo 3: Pre-Diagnosis Engine - Turn Humans Into Validators, Not Detectives"""
    print("\n\n" + "=" * 80)
    print("DEMO 3: PRE-DIAGNOSIS ENGINE")
    print("=" * 80)
    print("\nCore Principle: Before escalation, generate hypothesis, not just symptoms")
    
    # Test 1: API timeout with strong evidence
    print("\n" + "-" * 80)
    print("Test 1: API Timeout (Strong Evidence)")
    
    evidence = [
        "API response time p95: 5000ms (baseline: 100ms)",
        "Network connection errors: 47 in last 60 seconds",
        "Similar pattern in incident INC-2024-1203 (resolved by provider)",
        "No application errors in logs (rules out code bug)",
        "CPU usage normal at 35% (rules out resource exhaustion)"
    ]
    
    diagnosis = PreDiagnosisEngine.generate_diagnosis(
        failure_type="api_timeout",
        evidence=evidence
    )
    
    print(f"\n  Probable Cause: {diagnosis.probable_cause}")
    print(f"  Confidence: {diagnosis.confidence}")
    print(f"\n  Alternative Causes:")
    for i, cause in enumerate(diagnosis.alternative_causes, 1):
        print(f"    {i}. {cause}")
    print(f"\n  Supporting Evidence:")
    for i, ev in enumerate(diagnosis.supporting_evidence, 1):
        print(f"    {i}. {ev}")
    print(f"\n  Next Diagnostic Steps:")
    for i, step in enumerate(diagnosis.next_diagnostic_steps, 1):
        print(f"    {i}. {step}")
    
    # Test 2: Memory exhaustion
    print("\n" + "-" * 80)
    print("Test 2: Memory Exhaustion")
    
    evidence = [
        "Memory usage: 98% (baseline 45%)",
        "Cache size: 15GB (expected max 1GB)",
        "Deploy #4523 changed cache config 2 hours ago"
    ]
    
    diagnosis = PreDiagnosisEngine.generate_diagnosis(
        failure_type="memory_exhausted",
        evidence=evidence
    )
    
    print(f"\n  Probable Cause: {diagnosis.probable_cause}")
    print(f"  Confidence: {diagnosis.confidence}")
    print(f"  Alternative Causes: {', '.join(diagnosis.alternative_causes)}")
    
    # Test 3: Novel failure (low confidence)
    print("\n" + "-" * 80)
    print("Test 3: Novel Failure Pattern (Low Confidence)")
    
    evidence = [
        "Error rate elevated to 15%",
        "No clear pattern in logs"
    ]
    
    diagnosis = PreDiagnosisEngine.generate_diagnosis(
        failure_type="unknown_error",
        evidence=evidence
    )
    
    print(f"\n  Probable Cause: {diagnosis.probable_cause}")
    print(f"  Confidence: {diagnosis.confidence} (LOW - needs more evidence)")
    print(f"  Alternative Causes: {', '.join(diagnosis.alternative_causes)}")


def demo_4_rate_limiting():
    """Demo 4: Escalation Rate Limiting - Prevent Burnout"""
    print("\n\n" + "=" * 80)
    print("DEMO 4: ESCALATION RATE LIMITING")
    print("=" * 80)
    print("\nLimits:")
    print("  - Max 3 pages per hour")
    print("  - Max 20 pages per day")
    print("  - 30 minute cooldown for same failure_class")
    print("  - Critical severity bypasses limits")
    
    rate_limiter = EscalationRateLimiter(
        max_pages_per_hour=3,
        max_pages_per_day=20,
        cooldown_minutes=30
    )
    
    base_time = datetime(2026, 1, 5, 14, 0, 0)
    
    # Escalation 1: Allowed
    print("\n" + "-" * 80)
    print("Escalation 1: 14:00 - dependency failure, medium severity")
    allowed, reason = rate_limiter.is_allowed(
        failure_class="dependency",
        severity="medium",
        current_time=base_time
    )
    print(f"  Allowed: {allowed}")
    if allowed:
        rate_limiter.record_escalation("dependency", "medium", base_time.isoformat() + "Z")
    
    # Escalation 2: Allowed (different class)
    print("\n" + "-" * 80)
    print("Escalation 2: 14:15 - infrastructure failure, high severity")
    allowed, reason = rate_limiter.is_allowed(
        failure_class="infrastructure",
        severity="high",
        current_time=base_time.replace(minute=15)
    )
    print(f"  Allowed: {allowed}")
    if allowed:
        rate_limiter.record_escalation("infrastructure", "high", base_time.replace(minute=15).isoformat() + "Z")
    
    # Escalation 3: Blocked (cooldown)
    print("\n" + "-" * 80)
    print("Escalation 3: 14:20 - dependency failure again (within 30 min cooldown)")
    allowed, reason = rate_limiter.is_allowed(
        failure_class="dependency",
        severity="medium",
        current_time=base_time.replace(minute=20)
    )
    print(f"  Allowed: {allowed}")
    if not allowed:
        print(f"  Reason: {reason}")
    
    # Escalation 4: Allowed (critical bypasses cooldown)
    print("\n" + "-" * 80)
    print("Escalation 4: 14:25 - dependency failure, CRITICAL severity (bypass)")
    allowed, reason = rate_limiter.is_allowed(
        failure_class="dependency",
        severity="critical",
        current_time=base_time.replace(minute=25)
    )
    print(f"  Allowed: {allowed} (critical severity bypasses cooldown)")
    if allowed:
        rate_limiter.record_escalation("dependency", "critical", base_time.replace(minute=25).isoformat() + "Z")
    
    # Escalation 5, 6, 7: Fill hourly quota
    for i, minute in enumerate([30, 35, 40], start=5):
        rate_limiter.record_escalation("data", "medium", base_time.replace(minute=minute).isoformat() + "Z")
    
    # Escalation 8: Blocked (hourly limit)
    print("\n" + "-" * 80)
    print("Escalation 8: 14:45 - data failure (4th escalation in hour)")
    allowed, reason = rate_limiter.is_allowed(
        failure_class="data",
        severity="medium",
        current_time=base_time.replace(minute=45)
    )
    print(f"  Allowed: {allowed}")
    if not allowed:
        print(f"  Reason: {reason}")


def demo_5_complete_escalation():
    """Demo 5: Complete Escalation Flow - Decision-Grade Context"""
    print("\n\n" + "=" * 80)
    print("DEMO 5: COMPLETE ESCALATION FLOW")
    print("=" * 80)
    print("\nScenario: Payment API timeout → retry failed → fallback degraded → rollback blocked")
    
    engine = EscalationEngine()
    
    # Build system state
    current_state = SystemState(
        state="hard_stop",
        health_score=0.15,
        active_failures=3,
        services_affected=["payment_api", "order_service"],
        uptime_seconds=86400,
        last_healthy_timestamp="2026-01-05T14:23:45Z",
        automation_locked=True
    )
    
    # Build recovery actions attempted
    actions_attempted = [
        RecoveryAction(
            strategy="retry",
            timestamp="2026-01-05T14:25:12Z",
            result="recovery_failed",
            details="Max retry attempts (3) exceeded, timeouts persist"
        ),
        RecoveryAction(
            strategy="fallback",
            timestamp="2026-01-05T14:25:45Z",
            result="recovered_degraded",
            details="Fallback to cached_response succeeded, quality degraded"
        ),
        RecoveryAction(
            strategy="rollback",
            timestamp="2026-01-05T14:26:20Z",
            result="recovery_aborted",
            details="Snapshot integrity verification failed, rollback blocked"
        )
    ]
    
    # Build actions blocked
    actions_blocked = [
        RecoveryAction(
            strategy="rollback",
            timestamp="2026-01-05T14:26:18Z",
            reason="Snapshot checksum mismatch detected"
        ),
        RecoveryAction(
            strategy="retry",
            timestamp="2026-01-05T14:27:00Z",
            reason="Max retry limit (3) already reached"
        )
    ]
    
    # Evidence for diagnosis
    evidence = [
        "API response time p95: 5000ms (baseline: 100ms)",
        "Network connection errors: 47 in last 60 seconds",
        "Similar pattern in incident INC-2024-1203 (resolved by provider)",
        "Provider status page shows 'investigating connectivity issues'"
    ]
    
    # Attempt escalation
    print("\n" + "-" * 80)
    print("Attempting Escalation...")
    
    escalated, payload, reason = engine.attempt_escalation(
        incident_id="f47ac10b-58cc-4372-a567-0e02b2c3d479",
        failure_class="dependency",
        failure_type="api_timeout",
        severity="high",
        blast_radius="regional",
        failure_mode="hard_stop",
        current_state=current_state,
        actions_attempted=actions_attempted,
        actions_blocked=actions_blocked,
        recovery_exhausted=True,
        evidence=evidence
    )
    
    print(f"\n  Escalated: {escalated}")
    
    if escalated and payload:
        print(f"\n  Incident ID: {payload.incident_id}")
        print(f"  Failure: {payload.failure_class} / {payload.failure_type}")
        print(f"  Severity: {payload.severity}")
        print(f"  Blast Radius: {payload.blast_radius}")
        print(f"  Confidence: {payload.confidence_score}")
        print(f"  Channel: {payload.escalation_metadata['channel'].upper()}")
        
        print(f"\n  Current System State:")
        print(f"    - State: {payload.current_system_state.state}")
        print(f"    - Health Score: {payload.current_system_state.health_score}")
        print(f"    - Active Failures: {payload.current_system_state.active_failures}")
        print(f"    - Services Affected: {', '.join(payload.current_system_state.services_affected)}")
        
        print(f"\n  Actions Attempted ({len(payload.actions_attempted)}):")
        for action in payload.actions_attempted:
            print(f"    - {action.strategy}: {action.result} - {action.details}")
        
        print(f"\n  Actions Blocked ({len(payload.actions_blocked)}):")
        for action in payload.actions_blocked:
            print(f"    - {action.strategy}: {action.reason}")
        
        if payload.pre_diagnosis:
            print(f"\n  Pre-Diagnosis:")
            print(f"    Probable Cause: {payload.pre_diagnosis.probable_cause}")
            print(f"    Confidence: {payload.pre_diagnosis.confidence}")
            print(f"    Alternative Causes:")
            for cause in payload.pre_diagnosis.alternative_causes:
                print(f"      - {cause}")
        
        print(f"\n  Recommended Next Steps:")
        for action in payload.recommended_next_steps:
            safety_marker = {
                SafetyLevel.SAFE: "✓ SAFE",
                SafetyLevel.CAUTION: "⚠ CAUTION",
                SafetyLevel.FORBIDDEN: "✗ FORBIDDEN"
            }[action.safety_level]
            print(f"    [{safety_marker}] {action.action}")
            print(f"      Rationale: {action.rationale}")
    
    else:
        print(f"  Reason Blocked: {reason}")


def demo_6_human_override():
    """Demo 6: Human Override Tracking - Dangerous and Tracked"""
    print("\n\n" + "=" * 80)
    print("DEMO 6: HUMAN OVERRIDE TRACKING")
    print("=" * 80)
    print("\nCore Principle: Overrides are dangerous and tracked. Every override creates audit trail.")
    
    engine = EscalationEngine()
    
    # Scenario: Human approves rollback after snapshot is verified
    print("\n" + "-" * 80)
    print("Scenario: Oncall engineer approves manual rollback")
    
    # System state before override
    state_before = SystemState(
        state="hard_stop",
        health_score=0.15,
        active_failures=3,
        services_affected=["payment_api"],
        uptime_seconds=86400,
        last_healthy_timestamp="2026-01-05T14:23:45Z",
        automation_locked=True
    )
    
    # System state after override
    state_after = SystemState(
        state="degraded",
        health_score=0.75,
        active_failures=1,
        services_affected=["payment_api"],
        uptime_seconds=86400,
        last_healthy_timestamp="2026-01-05T14:35:00Z",
        automation_locked=False
    )
    
    # Operator identity
    operator = OperatorIdentity(
        user_id="alice@company.com",
        role="oncall_engineer",
        authentication_method="mfa",
        session_id="sess_abc123xyz789",
        source_ip="192.168.1.100"
    )
    
    # Create override record
    override = HumanOverride(
        override_id=str("d3f7c10b-58cc-4372-a567-0e02b2c3d999"),
        incident_id="f47ac10b-58cc-4372-a567-0e02b2c3d479",
        timestamp=datetime.utcnow().isoformat() + "Z",
        operator_identity=operator,
        override_type=OverrideType.APPROVE_ROLLBACK,
        justification="Rollback to snapshot_v3 approved after verifying snapshot integrity (checksum match) and validating all invariants. Restores payment API to 14:20 state, loses ~5 min of transactions (acceptable per SLA).",
        system_state_before=state_before,
        system_state_after=state_after,
        action_taken="Executed rollback to snapshot_v3 (timestamp 14:20:00), validated invariants (schema, referential integrity, business rules all passed), restarted payment_api with 60s traffic drain, health check passed",
        outcome=OverrideOutcome.SUCCESS_FULLY_RECOVERED,
        duration_ms=45000,
        pre_override_warnings=[
            "Rollback will lose approximately 5 minutes of transaction data",
            "Snapshot age: 12 minutes (acceptable: <30 min)",
            "Invariant validation will be performed post-rollback"
        ],
        override_token="override_token_abc123",
        risk_level="medium"
    )
    
    # Record override
    engine.record_override(override)
    
    print(f"\n  Override ID: {override.override_id}")
    print(f"  Incident ID: {override.incident_id}")
    print(f"  Type: {override.override_type.value}")
    print(f"  Operator: {override.operator_identity.user_id} ({override.operator_identity.role})")
    print(f"  Auth Method: {override.operator_identity.authentication_method}")
    print(f"  Risk Level: {override.risk_level}")
    
    print(f"\n  Justification:")
    print(f"    {override.justification}")
    
    print(f"\n  System State Before:")
    print(f"    State: {override.system_state_before.state}")
    print(f"    Health Score: {override.system_state_before.health_score}")
    print(f"    Automation Locked: {override.system_state_before.automation_locked}")
    
    print(f"\n  System State After:")
    print(f"    State: {override.system_state_after.state}")
    print(f"    Health Score: {override.system_state_after.health_score}")
    print(f"    Automation Locked: {override.system_state_after.automation_locked}")
    
    print(f"\n  Action Taken:")
    print(f"    {override.action_taken}")
    
    print(f"\n  Outcome: {override.outcome.value}")
    print(f"  Duration: {override.duration_ms}ms ({override.duration_ms / 1000:.1f} seconds)")
    
    print(f"\n  Pre-Override Warnings ({len(override.pre_override_warnings)}):")
    for warning in override.pre_override_warnings:
        print(f"    ⚠ {warning}")
    
    # Show override history
    print("\n" + "-" * 80)
    print("Override History:")
    history = engine.get_override_history(incident_id="f47ac10b-58cc-4372-a567-0e02b2c3d479")
    print(f"  Total overrides for incident: {len(history)}")
    for ovr in history:
        print(f"    - {ovr.override_type.value} by {ovr.operator_identity.user_id} → {ovr.outcome.value}")


if __name__ == "__main__":
    demo_1_escalation_eligibility()
    demo_2_confidence_scoring()
    demo_3_pre_diagnosis()
    demo_4_rate_limiting()
    demo_5_complete_escalation()
    demo_6_human_override()
    
    print("\n\n" + "=" * 80)
    print("SECTION 5 DEMO COMPLETE")
    print("=" * 80)
    print("\nKey Takeaways:")
    print("  1. Escalation is a failure of automation — not a success")
    print("  2. Confidence >= 0.8 required (prevents false alarms)")
    print("  3. Tiered channels: low (email), medium (slack), high (pagerduty)")
    print("  4. Pre-diagnosis turns humans into validators, not detectives")
    print("  5. Rate limiting prevents burnout (3/hour, 20/day, 30min cooldown)")
    print("  6. Human overrides are dangerous and tracked (full audit trail)")
    print("  7. Humans receive decision-grade context, never raw logs")
    print("\n" + "=" * 80)
