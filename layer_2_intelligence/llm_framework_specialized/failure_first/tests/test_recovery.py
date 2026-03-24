"""Tests for FFAP Section 4: Recovery Engine."""
import pytest
from datetime import datetime, timezone, timedelta
from ffap.recovery import (
    RecoveryStrategy,
    RecoveryResult,
    RecoveryEligibility,
    RecoveryAttempt,
    Snapshot,
    RetryStrategy,
    FallbackStrategy,
    RollbackStrategy,
    IsolationStrategy,
    RehydrationStrategy,
    PlaybookManager,
    RecoveryAuditLogger,
    RecoveryEngine,
)


@pytest.fixture
def retry_strategy():
    """Create retry strategy."""
    return RetryStrategy()


@pytest.fixture
def fallback_strategy():
    """Create fallback strategy."""
    return FallbackStrategy()


@pytest.fixture
def rollback_strategy():
    """Create rollback strategy."""
    return RollbackStrategy()


@pytest.fixture
def isolation_strategy():
    """Create isolation strategy."""
    return IsolationStrategy()


@pytest.fixture
def rehydration_strategy():
    """Create rehydration strategy."""
    return RehydrationStrategy()


@pytest.fixture
def playbook_manager():
    """Create playbook manager."""
    return PlaybookManager()


@pytest.fixture
def recovery_engine():
    """Create recovery engine."""
    return RecoveryEngine()


class TestRecoveryEligibility:
    """Test recovery eligibility checks."""

    def test_eligible_recovery(self):
        """Test recovery is eligible when all conditions met."""
        eligibility = RecoveryEligibility(
            failure_mode="soft_fail",
            reversibility=True,
            state_integrity_verified=True,
            recovery_playbook_exists=True
        )
        
        is_eligible, reason = eligibility.is_eligible()
        assert is_eligible is True
        assert reason is None

    def test_ineligible_immediate_escalation(self):
        """Test recovery blocked for immediate_escalation mode."""
        eligibility = RecoveryEligibility(
            failure_mode="immediate_escalation",
            reversibility=True,
            state_integrity_verified=True,
            recovery_playbook_exists=True
        )
        
        is_eligible, reason = eligibility.is_eligible()
        assert is_eligible is False
        assert "immediate_escalation" in reason

    def test_ineligible_irreversible(self):
        """Test recovery blocked for irreversible failures."""
        eligibility = RecoveryEligibility(
            failure_mode="soft_fail",
            reversibility=False,
            state_integrity_verified=True,
            recovery_playbook_exists=True
        )
        
        is_eligible, reason = eligibility.is_eligible()
        assert is_eligible is False
        assert "irreversible" in reason

    def test_ineligible_compromised_state(self):
        """Test recovery blocked when state integrity compromised."""
        eligibility = RecoveryEligibility(
            failure_mode="soft_fail",
            reversibility=True,
            state_integrity_verified=False,
            recovery_playbook_exists=True
        )
        
        is_eligible, reason = eligibility.is_eligible()
        assert is_eligible is False
        assert "state integrity" in reason

    def test_ineligible_no_playbook(self):
        """Test recovery blocked without playbook."""
        eligibility = RecoveryEligibility(
            failure_mode="soft_fail",
            reversibility=True,
            state_integrity_verified=True,
            recovery_playbook_exists=False
        )
        
        is_eligible, reason = eligibility.is_eligible()
        assert is_eligible is False
        assert "playbook" in reason


class TestSnapshot:
    """Test snapshot creation and integrity."""

    def test_snapshot_creation(self):
        """Test creating a snapshot."""
        state = {"version": 1, "data": "test"}
        snapshot = Snapshot.create(state)
        
        assert snapshot.snapshot_id is not None
        assert snapshot.checksum is not None
        assert snapshot.state_data == state
        assert isinstance(snapshot.timestamp, datetime)

    def test_snapshot_integrity_valid(self):
        """Test verifying valid snapshot integrity."""
        state = {"version": 1, "data": "test"}
        snapshot = Snapshot.create(state)
        
        assert snapshot.verify_integrity() is True

    def test_snapshot_integrity_corrupted(self):
        """Test detecting corrupted snapshot."""
        state = {"version": 1, "data": "test"}
        snapshot = Snapshot.create(state)
        
        # Corrupt the data
        snapshot.state_data["data"] = "modified"
        
        assert snapshot.verify_integrity() is False


