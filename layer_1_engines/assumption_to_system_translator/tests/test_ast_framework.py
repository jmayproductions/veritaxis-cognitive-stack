"""
Tests for Assumption-to-System Translator (AST) Framework.
Covers all non-LLM components: data models, ledgers.

Note: contract.py has a broken dataclass (ContractDegradedMode has non-default
field 'fallback_priority' after default fields) which prevents importing the
contract module. Contract + ContractLedger tests are skipped.
workflow.py uses package-relative imports incompatible with the flat-import
style of the rest of the module, so WorkflowOrchestrator tests are skipped.
WorkflowState is testable as it has no relative import issues.
"""

import sys
import json
import tempfile
import pytest
from pathlib import Path
from datetime import datetime

# Add the module directory to sys.path for flat imports
MODULE_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(MODULE_DIR))

from assumption import Assumption
from ledger import AssumptionLedger
from logic import SystemLogic
from logic_ledger import LogicLedger
from failure import FailureTaxonomy
from failure_ledger import FailureLedger
from degradation import (
    DegradationStrategy, FallbackPriority, SystemMode, DegradedMode, ExitCriteria
)
from degradation_ledger import DegradationLedger
from telemetry import (
    TelemetryDomain, Signal, LogEvent, Metric, ConfidenceIndicator,
    RetentionRequirement, SeverityLevel, AuditImportance, AggregationMethod
)
from telemetry_ledger import TelemetryLedger


# ─── Fixtures ─────────────────────────────────────────────────────────────────

def make_assumption(id="A1", severity="High", clarity="Explicit", type="Technical"):
    return Assumption(
        id=id,
        statement=f"Users will authenticate with {id}",
        type=type,
        clarity=clarity,
        why_it_exists="System needs identity verification",
        what_breaks="All user actions fail without auth",
        severity=severity,
    )


def make_logic(assumption_id="A1", confidence="High", ready=True):
    return SystemLogic(
        assumption_id=assumption_id,
        assumption_statement="Users will authenticate",
        inputs=["user_token", "session_id"],
        conditions=["token is not None", "session_id is valid"],
        decision_logic=["IF token valid AND session active THEN allow"],
        outputs=["authenticated_user", "session_context"],
        failure_case="Token expired or invalid",
        fallback_strategy="Redirect to login page",
        confidence_level=confidence,
        implementation_ready=ready,
    )


def make_failure(fid="F1", severity="High", acceptable="No", detection="Immediate"):
    return FailureTaxonomy(
        failure_case_id=fid,
        originating_assumption_id="A1",
        failure_description=f"Auth token validation fails ({fid})",
        failure_class="Input Failure",
        trigger_signal="HTTP 401 spike",
        detection_method="Error rate monitoring",
        time_to_detection=detection,
        blast_radius=["External Users"],
        severity=severity,
        is_acceptable=acceptable,
        immediate_action="Alert on-call engineer",
        degraded_mode_behavior="Return cached session or guest mode",
        escalation_condition="Error rate > 5% for 5 minutes",
        automatic_recovery="Token refresh on next request",
        manual_recovery="Restart auth service",
        logging_requirement="Log all 401 events with user_id",
        retention_importance="90 days for compliance",
    )


def make_degradation(did="D1", failure_id="F1", priority=FallbackPriority.DEGRADE,
                     time_limited=True, manual=False):
    return DegradationStrategy(
        degradation_id=did,
        failure_case_id=failure_id,
        failure_class="Input Failure",
        severity="High",
        primary_mode=SystemMode(
            mode_name="Normal",
            allowed_capabilities=["auth", "data", "api"],
            disallowed_capabilities=[],
        ),
        degraded_mode=DegradedMode(
            entry_condition="Auth service unavailable",
            allowed_capabilities=["cached_session"],
            disabled_capabilities=["new_login", "password_reset"],
            user_facing_behavior="Show maintenance banner",
            data_handling_rules="Read-only mode, no writes",
            time_limit_minutes=30 if time_limited else None,
        ),
        fallback_priority=priority,
        exit_criteria=ExitCriteria(
            signals_required=["auth_service_healthy", "error_rate_normal"],
            manual_approval_required=manual,
            verification_steps=["Run smoke tests"],
        ),
    )


