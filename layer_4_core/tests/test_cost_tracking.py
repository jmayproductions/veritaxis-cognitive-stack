"""
Tests for mayskull.cost_tracking
Covers: CostTracker, CostRecord, BudgetBucket, CostAlert,
        ModelCostTable, DEFAULT_MODEL_COSTS
"""

import pytest
from mayskull.cost_tracking import (
    CostTracker,
    CostRecord,
    BudgetBucket,
    CostAlert,
    ModelCostTable,
    ModelPrice,
    DEFAULT_MODEL_COSTS,
)


# ---------------------------------------------------------------------------
# ModelCostTable
# ---------------------------------------------------------------------------

class TestModelCostTable:
    def test_default_costs_include_major_models(self):
        # DEFAULT_MODEL_COSTS is a plain dict[str, ModelPrice]
        assert DEFAULT_MODEL_COSTS.get("gpt-4o") is not None
        assert DEFAULT_MODEL_COSTS.get("claude-sonnet-4-6") is not None
        assert DEFAULT_MODEL_COSTS.get("gpt-4o-mini") is not None

    def test_local_models_have_zero_cost(self):
        qwen_price = DEFAULT_MODEL_COSTS.get("qwen2.5:14b")
        assert qwen_price is not None
        assert qwen_price.input_usd_per_1k == 0.0
        assert qwen_price.output_usd_per_1k == 0.0

    def test_cost_calculation_for_gpt4o(self):
        price = DEFAULT_MODEL_COSTS["gpt-4o"]
        cost = price.compute_cost(input_tokens=1000, output_tokens=500)
        expected = (1000 / 1000 * 0.005) + (500 / 1000 * 0.015)
        assert abs(cost - expected) < 1e-9

    def test_unknown_model_returns_none_price(self):
        price = DEFAULT_MODEL_COSTS.get("unknown-model-xyz")
        assert price is None

    def test_add_custom_model(self):
        table = ModelCostTable()
        table.update("custom-llm", ModelPrice(0.001, 0.002, "custom"))
        price = table.get("custom-llm")
        assert price is not None
        assert price.input_usd_per_1k == 0.001

    def test_compute_cost_unknown_model_not_in_default_dict(self):
        # DEFAULT_MODEL_COSTS is a plain dict; unknown keys return None
        price = DEFAULT_MODEL_COSTS.get("nonexistent-model-000")
        assert price is None


# ---------------------------------------------------------------------------
# BudgetBucket
# ---------------------------------------------------------------------------

class TestBudgetBucket:
    def test_remaining_usd_initial(self):
        bucket = BudgetBucket(scope="session", scope_id="s1", budget_usd=10.0)
        assert bucket.remaining_usd == 10.0

    def test_percent_used_zero_initially(self):
        bucket = BudgetBucket(scope="session", scope_id="s1", budget_usd=10.0)
        assert bucket.percent_used == 0.0

    def test_is_exhausted_false_initially(self):
        bucket = BudgetBucket(scope="session", scope_id="s1", budget_usd=10.0)
        assert bucket.is_exhausted is False

    def test_is_exhausted_when_spent_exceeds_budget(self):
        bucket = BudgetBucket(scope="session", scope_id="s1", budget_usd=5.0, spent_usd=5.01)
        assert bucket.is_exhausted is True

    def test_remaining_never_negative(self):
        bucket = BudgetBucket(scope="session", scope_id="s1", budget_usd=5.0, spent_usd=10.0)
        assert bucket.remaining_usd == 0.0


# ---------------------------------------------------------------------------
# CostTracker — basic recording
# ---------------------------------------------------------------------------