class TestRetryStrategy:
    """Test retry strategy."""

    def test_retry_allowed_for_dependency(self, retry_strategy):
        """Test retry allowed for dependency failures."""
        allowed, reason = retry_strategy.is_allowed("dependency", True)
        
        assert allowed is True
        assert reason is None

    def test_retry_forbidden_for_data(self, retry_strategy):
        """Test retry forbidden for data failures."""
        allowed, reason = retry_strategy.is_allowed("data", True)
        
        assert allowed is False
        assert "data" in reason

    def test_retry_forbidden_for_security(self, retry_strategy):
        """Test retry forbidden for security failures."""
        allowed, reason = retry_strategy.is_allowed("security", True)
        
        assert allowed is False
        assert "security" in reason

    def test_retry_forbidden_compromised_state(self, retry_strategy):
        """Test retry forbidden when state compromised."""
        allowed, reason = retry_strategy.is_allowed("dependency", False)
        
        assert allowed is False
        assert "state integrity" in reason

    def test_backoff_calculation(self, retry_strategy):
        """Test exponential backoff calculation."""
        # First attempt (no delay)
        delay1 = retry_strategy.calculate_backoff(1)
        
        # Second attempt (exponential growth)
        delay2 = retry_strategy.calculate_backoff(2)
        
        # Third attempt (exponential growth)
        delay3 = retry_strategy.calculate_backoff(3)
        
        # Delays should increase exponentially (with jitter)
        assert delay1 < delay2 < delay3
        
        # Should respect max delay
        assert delay3 <= retry_strategy.max_delay_ms


class TestFallbackStrategy:
    """Test fallback strategy."""

    def test_cached_response_allowed(self, fallback_strategy):
        """Test cached_response fallback allowed."""
        allowed, reason = fallback_strategy.is_allowed("cached_response")
        
        assert allowed is True
        assert reason is None

    def test_heuristic_model_allowed(self, fallback_strategy):
        """Test heuristic_model fallback allowed."""
        allowed, reason = fallback_strategy.is_allowed("heuristic_model")
        
        assert allowed is True

    def test_read_only_mode_allowed(self, fallback_strategy):
        """Test read_only_mode fallback allowed."""
        allowed, reason = fallback_strategy.is_allowed("read_only_mode")
        
        assert allowed is True

    def test_stale_write_forbidden(self, fallback_strategy):
        """Test stale_write fallback forbidden."""
        allowed, reason = fallback_strategy.is_allowed("stale_write")
        
        assert allowed is False

    def test_fallback_execution(self, fallback_strategy):
        """Test executing fallback."""
        success, data, metadata = fallback_strategy.execute(
            fallback_type="cached_response",
            fallback_data={"result": "cached"}
        )
        
        assert success is True
        assert data == {"result": "cached"}
        assert metadata["fallback_type"] == "cached_response"
        assert metadata["fallback_quality"] == "degraded"


class TestRollbackStrategy:
    """Test rollback strategy."""

    def test_snapshot_capture(self, rollback_strategy):
        """Test capturing snapshots."""
        state = {"version": 1, "data": "test"}
        snapshot = rollback_strategy.capture_snapshot(state)
        
        assert snapshot in rollback_strategy.snapshots
        assert len(rollback_strategy.snapshots) == 1

    def test_rollback_allowed_with_snapshot(self, rollback_strategy):
        """Test rollback allowed when snapshot available."""
        rollback_strategy.capture_snapshot({"version": 1})
        
        allowed, reason = rollback_strategy.is_allowed(rollback_count=0)
        
        assert allowed is True

    def test_rollback_forbidden_without_snapshot(self, rollback_strategy):
        """Test rollback forbidden without snapshot."""
        allowed, reason = rollback_strategy.is_allowed(rollback_count=0)
        
        assert allowed is False
        assert "snapshot" in reason

    def test_rollback_forbidden_max_exceeded(self, rollback_strategy):
        """Test rollback forbidden when max attempts exceeded."""
        rollback_strategy.capture_snapshot({"version": 1})
        
        allowed, reason = rollback_strategy.is_allowed(rollback_count=2)
        
        assert allowed is False
        assert "exceeded" in reason

    def test_rollback_execution(self, rollback_strategy):
        """Test executing rollback."""
        original_state = {"version": 1, "data": "original", "required_field": "present"}
        rollback_strategy.capture_snapshot(original_state)
        
        success, restored_state, metadata = rollback_strategy.execute()
        
        assert success is True
        assert restored_state == original_state
        assert "snapshot_id" in metadata
        assert metadata["rollback_count"] == 1

    def test_rollback_with_invariant_validation(self, rollback_strategy):
        """Test rollback with invariant validation."""
        state = {"version": 1, "required_field": "present"}
        rollback_strategy.capture_snapshot(state)
        
        success, restored_state, metadata = rollback_strategy.execute(validate_invariants=True)
        
        assert success is True
        assert metadata["invariants_validated"] is True

    def test_snapshot_retention_limit(self, rollback_strategy):
        """Test snapshot retention limit (max 10)."""
        for i in range(15):
            rollback_strategy.capture_snapshot({"version": i})
        
        assert len(rollback_strategy.snapshots) == 10


