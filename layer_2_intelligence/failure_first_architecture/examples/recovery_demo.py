"""
FFAP Section 4: Recovery Engine Demo

Demonstrates automatic recovery & rollback capabilities.
Shows retry, fallback, rollback, isolation, and rehydration strategies.
"""

from ffap.recovery import (
    RecoveryEngine,
    RecoveryStrategy,
    RecoveryResult,
    Snapshot,
    RetryStrategy,
    FallbackStrategy,
    RollbackStrategy,
    IsolationStrategy,
    RehydrationStrategy,
)


def demo_retry_strategy():
    """Demo 1: Retry with exponential backoff and jitter."""
    print("\n" + "=" * 80)
    print("DEMO 1: Retry Strategy (Exponential Backoff + Jitter)")
    print("=" * 80)
    
    retry = RetryStrategy()
    
    print("\nRetry Configuration:")
    print(f"  Max Attempts: {retry.max_attempts}")
    print(f"  Base Delay: {retry.base_delay_ms}ms")
    print(f"  Max Delay: {retry.max_delay_ms}ms")
    print(f"  Jitter Factor: {retry.jitter_factor * 100}%")
    
    print("\nBackoff Delays (with jitter):")
    for attempt in range(1, retry.max_attempts + 1):
        delay = retry.calculate_backoff(attempt)
        print(f"  Attempt {attempt}: ~{delay}ms")
    
    print("\nRetry Eligibility Checks:")
    
    # Allowed: dependency failure
    allowed, reason = retry.is_allowed("dependency", True)
    print(f"  Dependency failure: {'✓ ALLOWED' if allowed else f'✗ BLOCKED - {reason}'}")
    
    # Forbidden: data failure
    allowed, reason = retry.is_allowed("data", True)
    print(f"  Data failure: {'✓ ALLOWED' if allowed else f'✗ BLOCKED - {reason}'}")
    
    # Forbidden: security failure
    allowed, reason = retry.is_allowed("security", True)
    print(f"  Security failure: {'✓ ALLOWED' if allowed else f'✗ BLOCKED - {reason}'}")
    
    # Forbidden: compromised state
    allowed, reason = retry.is_allowed("dependency", False)
    print(f"  Compromised state: {'✓ ALLOWED' if allowed else f'✗ BLOCKED - {reason}'}")


def demo_fallback_strategy():
    """Demo 2: Fallback to degraded but safe alternatives."""
    print("\n" + "=" * 80)
    print("DEMO 2: Fallback Strategy (Degraded Continuity)")
    print("=" * 80)
    
    fallback = FallbackStrategy()
    
    print("\nAllowed Fallback Types:")
    for fallback_type in fallback.allowed_types:
        print(f"  ✓ {fallback_type}")
    
    print("\nFallback Scenarios:")
    
    # Cached response
    success, data, metadata = fallback.execute(
        fallback_type="cached_response",
        fallback_data={"result": "cached_value", "age_seconds": 120}
    )
    print(f"\n  Cached Response:")
    print(f"    Success: {success}")
    print(f"    Data: {data}")
    print(f"    Quality: {metadata.get('fallback_quality')}")
    
    # Heuristic model
    success, data, metadata = fallback.execute(
        fallback_type="heuristic_model",
        fallback_data={"model": "simple_heuristic", "confidence": 0.7}
    )
    print(f"\n  Heuristic Model:")
    print(f"    Success: {success}")
    print(f"    Data: {data}")
    print(f"    Quality: {metadata.get('fallback_quality')}")
    
    # Read-only mode
    success, data, metadata = fallback.execute(
        fallback_type="read_only_mode",
        fallback_data={"operations": ["read", "query"], "writes_blocked": True}
    )
    print(f"\n  Read-Only Mode:")
    print(f"    Success: {success}")
    print(f"    Data: {data}")
    print(f"    Quality: {metadata.get('fallback_quality')}")
    
    # Forbidden: stale write
    allowed, reason = fallback.is_allowed("stale_write")
    print(f"\n  Stale Write Attempt: {'✓ ALLOWED' if allowed else f'✗ BLOCKED - {reason}'}")