def make_telemetry_domain(tid="T1", domain="Inputs", cover_failures=None):
    domain_obj = TelemetryDomain(
        telemetry_id=tid,
        domain_name=domain,
        signals=[
            Signal(
                signal_name="auth_error_rate",
                description="Rate of auth failures",
                data_type="float",
                normal_range="< 0.01",
                failure_threshold="> 0.05",
                associated_failure_ids=cover_failures or ["F1"],
            )
        ],
        events=[
            LogEvent(
                event_name="auth_failure",
                trigger_condition="HTTP 401 received",
                required_fields=["user_id", "timestamp", "ip"],
                severity_level=SeverityLevel.ERROR,
            )
        ],
        metrics=[
            Metric(
                metric_name="auth_latency_p99",
                definition="99th percentile auth response time",
                aggregation_method=AggregationMethod.P99,
                alert_threshold="> 500ms",
            )
        ],
        confidence_indicators=[
            ConfidenceIndicator(
                indicator_name="token_freshness",
                meaning="How recent the auth token is",
                when_to_degrade="Token older than 1 hour",
            )
        ],
        retention_requirements=[
            RetentionRequirement(
                what_to_retain="All auth events",
                minimum_retention_days=90,
                audit_importance=AuditImportance.HIGH,
                reason="Compliance requirement",
            )
        ],
        covers_failure_ids=cover_failures or ["F1"],
    )
    return domain_obj



# ─── Assumption Tests ──────────────────────────────────────────────────────────

class TestAssumption:
    def test_create_basic(self):
        a = make_assumption()
        assert a.id == "A1"
        assert a.severity == "High"
        assert a.clarity == "Explicit"

    def test_created_at_defaults_to_now(self):
        a = make_assumption()
        assert isinstance(a.created_at, datetime)

    def test_to_dict_round_trip(self):
        a = make_assumption()
        d = a.to_dict()
        a2 = Assumption.from_dict(d)
        assert a2.id == a.id
        assert a2.statement == a.statement
        assert a2.severity == a.severity
        assert isinstance(a2.created_at, datetime)

    def test_to_dict_has_iso_date(self):
        a = make_assumption()
        d = a.to_dict()
        assert isinstance(d["created_at"], str)
        assert "T" in d["created_at"]

    def test_to_markdown(self):
        a = make_assumption()
        md = a.to_markdown()
        assert "A1" in md
        assert "High" in md
        assert "Explicit" in md

    def test_str_representation(self):
        a = make_assumption()
        s = str(a)
        assert "A1" in s
        assert "High" in s

    def test_optional_notes(self):
        a = make_assumption(id="A2")
        assert a.notes is None
        a.notes = "Important note"
        assert "Important" in a.to_markdown()

    def test_from_dict_with_string_date(self):
        d = make_assumption().to_dict()
        d["created_at"] = "2026-01-15T10:30:00"
        a = Assumption.from_dict(d)
        assert a.created_at.year == 2026


# ─── AssumptionLedger Tests ────────────────────────────────────────────────────

