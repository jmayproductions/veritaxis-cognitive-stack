"""
Tests for Narrative Intelligence module:
- NarrativeIntelligenceLayer (NIL)
- EquilibriumNarrativeSynthesizer (ENS)
"""

import pytest
import tempfile
import os
from pathlib import Path

from layer_2_intelligence.narrative_intelligence import (
    NarrativeIntelligenceLayer,
    NarrativeBeat,
    NarrativeArc,
    TurningPoint,
    NarrativeScene,
    EmotionalStatePoint,
    EquilibriumNarrativeSynthesizer,
    create_equilibrium_narrative_synthesizer,
    ENSQueryInterface,
    HypothesisScore,
    ContradictionResolution,
    EquilibriumTest,
    NarrativeStructure,
    MultimodalConsistency,
    BiasAdjustment,
    EquilibriumNarrative,
    NarrativeConfidenceReport,
)


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def tmp_investigation(tmp_path):
    return str(tmp_path / "inv_001")


@pytest.fixture
def nil_engine(tmp_investigation):
    return NarrativeIntelligenceLayer(tmp_investigation)


@pytest.fixture
def ens_engine(tmp_investigation):
    return EquilibriumNarrativeSynthesizer(tmp_investigation)


@pytest.fixture
def mock_evidence_fabric():
    return {
        "slots": [
            {"slot_id": "S1", "modality": "vision", "timestamp": 5.0, "confidence": 0.85,
             "metadata": {"detected": "person entering scene", "entity": "Actor1"}},
            {"slot_id": "S2", "modality": "audio", "timestamp": 5.2, "confidence": 0.78,
             "metadata": {"detected": "door sound"}},
            {"slot_id": "S3", "modality": "text", "timestamp": 15.0, "confidence": 0.82,
             "metadata": {"content": "confrontation statement", "entity": "Actor2"}},
            {"slot_id": "S4", "modality": "vision", "timestamp": 28.0, "confidence": 0.88,
             "metadata": {"detected": "aggressive gesture", "entity": "Actor1"}},
        ],
        "bundles": [
            {"bundle_id": "B1", "event_id": "E1", "support_score": 0.83,
             "modalities": ["vision", "audio"], "provenance": {"source": "camera_1"}},
            {"bundle_id": "B2", "event_id": "E2", "support_score": 0.76,
             "modalities": ["text", "vision"], "provenance": {"source": "transcript"}},
        ],
    }


@pytest.fixture
def mock_timeline_data():
    return {
        "events": [
            {"id": "E1", "timestamp": 5.0, "description": "Actor1 enters scene", "confidence": 0.85},
            {"id": "E2", "timestamp": 12.0, "description": "confrontation and conflict begins", "confidence": 0.78},
            {"id": "E3", "timestamp": 18.0, "description": "peak aggressive escalation", "confidence": 0.72},
            {"id": "E4", "timestamp": 25.0, "description": "reveal hidden motive", "confidence": 0.80},
            {"id": "E5", "timestamp": 32.0, "description": "resolution and agreement reached", "confidence": 0.75},
        ]
    }


@pytest.fixture
def mock_kg_data():
    return {
        "entities": [
            {"id": "Actor1", "type": "person"},
            {"id": "Actor2", "type": "person"},
            {"id": "Actor3", "type": "organization"},
        ],
        "relations": [
            {"source": "Actor1", "target": "Actor2", "relation": "conflicts_with"},
            {"source": "Actor2", "target": "Actor3", "relation": "represents"},
        ],
    }


@pytest.fixture
def mock_doe_distributive():
    return {
        "hypotheses": [
            {"id": "H0_canonical", "type": "canonical", "confidence": 0.85,
             "event_count": 25, "causal_edges": 15},
            {"id": "H1_alternative", "type": "alternative", "confidence": 0.72,
             "event_count": 22, "causal_edges": 12},
            {"id": "H2_speculative", "type": "speculative", "confidence": 0.58,
             "event_count": 18, "causal_edges": 9},
        ],
        "contradictions": [
            {"id": "C1", "type": "temporal",
             "hypotheses": ["H0_canonical", "H1_alternative"], "confidence": 0.7},
            {"id": "C2", "type": "causal",
             "hypotheses": ["H0_canonical", "H2_speculative"], "confidence": 0.65},
        ],
    }