def demo_rollback_strategy():
    """Demo 3: Rollback to last known good state."""
    print("\n" + "=" * 80)
    print("DEMO 3: Rollback Strategy (State Reversal)")
    print("=" * 80)
    
    rollback = RollbackStrategy()
    
    print("\nRollback Configuration:")
    print(f"  Max Rollbacks Per Incident: {rollback.max_rollbacks_per_incident}")
    print(f"  Snapshot Retention: 10")
    
    # Create snapshots
    print("\nCapturing Snapshots:")
    states = [
        {"version": 1, "data": "initial", "required_field": "present"},
        {"version": 2, "data": "updated", "required_field": "present"},
        {"version": 3, "data": "latest", "required_field": "present"},
    ]
    
    for state in states:
        snapshot = rollback.capture_snapshot(state)
        print(f"  ✓ Snapshot {snapshot.snapshot_id[:8]}... - v{state['version']}")
        print(f"    Checksum: {snapshot.checksum[:16]}...")
        print(f"    Timestamp: {snapshot.timestamp.isoformat()}")
    
    print(f"\n  Total Snapshots: {len(rollback.snapshots)}")
    
    # Verify snapshot integrity
    print("\nVerifying Snapshot Integrity:")
    latest_snapshot = rollback.snapshots[-1]
    integrity_ok = latest_snapshot.verify_integrity()
    print(f"  Latest Snapshot: {'✓ VALID' if integrity_ok else '✗ CORRUPTED'}")
    
    # Rollback to previous state
    print("\nRollback Attempt 1:")
    success, restored_state, metadata = rollback.execute(validate_invariants=True)
    print(f"  Success: {success}")
    print(f"  Restored State: {restored_state}")
    print(f"  Snapshot Age: {metadata.get('snapshot_age_seconds', 0):.2f}s")
    print(f"  Rollback Count: {metadata.get('rollback_count')}")
    
    # Second rollback
    print("\nRollback Attempt 2:")
    success, restored_state, metadata = rollback.execute(validate_invariants=True)
    print(f"  Success: {success}")
    print(f"  Rollback Count: {metadata.get('rollback_count')}")
    
    # Third rollback (should be blocked)
    print("\nRollback Attempt 3:")
    success, restored_state, metadata = rollback.execute()
    if not success:
        print(f"  ✗ BLOCKED: {metadata.get('error')}")


def demo_isolation_strategy():
    """Demo 4: Isolation to prevent blast radius expansion."""
    print("\n" + "=" * 80)
    print("DEMO 4: Isolation Strategy (Containment)")
    print("=" * 80)
    
    isolation = IsolationStrategy()
    
    print("\nIsolation Levels:")
    for level in isolation.isolation_levels:
        print(f"  - {level}")
    
    # Soft isolation
    print("\nSoft Isolation (Level 1):")
    success, state, metadata = isolation.execute(
        isolation_level="soft",
        actions=["rate_limit_traffic", "disable_writes", "alert_on_call"]
    )
    print(f"  Success: {success}")
    print(f"  Isolation Level: {metadata.get('isolation_level')}")
    print(f"  Actions Taken:")
    for action in metadata.get('isolation_actions', []):
        print(f"    - {action}")
    
    # Hard isolation
    print("\nHard Isolation (Level 2):")
    success, state, metadata = isolation.execute(
        isolation_level="hard"
    )
    print(f"  Success: {success}")
    print(f"  Isolation Level: {metadata.get('isolation_level')}")
    print(f"  Actions Taken:")
    for action in metadata.get('isolation_actions', []):
        print(f"    - {action}")
    
    # Total isolation
    print("\nTotal Isolation (Level 3):")
    success, state, metadata = isolation.execute(
        isolation_level="total"
    )
    print(f"  Success: {success}")
    print(f"  Isolation Level: {metadata.get('isolation_level')}")
    print(f"  Actions Taken:")
    for action in metadata.get('isolation_actions', []):
        print(f"    - {action}")


def demo_rehydration_strategy():
    """Demo 5: Rehydration after cold start."""
    print("\n" + "=" * 80)
    print("DEMO 5: Rehydration Strategy (Cold Recovery)")
    print("=" * 80)
    
    rehydration = RehydrationStrategy()
    
    # Create a snapshot
    print("\nCreating Snapshot:")
    original_state = {
        "version": 1,
        "data": "production_data",
        "connections": 100,
        "cache_size": 1024
    }
    snapshot = Snapshot.create(original_state)
    print(f"  Snapshot ID: {snapshot.snapshot_id[:8]}...")
    print(f"  Timestamp: {snapshot.timestamp.isoformat()}")
    print(f"  Checksum: {snapshot.checksum[:16]}...")
    
    # Define expected schema
    expected_schema = {
        "version": int,
        "data": str,
        "connections": int,
        "cache_size": int
    }
    
    print("\nExpected Schema:")
    for field, field_type in expected_schema.items():
        print(f"  {field}: {field_type.__name__}")
    
    # Rehydrate from snapshot
    print("\nRehydration Attempt:")
    success, rehydrated_state, metadata = rehydration.execute(
        snapshot=snapshot,
        expected_schema=expected_schema
    )
    print(f"  Success: {success}")
    print(f"  Rehydrated State: {rehydrated_state}")
    print(f"  Schema Validated: {metadata.get('schema_validated')}")
    print(f"  Source: {metadata.get('rehydrated_from')}")


