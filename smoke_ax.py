"""
smoke_ax.py — Smoke tests for Stack AX (Institutional Decay)
22 tests: EliteOversightAnalyzer, InstitutionalDriftDetector, IDI aggregate, routing.
"""
import pytest


# ---------------------------------------------------------------------------
# EliteOversightAnalyzer (6)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def eoi():
    from layer_2_intelligence.elite_oversight import EliteAccountabilityScorer
    return EliteAccountabilityScorer()


@pytest.fixture(scope="module")
def eoi_result(eoi):
    return eoi.score(entity_id="test_institution")


def test_eoi_instantiates(eoi):
    assert eoi is not None

def test_eoi_has_score_method(eoi):
    assert callable(getattr(eoi, "score", None))

def test_eoi_result_not_none(eoi_result):
    assert eoi_result is not None

def test_eoi_accountability_in_range(eoi_result):
    assert 0.0 <= eoi_result.accountability_score <= 10.0

def test_eoi_oversight_gap_in_range(eoi_result):
    assert 0.0 <= eoi_result.oversight_gap <= 1.0

def test_eoi_systemic_risk_string(eoi_result):
    assert eoi_result.systemic_risk in ("Low", "Moderate", "High", "Critical")


# ---------------------------------------------------------------------------
# InstitutionalDriftDetector (9)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def drift_report():
    from layer_2_intelligence.institutional_drift import (
        InstitutionalDriftDetector, JustificationSnapshot,
        InstitutionType, DriftSignal,
    )
    det = InstitutionalDriftDetector()
    det.add_snapshot("fbi", InstitutionType.EXECUTIVE, JustificationSnapshot(
        period="baseline",
        stated_mandate="Law enforcement within constitutional bounds",
        actual_behavior_score=8.0,
        public_trust=8.0,
        accountability_score=7.5,
        transparency_score=7.0,
        mission_creep_count=0,
        exception_count=0,
        signals=[],
    ))
    det.add_snapshot("fbi", InstitutionType.EXECUTIVE, JustificationSnapshot(
        period="current",
        stated_mandate="Expanded national security mandate",
        actual_behavior_score=5.0,
        public_trust=4.5,
        accountability_score=4.0,
        transparency_score=3.5,
        mission_creep_count=3,
        exception_count=2,
        signals=[DriftSignal.SCOPE_CREEP, DriftSignal.ACCOUNTABILITY_GAP],
    ))
    return det.analyze("fbi")


def test_drift_report_not_none(drift_report):
    assert drift_report is not None

def test_drift_legitimacy_score_in_range(drift_report):
    assert 0.0 <= drift_report.legitimacy_score <= 10.0

def test_drift_phase_has_value(drift_report):
    assert hasattr(drift_report.phase, "value")

def test_drift_cumulative_erosion_in_range(drift_report):
    assert 0.0 <= drift_report.cumulative_erosion <= 1.0

def test_drift_active_signals_list(drift_report):
    assert isinstance(drift_report.active_signals, list)

def test_drift_authority_decay_in_range(drift_report):
    assert 0.0 <= drift_report.authority_decay <= 1.0

def test_drift_backsliding_risk_in_range(drift_report):
    assert 0.0 <= drift_report.backsliding_risk <= 1.0

def test_drift_znie_entropy_boost_float(drift_report):
    assert isinstance(drift_report.znie_entropy_boost, float)

def test_drift_nli_in_range(drift_report):
    assert 0.0 <= drift_report.nli <= 10.0


# ---------------------------------------------------------------------------
# Pipeline stack AX (5)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def ax_result():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    return di._run_stack_ax("institutional drift accountability gap regulatory capture fbi")


def test_ax_stack_label(ax_result):
    assert ax_result["stack"] == "AX"

def test_ax_stages_include_eoi_ijd(ax_result):
    assert "EOI" in ax_result["stages"]
    assert "IJD" in ax_result["stages"]

def test_ax_idi_present(ax_result):
    assert "institutional_decay_index" in ax_result

def test_ax_idi_score_in_range(ax_result):
    idi = ax_result["institutional_decay_index"]["idi_score"]
    assert 0.0 <= idi <= 1.0

def test_ax_routing():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    assert di._classify_domain("institutional decay accountability gap legitimacy erosion") == "AX"


# ---------------------------------------------------------------------------
# Cross-stack: DriftSignal enum completeness (2)
# ---------------------------------------------------------------------------

def test_drift_signal_accountability_gap_exists():
    from layer_2_intelligence.institutional_drift import DriftSignal
    assert DriftSignal.ACCOUNTABILITY_GAP is not None

def test_drift_signal_scope_creep_exists():
    from layer_2_intelligence.institutional_drift import DriftSignal
    assert DriftSignal.SCOPE_CREEP is not None
