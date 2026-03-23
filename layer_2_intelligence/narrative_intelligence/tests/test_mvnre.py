"""
Tests for MultiViewNarrativeRenderingEngine (MVNRE §48)
Port of omnicopilot integration test suite to pytest.
"""
import json
import os
import pytest
from pathlib import Path

from layer_2_intelligence.narrative_intelligence import (
    MultiViewNarrativeRenderingEngine,
    create_multi_view_narrative_rendering_engine,
    MVNREQueryInterface,
    ViewWeights,
    LegalView,
    OSINTView,
    EmotionalView,
    StrategicView,
    DeceptionView,
    MultiViewPackage,
)


# ---------------------------------------------------------------------------
# Mock data
# ---------------------------------------------------------------------------

def _canonical():
    return {
        "bundle_id": "inv_test_mvnre_001_canonical_20241211_120000",
        "investigation_id": "inv_test_mvnre_001",
        "claim_evidence_maps": [
            {"claim_id": "claim_001", "claim_text": "Event occurred at 5.0s", "confidence_level": 0.85, "supporting_evidence": ["bundle_001"]},
            {"claim_id": "claim_002", "claim_text": "Agent A initiated action", "confidence_level": 0.78, "supporting_evidence": ["bundle_002"]},
        ],
        "causal_certainty_indices": [
            {"causal_chain_id": "chain_001", "overall_certainty": 0.82, "events": ["event_001", "event_002"]},
            {"causal_chain_id": "chain_002", "overall_certainty": 0.75, "events": ["event_002", "event_003"]},
        ],
        "agent_profiles": [
            {"agent_id": "agent_001", "name": "Agent A"},
            {"agent_id": "agent_002", "name": "Agent B"},
            {"agent_id": "agent_003", "name": "Agent C"},
        ],
    }


def _eq():
    return {
        "investigation_id": "inv_test_mvnre_001",
        "overall_confidence": 0.672,
        "stability_score": 1.000,
        "emotional_arcs": [
            {"entity": "Agent A", "states": [{"time": 0, "valence": 0.2}, {"time": 20, "valence": -0.5}]},
            {"entity": "Agent B", "states": [{"time": 0, "valence": 0.1}, {"time": 20, "valence": 0.6}]},
        ],
        "agent_motives": {
            "Agent A": {"primary_goal": "Establish dominance", "hidden_motives": ["Protect reputation"]},
            "Agent B": {"primary_goal": "Maintain neutrality", "hidden_motives": []},
            "Agent C": {"primary_goal": "Escalate conflict", "hidden_motives": ["Personal vendetta"]},
        },
        "deception_episodes": [
            {"type": "omission", "agent": "Agent A", "timestamp": 8.0, "confidence": 0.73},
            {"type": "fabrication", "agent": "Agent C", "timestamp": 14.0, "confidence": 0.68},
        ],
        "turning_points": [
            {"type": "crisis", "description": "Critical decision", "timestamp": 12.0},
            {"type": "revelation", "description": "Key information", "timestamp": 18.0},
        ],
    }


def _evidence_map():
    return {"total_links": 15, "links_by_type": {"vision": 6, "audio": 5, "text": 4}}


def _contradiction_map():
    return [{"type": "temporal", "resolution": "dominant_override", "confidence_before": 0.70, "confidence_after": 0.60}]


def _role_map():
    return {
        "Agent A": ["leader", "aggressor"],
        "Agent B": ["mediator", "observer"],
        "Agent C": ["instigator", "manipulator"],
    }


def _intentions():
    return [
        {"agent": "Agent A", "primary_intention": "dominance", "confidence": 0.82},
        {"agent": "Agent B", "primary_intention": "peace", "confidence": 0.75},
        {"agent": "Agent C", "primary_intention": "chaos", "confidence": 0.79},
    ]


def _deception_signals():
    return [
        {"agent": "Agent A", "type": "omission", "timestamp": 8.0, "severity": 0.6},
        {"agent": "Agent C", "type": "fabrication", "timestamp": 14.0, "severity": 0.8},
    ]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def tmp_inv(tmp_path):
    return str(tmp_path / "inv_test_mvnre_001")


@pytest.fixture
def mvnre(tmp_inv):
    return create_multi_view_narrative_rendering_engine(tmp_inv)