class TestAssumptionLedger:
    def test_create_empty(self):
        ledger = AssumptionLedger()
        assert len(ledger) == 0

    def test_add_single(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1"))
        assert len(ledger) == 1

    def test_add_batch(self):
        ledger = AssumptionLedger()
        ledger.add_assumptions([make_assumption("A1"), make_assumption("A2")])
        assert len(ledger) == 2

    def test_get_by_id(self):
        ledger = AssumptionLedger()
        a = make_assumption("A1")
        ledger.add_assumption(a)
        assert ledger.get_assumption("A1") is a

    def test_get_missing_returns_none(self):
        ledger = AssumptionLedger()
        assert ledger.get_assumption("MISSING") is None

    def test_get_all(self):
        ledger = AssumptionLedger()
        ledger.add_assumptions([make_assumption("A1"), make_assumption("A2")])
        all_a = ledger.get_all()
        assert len(all_a) == 2

    def test_get_by_severity(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", severity="High"))
        ledger.add_assumption(make_assumption("A2", severity="Low"))
        assert len(ledger.get_by_severity("High")) == 1
        assert len(ledger.get_by_severity("Low")) == 1

    def test_get_by_type(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", type="Technical"))
        ledger.add_assumption(make_assumption("A2", type="Business"))
        assert len(ledger.get_by_type("Technical")) == 1

    def test_get_by_clarity(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", clarity="Explicit"))
        ledger.add_assumption(make_assumption("A2", clarity="Implied"))
        assert len(ledger.get_by_clarity("Implied")) == 1

    def test_get_critical(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", severity="Existential"))
        ledger.add_assumption(make_assumption("A2", severity="High"))
        ledger.add_assumption(make_assumption("A3", severity="Low"))
        assert len(ledger.get_critical()) == 2

    def test_get_implied(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", clarity="Implied"))
        ledger.add_assumption(make_assumption("A2", clarity="Explicit"))
        assert len(ledger.get_implied()) == 1

    def test_update_assumption(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", severity="Low"))
        ledger.update_assumption("A1", severity="High")
        assert ledger.get_assumption("A1").severity == "High"

    def test_update_missing_raises(self):
        ledger = AssumptionLedger()
        with pytest.raises(KeyError):
            ledger.update_assumption("MISSING", severity="High")

    def test_delete_assumption(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1"))
        ledger.delete_assumption("A1")
        assert len(ledger) == 0

    def test_summary(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", severity="High", clarity="Explicit"))
        ledger.add_assumption(make_assumption("A2", severity="Low", clarity="Implied"))
        s = ledger.summary()
        assert s["total_assumptions"] == 2
        assert s["severity_distribution"]["High"] == 1
        assert s["implied_count"] == 1
        assert s["critical_count"] == 1

    def test_repr(self):
        ledger = AssumptionLedger()
        ledger.add_assumption(make_assumption("A1", severity="Existential"))
        r = repr(ledger)
        assert "1 assumptions" in r

    def test_save_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "ledger.json"
            ledger = AssumptionLedger(ledger_path=path)
            ledger.add_assumption(make_assumption("A1", severity="High"))
            ledger.save()
            assert path.exists()

            ledger2 = AssumptionLedger(ledger_path=path)
            assert len(ledger2) == 1
            assert ledger2.get_assumption("A1").severity == "High"

    def test_save_without_path_raises(self):
        ledger = AssumptionLedger()
        with pytest.raises(ValueError):
            ledger.save()

    def test_load_nonexistent_raises(self):
        ledger = AssumptionLedger()
        ledger.ledger_path = Path("/nonexistent/path/ledger.json")
        with pytest.raises(FileNotFoundError):
            ledger.load()


# ─── SystemLogic Tests ─────────────────────────────────────────────────────────

class TestSystemLogic:
    def test_create_basic(self):
        logic = make_logic()
        assert logic.assumption_id == "A1"
        assert logic.confidence_level == "High"

    def test_to_dict_round_trip(self):
        logic = make_logic()
        d = logic.to_dict()
        logic2 = SystemLogic.from_dict(d)
        assert logic2.assumption_id == logic.assumption_id
        assert logic2.inputs == logic.inputs

    def test_to_json(self):
        logic = make_logic()
        j = logic.to_json()
        data = json.loads(j)
        assert data["assumption_id"] == "A1"

    def test_to_yaml_like(self):
        logic = make_logic()
        y = logic.to_yaml_like()
        assert "A1" in y
        assert "Inputs:" in y
        assert "Conditions:" in y

    def test_to_pseudocode(self):
        logic = make_logic()
        pc = logic.to_pseudocode()
        assert "validate_assumption_A1" in pc
        assert "FAILURE HANDLING" in pc

    def test_get_test_spec(self):
        logic = make_logic()
        spec = logic.get_test_spec()
        assert spec["assumption_id"] == "A1"
        assert "test_name" in spec
        assert "failure_test" in spec

    def test_str_ready(self):
        logic = make_logic(ready=True)
        assert "✅" in str(logic)

    def test_str_not_ready(self):
        logic = make_logic(ready=False)
        assert "⚠️" in str(logic)

    def test_created_at_defaults(self):
        logic = make_logic()
        assert isinstance(logic.created_at, datetime)


# ─── LogicLedger Tests ─────────────────────────────────────────────────────────

class TestLogicLedger:
    def test_create_empty(self):
        ledger = LogicLedger()
        assert len(ledger) == 0

    def test_add_and_get(self):
        ledger = LogicLedger()
        logic = make_logic("A1")
        ledger.add_logic(logic)
        assert ledger.get_logic("A1") is logic

    def test_add_batch(self):
        ledger = LogicLedger()
        ledger.add_logic_batch([make_logic("A1"), make_logic("A2")])
        assert len(ledger) == 2

    def test_get_all(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1"))
        ledger.add_logic(make_logic("A2"))
        assert len(ledger.get_all()) == 2

    def test_get_by_confidence(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", confidence="High"))
        ledger.add_logic(make_logic("A2", confidence="Low"))
        assert len(ledger.get_by_confidence("High")) == 1
        assert len(ledger.get_high_confidence()) == 1
        assert len(ledger.get_low_confidence()) == 1

    def test_get_unimplementable(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", ready=True))
        ledger.add_logic(make_logic("A2", ready=False))
        assert len(ledger.get_unimplementable()) == 1
        assert len(ledger.get_implementable()) == 1

    def test_get_critical_path(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", confidence="High", ready=True))
        ledger.add_logic(make_logic("A2", confidence="Low", ready=False))
        cp = ledger.get_critical_path()
        assert any(l.assumption_id == "A1" for l in cp)

    def test_get_risk_path(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", confidence="High", ready=True))
        ledger.add_logic(make_logic("A2", confidence="Low", ready=False))
        rp = ledger.get_risk_path()
        assert any(l.assumption_id == "A2" for l in rp)

    def test_update_logic(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", confidence="Low"))
        ledger.update_logic("A1", confidence_level="High")
        assert ledger.get_logic("A1").confidence_level == "High"

    def test_update_missing_raises(self):
        ledger = LogicLedger()
        with pytest.raises(KeyError):
            ledger.update_logic("MISSING", confidence_level="High")

    def test_delete_logic(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1"))
        ledger.delete_logic("A1")
        assert len(ledger) == 0

    def test_summary(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", confidence="High", ready=True))
        s = ledger.summary()
        assert s["total_logic_objects"] == 1
        assert s["implementable_count"] == 1

    def test_implementation_status(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1", confidence="High", ready=True))
        status = ledger.implementation_status()
        assert "A1" in status["phase_1_ready"]

    def test_save_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "logic.json"
            ledger = LogicLedger(ledger_path=path)
            ledger.add_logic(make_logic("A1"))
            ledger.save()

            ledger2 = LogicLedger(ledger_path=path)
            assert len(ledger2) == 1
            assert ledger2.get_logic("A1").assumption_id == "A1"

    def test_repr(self):
        ledger = LogicLedger()
        ledger.add_logic(make_logic("A1"))
        r = repr(ledger)
        assert "LogicLedger" in r


# ─── FailureTaxonomy Tests ─────────────────────────────────────────────────────

class TestFailureTaxonomy:
    def test_create_basic(self):
        f = make_failure()
        assert f.failure_case_id == "F1"
        assert f.severity == "High"

    def test_to_dict_round_trip(self):
        f = make_failure()
        d = f.to_dict()
        f2 = FailureTaxonomy.from_dict(d)
        assert f2.failure_case_id == f.failure_case_id
        assert f2.severity == f.severity

    def test_is_critical(self):
        f_crit = make_failure(severity="Critical")
        f_exist = make_failure(severity="Existential")
        f_low = make_failure(severity="Low")
        assert f_crit.is_critical()
        assert f_exist.is_critical()
        assert not f_low.is_critical()

    def test_is_unacceptable(self):
        f_no = make_failure(acceptable="No")
        f_yes = make_failure(acceptable="Yes")
        assert f_no.is_unacceptable()
        assert not f_yes.is_unacceptable()

    def test_is_silent(self):
        f_silent = make_failure(detection="Silent")
        f_imm = make_failure(detection="Immediate")
        assert f_silent.is_silent()
        assert not f_imm.is_silent()

    def test_requires_hard_stop(self):
        f = make_failure()
        assert not f.requires_hard_stop()
        f.hard_stop_condition = "Data corruption detected"
        assert f.requires_hard_stop()

    def test_to_yaml_like(self):
        f = make_failure()
        y = f.to_yaml_like()
        assert "F1" in y
        assert "Input Failure" in y

    def test_to_incident_response(self):
        f = make_failure()
        ir = f.to_incident_response()
        assert "F1" in ir
        assert "Detection" in ir
        assert "Recovery" in ir

    def test_str_representation(self):
        f = make_failure()
        s = str(f)
        assert "F1" in s

    def test_created_at_defaults(self):
        f = make_failure()
        assert isinstance(f.created_at, datetime)


# ─── FailureLedger Tests ───────────────────────────────────────────────────────

class TestFailureLedger:
    def test_create_empty(self):
        ledger = FailureLedger()
        assert len(ledger) == 0

    def test_add_and_get(self):
        ledger = FailureLedger()
        f = make_failure("F1")
        ledger.add_failure(f)
        assert ledger.get_failure("F1") is f

    def test_add_batch(self):
        ledger = FailureLedger()
        ledger.add_failures_batch([make_failure("F1"), make_failure("F2")])
        assert len(ledger) == 2

    def test_get_all(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1"))
        assert len(ledger.get_all()) == 1

    def test_get_by_class(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1"))
        assert len(ledger.get_by_class("Input Failure")) == 1
        assert len(ledger.get_by_class("Logic Failure")) == 0

    def test_get_by_severity(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", severity="High"))
        ledger.add_failure(make_failure("F2", severity="Low"))
        assert len(ledger.get_by_severity("High")) == 1

    def test_get_unacceptable(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", acceptable="No"))
        ledger.add_failure(make_failure("F2", acceptable="Yes"))
        assert len(ledger.get_unacceptable()) == 1

    def test_get_acceptable(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", acceptable="Yes"))
        assert len(ledger.get_acceptable()) == 1

    def test_get_critical(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", severity="Critical"))
        ledger.add_failure(make_failure("F2", severity="Low"))
        assert len(ledger.get_critical()) == 1

    def test_get_silent(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", detection="Silent"))
        ledger.add_failure(make_failure("F2", detection="Immediate"))
        assert len(ledger.get_silent()) == 1

    def test_get_hard_stops(self):
        ledger = FailureLedger()
        f = make_failure("F1")
        f.hard_stop_condition = "stop"
        ledger.add_failure(f)
        ledger.add_failure(make_failure("F2"))
        assert len(ledger.get_hard_stops()) == 1

    def test_get_external_impact(self):
        ledger = FailureLedger()
        f = make_failure("F1")
        f.blast_radius = ["External Users"]
        ledger.add_failure(f)
        assert len(ledger.get_external_impact()) == 1

    def test_get_requiring_data_repair(self):
        ledger = FailureLedger()
        f = make_failure("F1")
        f.data_repair_required = True
        ledger.add_failure(f)
        ledger.add_failure(make_failure("F2"))
        assert len(ledger.get_requiring_data_repair()) == 1

    def test_update_failure(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", severity="Low"))
        ledger.update_failure("F1", severity="High")
        assert ledger.get_failure("F1").severity == "High"

    def test_update_missing_raises(self):
        ledger = FailureLedger()
        with pytest.raises(KeyError):
            ledger.update_failure("MISSING", severity="High")

    def test_delete_failure(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1"))
        ledger.delete_failure("F1")
        assert len(ledger) == 0

    def test_summary(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1", severity="Critical", acceptable="No", detection="Silent"))
        s = ledger.summary()
        assert s["total_failures"] == 1
        assert s["severity_distribution"]["Critical"] == 1
        assert s["unacceptable_count"] == 1
        assert s["silent_count"] == 1

    def test_risk_assessment(self):
        ledger = FailureLedger()
        f = make_failure("F1", acceptable="No", detection="Silent", severity="Critical")
        f.blast_radius = ["External Users", "Legal / Reputational"]
        ledger.add_failure(f)
        risk = ledger.risk_assessment()
        assert risk["total_failures"] == 1
        assert risk["unacceptable_failures"] == 1

    def test_save_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "failures.json"
            ledger = FailureLedger(ledger_path=path)
            ledger.add_failure(make_failure("F1"))
            ledger.save()

            ledger2 = FailureLedger(ledger_path=path)
            assert len(ledger2) == 1
            assert ledger2.get_failure("F1").failure_case_id == "F1"

    def test_repr(self):
        ledger = FailureLedger()
        ledger.add_failure(make_failure("F1"))
        r = repr(ledger)
        assert "FailureLedger" in r


# ─── DegradationStrategy Tests ────────────────────────────────────────────────

class TestDegradationStrategy:
    def test_create_basic(self):
        d = make_degradation()
        assert d.degradation_id == "D1"
        assert d.fallback_priority == FallbackPriority.DEGRADE

    def test_to_dict_round_trip(self):
        d = make_degradation()
        dd = d.to_dict()
        d2 = DegradationStrategy.from_dict(dd)
        assert d2.degradation_id == d.degradation_id
        assert d2.fallback_priority == d.fallback_priority

    def test_is_time_limited(self):
        d_limited = make_degradation(time_limited=True)
        d_open = make_degradation(time_limited=False)
        assert d_limited.is_time_limited()
        assert not d_open.is_time_limited()

    def test_requires_manual_recovery(self):
        d_manual = make_degradation(manual=True)
        d_auto = make_degradation(manual=False)
        assert d_manual.requires_manual_recovery()
        assert not d_auto.requires_manual_recovery()

    def test_is_shutdown_priority(self):
        d_shutdown = make_degradation(priority=FallbackPriority.SHUT_DOWN)
        d_degrade = make_degradation(priority=FallbackPriority.DEGRADE)
        assert d_shutdown.is_shutdown_priority()
        assert not d_degrade.is_shutdown_priority()

    def test_preserves_data(self):
        d = make_degradation()
        assert d.preserves_data()  # Default is "High"
        d.data_preservation_priority = "Low"
        assert not d.preserves_data()

    def test_preserves_trust(self):
        d = make_degradation()
        assert d.preserves_trust()  # Default is "High"

    def test_to_spec(self):
        d = make_degradation()
        spec = d.to_spec()
        assert "F1" in spec
        assert "Degrade" in spec

    def test_str_representation(self):
        d = make_degradation()
        s = str(d)
        assert "D1" in s
        assert "F1" in s

    def test_fallback_priority_enum(self):
        assert FallbackPriority.DEGRADE.value == "Degrade"
        assert FallbackPriority.FREEZE.value == "Freeze"
        assert FallbackPriority.ROLLBACK.value == "Rollback"
        assert FallbackPriority.SHUT_DOWN.value == "Shut Down"


class TestSystemModeAndDegradedMode:
    def test_system_mode_to_dict(self):
        mode = SystemMode(
            mode_name="Normal",
            allowed_capabilities=["a", "b"],
            disallowed_capabilities=["c"],
        )
        d = mode.to_dict()
        assert d["mode_name"] == "Normal"
        assert "a" in d["allowed_capabilities"]

    def test_degraded_mode_to_dict(self):
        dm = DegradedMode(
            entry_condition="DB down",
            allowed_capabilities=["read"],
            disabled_capabilities=["write"],
            user_facing_behavior="Read only",
            data_handling_rules="No writes",
            time_limit_minutes=60,
        )
        d = dm.to_dict()
        assert d["time_limit_minutes"] == 60

    def test_exit_criteria_to_dict(self):
        ec = ExitCriteria(
            signals_required=["db_healthy"],
            manual_approval_required=True,
            verification_steps=["smoke test"],
        )
        d = ec.to_dict()
        assert d["manual_approval_required"] is True
        assert "smoke test" in d["verification_steps"]


# ─── DegradationLedger Tests ───────────────────────────────────────────────────

class TestDegradationLedger:
    def test_create_empty(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            assert len(ledger.get_all()) == 0

    def test_add_and_get(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            d = make_degradation("D1")
            ledger.add_strategy(d)
            assert ledger.get_strategy("D1") is d

    def test_add_batch(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategies_batch([make_degradation("D1"), make_degradation("D2")])
            assert len(ledger.get_all()) == 2

    def test_get_by_failure_id(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1", failure_id="F1"))
            result = ledger.get_by_failure_id("F1")
            assert result is not None
            assert result.degradation_id == "D1"

    def test_get_by_priority(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1", priority=FallbackPriority.DEGRADE))
            ledger.add_strategy(make_degradation("D2", priority=FallbackPriority.SHUT_DOWN))
            assert len(ledger.get_by_priority(FallbackPriority.SHUT_DOWN)) == 1
            assert len(ledger.get_shutdown_required()) == 1

    def test_get_time_limited(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1", time_limited=True))
            ledger.add_strategy(make_degradation("D2", time_limited=False))
            assert len(ledger.get_time_limited()) == 1

    def test_get_manual_recovery(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1", manual=True))
            ledger.add_strategy(make_degradation("D2", manual=False))
            assert len(ledger.get_manual_recovery()) == 1

    def test_degradation_matrix(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1"))
            matrix = ledger.degradation_matrix()
            assert matrix["total_strategies"] == 1
            assert "by_priority" in matrix

    def test_recovery_complexity_score_empty(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            score = ledger.recovery_complexity_score()
            assert score["score"] == 0

    def test_recovery_complexity_score_with_data(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1", manual=True))
            score = ledger.recovery_complexity_score()
            assert score["manual_count"] == 1

    def test_save_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1"))
            ledger.save()
            assert path.exists()

            ledger2 = DegradationLedger(ledger_path=path)
            assert len(ledger2.get_all()) == 1
            assert ledger2.get_strategy("D1").degradation_id == "D1"

    def test_summary(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "degrade.json"
            ledger = DegradationLedger(ledger_path=path)
            ledger.add_strategy(make_degradation("D1"))
            s = ledger.summary()
            assert s["total_strategies"] == 1


# ─── Telemetry Tests ───────────────────────────────────────────────────────────

class TestTelemetryDataModel:
    def test_signal_to_dict(self):
        sig = Signal(
            signal_name="error_rate",
            description="Error rate",
            data_type="float",
            normal_range="< 0.01",
            failure_threshold="> 0.05",
            associated_failure_ids=["F1"],
        )
        d = sig.to_dict()
        assert d["signal_name"] == "error_rate"
        assert d["associated_failure_ids"] == ["F1"]

    def test_log_event_to_dict(self):
        ev = LogEvent(
            event_name="auth_fail",
            trigger_condition="401 response",
            required_fields=["user_id"],
            severity_level=SeverityLevel.ERROR,
        )
        d = ev.to_dict()
        assert d["severity_level"] == "Error"

    def test_metric_to_dict(self):
        m = Metric(
            metric_name="latency",
            definition="Response time",
            aggregation_method=AggregationMethod.P99,
            alert_threshold="> 500ms",
        )
        d = m.to_dict()
        assert d["aggregation_method"] == "P99"

    def test_confidence_indicator_to_dict(self):
        ci = ConfidenceIndicator(
            indicator_name="token_age",
            meaning="Age of auth token",
            when_to_degrade="Token > 1h old",
        )
        d = ci.to_dict()
        assert d["indicator_name"] == "token_age"

    def test_retention_requirement_to_dict(self):
        r = RetentionRequirement(
            what_to_retain="Auth events",
            minimum_retention_days=90,
            audit_importance=AuditImportance.HIGH,
            reason="Compliance",
        )
        d = r.to_dict()
        assert d["minimum_retention_days"] == 90
        assert d["audit_importance"] == "High"

    def test_telemetry_domain_to_dict(self):
        td = make_telemetry_domain()
        d = td.to_dict()
        assert d["telemetry_id"] == "T1"
        assert len(d["signals"]) == 1
        assert len(d["events"]) == 1

    def test_telemetry_domain_from_dict(self):
        td = make_telemetry_domain()
        d = td.to_dict()
        td2 = TelemetryDomain.from_dict(d)
        assert td2.telemetry_id == td.telemetry_id
        assert len(td2.signals) == len(td.signals)
        assert td2.signals[0].signal_name == td.signals[0].signal_name

    def test_signal_to_noise_ratio(self):
        td = make_telemetry_domain(cover_failures=["F1", "F2"])
        ratio = td.signal_to_noise_ratio()
        # 3 observability points (1 signal + 1 event + 1 metric) / 2 failures = 1.5
        assert ratio == 1.5

    def test_has_critical_logging_false(self):
        td = make_telemetry_domain()
        # Event has ERROR, not CRITICAL
        assert not td.has_critical_logging()

    def test_has_critical_logging_true(self):
        td = make_telemetry_domain()
        td.events[0].severity_level = SeverityLevel.CRITICAL
        assert td.has_critical_logging()

    def test_requires_long_retention(self):
        td = make_telemetry_domain()
        # retention is 90 days — requires_long_retention uses > 90, so false
        assert not td.requires_long_retention()
        td.retention_requirements[0].minimum_retention_days = 91
        assert td.requires_long_retention()

    def test_str_representation(self):
        td = make_telemetry_domain()
        s = str(td)
        assert "T1" in s
        assert "Inputs" in s

    def test_to_spec(self):
        td = make_telemetry_domain()
        spec = td.to_spec()
        assert "Signals:" in spec
        assert "Events to Log:" in spec
        assert "Metrics to Track:" in spec

    def test_severity_level_enum(self):
        assert SeverityLevel.CRITICAL.value == "Critical"
        assert SeverityLevel.DEBUG.value == "Debug"

    def test_audit_importance_enum(self):
        assert AuditImportance.HIGH.value == "High"
        assert AuditImportance.LOW.value == "Low"

    def test_aggregation_method_enum(self):
        assert AggregationMethod.P99.value == "P99"
        assert AggregationMethod.AVG.value == "Average"


# ─── TelemetryLedger Tests ─────────────────────────────────────────────────────

class TestTelemetryLedger:
    def test_create_empty(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            assert len(ledger.get_all()) == 0

    def test_add_and_get(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            td = make_telemetry_domain("T1")
            ledger.add_domain(td)
            assert ledger.get_domain("T1") is td

    def test_get_by_domain_name(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1", domain="Inputs"))
            result = ledger.get_by_domain_name("inputs")  # case insensitive
            assert result is not None

    def test_get_covering_failure(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1", cover_failures=["F1", "F2"]))
            covering = ledger.get_covering_failure("F1")
            assert len(covering) == 1

    def test_get_critical_logging(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            td = make_telemetry_domain("T1")
            td.events[0].severity_level = SeverityLevel.CRITICAL
            ledger.add_domain(td)
            assert len(ledger.get_critical_logging()) == 1

    def test_get_long_retention(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            td = make_telemetry_domain("T1")
            td.retention_requirements[0].minimum_retention_days = 91  # > 90 threshold
            ledger.add_domain(td)
            assert len(ledger.get_long_retention()) == 1

    def test_get_high_audit(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1"))
            assert len(ledger.get_high_audit()) == 1

    def test_coverage_analysis(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1", cover_failures=["F1"]))
            analysis = ledger.coverage_analysis()
            assert analysis["total_domains"] == 1
            assert analysis["failures_covered"] == 1
            assert analysis["total_signals"] == 1

    def test_silent_failures(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1", cover_failures=["F1"]))
            silent = ledger.silent_failures(["F1", "F2", "F3"])
            assert "F2" in silent
            assert "F3" in silent
            assert "F1" not in silent

    def test_observability_complexity(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1", cover_failures=["F1"]))
            oc = ledger.observability_complexity()
            assert "level" in oc
            assert oc["total_points"] > 0

    def test_retention_summary(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1"))
            rs = ledger.retention_summary()
            assert rs["total"] == 1
            assert rs["max_days"] == 90

    def test_save_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1"))
            ledger.save()

            ledger2 = TelemetryLedger(ledger_path=path)
            assert len(ledger2.get_all()) == 1
            assert ledger2.get_domain("T1").telemetry_id == "T1"

    def test_summary(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "telemetry.json"
            ledger = TelemetryLedger(ledger_path=path)
            ledger.add_domain(make_telemetry_domain("T1"))
            s = ledger.summary()
            assert s["total_domains"] == 1


# ─── AssumptionExtractor._parse_extraction (no API) ───────────────────────────

class TestAssumptionExtractorParser:
    """Test the parsing logic without calling the API."""

    def test_parse_valid_json(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        extractor.client = None  # Not needed for parse
        json_text = json.dumps({
            "assumptions": [
                {
                    "id": "A1",
                    "statement": "Users will sign up",
                    "type": "User Behavior",
                    "clarity": "Implied",
                    "why_it_exists": "Core assumption",
                    "what_breaks": "No users",
                    "severity": "Existential"
                }
            ]
        })
        results = extractor._parse_extraction(json_text)
        assert len(results) == 1
        assert results[0].id == "A1"
        assert results[0].severity == "Existential"

    def test_parse_invalid_json_raises(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        with pytest.raises(ValueError, match="No JSON found"):
            extractor._parse_extraction("This is not JSON at all")

    def test_parse_with_extra_text(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        json_part = json.dumps({"assumptions": [
            {"id": "A1", "statement": "Test", "type": "Technical",
             "clarity": "Explicit", "why_it_exists": "why", "what_breaks": "what",
             "severity": "Low"}
        ]})
        text_with_extra = f"Here is the analysis:\n{json_part}\n\nEnd of analysis."
        results = extractor._parse_extraction(text_with_extra)
        assert len(results) == 1

    def test_validate_quality_few_assumptions(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        assumptions = [make_assumption(f"A{i}", severity="High") for i in range(3)]
        quality = extractor.validate_quality(assumptions)
        assert any("Fewer than 8" in issue for issue in quality["quality_issues"])

    def test_validate_quality_no_high_severity(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        assumptions = [make_assumption(f"A{i}", severity="Low") for i in range(10)]
        quality = extractor.validate_quality(assumptions)
        assert any("No High/Existential" in issue for issue in quality["quality_issues"])

    def test_validate_quality_all_explicit(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        assumptions = [make_assumption(f"A{i}", clarity="Explicit", severity="High") for i in range(10)]
        quality = extractor.validate_quality(assumptions)
        assert any("explicit" in issue.lower() for issue in quality["quality_issues"])

    def test_validate_quality_clean(self):
        from extractor import AssumptionExtractor
        extractor = AssumptionExtractor.__new__(AssumptionExtractor)
        assumptions = []
        for i in range(10):
            a = make_assumption(f"A{i}", severity="High" if i < 5 else "Low",
                                clarity="Implied" if i < 3 else "Explicit")
            assumptions.append(a)
        quality = extractor.validate_quality(assumptions)
        assert quality["total_count"] == 10
        assert quality["quality_issues"] == []