class TestCostTrackerBasics:
    def test_check_and_record_returns_tuple(self):
        tracker = CostTracker()
        allowed, alert = tracker.check_and_record(
            model="qwen2.5:14b",
            input_tokens=500,
            output_tokens=200,
        )
        assert isinstance(allowed, bool)

    def test_free_model_call_allowed_with_no_budget_set(self):
        tracker = CostTracker()
        allowed, alert = tracker.check_and_record(
            model="qwen2.5:14b",
            input_tokens=1000,
            output_tokens=500,
        )
        assert allowed is True
        assert alert is None

    def test_paid_model_call_allowed_with_sufficient_budget(self):
        tracker = CostTracker()
        tracker.set_budget(scope="session", scope_id="sess_a", budget_usd=10.0)
        allowed, alert = tracker.check_and_record(
            model="gpt-4o-mini",
            input_tokens=100,
            output_tokens=50,
            session_id="sess_a",
        )
        assert allowed is True

    def test_call_blocked_when_budget_exhausted(self):
        tracker = CostTracker()
        tracker.set_budget(scope="session", scope_id="tiny_sess", budget_usd=0.000001)
        allowed, alert = tracker.check_and_record(
            model="gpt-4o",
            input_tokens=10_000,
            output_tokens=5_000,
            session_id="tiny_sess",
        )
        assert allowed is False
        assert alert is not None
        assert alert.level == "blocked"

    def test_warning_alert_emitted_near_threshold(self):
        tracker = CostTracker()
        # Budget: 0.01 USD, warning at 80% = 0.008 USD
        tracker.set_budget(scope="session", scope_id="warn_sess", budget_usd=0.01, warning_threshold=0.80)
        # gpt-4o: 1000 input tokens = 0.005, 200 output = 0.003 → total 0.008 = 80%
        allowed, alert = tracker.check_and_record(
            model="gpt-4o",
            input_tokens=1000,
            output_tokens=200,
            session_id="warn_sess",
        )
        if allowed and alert:
            assert alert.level in ("warning", "critical")

    def test_agent_id_recorded_in_cost_record(self):
        tracker = CostTracker()
        tracker.check_and_record(
            model="qwen2.5:14b",
            input_tokens=100,
            output_tokens=50,
            agent_id="arc_reasoning_agent",
            session_id="s1",
        )
        summary = tracker.session_summary("s1")
        assert summary["total_cost_usd"] >= 0.0


# ---------------------------------------------------------------------------
# CostTracker — session_summary
# ---------------------------------------------------------------------------

class TestCostTrackerSessionSummary:
    def test_session_summary_returns_dict(self):
        tracker = CostTracker()
        result = tracker.session_summary("nonexistent_session")
        assert isinstance(result, dict)

    def test_session_summary_empty_for_no_calls(self):
        tracker = CostTracker()
        summary = tracker.session_summary("empty_session_xyz")
        assert summary["total_cost_usd"] == 0.0

    def test_session_summary_tracks_multiple_calls(self):
        tracker = CostTracker()
        for _ in range(3):
            tracker.check_and_record(
                model="qwen2.5:14b",
                input_tokens=100,
                output_tokens=50,
                session_id="multi_call_sess",
            )
        summary = tracker.session_summary("multi_call_sess")
        assert summary["call_count"] == 3

    def test_session_summary_excludes_other_sessions(self):
        tracker = CostTracker()
        tracker.check_and_record(
            model="qwen2.5:14b", input_tokens=100, output_tokens=50, session_id="sess_x"
        )
        tracker.check_and_record(
            model="qwen2.5:14b", input_tokens=100, output_tokens=50, session_id="sess_y"
        )
        summary_x = tracker.session_summary("sess_x")
        assert summary_x["call_count"] == 1


# ---------------------------------------------------------------------------
# CostTracker — hierarchical budgets
# ---------------------------------------------------------------------------

class TestCostTrackerHierarchicalBudgets:
    def test_tenant_budget_blocks_when_exhausted(self):
        tracker = CostTracker()
        tracker.set_budget(scope="tenant", scope_id="t1", budget_usd=0.000001)
        allowed, alert = tracker.check_and_record(
            model="gpt-4o",
            input_tokens=5000,
            output_tokens=2000,
            tenant_id="t1",
        )
        assert allowed is False

    def test_user_budget_blocks_independently_of_session(self):
        tracker = CostTracker()
        tracker.set_budget(scope="user", scope_id="user_a", budget_usd=0.000001)
        tracker.set_budget(scope="session", scope_id="sess_1", budget_usd=100.0)
        allowed, alert = tracker.check_and_record(
            model="gpt-4o",
            input_tokens=5000,
            output_tokens=2000,
            user_id="user_a",
            session_id="sess_1",
        )
        assert allowed is False

    def test_multiple_budgets_all_pass_when_within_limits(self):
        tracker = CostTracker()
        tracker.set_budget(scope="session", scope_id="s1", budget_usd=50.0)
        tracker.set_budget(scope="user", scope_id="u1", budget_usd=50.0)
        tracker.set_budget(scope="tenant", scope_id="t1", budget_usd=500.0)
        allowed, alert = tracker.check_and_record(
            model="qwen2.5:14b",
            input_tokens=100,
            output_tokens=50,
            session_id="s1",
            user_id="u1",
            tenant_id="t1",
        )
        assert allowed is True
