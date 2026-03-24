"""
Tests for SECTION 5 — HUMAN ESCALATION & INCIDENT CONTEXT
"Wake Humans Only When It Matters — and Arm Them Properly"
"""

import pytest
from datetime import datetime, timedelta, timezone

from ffap.escalation import (
    EscalationEligibility,
    EscalationConfidence,
    PreDiagnosisEngine,
    EscalationRateLimiter,
    IncidentContext,
    EscalationEngine,
    SystemState,
    RecoveryAction,
    OperatorIdentity,
    HumanOverride,
    OverrideType,
    OverrideOutcome,
    EscalationChannel,
    SafetyLevel,
    PreDiagnosis,
    RecommendedAction,
)


# ============================================================================
# TEST ESCALATION ELIGIBILITY
# ============================================================================

class TestEscalationEligibility:
    """Test escalation eligibility checking"""
    
    def test_eligible_hard_stop(self):
        """Hard stop with high confidence → eligible"""
        eligible, reason = EscalationEligibility.is_eligible(
            failure_mode="hard_stop",
            recovery_exhausted=False,
            legal_or_financial_risk=False,
            confidence_score=0.92
        )
        assert eligible is True
        assert reason is None
    
    def test_eligible_recovery_exhausted(self):
        """Recovery exhausted → eligible"""
        eligible, reason = EscalationEligibility.is_eligible(
            failure_mode="soft_fail",
            recovery_exhausted=True,
            legal_or_financial_risk=False,
            confidence_score=0.85
        )
        assert eligible is True
    
    def test_eligible_immediate_escalation(self):
        """Immediate escalation mode → eligible"""
        eligible, reason = EscalationEligibility.is_eligible(
            failure_mode="immediate_escalation",
            recovery_exhausted=False,
            legal_or_financial_risk=True,
            confidence_score=0.98
        )
        assert eligible is True
    
    def test_blocked_low_confidence(self):
        """Low confidence → blocked"""
        eligible, reason = EscalationEligibility.is_eligible(
            failure_mode="hard_stop",
            recovery_exhausted=False,
            legal_or_financial_risk=False,
            confidence_score=0.65
        )
        assert eligible is False
        assert "below threshold" in reason
    
    def test_blocked_no_trigger(self):
        """No trigger met → blocked"""
        eligible, reason = EscalationEligibility.is_eligible(
            failure_mode="soft_fail",
            recovery_exhausted=False,
            legal_or_financial_risk=False,
            confidence_score=0.90
        )
        assert eligible is False
        assert "No escalation trigger" in reason
    
    def test_channel_selection_high(self):
        """Critical + global → HIGH channel"""
        channel = EscalationEligibility.select_channel(
            severity="critical",
            blast_radius="global",
            failure_mode="hard_stop"
        )
        assert channel == EscalationChannel.HIGH
    
    def test_channel_selection_medium(self):
        """Medium severity → MEDIUM channel"""
        channel = EscalationEligibility.select_channel(
            severity="medium",
            blast_radius="user_specific",
            failure_mode="soft_fail"
        )
        assert channel == EscalationChannel.MEDIUM
    
    def test_channel_selection_low(self):
        """Low severity + isolated → LOW channel"""
        channel = EscalationEligibility.select_channel(
            severity="low",
            blast_radius="isolated",
            failure_mode="soft_fail"
        )
        assert channel == EscalationChannel.LOW


# ============================================================================
# TEST ESCALATION CONFIDENCE SCORING
# ============================================================================