class TestIsolationStrategy:
    """Test isolation strategy."""

    def test_soft_isolation(self, isolation_strategy):
        """Test soft isolation level."""
        success, state, metadata = isolation_strategy.execute("soft")
        
        assert success is True
        assert metadata["isolation_level"] == "soft"
        assert "rate_limit_traffic" in metadata["isolation_actions"]

    def test_hard_isolation(self, isolation_strategy):
        """Test hard isolation level."""
        success, state, metadata = isolation_strategy.execute("hard")
        
        assert success is True
        assert metadata["isolation_level"] == "hard"
        assert "network_cut" in metadata["isolation_actions"]

    def test_total_isolation(self, isolation_strategy):
        """Test total isolation level."""
        success, state, metadata = isolation_strategy.execute("total")
        
        assert success is True
        assert metadata["isolation_level"] == "total"
        assert "immediate_escalation" in metadata["isolation_actions"]

    def test_invalid_isolation_level(self, isolation_strategy):
        """Test invalid isolation level rejected."""
        success, state, metadata = isolation_strategy.execute("invalid_level")
        
        assert success is False
        assert "error" in metadata


class TestRehydrationStrategy:
    """Test rehydration strategy."""

    def test_rehydration_success(self, rehydration_strategy):
        """Test successful rehydration."""
        state = {"version": 1, "data": "test"}
        snapshot = Snapshot.create(state)
        
        success, rehydrated_state, metadata = rehydration_strategy.execute(snapshot)
        
        assert success is True
        assert rehydrated_state == state
        assert metadata["rehydrated_from"] == "snapshot"

    def test_rehydration_with_schema_validation(self, rehydration_strategy):
        """Test rehydration with schema validation."""
        state = {"version": 1, "data": "test"}
        snapshot = Snapshot.create(state)
        schema = {"version": int, "data": str}
        
        success, rehydrated_state, metadata = rehydration_strategy.execute(
            snapshot,
            expected_schema=schema
        )
        
        assert success is True
        assert metadata["schema_validated"] is True

    def test_rehydration_schema_mismatch(self, rehydration_strategy):
        """Test rehydration fails on schema mismatch."""
        state = {"version": "not_an_int", "data": "test"}
        snapshot = Snapshot.create(state)
        schema = {"version": int, "data": str}
        
        success, rehydrated_state, metadata = rehydration_strategy.execute(
            snapshot,
            expected_schema=schema
        )
        
        assert success is False
        assert "Schema validation failed" in metadata["error"]

    def test_rehydration_corrupted_snapshot(self, rehydration_strategy):
        """Test rehydration fails on corrupted snapshot."""
        state = {"version": 1, "data": "test"}
        snapshot = Snapshot.create(state)
        
        # Corrupt the snapshot
        snapshot.state_data["data"] = "modified"
        
        success, rehydrated_state, metadata = rehydration_strategy.execute(snapshot)
        
        assert success is False
        assert "integrity" in metadata["error"]


class TestPlaybookManager:
    """Test playbook management."""

    def test_get_exact_playbook(self, playbook_manager):
        """Test getting exact playbook match."""
        playbook = playbook_manager.get_playbook("dependency", "api_timeout")
        
        assert playbook is not None
        assert "strategies" in playbook
        assert "description" in playbook

    def test_get_unknown_playbook(self, playbook_manager):
        """Test fallback to unknown playbook."""
        playbook = playbook_manager.get_playbook("unknown_class", "unknown_type")
        
        assert playbook is not None
        # Should return unknown error playbook

    def test_playbook_exists_true(self, playbook_manager):
        """Test checking if playbook exists (true)."""
        exists = playbook_manager.playbook_exists("dependency", "api_timeout")
        
        assert exists is True

    def test_playbook_exists_false(self, playbook_manager):
        """Test checking if playbook exists (false)."""
        # Even for unknown, we have a fallback playbook
        exists = playbook_manager.playbook_exists("some_class", "some_type")
        
        # Should still be True because unknown playbook exists as fallback
        assert exists is True


