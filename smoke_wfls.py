"""
smoke_wfls.py — Smoke tests for WFLS (Western Financial Power Lineage)
22 tests across all 6 agents, BCIEngine, InfluenceGraph, and WFLSSystem.
"""
import io
import sys
import pytest


@pytest.fixture(scope="module")
def wfls():
    from layer_2_intelligence.western_finance_lineage import WFLSSystem
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        w = WFLSSystem().load(verbose=True)
    finally:
        sys.stdout = old
    return w


@pytest.fixture(scope="module")
def report(wfls):
    """Full analysis for blackrock — used by agent-level tests."""
    return wfls.full_analysis("blackrock")


# ---------------------------------------------------------------------------
# Lifecycle (2)
# ---------------------------------------------------------------------------

def test_load_sets_loaded():
    from layer_2_intelligence.western_finance_lineage import WFLSSystem
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        w = WFLSSystem().load(verbose=True)
    finally:
        sys.stdout = old
    assert w._loaded is True

def test_registry_has_entities(wfls):
    assert len(wfls.registry.entities) >= 5


# ---------------------------------------------------------------------------
# BCIEngine (4)
# ---------------------------------------------------------------------------

def test_bci_pair_returns_report(wfls):
    r = wfls.bci_pair("blackrock", "vanguard")
    assert r is not None

def test_bci_pair_score_in_range(wfls):
    r = wfls.bci_pair("blackrock", "vanguard")
    assert hasattr(r, "score")
    assert 0.0 <= r.score.bci <= 100.0

def test_score_big_three_returns_report(wfls):
    r = wfls.score_big_three()
    assert r is not None

def test_big_three_mean_bci_float(wfls):
    r = wfls.score_big_three()
    assert hasattr(r, "mean_bci")
    assert isinstance(r.mean_bci, float)


# ---------------------------------------------------------------------------
# LineageTracerAgent (3)
# ---------------------------------------------------------------------------

def test_trace_lineage_entity(wfls):
    r = wfls.trace_lineage("rothschild_network")
    assert r is not None

def test_lineage_span_years_positive(wfls):
    r = wfls.trace_lineage("rothschild_network")
    assert hasattr(r, "span_years") and r.span_years >= 0

def test_top_influencers_list(wfls):
    r = wfls.top_influencers(3)
    assert isinstance(r, list) and len(r) <= 3


# ---------------------------------------------------------------------------
# OwnershipGraphAgent (2)
# ---------------------------------------------------------------------------

def test_ownership_graph_in_full_analysis(report):
    assert report.ownership is not None

def test_ownership_graph_has_nodes(report):
    assert hasattr(report.ownership, "nodes")


# ---------------------------------------------------------------------------
# InfluenceCorrelationAgent (2)
# ---------------------------------------------------------------------------

def test_cross_domain_in_full_analysis(report):
    assert report.cross_domain is not None

def test_cross_domain_has_multi_domain_index(report):
    assert hasattr(report.cross_domain, "multi_domain_index")
    assert 0.0 <= report.cross_domain.multi_domain_index <= 100.0


# ---------------------------------------------------------------------------
# NarrativeAlignmentAgent (2)
# ---------------------------------------------------------------------------

def test_narrative_alignment_in_full_analysis(report):
    assert report.narrative_alignment is not None

def test_narrative_alignment_score_float(report):
    assert hasattr(report.narrative_alignment, "alignment_score")
    assert isinstance(report.narrative_alignment.alignment_score, float)


# ---------------------------------------------------------------------------
# DonorFlowAgent (2)
# ---------------------------------------------------------------------------

def test_donor_flow_in_full_analysis(report):
    assert report.donor_flow is not None

def test_donor_political_capital_float(report):
    assert hasattr(report.donor_flow, "political_capital_score")
    assert isinstance(report.donor_flow.political_capital_score, float)


# ---------------------------------------------------------------------------
# InfluenceGraph + full_analysis (5)
# ---------------------------------------------------------------------------

def test_trace_path_exists(wfls):
    r = wfls.trace_path("catholic_church_medieval", "blackrock")
    # Path may or may not exist depending on graph — just verify no exception
    assert r is None or hasattr(r, "path")

def test_full_analysis_blackrock(wfls):
    r = wfls.full_analysis("blackrock")
    assert r is not None and r.target_id == "blackrock"

def test_full_analysis_summary_keys(wfls):
    s = wfls.full_analysis("blackrock").summary()
    assert "target" in s and s["target"] == "blackrock"

def test_full_analysis_bci_scores_list(wfls):
    r = wfls.full_analysis("blackrock")
    assert isinstance(r.bci_scores, list)

def test_veritaxis_entry_keys(wfls):
    e = wfls.to_veritaxis_registry_entry()
    for k in ("module_id", "wfls_items_covered", "agents"):
        assert k in e