@pytest.fixture
def mock_causality_data():
    return {
        "causal_edges": [
            {"cause": "E1", "effect": "E2", "strength": 0.82},
            {"cause": "E2", "effect": "E3", "strength": 0.75},
        ],
        "causal_threads": [
            {"thread_id": "CT1", "events": ["E1", "E2", "E3", "E4"], "confidence": 0.78},
            {"thread_id": "CT2", "events": ["E5", "E6", "E7"], "confidence": 0.71},
        ],
    }


@pytest.fixture
def mock_nil_data():
    return {
        "narrative_beats": [
            {"beat_id": "nb_000", "beat_type": "inciting_incident", "timestamp": 5.0,
             "description": "Actor1 enters scene", "confidence": 0.85, "sentiment": 0.1},
            {"beat_id": "nb_001", "beat_type": "escalation", "timestamp": 15.0,
             "description": "conflict begins", "confidence": 0.78, "sentiment": -0.45},
            {"beat_id": "nb_002", "beat_type": "climax", "timestamp": 28.0,
             "description": "peak confrontation", "confidence": 0.88, "sentiment": -0.72},
        ],
        "arc_map": {"arcs": [{"arc_id": "arc_000", "arc_type": "conflict", "start_time": 5.0, "end_time": 32.0}]},
        "turning_points": [
            {"tp_id": "tp_000", "tp_type": "crisis", "timestamp": 28.0, "impact": 0.85, "description": "Crisis"},
        ],
        "tension_curve": [0.2, 0.5, 0.8, 0.9, 0.5],
        "scenes": [],
        "emotional_state_map": {
            "Actor1": [{"timestamp": 5.0, "state": "neutral", "valence": 0.1, "arousal": 0.3}],
        },
    }


@pytest.fixture
def mock_ime_data():
    return {
        "intention_profiles": [
            {"entity": "Actor1", "primary_goal": "obtain_resource",
             "secondary_goals": ["maintain_status"], "hidden_motives": [],
             "confidence": 0.75, "consistency_score": 0.78},
            {"entity": "Actor2", "primary_goal": "protect_territory",
             "secondary_goals": [], "hidden_motives": [],
             "confidence": 0.82, "consistency_score": 0.85},
        ],
        "emotional_trajectory": {"consistency_score": 0.73},
    }


@pytest.fixture
def mock_aime_data():
    return {
        "agendas": [
            {"agenda_id": "A1", "owner": "Actor1", "priority": 0.85,
             "bias_score": 0.35, "influence_score": 0.72},
        ],
        "incentives": [],
        "influences": [],
    }


@pytest.fixture
def mock_rre_data():
    return {
        "role_transitions": [
            {"id": "RT1", "entity": "Actor1", "from_role": "observer",
             "to_role": "agent", "timestamp": 15.0, "transition_type": "smooth"},
        ],
        "agent_behaviors": {
            "Actor1": [{"id": "B1", "type": "aggressive", "timestamp": 18.0, "moral_score": 0.45}],
        },
    }


@pytest.fixture
def mock_donme_data():
    return {
        "deception_patterns": [
            {"pattern_id": "DP1", "actor": "Actor2", "type": "omission",
             "confidence": 0.72, "resolution_status": "resolved"},
        ],
        "manipulation_tactics": [],
    }


@pytest.fixture
def mock_cere_data():
    return {
        "tension_fields": [
            {"field_id": "TF1", "intensity": 0.75, "direction": "escalation",
             "affected_actors": ["Actor1", "Actor2"]},
        ],
        "escalation_vectors": [
            {"vector_id": "EV1", "magnitude": 1.45, "direction": "up", "velocity": 0.68},
        ],
        "equilibria": [
            {"equilibrium_id": "EQ1", "type": "nash", "stability_score": 0.71, "pareto_optimal": True},
        ],
        "resolution_paths": [
            {"path_id": "RP1", "type": "negotiated", "success_probability": 0.68},
        ],
    }


