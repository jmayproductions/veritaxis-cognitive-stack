"""
smoke_ay.py — Smoke tests for Stack AY (Intelligence Operations)
22 tests: AgencyDecisionEngine (IAL), FFPDS, IOI aggregate, pipeline routing.
"""
import pytest


# ---------------------------------------------------------------------------
# AgencyDecisionEngine — IAL (7)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def ial_engine():
    from layer_2_intelligence.intelligence_agencies import AgencyDecisionEngine
    return AgencyDecisionEngine()


@pytest.fixture(scope="module")
def ial_result(ial_engine):
    return ial_engine.assess_relevant(
        "cia operation covert action signals intelligence humint regime change"
    )


def test_ial_engine_instantiates(ial_engine):
    assert ial_engine is not None


def test_ial_has_assess_relevant(ial_engine):
    assert callable(getattr(ial_engine, "assess_relevant", None))


def test_ial_result_not_none(ial_result):
    assert ial_result is not None


def test_ial_agencies_assessed_list(ial_result):
    assert isinstance(ial_result.agencies_assessed, list)


def test_ial_combined_threat_score_in_range(ial_result):
    assert 0.0 <= ial_result.combined_threat_score <= 10.0


def test_ial_most_likely_actor_string(ial_result):
    assert isinstance(ial_result.most_likely_actor, str)


def test_ial_znie_entropy_boost_float(ial_result):
    assert isinstance(ial_result.znie_entropy_boost, float)


# ---------------------------------------------------------------------------
# FFPDS — False Flag / PsyOp Detection (7)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def ffpds():
    from layer_2_intelligence.false_flag_detection import FFPDS
    return FFPDS()


@pytest.fixture(scope="module")
def ffp_events(ffpds):
    return ffpds.analyze(
        "staged operation covert false flag plausible deniability beneficiary actor psyop",
        min_score=0.0,
    )


def test_ffpds_instantiates(ffpds):
    assert ffpds is not None


def test_ffpds_has_analyze(ffpds):
    assert callable(getattr(ffpds, "analyze", None))


def test_ffp_events_list(ffp_events):
    assert isinstance(ffp_events, list)


def test_ffp_events_not_empty(ffp_events):
    assert len(ffp_events) >= 1


def test_ffp_score_in_range(ffp_events):
    assert 0.0 <= ffp_events[0].ffp_score <= 1.0


def test_ffp_classification_valid(ffp_events):
    assert ffp_events[0].classification.value in ("green", "yellow", "red", "blue")


def test_ffp_beneficiary_actors_list(ffp_events):
    assert isinstance(ffp_events[0].beneficiary_actors, list)


# ---------------------------------------------------------------------------
# Pipeline stack AY (6)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def ay_result():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    return di._run_stack_ay(
        "cia operation sigint humint covert action false flag detection agency decision"
    )


def test_ay_stack_label(ay_result):
    assert ay_result["stack"] == "AY"


def test_ay_stages_include_ial(ay_result):
    assert "IAL" in ay_result["stages"]


def test_ay_stages_include_ffpds(ay_result):
    assert "FFPDS" in ay_result["stages"]


def test_ay_ioi_present(ay_result):
    assert "intelligence_operations_index" in ay_result


def test_ay_ioi_score_in_range(ay_result):
    ioi = ay_result["intelligence_operations_index"]["ioi_score"]
    assert 0.0 <= ioi <= 1.0


def test_ay_routing():
    import sys; sys.path.insert(0, "_stubs")
    from pipeline import DomainIntelligenceStage
    di = DomainIntelligenceStage()
    assert di._classify_domain(
        "intelligence agency sigint humint covert operation false flag detection"
    ) == "AY"


# ---------------------------------------------------------------------------
# Cross-stack: FFPClassification enum completeness (2)
# ---------------------------------------------------------------------------

def test_ffp_classification_green_exists():
    from layer_2_intelligence.false_flag_detection import FFPClassification
    assert FFPClassification.GREEN is not None


def test_ffp_classification_red_exists():
    from layer_2_intelligence.false_flag_detection import FFPClassification
    assert FFPClassification.RED is not None