@pytest.fixture
def full_results(mvnre):
    return mvnre.process_investigation(
        canonical_narrative=_canonical(),
        equilibrium_narrative=_eq(),
        evidence_map=_evidence_map(),
        contradiction_map=_contradiction_map(),
        role_map=_role_map(),
        intention_profiles=_intentions(),
        deception_signals=_deception_signals(),
    )


# ---------------------------------------------------------------------------
# Initialization
# ---------------------------------------------------------------------------

class TestMVNREInit:
    def test_factory_returns_engine(self, tmp_inv):
        engine = create_multi_view_narrative_rendering_engine(tmp_inv)
        assert isinstance(engine, MultiViewNarrativeRenderingEngine)

    def test_investigation_id_stored(self, mvnre, tmp_inv):
        assert mvnre.investigation_id == tmp_inv

    def test_mvnre_dir_created(self, mvnre):
        assert os.path.exists(mvnre.mvnre_dir)

    def test_views_dir_created(self, mvnre):
        assert os.path.exists(mvnre.views_dir)

    def test_default_weights_has_five_entries(self, mvnre):
        assert len(mvnre.default_weights) == 5

    def test_default_weights_keys(self, mvnre):
        assert set(mvnre.default_weights.keys()) == {"legal", "osint", "emotional", "strategic", "deception"}


# ---------------------------------------------------------------------------
# Legal view
# ---------------------------------------------------------------------------

class TestLegalView:
    @pytest.fixture
    def legal_view(self, mvnre):
        return mvnre._generate_legal_view(_canonical(), _eq(), _evidence_map(), _contradiction_map())

    def test_returns_legal_view_instance(self, legal_view):
        assert isinstance(legal_view, LegalView)

    def test_investigation_id(self, legal_view):
        assert legal_view.investigation_id == "inv_test_mvnre_001"

    def test_claims_count(self, legal_view):
        assert len(legal_view.claims) == 2

    def test_evidence_provenance_count(self, legal_view):
        # 3 modalities in evidence_map
        assert len(legal_view.evidence_provenance) == 3

    def test_causal_certainty_assessments_count(self, legal_view):
        assert len(legal_view.causal_certainty_assessments) == 2

    def test_lens_weights_causality(self, legal_view):
        assert legal_view.lens_weights.weight_causality == 1.0

    def test_lens_weights_deception(self, legal_view):
        assert legal_view.lens_weights.weight_deception == 0.9


# ---------------------------------------------------------------------------
# OSINT view
# ---------------------------------------------------------------------------

class TestOSINTView:
    @pytest.fixture
    def osint_view(self, mvnre):
        return mvnre._generate_osint_view(_canonical(), _eq(), _evidence_map())

    def test_returns_osint_view_instance(self, osint_view):
        assert isinstance(osint_view, OSINTView)

    def test_investigation_id(self, osint_view):
        assert osint_view.investigation_id == "inv_test_mvnre_001"

    def test_source_credibility_count(self, osint_view):
        assert len(osint_view.source_credibility_scores) == 3

    def test_disinformation_likelihood(self, osint_view):
        assert osint_view.disinformation_likelihood == pytest.approx(0.15, abs=1e-4)

    def test_cross_sensor_vision_audio(self, osint_view):
        assert osint_view.cross_sensor_consistency["vision_audio"] == pytest.approx(0.82)

    def test_lens_weights_evidence(self, osint_view):
        assert osint_view.lens_weights.weight_evidence == 1.0


# ---------------------------------------------------------------------------
# Emotional view
# ---------------------------------------------------------------------------

class TestEmotionalView:
    @pytest.fixture
    def emotional_view(self, mvnre):
        return mvnre._generate_emotional_view(_canonical(), _eq(), None)

    def test_returns_emotional_view_instance(self, emotional_view):
        assert isinstance(emotional_view, EmotionalView)

    def test_investigation_id(self, emotional_view):
        assert emotional_view.investigation_id == "inv_test_mvnre_001"

    def test_emotional_trajectories_count(self, emotional_view):
        assert len(emotional_view.emotional_trajectories) == 2

    def test_stress_peaks_count(self, emotional_view):
        # 2 deception episodes → 2 stress peaks
        assert len(emotional_view.stress_peaks) == 2

    def test_escalation_curves_length(self, emotional_view):
        assert len(emotional_view.escalation_deescalation_curves) == 6

    def test_lens_weights_emotion(self, emotional_view):
        assert emotional_view.lens_weights.weight_emotion == 1.0

    def test_lens_weights_arc(self, emotional_view):
        assert emotional_view.lens_weights.weight_arc == 0.8


