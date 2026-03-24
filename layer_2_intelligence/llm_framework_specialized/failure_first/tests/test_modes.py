"""Tests for FFAP Section 3: Failure Modes."""
import pytest
from datetime import datetime, timedelta
from ffap.modes import (
    FailureMode,
    ModeDecision,
    ModeSelector,
    PermissionManager,
    EscalationGuardrails,
    FailureModeHandler,
    ModeResponse,
)


@pytest.fixture
def mode_selector():
    """Create mode selector with test data."""
    return ModeSelector()


@pytest.fixture
def permission_manager():
    """Create permission manager with default permissions."""
    return PermissionManager()


@pytest.fixture
def escalation_guardrails():
    """Create escalation guardrails with default limits."""
    return EscalationGuardrails()


@pytest.fixture
def failure_handler():
    """Create failure mode handler."""
    return FailureModeHandler()


class TestModeSelector:
    """Test mode selection logic."""

    def test_rule_r001_existential_severity(self, mode_selector):
        """R001: Existential severity → immediate_escalation."""
        decision = mode_selector.select_mode(
            failure_class="security",
            failure_type="data_breach",
            severity="existential",
            reversibility=False,
            blast_radius="organization",
            confidence=0.95,
            state_integrity=False,
        )
        assert decision.mode == FailureMode.IMMEDIATE_ESCALATION
        assert decision.rule_id == "R001"
        assert decision.override_allowed is False

    def test_rule_r002_security_high_severity(self, mode_selector):
        """R002: Security + high/critical → immediate_escalation."""
        decision = mode_selector.select_mode(
            failure_class="security",
            failure_type="auth_breach",
            severity="high",
            reversibility=False,
            blast_radius="service",
            confidence=0.9,
            state_integrity=False,
        )
        assert decision.mode == FailureMode.IMMEDIATE_ESCALATION
        assert decision.rule_id == "R002"

    def test_rule_r003_irreversible_system_blast(self, mode_selector):
        """R003: Irreversible + system/org blast → hard_stop."""
        decision = mode_selector.select_mode(
            failure_class="data",
            failure_type="data_corruption",
            severity="critical",
            reversibility=False,
            blast_radius="system",
            confidence=0.9,
            state_integrity=False,
        )
        assert decision.mode == FailureMode.HARD_STOP
        assert decision.rule_id == "R003"
        assert decision.override_allowed is False

    def test_rule_r004_data_integrity_violations(self, mode_selector):
        """R004: Data integrity violations → hard_stop."""
        decision = mode_selector.select_mode(
            failure_class="data",
            failure_type="schema_drift",
            severity="high",
            reversibility=True,
            blast_radius="service",
            confidence=0.85,
            state_integrity=False,
        )
        assert decision.mode == FailureMode.HARD_STOP
        assert decision.rule_id == "R004"

    def test_rule_r005_runaway_recursion(self, mode_selector):
        """R005: Runaway recursion/infinite loop → hard_stop."""
        decision = mode_selector.select_mode(
            failure_class="agent",
            failure_type="runaway_recursion",
            severity="high",
            reversibility=True,
            blast_radius="service",
            confidence=0.9,
            state_integrity=True,
        )
        assert decision.mode == FailureMode.HARD_STOP
        assert decision.rule_id == "R005"
        assert decision.override_allowed is False

    def test_rule_r006_high_confidence_reversible(self, mode_selector):
        """R006: High/critical + confidence≥0.8 + reversible → hard_stop."""
        decision = mode_selector.select_mode(
            failure_class="infra",
            failure_type="memory_exhausted",
            severity="high",
            reversibility=True,
            blast_radius="service",
            confidence=0.85,
            state_integrity=True,
        )
        assert decision.mode == FailureMode.HARD_STOP
        assert decision.rule_id == "R006"

    def test_rule_r007_low_confidence_soft_fail(self, mode_selector):
        """R007: Low/medium + reversible + confidence<0.8 → soft_fail."""
        decision = mode_selector.select_mode(
            failure_class="dependency",
            failure_type="api_timeout",
            severity="medium",
            reversibility=True,
            blast_radius="user",
            confidence=0.75,
            state_integrity=True,
        )
        assert decision.mode == FailureMode.SOFT_FAIL
        assert decision.rule_id == "R007"
        assert decision.override_allowed is True

    def test_rule_r008_agent_with_state_integrity(self, mode_selector):
        """R008: Agent failures + state_integrity → soft_fail."""
        decision = mode_selector.select_mode(
            failure_class="agent",
            failure_type="low_confidence",
            severity="medium",
            reversibility=True,
            blast_radius="user",
            confidence=0.8,
            state_integrity=True,
        )
        assert decision.mode == FailureMode.SOFT_FAIL
        assert decision.rule_id == "R008"

    def test_rule_r009_dependency_bounded_radius(self, mode_selector):
        """R009: Dependency failures + bounded radius → soft_fail."""
        decision = mode_selector.select_mode(
            failure_class="dependency",
            failure_type="rate_limit_hit",
            severity="medium",
            reversibility=True,
            blast_radius="user",
            confidence=0.85,
            state_integrity=True,
        )
        assert decision.mode == FailureMode.SOFT_FAIL
        assert decision.rule_id == "R009"

    def test_rule_r010_critical_org_blast(self, mode_selector):
        """R010: Critical + org blast radius → immediate_escalation."""
        # Note: This matches R003 first (irreversible + org blast)
        # R003 has higher priority than R010, so we get HARD_STOP
        decision = mode_selector.select_mode(
            failure_class="data",
            failure_type="data_loss",
            severity="critical",
            reversibility=False,
            blast_radius="organization",
            confidence=0.9,
            state_integrity=False,
        )
        # R003 takes precedence (priority 3 < priority 10)
        assert decision.mode == FailureMode.HARD_STOP
        assert decision.rule_id == "R003"

    def test_rule_r999_default_hard_stop(self, mode_selector):
        """R999: Default → hard_stop when uncertain."""
        decision = mode_selector.select_mode(
            failure_class="unknown",
            failure_type="unknown_error",
            severity="unknown",
            reversibility=False,
            blast_radius="unknown",
            confidence=0.5,
            state_integrity=False,
        )
        assert decision.mode == FailureMode.HARD_STOP
        assert decision.rule_id == "R999"

    def test_response_matrix_lookup(self, mode_selector):
        """Test response matrix hint lookup."""
        hint = mode_selector.get_response_hint("infra", "disk_full")
        assert hint == "hard_stop"

        hint = mode_selector.get_response_hint("dependency", "api_timeout")
        assert hint == "soft_fail"

        hint = mode_selector.get_response_hint("security", "auth_breach")
        assert hint in ["hard_stop", "immediate_escalation"]