class TestEscalationConfidence:
    """Test confidence score calculation"""
    
    def test_high_confidence_scenario(self):
        """Perfect signals + critical + global → high confidence"""
        score = EscalationConfidence.calculate_score(
            signal_agreement=1.0,
            severity_level="critical",
            blast_radius="global",
            historical_match=0.87
        )
        assert score >= 0.8
        assert score == 0.97
    
    def test_medium_confidence_scenario(self):
        """Partial agreement + high + regional → medium confidence"""
        score = EscalationConfidence.calculate_score(
            signal_agreement=0.67,
            severity_level="high",
            blast_radius="regional",
            historical_match=0.5
        )
        assert score < 0.8
        assert score == 0.69
    
    def test_low_confidence_scenario(self):
        """Poor signals + medium + isolated → low confidence"""
        score = EscalationConfidence.calculate_score(
            signal_agreement=0.33,
            severity_level="medium",
            blast_radius="isolated",
            historical_match=0.0
        )
        assert score < 0.5
        assert score == 0.31
    
    def test_score_range(self):
        """Score should be between 0.0 and 1.0"""
        score = EscalationConfidence.calculate_score(
            signal_agreement=1.0,
            severity_level="critical",
            blast_radius="global",
            historical_match=1.0
        )
        assert 0.0 <= score <= 1.0


# ============================================================================
# TEST PRE-DIAGNOSIS ENGINE
# ============================================================================

class TestPreDiagnosisEngine:
    """Test hypothesis generation"""
    
    def test_api_timeout_diagnosis(self):
        """API timeout with strong evidence → high confidence diagnosis"""
        evidence = [
            "API response time p95: 5000ms (baseline: 100ms)",
            "Network connection errors: 47 in last 60 seconds",
            "Similar pattern in incident INC-2024-1203",
            "No application errors in logs",
            "CPU usage normal at 35%"
        ]
        
        diagnosis = PreDiagnosisEngine.generate_diagnosis(
            failure_type="api_timeout",
            evidence=evidence
        )
        
        assert diagnosis.probable_cause is not None
        assert "timeout" in diagnosis.probable_cause.lower()
        assert diagnosis.confidence >= 0.6
        assert len(diagnosis.alternative_causes) > 0
        assert len(diagnosis.supporting_evidence) == len(evidence)
        assert len(diagnosis.next_diagnostic_steps) > 0
    
    def test_memory_exhaustion_diagnosis(self):
        """Memory exhaustion → specific diagnosis"""
        evidence = [
            "Memory usage: 98% (baseline 45%)",
            "Cache size: 15GB (expected max 1GB)",
            "Deploy #4523 changed cache config 2 hours ago"
        ]
        
        diagnosis = PreDiagnosisEngine.generate_diagnosis(
            failure_type="memory_exhausted",
            evidence=evidence
        )
        
        assert "memory" in diagnosis.probable_cause.lower()
        assert diagnosis.confidence >= 0.6
    
    def test_novel_failure_low_confidence(self):
        """Novel failure with limited evidence → low confidence"""
        evidence = [
            "Error rate elevated to 15%",
            "No clear pattern in logs"
        ]
        
        diagnosis = PreDiagnosisEngine.generate_diagnosis(
            failure_type="unknown_error",
            evidence=evidence
        )
        
        assert diagnosis.confidence <= 0.7
        assert "Novel" in diagnosis.alternative_causes[0] or "unknown" in diagnosis.probable_cause.lower()
    
    def test_contradicting_evidence_lowers_confidence(self):
        """Contradicting evidence → lower confidence"""
        evidence = ["API timeout detected", "High latency observed"]
        contradicting = ["Provider status page shows all systems operational"]
        
        diagnosis = PreDiagnosisEngine.generate_diagnosis(
            failure_type="api_timeout",
            evidence=evidence,
            contradicting_evidence=contradicting
        )
        
        assert len(diagnosis.contradicting_evidence) == 1


# ============================================================================
# TEST ESCALATION RATE LIMITER
# ============================================================================

