"""
smoke_ceks.py — Smoke tests for CEKS (Colonial Expansion Knowledge System)
28 tests across all 6 agents, graph, and CEKSSystem facade.
"""
import pytest


@pytest.fixture(scope="module")
def ceks():
    from layer_2_intelligence.ceks import CEKSSystem
    s = CEKSSystem()
    s.load(verbose=False)
    return s


# ---------------------------------------------------------------------------
# Lifecycle (2)
# ---------------------------------------------------------------------------

def test_load_populates_registry():
    from layer_2_intelligence.ceks import CEKSSystem
    s = CEKSSystem()
    s.load(verbose=False)
    assert s._registry is not None

def test_registry_has_colonies(ceks):
    assert len(ceks._registry.colonies) >= 8


# ---------------------------------------------------------------------------
# ExtractionAnalyzerAgent — CEI (5)
# ---------------------------------------------------------------------------

def test_rank_by_cei_nonempty(ceks):
    r = ceks.rank_by_cei()
    assert isinstance(r, list) and len(r) > 0

def test_rank_by_cei_tuples(ceks):
    cid, score = ceks.rank_by_cei()[0]
    assert isinstance(cid, str) and isinstance(score, float)

def test_rank_by_cei_sorted_descending(ceks):
    scores = [s for _, s in ceks.rank_by_cei()]
    assert scores == sorted(scores, reverse=True)

def test_severe_extraction_cases_list(ceks):
    assert isinstance(ceks.severe_extraction_cases(), list)

def test_extraction_analysis_india(ceks):
    r = ceks.extraction_analysis("india")
    assert r is not None
    assert hasattr(r, "cei")
    assert 0.0 <= r.cei <= 100.0


# ---------------------------------------------------------------------------
# ControlClassifierAgent (3)
# ---------------------------------------------------------------------------

def test_neo_colonial_cases_list(ceks):
    assert isinstance(ceks.neo_colonial_cases(), list)

def test_control_distribution_dict(ceks):
    d = ceks.control_distribution()
    assert isinstance(d, dict) and len(d) > 0

def test_control_report_india(ceks):
    r = ceks.control_report("india")
    assert r is not None and hasattr(r, "label")


# ---------------------------------------------------------------------------
# DependencyTrackerAgent (3)
# ---------------------------------------------------------------------------

def test_rank_by_drs_nonempty(ceks):
    assert len(ceks.rank_by_drs()) > 0

def test_critical_dependency_cases_list(ceks):
    assert isinstance(ceks.critical_dependency_cases(), list)

def test_dependency_report_india(ceks):
    r = ceks.dependency_report("india")
    assert r is not None and hasattr(r, "drs")
    assert 0.0 <= r.drs <= 100.0


# ---------------------------------------------------------------------------
# LineageAgent (3)
# ---------------------------------------------------------------------------

def test_top_source_lineages_list(ceks):
    r = ceks.top_source_lineages(3)
    assert isinstance(r, list) and len(r) <= 3

def test_institutional_successors_list(ceks):
    r = ceks.institutional_successors("british_empire")
    assert isinstance(r, list)

def test_trace_lineage_india(ceks):
    r = ceks.trace_lineage("british_empire")
    assert r is not None


# ---------------------------------------------------------------------------
# NarrativeAuditAgent (3)
# ---------------------------------------------------------------------------

def test_narrative_audit_all_returns_result(ceks):
    r = ceks.narrative_audit()
    assert r is not None

def test_obfuscation_index_float(ceks):
    o = ceks.obfuscation_index()
    assert isinstance(o, float) and 0.0 <= o <= 100.0

def test_narrative_bias_ranking_nonempty(ceks):
    assert len(ceks.narrative_bias_ranking()) > 0


# ---------------------------------------------------------------------------
# SimulationAgent (3)
# ---------------------------------------------------------------------------

def test_simulate_india_returns_result(ceks):
    r = ceks.simulate("india")
    assert r is not None and hasattr(r, "current_stage")

def test_high_risk_simulations_list(ceks):
    assert isinstance(ceks.high_risk_simulations(), list)

def test_imf_analog_cases_list(ceks):
    assert isinstance(ceks.imf_analog_cases(), list)


# ---------------------------------------------------------------------------
# Graph + Full Report (4)
# ---------------------------------------------------------------------------

def test_top_extractors_list(ceks):
    r = ceks.top_extractors(3)
    assert isinstance(r, list) and len(r) <= 3

def test_influence_map_nonempty(ceks):
    assert len(ceks.influence_map()) > 0

def test_full_report_india_summary(ceks):
    r = ceks.full_report("india")
    s = r.summary()
    assert "colony_id" in s and s["colony_id"] == "india"
    assert "cei" in s and isinstance(s["cei"], float)

def test_full_report_flags_list(ceks):
    r = ceks.full_report("india")
    assert isinstance(r.flags, list)
