"""
smoke_msc.py — Smoke tests for MSC (Modern Soft Colonialism & Capital-Driven Control)
31 tests across all 8 agents and the MSCSystem facade.
"""
import pytest


@pytest.fixture(scope="module")
def msc():
    from layer_2_intelligence.msc import MSCSystem
    return MSCSystem().load(verbose=False)


# ---------------------------------------------------------------------------
# Lifecycle (2)
# ---------------------------------------------------------------------------

def test_load_returns_self():
    from layer_2_intelligence.msc import MSCSystem
    s = MSCSystem().load(verbose=False)
    assert s is not None

def test_registry_has_cases(msc):
    assert len(msc.registry.scis_scores) >= 7


# ---------------------------------------------------------------------------
# SCISScoringAgent (9)
# ---------------------------------------------------------------------------

def test_rank_by_scis_is_list(msc):
    r = msc.rank_by_scis()
    assert isinstance(r, list) and len(r) > 0

def test_rank_by_scis_tuples(msc):
    cid, score = msc.rank_by_scis()[0]
    assert isinstance(cid, str) and isinstance(score, float)

def test_rank_by_scis_sorted_descending(msc):
    scores = [s for _, s in msc.rank_by_scis()]
    assert scores == sorted(scores, reverse=True)

def test_mean_scis_float_in_range(msc):
    m = msc.mean_scis()
    assert isinstance(m, float) and 0.0 <= m <= 100.0

def test_highest_scis_tuple(msc):
    cid, score = msc.highest_scis()
    assert isinstance(cid, str) and isinstance(score, float)

def test_cases_above_zero_nonempty(msc):
    assert len(msc.cases_above(0.0)) > 0

def test_cases_above_max_empty(msc):
    assert len(msc.cases_above(101.0)) == 0

def test_entrenched_cases_is_list(msc):
    assert isinstance(msc.entrenched_cases(), list)

def test_summary_report_fields(msc):
    sr = msc.summary_report()
    assert hasattr(sr, "mean_scis")
    assert hasattr(sr, "total_cases")
    assert sr.total_cases >= 7


# ---------------------------------------------------------------------------
# Full report (3)
# ---------------------------------------------------------------------------

def test_full_report_known_case(msc):
    assert msc.full_report("sc_005_nigeria") is not None

def test_full_report_unknown_returns_none(msc):
    assert msc.full_report("sc_nonexistent_xyz") is None

def test_full_report_has_scis_score(msc):
    r = msc.full_report("sc_001_imf")
    assert r is not None and hasattr(r, "scis")


# ---------------------------------------------------------------------------
# DebtAnalysisAgent (3)
# ---------------------------------------------------------------------------

def test_debt_report_known_case(msc):
    assert msc.debt_report("imf_gs_lending") is not None

def test_debt_trap_cases_list(msc):
    assert isinstance(msc.debt_trap_cases(), list)

def test_rank_by_conditionality_nonempty(msc):
    assert len(msc.rank_by_conditionality()) > 0


# ---------------------------------------------------------------------------
# LaborConstraintAgent (2)
# ---------------------------------------------------------------------------

def test_critical_labor_cases_list(msc):
    assert isinstance(msc.critical_labor_cases(), list)

def test_rank_by_exploitation_nonempty(msc):
    assert len(msc.rank_by_exploitation()) > 0


# ---------------------------------------------------------------------------
# ContractAuditAgent (2)
# ---------------------------------------------------------------------------

def test_exploitative_contracts_list(msc):
    assert isinstance(msc.exploitative_contracts(), list)

def test_rank_by_capture_nonempty(msc):
    assert len(msc.rank_by_capture()) > 0


# ---------------------------------------------------------------------------
# PlatformDependencyAgent (2)
# ---------------------------------------------------------------------------

def test_high_lock_in_cases_list(msc):
    assert isinstance(msc.high_lock_in_cases(), list)

def test_rank_by_lock_in_nonempty(msc):
    assert len(msc.rank_by_lock_in()) > 0


# ---------------------------------------------------------------------------
# SupplyChainAgent (2)
# ---------------------------------------------------------------------------

def test_critical_supply_cases_list(msc):
    assert isinstance(msc.critical_supply_cases(), list)

def test_rank_by_supply_pressure_nonempty(msc):
    assert len(msc.rank_by_supply_pressure()) > 0


# ---------------------------------------------------------------------------
# NarrativeAuditAgent (2)
# ---------------------------------------------------------------------------

def test_high_capture_narratives_list(msc):
    assert isinstance(msc.high_capture_narratives(), list)

def test_mean_narrative_capture_float(msc):
    assert isinstance(msc.mean_narrative_capture(), float)


# ---------------------------------------------------------------------------
# SCISEngine cross-module (4)
# ---------------------------------------------------------------------------

def test_influence_map_nonempty(msc):
    assert len(msc.influence_map()) > 0

def test_cross_module_flags_dict(msc):
    assert isinstance(msc.cross_module_flags(), dict)

def test_dominant_axis_distribution_nonempty(msc):
    assert len(msc.dominant_axis_distribution()) > 0

def test_veritaxis_registry_entry_keys(msc):
    e = msc.to_veritaxis_registry_entry()
    for k in ("module_id", "version", "stats", "agents"):
        assert k in e