class TestEscalationRateLimiter:
    """Test rate limiting to prevent burnout"""
    
    def test_first_escalation_allowed(self):
        """First escalation → allowed"""
        limiter = EscalationRateLimiter()
        base_time = datetime(2026, 1, 5, 14, 0, 0, tzinfo=timezone.utc)
        
        allowed, reason = limiter.is_allowed(
            failure_class="dependency",
            severity="medium",
            current_time=base_time
        )
        assert allowed is True
        assert reason is None
    
    def test_cooldown_blocks_duplicate(self):
        """Same failure class within cooldown → blocked"""
        limiter = EscalationRateLimiter(cooldown_minutes=30)
        base_time = datetime(2026, 1, 5, 14, 0, 0, tzinfo=timezone.utc)
        
        # First escalation
        limiter.record_escalation("dependency", "medium", base_time.isoformat())
        
        # Second escalation 10 minutes later (within 30 min cooldown)
        allowed, reason = limiter.is_allowed(
            failure_class="dependency",
            severity="medium",
            current_time=base_time + timedelta(minutes=10)
        )
        assert allowed is False
        assert "Cooldown active" in reason
    
    def test_critical_bypasses_cooldown(self):
        """Critical severity → bypasses cooldown"""
        limiter = EscalationRateLimiter(cooldown_minutes=30)
        base_time = datetime(2026, 1, 5, 14, 0, 0, tzinfo=timezone.utc)
        
        # First escalation
        limiter.record_escalation("dependency", "medium", base_time.isoformat())
        
        # Critical escalation 10 minutes later (should bypass cooldown)
        allowed, reason = limiter.is_allowed(
            failure_class="dependency",
            severity="critical",
            current_time=base_time + timedelta(minutes=10)
        )
        assert allowed is True
    
    def test_hourly_limit_enforced(self):
        """4th escalation in hour → blocked"""
        limiter = EscalationRateLimiter(max_pages_per_hour=3)
        base_time = datetime(2026, 1, 5, 14, 0, 0, tzinfo=timezone.utc)
        
        # Record 3 escalations
        for i in range(3):
            limiter.record_escalation(
                f"class_{i}",
                "medium",
                (base_time + timedelta(minutes=i * 10)).isoformat()
            )
        
        # 4th escalation should be blocked
        allowed, reason = limiter.is_allowed(
            failure_class="new_class",
            severity="medium",
            current_time=base_time + timedelta(minutes=40)
        )
        assert allowed is False
        assert "Rate limit exceeded" in reason
    
    def test_daily_limit_enforced(self):
        """21st escalation in day → blocked"""
        limiter = EscalationRateLimiter(max_pages_per_day=20, max_pages_per_hour=100)
        base_time = datetime(2026, 1, 5, 0, 0, 0, tzinfo=timezone.utc)
        
        # Record 20 escalations throughout the day
        for i in range(20):
            limiter.record_escalation(
                f"class_{i}",
                "medium",
                (base_time + timedelta(hours=i)).isoformat()
            )
        
        # 21st escalation should be blocked
        allowed, reason = limiter.is_allowed(
            failure_class="new_class",
            severity="medium",
            current_time=base_time + timedelta(hours=23)
        )
        assert allowed is False
        assert "Daily limit exceeded" in reason


# ============================================================================
# TEST INCIDENT CONTEXT
# ============================================================================

class TestIncidentContext:
    """Test incident context preservation"""
    
    def test_lock_evidence(self):
        """Evidence locking preserves all data"""
        context = IncidentContext("test-incident-123")
        
        context.lock_evidence(
            logs=["log1.txt", "log2.txt"],
            metrics={"p95": 500, "error_rate": 0.15},
            snapshots=["snap1", "snap2"],
            traces=["trace1", "trace2"]
        )
        
        assert context.locked_at is not None
        assert len(context.preserved_logs) == 2
        assert context.preserved_metrics["p95"] == 500
        assert len(context.preserved_snapshots) == 2
        assert len(context.preserved_traces) == 2
    
    def test_forensic_data_format(self):
        """Forensic data includes all required fields"""
        context = IncidentContext("test-incident-123")
        context.lock_evidence(logs=["log1"])
        
        forensic = context.get_forensic_data()
        
        assert "logs_location" in forensic
        assert "metrics_snapshot" in forensic
        assert "state_snapshots" in forensic
        assert "locked_at" in forensic


