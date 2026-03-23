"""
smoke_az.py — Smoke tests for Stack AZ (Narrative Truth + Nation Context)
26 tests: NarrativeTruthSystem (NTI), NationProfiler (NFP), NCI aggregate, routing.
"""
import pytest


# ---------------------------------------------------------------------------
# NarrativeTruthSystem — NTI (10)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def nts():
    from layer_2_intelligence.narrative_truth import NarrativeTruthSystem
    return NarrativeTruthSystem()


@pytest.fixture(scope="module")
def nti_result(nts):
    from layer_2_intelligence.narrative_truth import NPRSInput, SourceTier, GaslightIndicator
    return nts.analyze(
        entity_id="test_narrative",
        nprs_input=NPRSInput(
            text="government propaganda suppression narrative manipulation cover up",
            source_tier=SourceTier.SECONDARY,
            emotional_intensity=0.7,
            manipulation_cues=3,
            contradiction_count=2,
            source_diversity=0.4,
            attribution_clarity=0.4,
        ),
        gaslight_indicators=[
            GaslightIndicator(
                category="reality_denial",
                intensity=6.0,
                corroboration_count=3,
            )
        ],
        media_trust=0.45,
        source_diversity=0.4,
    )


def test_nts_instantiates(nts):
    assert nts is not None


def test_nts_has_analyze(nts):
    assert callable(getattr(nts, "analyze", None))


def test_nti_result_not_none(nti_result):
    assert nti_result is not None


def test_nti_composite_risk_in_range(nti_result):
    assert 0.0 <= nti_result.composite_risk <= 10.0


def test_nti_risk_label_valid(nti_result):
    assert nti_result.risk_label.value in ("Low Risk", "Moderate Risk", "High Risk", "Active Propaganda")


def test_nti_nprs_score_in_range(nti_result):
    assert 0.0 <= nti_result.nprs.nprs_score <= 10.0


def test_nti_gaslight_score_in_range(nti_result):
    assert 0.0 <= nti_result.gaslight.gaslight_score <= 10.0


def test_nti_truth_consensus_in_range(nti_result):
    assert 0.0 <= nti_result.truth_consensus <= 1.0


def test_nti_resilience_score_in_range(nti_result):
    assert 0.0 <= nti_result.resilience.resilience_score <= 10.0


def test_nti_nprs_active_flags_list(nti_result):
    assert isinstance(nti_result.nprs.active_flags, list)


# ---------------------------------------------------------------------------
# NationProfiler — NFP (8)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def nfp():
    from layer_2_intelligence.nation_fingerprint import NationProfiler
    return NationProfiler()


@pytest.fixture(scope="module")
def fp_usa(nfp):
    return nfp.profile("USA")


def test_nfp_instantiates(nfp):
    assert nfp is not None


def test_nfp_known_nations_list(nfp):
    known = nfp.known_nations
    assert isinstance(known, list)
    assert len(known) == 12


def test_fp_governance_score_in_range(fp_usa):
    assert 0.0 <= fp_usa.governance_score <= 1.0


def test_fp_fragility_index_in_range(fp_usa):
    assert 0.0 <= fp_usa.fragility_index <= 1.0


def test_fp_iw_threat_score_in_range(fp_usa):
    assert 0.0 <= fp_usa.iw_threat_score <= 1.0


def test_fp_energy_security_score_in_range(fp_usa):
    # Wave 27 extension
    assert 0.0 <= fp_usa.energy_security_score <= 1.0


def test_fp_environmental_risk_in_range(fp_usa):
    assert 0.0 <= fp_usa.environmental_risk_score <= 1.0


def test_fp_financial_opacity_in_range(fp_usa):
    assert 0.0 <= fp_usa.financial_opacity_score <= 1.0


# ---------------------------------------------------------------------------
# NationProfiler — extended coverage across all 12 nations (4)
# ---------------------------------------------------------------------------

def test_nfp_all_nations_profile(nfp):
    """All 12 pre-built nation profiles load without error."""
    for nid in nfp.known_nations:
        fp = nfp.profile(nid)
        assert 0.0 <= fp.fragility_index <= 1.0


def test_nfp_rank_by_fragility(nfp):
    ranked = nfp.rank_by_fragility()
    assert len(ranked) == 12
    scores = [s for _, s in ranked]
    assert scores == sorted(scores, reverse=True)


def test_nfp_compare_cosine(nfp):
    sim = nfp.compare("USA", "RUSSIA")
    assert 0.0 <= sim <= 1.0


def test_nfp_cluster_by_governance(nfp):
    clusters = nfp.cluster_by_governance(threshold=0.8)
    assert isinstance(clusters, list)
    assert len(clusters) >= 1


# ---------------------------------------------------------------------------
# Pipeline stack AZ (4)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def az_result():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    return di._run_stack_az(
        "nprs score narrative truth russia propaganda risk fragility index iw threat score"
    )


def test_az_stack_label(az_result):
    assert az_result["stack"] == "AZ"


def test_az_stages_include_nti_nfp(az_result):
    assert "NTI" in az_result["stages"]
    assert "NFP" in az_result["stages"]


def test_az_nci_present(az_result):
    assert "narrative_national_context_index" in az_result


def test_az_nci_score_in_range(az_result):
    nci = az_result["narrative_national_context_index"]["nci_score"]
    assert 0.0 <= nci <= 1.0


# ---------------------------------------------------------------------------
# Routing + NarrativeRisk enum (2) -- no wait, let me make it run separately
# ---------------------------------------------------------------------------

def test_az_routing():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    assert di._classify_domain(
        "nprs score nation fingerprint fragility index narrative truth"
    ) == "AZ"


def test_narrative_risk_enum_values():
    from layer_2_intelligence.narrative_truth import NarrativeRisk
    values = {r.value for r in NarrativeRisk}
    assert "Active Propaganda" in values
    assert "Low Risk" in values