class TestPermissionManager:
    """Test permission management."""

    def test_initial_permissions(self, permission_manager):
        """Test all permissions granted initially."""
        for permission in permission_manager.permissions:
            assert permission_manager.check_permission(permission)

    def test_soft_fail_revokes_dangerous_permissions(self, permission_manager):
        """Test soft fail strips dangerous permissions."""
        revoked = permission_manager.enter_soft_fail()

        assert "write_access" in revoked
        assert "external_calls" in revoked
        assert "irreversible_actions" in revoked
        assert "state_mutation" in revoked
        assert "privileged_operations" in revoked

        assert not permission_manager.check_permission("write_access")
        assert not permission_manager.check_permission("external_calls")
        assert not permission_manager.check_permission("irreversible_actions")

    def test_soft_fail_preserves_safe_permissions(self, permission_manager):
        """Test soft fail keeps read/monitoring permissions."""
        permission_manager.enter_soft_fail()

        assert permission_manager.check_permission("read_access")
        assert permission_manager.check_permission("internal_queries")
        assert permission_manager.check_permission("logging")
        assert permission_manager.check_permission("monitoring")

    def test_exit_soft_fail_restores_permissions(self, permission_manager):
        """Test exiting soft fail restores all permissions."""
        permission_manager.enter_soft_fail()
        restored = permission_manager.exit_soft_fail()

        assert len(restored) == 5
        for permission in permission_manager.permissions:
            assert permission_manager.check_permission(permission)