# ============================================================================
# TEST ESCALATION ENGINE
# ============================================================================

class TestEscalationEngine:
    """Test complete escalation orchestration"""
    
    def test_successful_escalation(self):
        """Eligible incident → successful escalation with payload"""
        engine = EscalationEngine()
        
        current_state = SystemState(
            state="hard_stop",
            health_score=0.15,
            active_failures=3,
            services_affected=["payment_api"],
            uptime_seconds=86400,
            last_healthy_timestamp="2026-01-05T14:23:45Z",
            automation_locked=True
        )
        
        actions_attempted = [
            RecoveryAction(
                strategy="retry",
                timestamp="2026-01-05T14:25:12Z",
                result="recovery_failed",
                details="Max retry attempts exceeded"
            )
        ]
        
        escalated, payload, reason = engine.attempt_escalation(
            incident_id="test-incident-123",
            failure_class="dependency",
            failure_type="api_timeout",
            severity="high",
            blast_radius="regional",
            failure_mode="hard_stop",
            current_state=current_state,
            actions_attempted=actions_attempted,
            actions_blocked=[],
            recovery_exhausted=True,
            evidence=["API timeout detected"]
        )
        
        assert escalated is True
        assert payload is not None
        assert payload.incident_id == "test-incident-123"
        assert payload.confidence_score >= 0.8
        assert len(payload.recommended_next_steps) > 0
    
    def test_blocked_escalation_low_confidence(self):
        """Low confidence → escalation blocked"""
        engine = EscalationEngine()
        
        current_state = SystemState(
            state="soft_fail",
            health_score=0.70,
            active_failures=1,
            services_affected=["api"],
            uptime_seconds=1000,
            last_healthy_timestamp="2026-01-05T14:00:00Z"
        )
        
        escalated, payload, reason = engine.attempt_escalation(
            incident_id="test-incident-456",
            failure_class="infrastructure",
            failure_type="unknown",
            severity="low",
            blast_radius="isolated",
            failure_mode="soft_fail",
            current_state=current_state,
            actions_attempted=[],
            actions_blocked=[],
            recovery_exhausted=False,
            legal_or_financial_risk=False
        )
        
        assert escalated is False
        assert payload is None
        assert reason is not None
    
    def test_rate_limit_blocks_escalation(self):
        """Rate limit exceeded → escalation blocked"""
        engine = EscalationEngine()
        engine.rate_limiter.max_pages_per_hour = 1
        
        current_state = SystemState(
            state="hard_stop",
            health_score=0.15,
            active_failures=1,
            services_affected=["api"],
            uptime_seconds=100,
            last_healthy_timestamp="2026-01-05T14:00:00Z"
        )
        
        # First escalation (should succeed)
        escalated1, _, _ = engine.attempt_escalation(
            incident_id="incident-1",
            failure_class="dependency",
            failure_type="api_timeout",
            severity="critical",  # High severity for high confidence
            blast_radius="global",  # Global for high confidence
            failure_mode="hard_stop",
            current_state=current_state,
            actions_attempted=[],
            actions_blocked=[],
            recovery_exhausted=True
        )
        assert escalated1 is True
        
        # Second escalation (should be blocked by rate limit)
        escalated2, _, reason2 = engine.attempt_escalation(
            incident_id="incident-2",
            failure_class="dependency",
            failure_type="api_timeout",
            severity="high",  # High severity (but not critical, won't bypass)
            blast_radius="global",  # High confidence to pass confidence check
            failure_mode="hard_stop",
            current_state=current_state,
            actions_attempted=[],
            actions_blocked=[],
            recovery_exhausted=True
        )
        assert escalated2 is False
        assert "Rate limit" in reason2 or "Cooldown" in reason2
    
    def test_override_tracking(self):
        """Human overrides are recorded in audit log"""
        engine = EscalationEngine()
        
        state_before = SystemState(
            state="hard_stop",
            health_score=0.15,
            active_failures=3,
            services_affected=["api"],
            uptime_seconds=1000,
            last_healthy_timestamp="2026-01-05T14:00:00Z",
            automation_locked=True
        )
        
        state_after = SystemState(
            state="degraded",
            health_score=0.75,
            active_failures=1,
            services_affected=["api"],
            uptime_seconds=1000,
            last_healthy_timestamp="2026-01-05T14:30:00Z",
            automation_locked=False
        )
        
        operator = OperatorIdentity(
            user_id="alice@company.com",
            role="oncall_engineer",
            authentication_method="mfa",
            session_id="sess_123",
            source_ip="192.168.1.1"
        )
        
        override = HumanOverride(
            override_id="override-123",
            incident_id="incident-123",
            timestamp=datetime.utcnow().isoformat() + "Z",
            operator_identity=operator,
            override_type=OverrideType.APPROVE_ROLLBACK,
            justification="Snapshot verified, invariants validated",
            system_state_before=state_before,
            system_state_after=state_after,
            action_taken="Executed rollback to snapshot_v3",
            outcome=OverrideOutcome.SUCCESS_FULLY_RECOVERED,
            duration_ms=45000
        )
        
        engine.record_override(override)
        
        history = engine.get_override_history()
        assert len(history) == 1
        assert history[0].override_id == "override-123"
        assert history[0].outcome == OverrideOutcome.SUCCESS_FULLY_RECOVERED
    
    def test_escalation_creates_audit_log(self):
        """Successful escalation creates audit log entry"""
        engine = EscalationEngine()
        
        current_state = SystemState(
            state="hard_stop",
            health_score=0.15,
            active_failures=1,
            services_affected=["api"],
            uptime_seconds=100,
            last_healthy_timestamp="2026-01-05T14:00:00Z"
        )
        
        engine.attempt_escalation(
            incident_id="test-incident",
            failure_class="dependency",
            failure_type="api_timeout",
            severity="high",
            blast_radius="regional",
            failure_mode="hard_stop",
            current_state=current_state,
            actions_attempted=[],
            actions_blocked=[],
            recovery_exhausted=True
        )
        
        recent = engine.get_recent_escalations(limit=1)
        assert len(recent) > 0
        assert recent[0]["incident_id"] == "test-incident"


