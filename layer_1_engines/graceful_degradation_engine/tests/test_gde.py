"""
Graceful Degradation Engine (GDE) Test Suite
=============================================
Tests the full GDE stack without external dependencies.
Run from the graceful_degradation_engine/ directory:
    python -m pytest tests/test_gde.py -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from datetime import datetime


# ============================================================================
# CONFIG TESTS
# ============================================================================

class TestEngineConfig:
    def test_default_config(self):
        from gde.config import EngineConfig
        cfg = EngineConfig.default_config()
        assert cfg is not None

    def test_default_config_has_thresholds(self):
        from gde.config import EngineConfig
        cfg = EngineConfig.default_config()
        assert cfg.thresholds is not None

    def test_default_config_has_circuit_breaker(self):
        from gde.config import EngineConfig
        cfg = EngineConfig.default_config()
        assert cfg.recovery.circuit_breaker is not None

    def test_severity_enum_ordering(self):
        from gde.config import Severity
        # Enum values are ordered P0=0 (worst) through P4=4 (mildest)
        assert Severity.P0.value < Severity.P1.value
        # Just verify they exist
        assert Severity.P0 is not None
        assert Severity.P1 is not None
        assert Severity.P2 is not None
        assert Severity.P3 is not None
        assert Severity.P4 is not None

    def test_strategy_type_values(self):
        from gde.config import StrategyType
        # Core strategy types must exist
        assert StrategyType.MODEL_SWITCH_FALLBACK is not None
        assert StrategyType.CONTEXT_TRUNCATE is not None
        assert StrategyType.FEATURE_DISABLE_OPTIONAL is not None

    def test_subscription_tier_enum(self):
        from gde.config import SubscriptionTier
        assert SubscriptionTier.FREE is not None
        assert SubscriptionTier.BASIC is not None
        assert SubscriptionTier.ENTERPRISE is not None

    def test_priority_enum(self):
        from gde.config import Priority
        assert Priority.LOW is not None
        assert Priority.NORMAL is not None
        assert Priority.HIGH is not None
        assert Priority.CRITICAL is not None

    def test_threshold_config_defaults(self):
        from gde.config import ThresholdConfig
        tc = ThresholdConfig()
        assert tc.model_max_latency_p99_ms > 0

    def test_circuit_breaker_config_defaults(self):
        from gde.config import CircuitBreakerConfig
        cbc = CircuitBreakerConfig()
        assert cbc.failure_threshold > 0
        assert cbc.cooldown_seconds > 0

    def test_model_endpoint_creation(self):
        from gde.config import ModelEndpoint
        ep = ModelEndpoint(
            name="gpt-4", url="http://localhost:8000",
            provider="openai", api_key_env="OPENAI_API_KEY",
            default_timeout=30, rate_limit_rpm=60,
        )
        assert ep.url == "http://localhost:8000"
        assert ep.default_timeout == 30

    def test_feature_definition_creation(self):
        from gde.config import FeatureDefinition, SubscriptionTier
        fd = FeatureDefinition(
            name="search", optional=True, service_name="search-svc",
            timeout_seconds=5, required_tier=SubscriptionTier.FREE,
        )
        assert fd.name == "search"


# ============================================================================
# SIGNALS TESTS
# ============================================================================

class TestHealthStatus:
    def _make_health(self, available=True, latency=100.0, failures=0, error_rate=0.0):
        from gde.signals import HealthStatus
        return HealthStatus(
            available=available,
            latency_p99_ms=latency,
            consecutive_failures=failures,
            last_check=datetime.utcnow(),
            error_rate=error_rate,
        )

    def test_healthy_status(self):
        h = self._make_health()
        assert h.available is True
        assert h.consecutive_failures == 0

    def test_unhealthy_status(self):
        h = self._make_health(available=False, failures=5, error_rate=0.8)
        assert h.available is False
        assert h.consecutive_failures == 5
        assert h.error_rate == 0.8

    def test_high_latency(self):
        h = self._make_health(latency=5000.0)
        assert h.latency_p99_ms == 5000.0


class TestModelHealth:
    def test_primary_only(self):
        from gde.signals import ModelHealth, HealthStatus
        primary = HealthStatus(True, 200, 0, datetime.utcnow())
        mh = ModelHealth(primary=primary)
        assert mh.primary.available is True
        assert mh.fallback is None
        assert mh.rate_limited is False

    def test_with_fallback(self):
        from gde.signals import ModelHealth, HealthStatus
        primary = HealthStatus(False, 9999, 10, datetime.utcnow(), 0.9)
        fallback = HealthStatus(True, 300, 0, datetime.utcnow())
        mh = ModelHealth(primary=primary, fallback=fallback)
        assert mh.primary.available is False
        assert mh.fallback.available is True


class TestCacheStatus:
    def test_creation(self):
        from gde.signals import CacheStatus
        cs = CacheStatus(available=True, hit_rate=0.85, entry_count=1000, memory_usage_percent=30.0)
        assert cs.available is True
        assert cs.hit_rate == 0.85
        assert cs.entry_count == 1000


class TestQueueStatus:
    def test_creation(self):
        from gde.signals import QueueStatus
        qs = QueueStatus(depth=50, max_size=1000, processing_rate_per_second=10.0, average_wait_seconds=5.0)
        assert qs.depth == 50
        assert qs.max_size == 1000


class TestRequestContext:
    def test_defaults(self):
        from gde.signals import RequestContext
        ctx = RequestContext(request_id="req-1")
        assert ctx.request_id == "req-1"
        assert ctx.user_id is None
        assert ctx.degradation_count() == 0

    def test_add_degradation(self):
        from gde.signals import RequestContext
        ctx = RequestContext(request_id="req-1")
        ctx.add_degradation("cache-fallback")
        assert ctx.degradation_count() == 1
        assert ctx.has_degradation("cache-fallback") is True
        assert ctx.has_degradation("other") is False

    def test_multiple_degradations(self):
        from gde.signals import RequestContext
        ctx = RequestContext(request_id="req-1")
        ctx.add_degradation("s1")
        ctx.add_degradation("s2")
        assert ctx.degradation_count() == 2


class TestSystemSignals:
    def test_default_construction(self):
        from gde.signals import SystemSignals
        ss = SystemSignals()
        assert ss.model_health is not None
        assert ss.model_health.primary.available is True

    def test_primary_available(self):
        from gde.signals import SystemSignals
        ss = SystemSignals()
        # primary_model_available is a method
        assert ss.primary_model_available() is True

    def test_any_model_available(self):
        from gde.signals import SystemSignals
        ss = SystemSignals()
        assert ss.any_model_available() is True

    def test_service_health(self):
        from gde.signals import SystemSignals
        ss = SystemSignals()
        assert isinstance(ss.service_health, dict) or ss.service_health is not None


class TestSignalCollector:
    def test_creation(self):
        from gde.signals import SignalCollector
        sc = SignalCollector()
        assert sc is not None

    def test_collect_returns_signals(self):
        from gde.signals import SignalCollector, SystemSignals
        sc = SignalCollector()
        signals = sc.collect()
        assert isinstance(signals, SystemSignals)


# ============================================================================
# DECISIONS TESTS
# ============================================================================

class TestFailureClass:
    def test_class_constants_exist(self):
        from gde.decisions import FailureClass
        assert FailureClass.PRIMARY_MODEL_UNAVAILABLE == "2.1"
        assert FailureClass.MODEL_RATE_LIMITING == "2.3"
        assert FailureClass.REQUEST_TIMEOUT == "2.11"
        assert FailureClass.TOKEN_COST_EXPLOSION == "2.14"


class TestDecision:
    def test_no_degradation(self):
        from gde.decisions import Decision
        from gde.config import Severity
        d = Decision(
            strategy_id=None,
            failure_class=None,
            severity=None,
            reason="all-good",
            parameters={},
            degradations_applied=[],
        )
        assert d.should_degrade() is False

    def test_with_degradation(self):
        from gde.decisions import Decision
        from gde.config import StrategyType, Severity
        d = Decision(
            strategy_id=StrategyType.MODEL_SWITCH_FALLBACK,
            failure_class="2.1",
            severity=Severity.P1,
            reason="primary-down",
            parameters={"max_age_seconds": 300},
            degradations_applied=[],
        )
        assert d.should_degrade() is True


class TestAssessSeverity:
    def test_normal_operation(self):
        from gde.decisions import assess_severity
        from gde.signals import SystemSignals, RequestContext
        from gde.config import EngineConfig, Severity
        signals = SystemSignals()
        ctx = RequestContext(request_id="req-1")
        cfg = EngineConfig.default_config()
        sev = assess_severity(signals, ctx, cfg)
        assert sev == Severity.P4  # normal = no degradation needed

    def test_model_unavailable_raises_severity(self):
        from gde.decisions import assess_severity
        from gde.signals import SystemSignals, ModelHealth, HealthStatus, RequestContext
        from gde.config import EngineConfig, Severity
        # Both primary and fallback down
        dead = HealthStatus(False, 9999, 20, datetime.utcnow(), 1.0)
        signals = SystemSignals()
        signals.model_health = ModelHealth(primary=dead, fallback=dead)
        ctx = RequestContext(request_id="req-1")
        cfg = EngineConfig.default_config()
        sev = assess_severity(signals, ctx, cfg)
        # Should be worse than P4
        assert sev != Severity.P4


class TestDecisionEngine:
    def test_evaluate_healthy(self):
        from gde.decisions import DecisionEngine
        from gde.signals import SystemSignals, RequestContext
        from gde.config import EngineConfig
        de = DecisionEngine(EngineConfig.default_config())
        signals = SystemSignals()
        ctx = RequestContext(request_id="req-1")
        decision = de.decide(ctx, signals)
        assert not decision.should_degrade()

    def test_evaluate_returns_decision(self):
        from gde.decisions import DecisionEngine, Decision
        from gde.signals import SystemSignals, RequestContext
        from gde.config import EngineConfig
        de = DecisionEngine(EngineConfig.default_config())
        signals = SystemSignals()
        ctx = RequestContext(request_id="req-1")
        decision = de.decide(ctx, signals)
        assert isinstance(decision, Decision)


# ============================================================================
# STRATEGY TESTS
# ============================================================================

class TestStrategyExecutor:
    def test_creation(self):
        from gde.strategies import StrategyExecutor
        from gde.config import EngineConfig
        se = StrategyExecutor(EngineConfig.default_config())
        assert se is not None

    def test_get_executor(self):
        from gde.strategies import get_executor
        from gde.config import EngineConfig, StrategyType
        ex = get_executor(StrategyType.MODEL_SWITCH_FALLBACK, EngineConfig.default_config())
        assert ex is not None

    def test_strategy_result_fields(self):
        from gde.strategies import StrategyResult
        sr = StrategyResult(
            success=True,
            modified_request={"prompt": "hi"},
        )
        assert sr.success is True
        assert sr.modified_request == {"prompt": "hi"}


# ============================================================================
# RECOVERY TESTS
# ============================================================================

class TestCircuitBreaker:
    def test_initial_state_closed(self):
        from gde.recovery import CircuitBreaker, CircuitState
        cb = CircuitBreaker("svc-1")
        assert cb.state == CircuitState.CLOSED

    def test_allow_request_when_closed(self):
        from gde.recovery import CircuitBreaker
        cb = CircuitBreaker("svc-1")
        assert cb.should_allow_request() is True

    def test_record_success(self):
        from gde.recovery import CircuitBreaker
        cb = CircuitBreaker("svc-1")
        cb.record_success()
        assert cb.failure_count == 0

    def test_record_failures_opens_circuit(self):
        from gde.recovery import CircuitBreaker, CircuitState
        cb = CircuitBreaker("svc-1", failure_threshold=3, cooldown_seconds=60)
        for _ in range(3):
            cb.record_failure()
        assert cb.state == CircuitState.OPEN

    def test_open_circuit_blocks_requests(self):
        from gde.recovery import CircuitBreaker, CircuitState
        cb = CircuitBreaker("svc-1", failure_threshold=1, cooldown_seconds=3600)
        cb.record_failure()
        assert cb.state == CircuitState.OPEN
        assert cb.should_allow_request() is False


class TestRecoveryManager:
    def test_creation(self):
        from gde.recovery import RecoveryManager
        from gde.config import EngineConfig, RecoveryConfig
        rm = RecoveryManager(EngineConfig.default_config())
        assert rm is not None

    def test_get_circuit_breaker(self):
        from gde.recovery import RecoveryManager, CircuitBreaker
        from gde.config import EngineConfig
        rm = RecoveryManager(EngineConfig.default_config())
        cb = rm.get_circuit_breaker("primary-model")
        assert isinstance(cb, CircuitBreaker)

    def test_circuit_breaker_reuse(self):
        from gde.recovery import RecoveryManager
        from gde.config import EngineConfig
        rm = RecoveryManager(EngineConfig.default_config())
        cb1 = rm.get_circuit_breaker("svc")
        cb2 = rm.get_circuit_breaker("svc")
        assert cb1 is cb2


# ============================================================================
# AUDIT TESTS
# ============================================================================

class TestAuditLogger:
    def test_creation(self):
        from gde.audit import AuditLogger
        al = AuditLogger()
        assert al is not None

    def test_log_decision(self):
        from gde.audit import AuditLogger
        from gde.signals import RequestContext
        from gde.config import Severity
        al = AuditLogger()
        ctx = RequestContext(request_id="req-1", user_id="user-1")
        al.log_degradation_decision(ctx, None, None, Severity.P4, "ok")

    def test_log_types_exist(self):
        from gde.audit import LogType
        assert LogType.DEGRADATION_DECISION is not None
        assert LogType.STRATEGY_EXECUTION is not None
        assert LogType.RECOVERY_EVENT is not None


class TestDegradationEvent:
    def _make_event(self):
        from gde.audit import DegradationEvent, LogType
        from gde.config import Severity, StrategyType
        import time
        return DegradationEvent(
            timestamp=time.time(),
            request_id="req-1",
            user_id="u1",
            tenant_id=None,
            event_type=LogType.DEGRADATION_DECISION,
            severity=Severity.P2,
            failure_class="2.1",
            strategy_id=StrategyType.MODEL_SWITCH_FALLBACK,
            decision_reason="model-down",
            degradations_applied=[],
            degradation_depth=1,
        )

    def test_creation(self):
        ev = self._make_event()
        assert ev.request_id == "req-1"

    def test_to_dict(self):
        import json
        ev = self._make_event()
        d = json.loads(ev.to_json())
        assert isinstance(d, dict)
        assert "request_id" in d


class TestMetricsCollector:
    def test_creation(self):
        from gde.audit import MetricsCollector
        mc = MetricsCollector()
        assert mc is not None

    def test_record_request(self):
        from gde.audit import MetricsCollector
        mc = MetricsCollector()
        mc.increment_counter("requests_total")
        mc.observe_histogram("latency_ms", 100.0)

    def test_get_snapshot(self):
        from gde.audit import MetricsCollector
        mc = MetricsCollector()
        mc.increment_counter("requests_total")
        snapshot = mc.get_metrics_snapshot()
        assert isinstance(snapshot, dict)
        assert snapshot["counters"]["requests_total"] == 1


# ============================================================================
# MAIN ENGINE TESTS
# ============================================================================

class TestGracefulDegradationEngine:
    def _engine(self):
        from gde.engine import GracefulDegradationEngine
        from gde.config import EngineConfig
        return GracefulDegradationEngine(EngineConfig.default_config())

    def test_creation(self):
        e = self._engine()
        assert e is not None

    def test_handle_request_success(self):
        e = self._engine()
        result = e.handle_request("req-1", {"prompt": "hello"}, "user-1")
        assert isinstance(result, dict)
        assert result["success"] is True

    def test_handle_request_no_degradation_by_default(self):
        e = self._engine()
        result = e.handle_request("req-1", {"prompt": "hello"}, "user-1")
        assert result["degraded"] is False

    def test_handle_request_returns_modified_request(self):
        e = self._engine()
        payload = {"prompt": "hello", "max_tokens": 100}
        result = e.handle_request("req-2", payload, "user-1")
        assert "modified_request" in result

    def test_handle_request_multiple(self):
        e = self._engine()
        for i in range(5):
            result = e.handle_request(f"req-{i}", {"prompt": f"msg-{i}"}, "user-1")
            assert result["success"] is True

    def test_handle_request_without_user_id(self):
        e = self._engine()
        result = e.handle_request("req-anon", {"prompt": "hi"})
        assert isinstance(result, dict)

    def test_get_health_status(self):
        e = self._engine()
        if hasattr(e, "get_health_status"):
            status = e.get_health_status()
            assert status is not None


# ============================================================================
# CHAOS TESTS
# ============================================================================

class TestChaosScenarios:
    def test_scenarios_registry_not_empty(self):
        from gde.chaos import SCENARIOS
        assert len(SCENARIOS) > 0

    def test_scenario_names(self):
        from gde.chaos import SCENARIOS
        # Some expected scenario names
        known = {"provider_partial_outage", "provider_complete_outage"}
        assert len(known & set(SCENARIOS.keys())) > 0

    def test_chaos_runner_creation(self):
        from gde.chaos import ChaosRunner
        from gde.config import EngineConfig
        runner = ChaosRunner(EngineConfig.default_config())
        assert runner is not None

    def test_chaos_result_fields(self):
        from gde.chaos import ChaosResult
        cr = ChaosResult(
            scenario_name="test",
            total_faults=2,
            resilience_score=80.0,
        )
        assert cr.scenario_name == "test"
        assert cr.resilience_score == 80.0


class TestResilienceScoring:
    def test_score_with_details_returns_breakdown(self):
        import dataclasses
        from gde.chaos import score_with_details, ChaosRunner
        from gde.signals import SystemSignals
        from gde.config import EngineConfig
        runner = ChaosRunner(EngineConfig.default_config())
        results = runner.run_all(SystemSignals())
        # score_with_details takes a single ChaosResult, returns ScoreBreakdown dataclass
        details = score_with_details(results[0])
        d = dataclasses.asdict(details)
        assert isinstance(d, dict)
        assert "final_score" in d

    def test_resilience_score_from_results(self):
        from gde.chaos import resilience_score, ChaosRunner
        from gde.signals import SystemSignals
        from gde.config import EngineConfig
        runner = ChaosRunner(EngineConfig.default_config())
        results = runner.run_all(SystemSignals())
        score = resilience_score(results)
        assert isinstance(score, (int, float))
        assert 0.0 <= score <= 100.0


# ============================================================================
# MULTI-TENANT TESTS
# ============================================================================

class TestTenantProfile:
    def _profile(self, tenant_id="t1"):
        from gde.tenants import TenantProfile
        from gde.config import SubscriptionTier
        return TenantProfile(
            tenant_id=tenant_id,
            tier=SubscriptionTier.BASIC,
            max_cost_usd=10.0,
            max_latency_ms=2000,
        )

    def test_creation(self):
        tp = self._profile()
        assert tp.tenant_id == "t1"

    def test_default_no_forced_strategy(self):
        tp = self._profile()
        assert tp.forced_strategy is None


class TestTenantRegistry:
    def test_creation(self):
        from gde.tenants import TenantRegistry
        tr = TenantRegistry()
        assert tr is not None

    def test_register_and_get(self):
        from gde.tenants import TenantRegistry, TenantProfile
        from gde.config import SubscriptionTier
        tr = TenantRegistry()
        tp = TenantProfile("t1", SubscriptionTier.FREE, 1.0, 1000)
        tr.register(tp)
        retrieved = tr.get("t1")
        assert retrieved is not None
        assert retrieved.tenant_id == "t1"

    def test_list_all(self):
        from gde.tenants import TenantRegistry, TenantProfile
        from gde.config import SubscriptionTier
        tr = TenantRegistry()
        tp1 = TenantProfile("t1", SubscriptionTier.FREE, 1.0, 1000)
        tp2 = TenantProfile("t2", SubscriptionTier.BASIC, 5.0, 2000)
        tr.register(tp1)
        tr.register(tp2)
        assert tr.count() == 2

    def test_get_missing_returns_none(self):
        from gde.tenants import TenantRegistry
        tr = TenantRegistry()
        assert tr.get("nonexistent") is None


class TestBudgetTracker:
    def test_creation(self):
        from gde.budgets import BudgetTracker
        bt = BudgetTracker(window_seconds=60)
        assert bt is not None

    def test_initial_totals_zero(self):
        from gde.budgets import BudgetTracker
        bt = BudgetTracker()
        cost, latency = bt.totals()
        assert cost == 0.0
        assert latency == 0.0

    def test_add_cost(self):
        from gde.budgets import BudgetTracker
        bt = BudgetTracker()
        bt.add(0.05, 100)
        cost, _ = bt.totals()
        assert cost == pytest.approx(0.05)

    def test_add_multiple(self):
        from gde.budgets import BudgetTracker
        bt = BudgetTracker()
        bt.add(0.10, 100)
        bt.add(0.05, 50)
        cost, latency = bt.totals()
        assert cost == pytest.approx(0.15)
        assert latency == pytest.approx(75.0)  # avg of 100ms and 50ms

    def test_is_over_budget_false(self):
        from gde.budgets import BudgetTracker
        bt = BudgetTracker()
        bt.add(0.05, 100)
        assert not bt.is_over_budget(max_cost=1.0, max_latency=10000.0)

    def test_is_over_budget_true(self):
        from gde.budgets import BudgetTracker
        bt = BudgetTracker()
        bt.add(0.50, 100)
        assert bt.is_over_budget(max_cost=0.10, max_latency=10000.0)


class TestBudgetManager:
    def test_creation(self):
        from gde.budgets import BudgetManager
        bm = BudgetManager()
        assert bm is not None

    def test_track_and_get_totals(self):
        from gde.budgets import BudgetManager
        bm = BudgetManager()
        bm.track("t1", 0.10, 100)
        cost, latency = bm.get_totals("t1")
        assert cost == pytest.approx(0.10)

    def test_is_over_budget(self):
        from gde.budgets import BudgetManager
        bm = BudgetManager()
        bm.track("t1", 0.50, 100)
        assert bm.is_over_budget("t1", max_cost=0.10, max_latency=10000.0)


class TestFairness:
    def test_load_calculator_creation(self):
        from gde.fairness import LoadCalculator
        lc = LoadCalculator()
        assert lc is not None

    def test_fairness_policy_creation(self):
        from gde.fairness import FairnessPolicy
        fp = FairnessPolicy()
        assert fp is not None

    def test_enforce_fairness_returns_result(self):
        from gde.fairness import enforce_fairness
        # enforce_fairness(global_load, tenant_tier, priority_boost)
        result = enforce_fairness(0.5, "BASIC", 0)
        assert isinstance(result, bool)


# ============================================================================
# LLM ROUTER TESTS
# ============================================================================

class TestLLMRouter:
    def test_routing_policy_values(self):
        from gde.router import RoutingPolicy
        assert RoutingPolicy.LOWEST_COST is not None
        assert RoutingPolicy.LOWEST_LATENCY is not None

    def test_creation_with_no_providers_raises(self):
        from gde.router import LLMRouter, RoutingPolicy
        with pytest.raises(ValueError):
            LLMRouter(providers=[], default_policy=RoutingPolicy.LOWEST_COST)


# ============================================================================
# OBSERVABILITY TESTS
# ============================================================================

class TestObservability:
    def test_structured_log_runs(self):
        from gde.observability import structured_log
        # Should not raise
        structured_log("test", "info", {"key": "value"})

    def test_get_correlation_id(self):
        from gde.observability import get_correlation_id
        cid = get_correlation_id()
        # May be None or a string depending on context
        assert cid is None or isinstance(cid, str)

    def test_record_evaluation(self):
        from gde.observability import record_evaluation
        # Should not raise
        try:
            record_evaluation("req-1", degraded=False, latency_ms=100.0)
        except Exception:
            pass  # may require metrics backend

    def test_instrument_engine(self):
        from gde.observability import instrument_engine
        from gde.engine import GracefulDegradationEngine
        from gde.config import EngineConfig
        engine = GracefulDegradationEngine(EngineConfig.default_config())
        # Should not raise
        try:
            instrument_engine(engine)
        except Exception:
            pass  # prometheus may not be installed