class TestEscalationGuardrails:
    """Test escalation rate limiting and duplicate suppression."""

    def test_first_escalation_allowed(self, escalation_guardrails):
        """Test first escalation always allowed."""
        allowed, _ = escalation_guardrails.can_escalate(
            failure_type="security_breach", confidence=0.95
        )
        assert allowed

    def test_low_confidence_blocked(self, escalation_guardrails):
        """Test low confidence escalations blocked."""
        allowed, reason = escalation_guardrails.can_escalate(
            failure_type="security_breach", confidence=0.7
        )
        assert not allowed
        assert "Confidence" in reason

    def test_rate_limit_enforcement(self, escalation_guardrails):
        """Test rate limiting (3/hour)."""
        # First 3 escalations allowed
        for i in range(3):
            allowed, _ = escalation_guardrails.can_escalate(
                failure_type=f"failure_{i}", confidence=0.95
            )
            assert allowed
            escalation_guardrails.record_escalation(f"failure_{i}")

        # 4th escalation blocked
        allowed, reason = escalation_guardrails.can_escalate(
            failure_type="failure_4", confidence=0.95
        )
        assert not allowed
        assert "Rate limit" in reason

    def test_duplicate_suppression(self, escalation_guardrails):
        """Test duplicate suppression (5 min window)."""
        failure_type = "security_breach"

        # First escalation allowed
        allowed, _ = escalation_guardrails.can_escalate(failure_type, 0.95)
        assert allowed
        escalation_guardrails.record_escalation(failure_type)

        # Duplicate within 5 min blocked
        allowed, reason = escalation_guardrails.can_escalate(failure_type, 0.95)
        assert not allowed
        assert "Duplicate" in reason

    def test_duplicate_allowed_after_window(self, escalation_guardrails):
        """Test duplicate allowed after 5 min window."""
        failure_type = "security_breach"

        # Record escalation 6 minutes ago
        past_time = datetime.now() - timedelta(minutes=6)
        escalation_guardrails.suppressed_duplicates[failure_type] = past_time

        # Duplicate now allowed
        allowed, _ = escalation_guardrails.can_escalate(failure_type, 0.95)
        assert allowed

    def test_rate_limit_resets_after_hour(self, escalation_guardrails):
        """Test rate limit resets after 1 hour."""
        # Record 3 escalations 61 minutes ago
        past_time = datetime.now() - timedelta(minutes=61)
        for i in range(3):
            escalation_guardrails.escalation_history.append(past_time)

        # New escalation allowed (old ones expired)
        allowed, _ = escalation_guardrails.can_escalate("new_failure", 0.95)
        assert allowed