def demo_recovery_engine():
    """Demo 6: Full recovery engine with playbooks."""
    print("\n" + "=" * 80)
    print("DEMO 6: Recovery Engine (Full Pipeline)")
    print("=" * 80)
    
    engine = RecoveryEngine()
    
    print("\nRecovery Scenarios:")
    
    # Scenario 1: API timeout (eligible for recovery)
    print("\n1. API Timeout (Transient Failure):")
    attempt = engine.attempt_recovery(
        failure_id="fail-001",
        failure_class="dependency",
        failure_type="api_timeout",
        failure_mode="soft_fail",
        reversibility=True,
        state_integrity_verified=True,
        current_state={"status": "degraded", "retries": 0},
        max_attempts=3
    )
    print(f"  Recovery ID: {attempt.recovery_id[:8]}...")
    print(f"  Strategy: {attempt.strategy.value}")
    print(f"  Success: {attempt.success}")
    print(f"  Result: {attempt.result_code.value}")
    print(f"  Duration: {attempt.duration_ms}ms")
    
    # Scenario 2: Data corruption (not eligible for recovery)
    print("\n2. Data Corruption (Irreversible Failure):")
    attempt = engine.attempt_recovery(
        failure_id="fail-002",
        failure_class="data",
        failure_type="schema_drift",
        failure_mode="immediate_escalation",
        reversibility=False,
        state_integrity_verified=False,
        current_state={"status": "failed", "data_corrupted": True},
        max_attempts=3
    )
    print(f"  Recovery ID: {attempt.recovery_id[:8]}...")
    print(f"  Success: {attempt.success}")
    print(f"  Result: {attempt.result_code.value}")
    print(f"  Reason: {attempt.metadata.get('error')}")
    
    # Scenario 3: Agent hallucination (fallback available)
    print("\n3. Agent Hallucination (Fallback Available):")
    attempt = engine.attempt_recovery(
        failure_id="fail-003",
        failure_class="agent",
        failure_type="hallucination",
        failure_mode="soft_fail",
        reversibility=True,
        state_integrity_verified=True,
        current_state={"status": "degraded", "model": "advanced"},
        max_attempts=3
    )
    print(f"  Recovery ID: {attempt.recovery_id[:8]}...")
    print(f"  Strategy: {attempt.strategy.value}")
    print(f"  Success: {attempt.success}")
    print(f"  Result: {attempt.result_code.value}")
    
    # Show audit log
    print("\nRecovery Audit Log:")
    recent = engine.audit_logger.get_recent_attempts(limit=3)
    print(f"  Total Attempts: {len(engine.audit_logger.audit_log)}")
    print(f"  Recent Attempts:")
    for log in recent:
        print(f"    - {log['recovery_id'][:8]}... | {log['strategy']} | {'✓' if log['success'] else '✗'} | {log['result_code']}")


def main():
    """Run all demos."""
    print("\n" + "=" * 80)
    print("  FFAP SECTION 4: RECOVERY ENGINE DEMO")
    print("  Fix It Without Making It Worse")
    print("=" * 80)
    
    demo_retry_strategy()
    demo_fallback_strategy()
    demo_rollback_strategy()
    demo_isolation_strategy()
    demo_rehydration_strategy()
    demo_recovery_engine()
    
    print("\n" + "=" * 80)
    print("All demos complete!")
    print("=" * 80)
    
    print("\nKey Takeaways:")
    print("  1. Recovery must never introduce new failure classes")
    print("  2. Retry forbidden for data/security failures")
    print("  3. Rollback requires verified snapshots (max 2 per incident)")
    print("  4. Isolation prevents blast radius expansion")
    print("  5. Every recovery attempt is audited")
    print("  6. No playbook = no recovery attempt")
    
    print("\n✓ Recovery is deterministic, bounded, auditable, and safe.")


if __name__ == "__main__":
    main()