@pytest.fixture
def mock_made_data():
    return {
        "coalitions": [
            {"coalition_id": "C1", "members": ["Actor1", "Actor2"],
             "stability_score": 0.75, "formation_reason": "shared_interest"},
        ],
        "strategies": [],
    }


@pytest.fixture
def mock_politigon_data():
    return {
        "ideology_coordinates": [
            {"entity": "Actor1", "x": 0.65, "y": 0.42, "confidence": 0.78},
        ]
    }


# ===========================================================================
# NIL Tests
# ===========================================================================

class TestNarrativeIntelligenceLayerInit:

    def test_creates_nil_dir(self, tmp_investigation):
        nil = NarrativeIntelligenceLayer(tmp_investigation)
        assert Path(tmp_investigation, "nil").exists()

    def test_beat_types_defined(self, nil_engine):
        assert "inciting_incident" in nil_engine.BEAT_TYPES
        assert "climax" in nil_engine.BEAT_TYPES
        assert "resolution" in nil_engine.BEAT_TYPES
        assert len(nil_engine.BEAT_TYPES) == 6

    def test_arc_types_defined(self, nil_engine):
        assert "conflict" in nil_engine.ARC_TYPES
        assert "investigation" in nil_engine.ARC_TYPES
        assert len(nil_engine.ARC_TYPES) == 6

    def test_turning_point_types(self, nil_engine):
        assert "causal_reorientation" in nil_engine.TURNING_POINT_TYPES
        assert "emotional_inflection" in nil_engine.TURNING_POINT_TYPES
        assert len(nil_engine.TURNING_POINT_TYPES) == 5

    def test_scene_types(self, nil_engine):
        assert "confrontation" in nil_engine.SCENE_TYPES
        assert "revelation" in nil_engine.SCENE_TYPES
        assert len(nil_engine.SCENE_TYPES) == 7

    def test_emotional_states(self, nil_engine):
        assert "neutral" in nil_engine.EMOTIONAL_STATES
        assert "aggressive" in nil_engine.EMOTIONAL_STATES
        assert len(nil_engine.EMOTIONAL_STATES) == 8


class TestNarrativeBeat:

    def test_to_dict(self):
        beat = NarrativeBeat(
            beat_id="nb_001",
            beat_type="inciting_incident",
            timestamp=5.0,
            description="Test event",
            confidence=0.85,
            sentiment=0.1,
            evidence_refs=["E1"],
            entity_refs=["Actor1"],
        )
        d = beat.to_dict()
        assert d["beat_id"] == "nb_001"
        assert d["beat_type"] == "inciting_incident"
        assert d["timestamp"] == 5.0
        assert d["sentiment"] == 0.1
        assert isinstance(d["evidence_refs"], list)

    def test_defaults(self):
        beat = NarrativeBeat("nb_000", "escalation", 10.0, "desc", 0.7, -0.3)
        d = beat.to_dict()
        assert d["evidence_refs"] == []
        assert d["entity_refs"] == []


class TestNarrativeArc:

    def test_to_dict(self):
        arc = NarrativeArc("arc_000", "conflict", 0.0, 30.0, ["nb_000", "nb_001"])
        d = arc.to_dict()
        assert d["arc_id"] == "arc_000"
        assert d["arc_type"] == "conflict"
        assert d["resolution_status"] == "unresolved"


class TestTurningPoint:

    def test_to_dict(self):
        tp = TurningPoint("tp_000", "crisis", 28.0, 0.85, "Peak crisis")
        d = tp.to_dict()
        assert d["tp_type"] == "crisis"
        assert d["impact"] == 0.85
        assert isinstance(d["entities_affected"], list)


