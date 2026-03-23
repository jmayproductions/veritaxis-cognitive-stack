"""
smoke_geofin.py — Smoke tests for GEOFIN (Geopolitical Western Financial Systems)
24 tests across all 5 agents, graph, and GEOFINSystem facade.
"""
import io
import sys
import pytest


@pytest.fixture(scope="module")
def geofin():
    from layer_2_intelligence.geofin import GEOFINSystem
    g = GEOFINSystem()
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        g.load(verbose=True)
    finally:
        sys.stdout = old
    return g


# ---------------------------------------------------------------------------
# Lifecycle (2)
# ---------------------------------------------------------------------------

def test_load_sets_loaded_flag():
    from layer_2_intelligence.geofin import GEOFINSystem
    g = GEOFINSystem()
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        g.load(verbose=True)
    finally:
        sys.stdout = old
    assert g._loaded is True

def test_registry_has_nations(geofin):
    assert len(geofin._registry.target_nations) >= 1


# ---------------------------------------------------------------------------
# ExtractionIndexer — HEI (4)
# ---------------------------------------------------------------------------

def test_extract_analysis_india_exists(geofin):
    r = geofin.extract_analysis("india")
    assert r is not None

def test_hei_score_in_range(geofin):
    r = geofin.extract_analysis("india")
    assert hasattr(r, "hei_score")
    assert 0.0 <= r.hei_score.hei <= 100.0

def test_hei_severity_string(geofin):
    r = geofin.extract_analysis("india")
    assert isinstance(r.hei_score.severity.value, str)

def test_extraction_flags_list(geofin):
    r = geofin.extract_analysis("india")
    assert isinstance(r.flags, list)


# ---------------------------------------------------------------------------
# DependencyScorer — DRS (3)
# ---------------------------------------------------------------------------

def test_dependency_analysis_india(geofin):
    r = geofin.dependency_analysis("india")
    assert r is not None

def test_drs_score_in_range(geofin):
    r = geofin.dependency_analysis("india")
    assert hasattr(r, "drs")
    assert 0.0 <= r.drs.drs <= 100.0

def test_drs_risk_level_string(geofin):
    r = geofin.dependency_analysis("india")
    assert isinstance(r.risk_level, str) and len(r.risk_level) > 0


# ---------------------------------------------------------------------------
# NarrativeBiasAgent (3)
# ---------------------------------------------------------------------------

def test_influence_map_nonempty(geofin):
    entries = geofin._engine.compute_influence_map()
    assert isinstance(entries, list) and len(entries) > 0

def test_influence_map_entry_has_source(geofin):
    entry = geofin._engine.compute_influence_map()[0]
    assert hasattr(entry, "source_id") and isinstance(entry.source_id, str)

def test_narrative_bias_agent_exists(geofin):
    assert geofin._narrative_agent is not None


# ---------------------------------------------------------------------------
# CapitalFlowAgent (2)
# ---------------------------------------------------------------------------

def test_flow_agent_exists(geofin):
    assert geofin._flow_agent is not None

def test_flow_analysis_returns_result(geofin):
    r = geofin._flow_agent.analyze()
    assert r is not None


# ---------------------------------------------------------------------------
# CapitalGraph (3)
# ---------------------------------------------------------------------------

def test_graph_exists(geofin):
    assert geofin._graph is not None

def test_graph_has_nodes(geofin):
    assert len(geofin.top_extractors(5)) >= 1

def test_centrality_computed(geofin):
    r = geofin.top_extractors(3)
    assert isinstance(r, list)


# ---------------------------------------------------------------------------
# GEOFINInfluenceReport (4)
# ---------------------------------------------------------------------------

def test_full_analysis_india_returns_report(geofin):
    r = geofin.full_analysis("india")
    assert r is not None
    assert r.target_id == "india"

def test_full_analysis_summary_has_hei(geofin):
    s = geofin.full_analysis("india").summary()
    assert "hei" in s and isinstance(s["hei"], float)

def test_full_analysis_summary_has_drs(geofin):
    s = geofin.full_analysis("india").summary()
    assert "drs" in s

def test_full_analysis_flags_list(geofin):
    assert isinstance(geofin.full_analysis("india").flags, list)


# ---------------------------------------------------------------------------
# Veritaxis registry entry (3)
# ---------------------------------------------------------------------------

def test_veritaxis_entry_keys(geofin):
    e = geofin.to_veritaxis_registry_entry()
    for k in ("module_id", "geofin_items_covered", "agents"):
        assert k in e

def test_veritaxis_entry_module_id(geofin):
    e = geofin.to_veritaxis_registry_entry()
    assert e["module_id"] == "geofin"

def test_compare_outcomes_result(geofin):
    keys = list(geofin._registry.outcome_divergences.keys())
    if keys:
        r = geofin._compare_agent.compare(keys[0])
        assert r is not None