# ---------------------------------------------------------------------------
# Strategic view
# ---------------------------------------------------------------------------

class TestStrategicView:
    @pytest.fixture
    def strategic_view(self, mvnre):
        return mvnre._generate_strategic_view(_canonical(), _eq(), _role_map(), _intentions(), None, None)

    def test_returns_strategic_view_instance(self, strategic_view):
        assert isinstance(strategic_view, StrategicView)

    def test_investigation_id(self, strategic_view):
        assert strategic_view.investigation_id == "inv_test_mvnre_001"

    def test_agent_strategies_count(self, strategic_view):
        assert len(strategic_view.agent_strategies) == 3

    def test_coalitions_count(self, strategic_view):
        assert len(strategic_view.coalitions) == 2

    def test_tipping_points_count(self, strategic_view):
        assert len(strategic_view.tipping_points) == 2

    def test_lens_weights_strategy(self, strategic_view):
        assert strategic_view.lens_weights.weight_strategy == 1.0


# ---------------------------------------------------------------------------
# Deception view
# ---------------------------------------------------------------------------

class TestDeceptionView:
    @pytest.fixture
    def deception_view(self, mvnre):
        return mvnre._generate_deception_view(_canonical(), _eq(), _deception_signals(), _contradiction_map())

    def test_returns_deception_view_instance(self, deception_view):
        assert isinstance(deception_view, DeceptionView)

    def test_investigation_id(self, deception_view):
        assert deception_view.investigation_id == "inv_test_mvnre_001"

    def test_deception_clusters_count(self, deception_view):
        assert len(deception_view.deception_clusters) == 2

    def test_omitted_information_zones(self, deception_view):
        # Only "omission" type → Agent A
        assert len(deception_view.omitted_information_zones) == 1

    def test_lens_weights_deception(self, deception_view):
        assert deception_view.lens_weights.weight_deception == 1.0


# ---------------------------------------------------------------------------
# View alignment
# ---------------------------------------------------------------------------

class TestViewAlignment:
    def test_verify_alignment_returns_true(self, mvnre):
        cn = _canonical()
        eq = _eq()
        ev = _evidence_map()
        views = {
            "legal":    mvnre._generate_legal_view(cn, eq, ev, None),
            "osint":    mvnre._generate_osint_view(cn, eq, ev),
            "emotional": mvnre._generate_emotional_view(cn, eq, None),
        }
        assert mvnre._verify_alignment(views, eq) is True


# ---------------------------------------------------------------------------
# Full pipeline
# ---------------------------------------------------------------------------

class TestFullPipeline:
    def test_returns_multi_view_package(self, full_results):
        assert "multi_view_package" in full_results
        assert isinstance(full_results["multi_view_package"], MultiViewPackage)

    def test_returns_views_dict(self, full_results):
        assert "views" in full_results
        views = full_results["views"]
        for k in ("legal", "osint", "emotional", "strategic", "deception"):
            assert k in views

    def test_alignment_verified(self, full_results):
        assert full_results["alignment_verified"] is True

    def test_package_five_views(self, full_results):
        assert len(full_results["multi_view_package"].views_generated) == 5

    def test_package_alignment_verified(self, full_results):
        assert full_results["multi_view_package"].alignment_verified is True

    def test_package_export_formats(self, full_results):
        pkg = full_results["multi_view_package"]
        assert "json" in pkg.export_formats
        assert "markdown" in pkg.export_formats

    def test_view_types(self, full_results):
        views = full_results["views"]
        assert isinstance(views["legal"],     LegalView)
        assert isinstance(views["osint"],     OSINTView)
        assert isinstance(views["emotional"], EmotionalView)
        assert isinstance(views["strategic"], StrategicView)
        assert isinstance(views["deception"], DeceptionView)

    def test_package_investigation_id_matches_canonical(self, full_results):
        pkg = full_results["multi_view_package"]
        assert pkg.investigation_id == _canonical()["investigation_id"]