class TestNILProcess:

    def test_process_returns_nil_data(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        assert "narrative_beats" in result
        assert "arc_map" in result
        assert "turning_points" in result
        assert "tension_curve" in result
        assert "scenes" in result
        assert "emotional_state_map" in result
        assert "summary" in result

    def test_beats_extracted(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        beats = result["narrative_beats"]
        assert len(beats) > 0
        for beat in beats:
            assert "beat_id" in beat
            assert "beat_type" in beat
            assert beat["beat_type"] in nil_engine.BEAT_TYPES
            assert 0 <= beat["confidence"] <= 1

    def test_tension_curve_bounded(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        curve = result["tension_curve"]
        assert len(curve) > 0
        assert all(0.0 <= v <= 1.0 for v in curve)

    def test_arc_map_structure(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        arc_map = result["arc_map"]
        assert "arcs" in arc_map
        assert "total_arcs" in arc_map
        if arc_map["arcs"]:
            arc = arc_map["arcs"][0]
            assert "arc_type" in arc
            assert arc["arc_type"] in nil_engine.ARC_TYPES

    def test_emotional_state_map_entities(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        esm = result["emotional_state_map"]
        assert isinstance(esm, dict)
        # Entities from kg should appear
        for entity_states in esm.values():
            assert isinstance(entity_states, list)
            for point in entity_states:
                assert "state" in point
                assert "valence" in point

    def test_summary_fields(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        summary = result["summary"]
        assert "beat_count" in summary
        assert "arc_count" in summary
        assert "turning_point_count" in summary
        assert "peak_tension" in summary
        assert summary["beat_count"] > 0

    def test_writes_json_file(self, nil_engine, tmp_investigation, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        assert Path(tmp_investigation, "nil", "nil_data.json").exists()

    def test_empty_inputs_no_crash(self, nil_engine):
        result = nil_engine.process_investigation({}, {}, {})
        assert "narrative_beats" in result
        assert isinstance(result["narrative_beats"], list)

    def test_turning_points_have_impact(self, nil_engine, mock_evidence_fabric, mock_timeline_data, mock_kg_data):
        result = nil_engine.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)
        for tp in result["turning_points"]:
            assert 0.0 <= tp["impact"] <= 1.0
            assert tp["tp_type"] in nil_engine.TURNING_POINT_TYPES


# ===========================================================================
# ENS Tests
# ===========================================================================

class TestENSInit:

    def test_creates_ens_dir(self, tmp_investigation):
        ens = EquilibriumNarrativeSynthesizer(tmp_investigation)
        assert Path(tmp_investigation, "ens").exists()

    def test_factory_function(self, tmp_investigation):
        ens = create_equilibrium_narrative_synthesizer(tmp_investigation)
        assert isinstance(ens, EquilibriumNarrativeSynthesizer)
        assert ens.investigation_id == tmp_investigation


class TestHypothesisScore:

    def test_to_dict(self):
        s = HypothesisScore(
            hypothesis_id="H0", meta_score=0.85, rank=1,
            causal_consistency=0.80, evidence_completeness=0.75,
            emotional_fit=0.70, role_continuity=0.72,
            intention_alignment=0.68, deception_resolution=0.65,
            coalition_stability=0.60, conflict_equilibrium_score=0.55,
            contradiction_density=0.20,
        )
        d = s.to_dict()
        assert d["hypothesis_id"] == "H0"
        assert d["meta_score"] == 0.85
        assert d["rank"] == 1


class TestContradictionResolution:

    def test_to_dict(self):
        cr = ContradictionResolution(
            contradiction_id="C1", contradiction_type="temporal",
            resolution_method="dominant_override",
            confidence_before=0.7, confidence_after=0.6,
            impact_score=0.15, resolution_rationale="test",
        )
        d = cr.to_dict()
        assert d["resolution_method"] == "dominant_override"
        assert d["confidence_before"] == 0.7


class TestEquilibriumTest:

    def test_to_dict(self):
        et = EquilibriumTest(
            hypothesis_id="H0",
            incentive_equilibrium=True,
            emotional_equilibrium=True,
            strategic_equilibrium=True,
            conflict_equilibrium=True,
            passes_equilibrium=True,
            stability_score=0.72,
        )
        d = et.to_dict()
        assert d["passes_equilibrium"] is True
        assert d["stability_score"] == 0.72


class TestENSHypothesisScoring:

    def test_scores_returned(self, ens_engine, mock_doe_distributive):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        assert len(scores) > 0
        assert all(isinstance(s, HypothesisScore) for s in scores)

    def test_meta_score_bounded(self, ens_engine, mock_doe_distributive):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        assert all(0 <= s.meta_score <= 1 for s in scores)

    def test_rank_starts_at_one(self, ens_engine, mock_doe_distributive):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        assert scores[0].rank == 1

    def test_sorted_descending(self, ens_engine, mock_doe_distributive):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        for i in range(len(scores) - 1):
            assert scores[i].meta_score >= scores[i + 1].meta_score


class TestENSContradictionMinimization:

    def test_resolutions_returned(self, ens_engine, mock_doe_distributive, mock_causality_data, mock_nil_data):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        resolutions = ens_engine._minimize_contradictions(
            scores, mock_doe_distributive, mock_causality_data, mock_nil_data,
        )
        assert len(resolutions) > 0
        assert all(isinstance(r, ContradictionResolution) for r in resolutions)

    def test_valid_resolution_methods(self, ens_engine, mock_doe_distributive, mock_causality_data, mock_nil_data):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        resolutions = ens_engine._minimize_contradictions(
            scores, mock_doe_distributive, mock_causality_data, mock_nil_data,
        )
        valid = {"dominant_override", "weighted_resolve", "contradiction_dilution", "path_pruning"}
        assert all(r.resolution_method in valid for r in resolutions)


class TestENSEquilibriumFiltering:

    def test_tests_returned(self, ens_engine, mock_doe_distributive, mock_aime_data, mock_ime_data, mock_made_data, mock_cere_data):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        tests = ens_engine._test_equilibrium(scores, mock_aime_data, mock_ime_data, mock_made_data, mock_cere_data)
        assert len(tests) > 0
        assert all(isinstance(t, EquilibriumTest) for t in tests)

    def test_stability_bounded(self, ens_engine, mock_doe_distributive, mock_aime_data, mock_ime_data, mock_made_data, mock_cere_data):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        tests = ens_engine._test_equilibrium(scores, mock_aime_data, mock_ime_data, mock_made_data, mock_cere_data)
        assert all(0 <= t.stability_score <= 1 for t in tests)


class TestENSMultimodalConsistency:

    def test_consistency_returned(self, ens_engine, mock_doe_distributive, mock_evidence_fabric):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        results = ens_engine._check_multimodal_consistency(scores, mock_evidence_fabric)
        assert len(results) > 0
        assert all(isinstance(r, MultimodalConsistency) for r in results)

    def test_consistency_bounded(self, ens_engine, mock_doe_distributive, mock_evidence_fabric):
        scores = ens_engine._score_hypotheses(
            mock_doe_distributive, None, None, None, None, None,
            None, None, None, None, None, None,
        )
        results = ens_engine._check_multimodal_consistency(scores, mock_evidence_fabric)
        for r in results:
            assert 0 <= r.overall_consistency <= 1
            assert 0 <= r.vision_consistency <= 1
            assert 0 <= r.audio_consistency <= 1
            assert 0 <= r.text_consistency <= 1


class TestENSFullPipeline:

    def test_process_returns_all_keys(
        self, ens_engine, mock_doe_distributive, mock_causality_data, mock_nil_data,
        mock_aime_data, mock_ime_data, mock_rre_data, mock_donme_data, mock_cere_data,
        mock_made_data, mock_evidence_fabric, mock_politigon_data,
    ):
        results = ens_engine.process_investigation(
            doe_distributive=mock_doe_distributive,
            causality_data=mock_causality_data,
            nil_data=mock_nil_data,
            aime_data=mock_aime_data,
            ime_data=mock_ime_data,
            rre_data=mock_rre_data,
            donme_data=mock_donme_data,
            cere_data=mock_cere_data,
            made_data=mock_made_data,
            evidence_fabric=mock_evidence_fabric,
            politigon_data=mock_politigon_data,
        )
        assert "equilibrium_narrative" in results
        assert "confidence_report" in results
        assert "hypothesis_scores" in results
        assert "contradiction_resolutions" in results
        assert "equilibrium_tests" in results
        assert "bias_adjustments" in results

    def test_equilibrium_narrative_type(self, ens_engine, mock_doe_distributive, mock_nil_data, mock_evidence_fabric):
        results = ens_engine.process_investigation(
            doe_distributive=mock_doe_distributive,
            nil_data=mock_nil_data,
            evidence_fabric=mock_evidence_fabric,
        )
        assert isinstance(results["equilibrium_narrative"], EquilibriumNarrative)

    def test_confidence_report_type(self, ens_engine, mock_doe_distributive, mock_nil_data, mock_evidence_fabric):
        results = ens_engine.process_investigation(
            doe_distributive=mock_doe_distributive,
            nil_data=mock_nil_data,
            evidence_fabric=mock_evidence_fabric,
        )
        assert isinstance(results["confidence_report"], NarrativeConfidenceReport)

    def test_narrative_confidence_bounded(self, ens_engine, mock_doe_distributive, mock_nil_data, mock_evidence_fabric):
        results = ens_engine.process_investigation(
            doe_distributive=mock_doe_distributive,
            nil_data=mock_nil_data,
            evidence_fabric=mock_evidence_fabric,
        )
        narrative = results["equilibrium_narrative"]
        assert 0 <= narrative.overall_confidence <= 1
        assert 0 <= narrative.stability_score <= 1

    def test_hypothesis_count_in_report(self, ens_engine, mock_doe_distributive, mock_nil_data, mock_evidence_fabric):
        results = ens_engine.process_investigation(
            doe_distributive=mock_doe_distributive,
            nil_data=mock_nil_data,
            evidence_fabric=mock_evidence_fabric,
        )
        report = results["confidence_report"]
        assert report.hypothesis_count == 3  # 3 hypotheses in mock

    def test_writes_json_files(self, ens_engine, tmp_investigation, mock_doe_distributive):
        ens_engine.process_investigation(doe_distributive=mock_doe_distributive)
        assert Path(tmp_investigation, "ens", "equilibrium_narrative.json").exists()
        assert Path(tmp_investigation, "ens", "narrative_confidence_report.json").exists()

    def test_empty_inputs_no_crash(self, ens_engine):
        results = ens_engine.process_investigation()
        assert "equilibrium_narrative" in results
        assert isinstance(results["equilibrium_narrative"], EquilibriumNarrative)

    def test_narrative_has_investigation_id(self, ens_engine, tmp_investigation, mock_doe_distributive):
        results = ens_engine.process_investigation(doe_distributive=mock_doe_distributive)
        assert results["equilibrium_narrative"].investigation_id == tmp_investigation


class TestENSQueryInterface:

    def test_query_returns_narrative(self, tmp_investigation, mock_doe_distributive):
        ens = EquilibriumNarrativeSynthesizer(tmp_investigation)
        ens.process_investigation(doe_distributive=mock_doe_distributive)
        query = ENSQueryInterface(tmp_investigation)
        narrative = query.get_equilibrium_narrative()
        assert narrative is not None
        assert isinstance(narrative, EquilibriumNarrative)

    def test_query_returns_report(self, tmp_investigation, mock_doe_distributive):
        ens = EquilibriumNarrativeSynthesizer(tmp_investigation)
        ens.process_investigation(doe_distributive=mock_doe_distributive)
        query = ENSQueryInterface(tmp_investigation)
        report = query.get_confidence_report()
        assert report is not None
        assert isinstance(report, NarrativeConfidenceReport)

    def test_query_none_when_missing(self, tmp_investigation):
        query = ENSQueryInterface(tmp_investigation + "_nonexistent")
        assert query.get_equilibrium_narrative() is None
        assert query.get_confidence_report() is None


class TestNILENSIntegration:
    """NIL output feeds directly into ENS."""

    def test_nil_feeds_ens(
        self, tmp_investigation, mock_evidence_fabric, mock_timeline_data,
        mock_kg_data, mock_doe_distributive, mock_causality_data,
    ):
        nil = NarrativeIntelligenceLayer(tmp_investigation + "_nil")
        nil_data = nil.process_investigation(mock_evidence_fabric, mock_timeline_data, mock_kg_data)

        ens = EquilibriumNarrativeSynthesizer(tmp_investigation + "_ens")
        results = ens.process_investigation(
            doe_distributive=mock_doe_distributive,
            nil_data=nil_data,
            causality_data=mock_causality_data,
            evidence_fabric=mock_evidence_fabric,
        )

        narrative = results["equilibrium_narrative"]
        assert len(narrative.narrative_beats) == len(nil_data["narrative_beats"])
        assert narrative.overall_confidence > 0