class TestFailureModeHandler:
    """Test complete failure mode handling."""

    def test_soft_fail_response(self, failure_handler):
        """Test soft fail mode execution."""
        response = failure_handler.handle_failure(
            failure_class="dependency",
            failure_type="api_timeout",
            severity="medium",
            reversibility=True,
            blast_radius="user",
            confidence=0.75,
            state_integrity=True,
        )

        assert response.mode == FailureMode.SOFT_FAIL
        assert "permissions_stripped" in response.actions_taken
        assert "fallback_enabled" in response.actions_taken
        assert response.state_change_requested == "degraded"
        assert response.escalation_triggered is False
        assert len(response.permissions_changed) > 0

    def test_hard_stop_response(self, failure_handler):
        """Test hard stop mode execution."""
        response = failure_handler.handle_failure(
            failure_class="data",
            failure_type="data_corruption",
            severity="critical",
            reversibility=False,
            blast_radius="system",
            confidence=0.9,
            state_integrity=False,
        )

        assert response.mode == FailureMode.HARD_STOP
        assert "state_frozen" in response.actions_taken
        assert "request_processing_stopped" in response.actions_taken
        assert response.state_change_requested == "failed"
        assert response.escalation_triggered is False
        assert response.metadata.get("manual_recovery_required") is True

    def test_immediate_escalation_response(self, failure_handler):
        """Test immediate escalation mode execution."""
        response = failure_handler.handle_failure(
            failure_class="security",
            failure_type="data_breach",
            severity="existential",
            reversibility=False,
            blast_radius="organization",
            confidence=0.95,
            state_integrity=False,
        )

        assert response.mode == FailureMode.IMMEDIATE_ESCALATION
        assert "component_isolated" in response.actions_taken
        assert "pagerduty_triggered" in response.actions_taken
        assert response.state_change_requested == "isolated"
        assert response.escalation_triggered is True
        assert response.metadata.get("response_sla_minutes") == 5

    def test_escalation_blocked_by_guardrails(self, failure_handler):
        """Test escalation blocked when rate limit hit."""
        # Trigger 3 escalations
        for i in range(3):
            failure_handler.handle_failure(
                failure_class="security",
                failure_type=f"breach_{i}",
                severity="existential",
                reversibility=False,
                blast_radius="organization",
                confidence=0.95,
                state_integrity=False,
            )

        # 4th escalation should be blocked - falls back to hard_stop
        response = failure_handler.handle_failure(
            failure_class="security",
            failure_type="breach_4",
            severity="existential",
            reversibility=False,
            blast_radius="organization",
            confidence=0.95,
            state_integrity=False,
        )

        # When escalation blocked, falls back to hard_stop
        assert response.mode == FailureMode.HARD_STOP
        assert response.escalation_triggered is False
        assert "escalation_blocked_reason" in response.metadata


class TestModeTransitions:
    """Test mode transition rules."""

    def test_healthy_to_degraded_allowed(self, failure_handler):
        """Test healthy → degraded transition (soft fail)."""
        response = failure_handler.handle_failure(
            failure_class="dependency",
            failure_type="api_timeout",
            severity="medium",
            reversibility=True,
            blast_radius="user",
            confidence=0.75,
            state_integrity=True,
        )

        assert response.state_change_requested == "degraded"

    def test_degraded_to_failed_allowed(self, failure_handler):
        """Test degraded → failed transition (hard stop timeout)."""
        response = failure_handler.handle_failure(
            failure_class="infra",
            failure_type="memory_exhausted",
            severity="high",
            reversibility=True,
            blast_radius="service",
            confidence=0.85,
            state_integrity=True,
        )

        assert response.state_change_requested == "failed"

    def test_any_to_isolated_allowed(self, failure_handler):
        """Test any → isolated transition (immediate escalation)."""
        response = failure_handler.handle_failure(
            failure_class="security",
            failure_type="data_breach",
            severity="existential",
            reversibility=False,
            blast_radius="organization",
            confidence=0.95,
            state_integrity=False,
        )

        assert response.state_change_requested == "isolated"


class TestFailureModeEnum:
    """Test FailureMode enum properties."""

    def test_soft_fail_properties(self):
        """Test soft fail mode properties."""
        mode = FailureMode.SOFT_FAIL
        assert mode.automation_allowed is True
        assert mode.human_involvement_required is False

    def test_hard_stop_properties(self):
        """Test hard stop mode properties."""
        mode = FailureMode.HARD_STOP
        assert mode.automation_allowed is False
        assert mode.human_involvement_required is True

    def test_immediate_escalation_properties(self):
        """Test immediate escalation mode properties."""
        mode = FailureMode.IMMEDIATE_ESCALATION
        assert mode.automation_allowed is False
        assert mode.human_involvement_required is True