# ============================================================================
# TEST RECOMMENDED ACTIONS
# ============================================================================

class TestRecommendedActions:
    """Test action recommendations and safety levels"""
    
    def test_safe_action_properties(self):
        """Safe actions have correct properties"""
        action = RecommendedAction(
            action="Investigate logs",
            safety_level=SafetyLevel.SAFE,
            rationale="Non-invasive, no system impact",
            estimated_impact="Diagnostic information only"
        )
        
        assert action.safety_level == SafetyLevel.SAFE
        assert "Non-invasive" in action.rationale
    
    def test_caution_action_properties(self):
        """Caution actions warn of risks"""
        action = RecommendedAction(
            action="Restart service",
            safety_level=SafetyLevel.CAUTION,
            rationale="May clear transient state, loses in-flight requests",
            estimated_impact="2-5 minute downtime"
        )
        
        assert action.safety_level == SafetyLevel.CAUTION
        assert "loses" in action.rationale.lower() or "downtime" in action.estimated_impact.lower()
    
    def test_forbidden_action_properties(self):
        """Forbidden actions clearly marked"""
        action = RecommendedAction(
            action="Edit database directly",
            safety_level=SafetyLevel.FORBIDDEN,
            rationale="Bypasses invariants, high corruption risk",
            estimated_impact="Data integrity violation"
        )
        
        assert action.safety_level == SafetyLevel.FORBIDDEN
        assert "corruption" in action.rationale.lower() or "violation" in action.estimated_impact.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