# ---------------------------------------------------------------------------
# Export files
# ---------------------------------------------------------------------------

class TestExportFiles:
    def test_multi_view_package_json_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "multi_view_package.json"))

    def test_legal_view_md_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "legal_view.md"))

    def test_osint_view_md_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "osint_view.md"))

    def test_emotional_view_md_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "emotional_view.md"))

    def test_strategic_view_md_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "strategic_view.md"))

    def test_deception_view_md_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "deception_view.md"))

    def test_timeline_view_json_exists(self, mvnre, full_results):
        assert os.path.exists(os.path.join(mvnre.views_dir, "timeline_view.json"))

    def test_package_json_valid(self, mvnre, full_results):
        with open(os.path.join(mvnre.views_dir, "multi_view_package.json")) as f:
            data = json.load(f)
        assert "views_generated" in data
        assert len(data["views_generated"]) == 5

    def test_timeline_has_investigation_id(self, mvnre, full_results):
        with open(os.path.join(mvnre.views_dir, "timeline_view.json")) as f:
            data = json.load(f)
        assert "investigation_id" in data


# ---------------------------------------------------------------------------
# Query interface
# ---------------------------------------------------------------------------

class TestQueryInterface:
    @pytest.fixture
    def qi(self, mvnre, full_results):
        return MVNREQueryInterface(mvnre.investigation_id)

    def test_get_multi_view_package(self, qi):
        pkg = qi.get_multi_view_package()
        assert pkg is not None
        assert isinstance(pkg, MultiViewPackage)
        assert pkg.investigation_id == "inv_test_mvnre_001"

    def test_get_legal_view_markdown(self, qi):
        md = qi.get_legal_view_markdown()
        assert md is not None
        assert "# LEGAL VIEW" in md

    def test_get_osint_view_markdown(self, qi):
        md = qi.get_osint_view_markdown()
        assert md is not None
        assert "# OSINT VIEW" in md

    def test_get_emotional_view_markdown(self, qi):
        md = qi.get_emotional_view_markdown()
        assert md is not None
        assert "# EMOTIONAL VIEW" in md

    def test_get_strategic_view_markdown(self, qi):
        md = qi.get_strategic_view_markdown()
        assert md is not None
        assert "# STRATEGIC VIEW" in md

    def test_get_deception_view_markdown(self, qi):
        md = qi.get_deception_view_markdown()
        assert md is not None
        assert "# DECEPTION VIEW" in md

    def test_get_timeline_view(self, qi):
        tl = qi.get_timeline_view()
        assert tl is not None
        assert "investigation_id" in tl


# ---------------------------------------------------------------------------
# CNE integration
# ---------------------------------------------------------------------------

class TestCNEIntegration:
    def test_legal_view_uses_cne_claims(self, mvnre):
        results = mvnre.process_investigation(
            canonical_narrative=_canonical(),
            equilibrium_narrative=_eq(),
        )
        pkg = results["multi_view_package"]
        assert pkg.legal_view is not None
        assert len(pkg.legal_view.claims) == 2

    def test_view_investigation_ids_match(self, mvnre):
        results = mvnre.process_investigation(
            canonical_narrative=_canonical(),
            equilibrium_narrative=_eq(),
        )
        pkg = results["multi_view_package"]
        inv_id = _canonical()["investigation_id"]
        assert pkg.legal_view.investigation_id == inv_id
        assert pkg.osint_view.investigation_id == inv_id

    def test_alignment_verified_on_cne_input(self, mvnre):
        results = mvnre.process_investigation(
            canonical_narrative=_canonical(),
            equilibrium_narrative=_eq(),
        )
        assert results["multi_view_package"].alignment_verified is True


# ---------------------------------------------------------------------------
# Empty inputs
# ---------------------------------------------------------------------------

class TestEmptyInputs:
    def test_no_crash_empty(self, mvnre):
        results = mvnre.process_investigation()
        assert "multi_view_package" in results

    def test_empty_evidence_map(self, mvnre):
        results = mvnre.process_investigation(
            canonical_narrative=_canonical(),
            equilibrium_narrative=_eq(),
            evidence_map={},
        )
        assert results["multi_view_package"].legal_view is not None