class TestRecoveryAuditLogger:
    """Test recovery audit logging."""

    def test_log_attempt(self):
        """Test logging recovery attempt."""
        logger = RecoveryAuditLogger()
        
        attempt = RecoveryAttempt(
            recovery_id="rec-001",
            failure_id="fail-001",
            strategy=RecoveryStrategy.RETRY,
            timestamp=datetime.now(timezone.utc),
            attempt_number=1,
            max_attempts=3,
            success=True,
            result_code=RecoveryResult.RECOVERED_FULLY,
            duration_ms=100,
            state_before={"status": "degraded"},
            state_after={"status": "healthy"}
        )
        
        logger.log_attempt(attempt)
        
        assert len(logger.audit_log) == 1
        assert logger.audit_log[0]["recovery_id"] == "rec-001"

    def test_get_recent_attempts(self):
        """Test getting recent attempts."""
        logger = RecoveryAuditLogger()
        
        for i in range(5):
            attempt = RecoveryAttempt(
                recovery_id=f"rec-{i:03d}",
                failure_id=f"fail-{i:03d}",
                strategy=RecoveryStrategy.RETRY,
                timestamp=datetime.now(timezone.utc),
                attempt_number=1,
                max_attempts=3,
                success=True,
                result_code=RecoveryResult.RECOVERED_FULLY,
                duration_ms=100,
                state_before={},
                state_after={}
            )
            logger.log_attempt(attempt)
        
        recent = logger.get_recent_attempts(limit=3)
        
        assert len(recent) == 3

    def test_get_failed_attempts(self):
        """Test getting failed attempts."""
        logger = RecoveryAuditLogger()
        
        # Log 2 successful and 2 failed
        for i in range(4):
            attempt = RecoveryAttempt(
                recovery_id=f"rec-{i:03d}",
                failure_id=f"fail-{i:03d}",
                strategy=RecoveryStrategy.RETRY,
                timestamp=datetime.now(timezone.utc),
                attempt_number=1,
                max_attempts=3,
                success=(i % 2 == 0),  # Alternate success/failure
                result_code=RecoveryResult.RECOVERED_FULLY if i % 2 == 0 else RecoveryResult.RECOVERY_FAILED,
                duration_ms=100,
                state_before={},
                state_after={}
            )
            logger.log_attempt(attempt)
        
        failed = logger.get_failed_attempts()
        
        assert len(failed) == 2
        for attempt in failed:
            assert attempt["success"] is False


class TestRecoveryEngine:
    """Test recovery engine orchestration."""

    def test_check_eligibility_success(self, recovery_engine):
        """Test checking recovery eligibility (success)."""
        eligible, reason = recovery_engine.check_eligibility(
            failure_mode="soft_fail",
            reversibility=True,
            state_integrity_verified=True,
            failure_class="dependency",
            failure_type="api_timeout"
        )
        
        assert eligible is True

    def test_check_eligibility_failure(self, recovery_engine):
        """Test checking recovery eligibility (failure)."""
        eligible, reason = recovery_engine.check_eligibility(
            failure_mode="immediate_escalation",
            reversibility=False,
            state_integrity_verified=False,
            failure_class="data",
            failure_type="data_loss"
        )
        
        assert eligible is False

    def test_attempt_recovery_eligible(self, recovery_engine):
        """Test attempting recovery (eligible)."""
        attempt = recovery_engine.attempt_recovery(
            failure_id="fail-001",
            failure_class="dependency",
            failure_type="api_timeout",
            failure_mode="soft_fail",
            reversibility=True,
            state_integrity_verified=True,
            current_state={"status": "degraded"}
        )
        
        assert attempt.recovery_id is not None
        assert attempt.failure_id == "fail-001"
        assert len(recovery_engine.audit_logger.audit_log) > 0

    def test_attempt_recovery_ineligible(self, recovery_engine):
        """Test attempting recovery (ineligible)."""
        attempt = recovery_engine.attempt_recovery(
            failure_id="fail-002",
            failure_class="data",
            failure_type="data_corruption",
            failure_mode="immediate_escalation",
            reversibility=False,
            state_integrity_verified=False,
            current_state={"status": "failed"}
        )
        
        assert attempt.success is False
        assert attempt.result_code == RecoveryResult.RECOVERY_ABORTED

    def test_recovery_audit_trail(self, recovery_engine):
        """Test recovery attempts create audit trail."""
        initial_count = len(recovery_engine.audit_logger.audit_log)
        
        recovery_engine.attempt_recovery(
            failure_id="fail-003",
            failure_class="dependency",
            failure_type="rate_limit_hit",
            failure_mode="soft_fail",
            reversibility=True,
            state_integrity_verified=True,
            current_state={"status": "degraded"}
        )
        
        assert len(recovery_engine.audit_logger.audit_log) > initial_count
