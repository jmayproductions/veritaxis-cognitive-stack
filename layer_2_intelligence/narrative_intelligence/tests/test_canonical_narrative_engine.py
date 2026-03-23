"""
Tests for CanonicalNarrativeEngine (CNE §47)
"""
import json
import pytest
from pathlib import Path

from layer_2_intelligence.narrative_intelligence import (
    CanonicalNarrativeEngine,
    create_canonical_narrative_engine,
    CNEQueryInterface,
    NarrativeLayer,
    EvidenceLink,
    ClaimEvidenceMap,
    CausalCertaintyIndex,
    AgentProfile,
    NarrativeConfidenceJustification,
    CanonicalNarrativeBundle,
)


# ---------------------------------------------------------------------------
# Shared mock data
# ---------------------------------------------------------------------------

MOCK_EQ_NARRATIVE = {
    "investigation_id": "test_inv_cne",
    "narrative_id": "H0_canonical",
    "overall_confidence": 0.672,
    "stability_score": 0.85,
    "narrative_beats": [
        {"beat_type": "inciting_incident", "description": "Initial confrontation", "timestamp": 0.0, "confidence": 0.8},
        {"beat_type": "escalation", "description": "Pressure applied", "timestamp": 8.0, "confidence": 0.75},
        {"beat_type": "climax", "description": "Final resolution", "timestamp": 20.0, "confidence": 0.7},
    ],
    "turning_points": [
        {"type": "crisis", "description": "Critical decision point", "timestamp": 10.0},
    ],
    "event_timeline": [
        {"timestamp": 5.0, "description": "First meeting", "confidence": 0.85, "event_type": "meeting"},
        {"timestamp": 12.0, "description": "Exchange occurs", "confidence": 0.78, "event_type": "exchange"},
    ],
    "causal_chains": [
        {"chain_id": "chain_001", "events": ["event_A", "event_B"], "confidence": 0.82},
        {"chain_id": "chain_002", "events": ["event_B", "event_C"], "confidence": 0.74},
    ],
    "agent_motives": {
        "agent_alpha": {"primary_goal": "acquire_resources", "hidden_motives": ["control"]},
        "agent_beta": {"primary_goal": "resist_pressure", "hidden_motives": []},
        "agent_gamma": {"primary_goal": "observe_outcome", "hidden_motives": ["sabotage"]},
    },
    "emotional_arcs": [
        {"entity": "agent_alpha", "states": [{"valence": 0.2}, {"valence": 0.8}]},
        {"entity": "agent_beta", "states": [{"valence": 0.6}, {"valence": 0.3}]},
    ],
    "deception_episodes": [
        {"agent": "agent_alpha", "type": "misdirection", "confidence": 0.7},
    ],
    "conflict_escalation": [{"level": "high", "timestamp": 12.0}],
    "conflict_resolution": [
        {"type": "negotiation", "success_probability": 0.6},
    ],
    "equilibrium_state": {"equilibrium_type": "Nash-stable", "meta_score": 0.672, "stability_score": 0.85},
    "evidence_references": [
        {"event_id": "ev_001", "bundle_id": "bndl_001", "support_score": 0.8},
        {"event_id": "ev_002", "bundle_id": "bndl_002", "support_score": 0.72},
    ],
    "counter_hypotheses": [
        {"hypothesis_id": "H1_alt", "reason_discarded": "Insufficient causal support"},
    ],
    "contradiction_explanations": ["Contradiction between agent_alpha testimony and physical evidence"],
}

MOCK_CONF_REPORT = {
    "causal_confidence": 0.78,
    "emotional_consistency_score": 0.72,
    "evidence_density": 0.65,
    "narrative_coherence_index": 0.80,
}

MOCK_EVIDENCE_LINKS = [
    {"bundle_id": "bndl_001", "modality": "vision", "confidence": 0.85, "timestamp": 5.0, "event_id": "ev_001"},
    {"bundle_id": "bndl_002", "modality": "audio", "confidence": 0.78, "timestamp": 12.0, "event_id": "ev_002"},
    {"bundle_id": "bndl_003", "modality": "text", "confidence": 0.90, "timestamp": 15.0, "event_id": "ev_003"},
]

MOCK_ROLE_MAPS = {
    "agent_alpha": ["protagonist", "manipulator"],
    "agent_beta": ["antagonist"],
}

MOCK_INTENTION_PROFILES = [
    {"agent": "agent_alpha", "primary_intention": "financial_gain"},
    {"agent": "agent_beta", "primary_intention": "self_preservation"},
]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def tmp_inv(tmp_path):
    return str(tmp_path / "inv_cne_test")


@pytest.fixture
def cne(tmp_inv):
    return create_canonical_narrative_engine(tmp_inv)


@pytest.fixture
def full_results(cne):
    return cne.process_investigation(
        equilibrium_narrative=MOCK_EQ_NARRATIVE,
        narrative_confidence_report=MOCK_CONF_REPORT,
        evidence_links=MOCK_EVIDENCE_LINKS,
        role_maps=MOCK_ROLE_MAPS,
        intention_profiles=MOCK_INTENTION_PROFILES,
        deception_flags=[],
        conflict_fields=[],
    )


# ---------------------------------------------------------------------------
# Init tests
# ---------------------------------------------------------------------------

class TestCNEInit:
    def test_factory_returns_engine(self, tmp_inv):
        engine = create_canonical_narrative_engine(tmp_inv)
        assert isinstance(engine, CanonicalNarrativeEngine)

    def test_dirs_created(self, tmp_inv):
        create_canonical_narrative_engine(tmp_inv)
        cne_dir = Path(tmp_inv) / "cne"
        bundle_dir = cne_dir / "bundle"
        assert cne_dir.exists()
        assert bundle_dir.exists()

    def test_investigation_id_stored(self, cne, tmp_inv):
        assert cne.investigation_id == tmp_inv


# ---------------------------------------------------------------------------
# Stage 1 — Layer Assembly
# ---------------------------------------------------------------------------

class TestLayerAssembly:
    def test_returns_six_layers(self, full_results):
        layers = full_results["narrative_layers"]
        assert len(layers) == 6

    def test_layer_types(self, full_results):
        types = [l.layer_type for l in full_results["narrative_layers"]]
        assert types == ["structural", "causal", "agent", "evidence", "emotional", "strategic"]

    def test_structural_layer_beats(self, full_results):
        structural = full_results["narrative_layers"][0]
        assert structural.layer_type == "structural"
        assert len(structural.content["beats"]) == len(MOCK_EQ_NARRATIVE["narrative_beats"])

    def test_causal_layer_edges(self, full_results):
        causal = full_results["narrative_layers"][1]
        assert causal.layer_type == "causal"
        assert len(causal.content["causal_edges"]) == len(MOCK_EQ_NARRATIVE["causal_chains"])

    def test_evidence_layer_multimodal_anchors(self, full_results):
        evidence = full_results["narrative_layers"][3]
        assert evidence.layer_type == "evidence"
        assert len(evidence.content["multimodal_anchors"]) == len(MOCK_EVIDENCE_LINKS)

    def test_agent_layer_has_roles_and_intentions(self, full_results):
        agent_layer = full_results["narrative_layers"][2]
        assert "roles" in agent_layer.content
        assert "intentions" in agent_layer.content

    def test_emotional_layer_has_arcs(self, full_results):
        emotional = full_results["narrative_layers"][4]
        assert "emotional_arcs" in emotional.content

    def test_strategic_layer_has_conflict(self, full_results):
        strategic = full_results["narrative_layers"][5]
        assert "conflict_fields" in strategic.content


# ---------------------------------------------------------------------------
# Stage 2 — Legal/Forensic
# ---------------------------------------------------------------------------

class TestLegalForensic:
    def test_witness_reliability_keyed_by_agent_motives(self, full_results):
        legal = full_results["legal_components"]
        wr = legal["witness_reliability"]
        # Must be keyed by agent names from agent_motives (3 agents)
        for agent in MOCK_EQ_NARRATIVE["agent_motives"]:
            assert agent in wr

    def test_claim_evidence_maps_present(self, full_results):
        legal = full_results["legal_components"]
        assert "claim_evidence_maps" in legal
        assert len(legal["claim_evidence_maps"]) > 0

    def test_causal_certainty_indices(self, full_results):
        legal = full_results["legal_components"]
        assert "causal_certainty_indices" in legal
        assert len(legal["causal_certainty_indices"]) == len(MOCK_EQ_NARRATIVE["causal_chains"])

    def test_deceptive_agent_lower_reliability(self, full_results):
        wr = full_results["legal_components"]["witness_reliability"]
        # agent_alpha is deceptive with confidence 0.7 → reliability < 0.80
        assert wr["agent_alpha"] < 0.80

    def test_non_deceptive_agent_reliability(self, full_results):
        wr = full_results["legal_components"]["witness_reliability"]
        # agent_beta is not deceptive → reliability == 0.80
        assert wr["agent_beta"] == pytest.approx(0.80)

    def test_contradiction_explanations_present(self, full_results):
        legal = full_results["legal_components"]
        assert "contradiction_explanations" in legal


# ---------------------------------------------------------------------------
# Stage 3 — Storyplane Rendering
# ---------------------------------------------------------------------------

class TestStoryplaneRendering:
    def test_narrative_summary_contains_marker(self, full_results):
        sp = full_results["storyplane"]
        assert "NARRATIVE SUMMARY" in sp["narrative_summary"]

    def test_chronological_reconstruction_marker(self, full_results):
        sp = full_results["storyplane"]
        assert "CHRONOLOGICAL RECONSTRUCTION" in sp["chronological_reconstruction"]

    def test_chronological_timestamps(self, full_results):
        chrono = full_results["storyplane"]["chronological_reconstruction"]
        # Mock timeline has events at 5.0s and 12.0s
        assert "[5.0s]" in chrono
        assert "[12.0s]" in chrono

    def test_turning_points_marker(self, full_results):
        sp = full_results["storyplane"]
        assert "TURNING POINTS" in sp["turning_points"]

    def test_motive_explanations_marker(self, full_results):
        sp = full_results["storyplane"]
        assert "AGENT MOTIVATIONS" in sp["motive_explanations"]

    def test_all_storyplane_fields_present(self, full_results):
        sp = full_results["storyplane"]
        expected_keys = [
            "narrative_summary", "chronological_reconstruction", "turning_points",
            "motive_explanations", "emotional_arc_narrative", "deception_revelations",
            "conflict_resolution_sequence",
        ]
        for k in expected_keys:
            assert k in sp


# ---------------------------------------------------------------------------
# Stage 4 — Evidence Weaving
# ---------------------------------------------------------------------------

class TestEvidenceWeaving:
    def test_evidence_links_count(self, full_results):
        ev = full_results["evidence_weave"]
        assert len(ev["evidence_links"]) == len(MOCK_EVIDENCE_LINKS)

    def test_evidence_link_types(self, full_results):
        links = full_results["evidence_weave"]["evidence_links"]
        types = {l.evidence_type for l in links}
        assert types == {"vision", "audio", "text"}

    def test_evidence_map_total_links(self, full_results):
        em = full_results["evidence_weave"]["evidence_map"]
        assert em["total_links"] == len(MOCK_EVIDENCE_LINKS)

    def test_evidence_map_links_by_type(self, full_results):
        em = full_results["evidence_weave"]["evidence_map"]
        lbt = em["links_by_type"]
        assert lbt["vision"] == 1
        assert lbt["audio"] == 1
        assert lbt["text"] == 1


# ---------------------------------------------------------------------------
# Stage 5 — Explanation Generation
# ---------------------------------------------------------------------------

class TestExplanationGeneration:
    def test_why_this_narrative_has_meta_score(self, full_results):
        why = full_results["explanations"]["why_this_narrative"]
        assert any("meta-score" in w for w in why)

    def test_hypothesis_decisions_includes_accepted(self, full_results):
        decisions = full_results["explanations"]["hypothesis_decisions"]
        accepted = [d for d in decisions if d["decision"] == "accepted"]
        assert len(accepted) >= 1

    def test_hypothesis_decisions_includes_rejected(self, full_results):
        decisions = full_results["explanations"]["hypothesis_decisions"]
        rejected = [d for d in decisions if d["decision"] == "rejected"]
        assert len(rejected) >= 1

    def test_coherence_explanation_has_confidence(self, full_results):
        coherence = full_results["explanations"]["coherence_explanation"]
        assert any("confidence" in c for c in coherence)


# ---------------------------------------------------------------------------
# CanonicalNarrativeBundle
# ---------------------------------------------------------------------------

class TestCanonicalNarrativeBundle:
    def test_bundle_returned(self, full_results):
        bundle = full_results["canonical_bundle"]
        assert isinstance(bundle, CanonicalNarrativeBundle)

    def test_confidence_justification_total(self, full_results):
        bundle = full_results["canonical_bundle"]
        assert bundle.confidence_justification.confidence_total == pytest.approx(
            MOCK_EQ_NARRATIVE["overall_confidence"]
        )

    def test_bundle_six_layers(self, full_results):
        bundle = full_results["canonical_bundle"]
        assert len(bundle.narrative_layers) == 6

    def test_bundle_chronozoom_compatible(self, full_results):
        bundle = full_results["canonical_bundle"]
        assert bundle.chronozoom_compatible is True

    def test_bundle_export_formats(self, full_results):
        bundle = full_results["canonical_bundle"]
        assert "json" in bundle.export_formats
        assert "markdown" in bundle.export_formats
        assert "chronozoom" in bundle.export_formats

    def test_agent_profiles_built(self, full_results):
        bundle = full_results["canonical_bundle"]
        agent_ids = {p.agent_id for p in bundle.agent_profiles}
        # All 3 agents from agent_motives should be present
        for agent in MOCK_EQ_NARRATIVE["agent_motives"]:
            assert agent in agent_ids

    def test_deceptive_agent_has_flags(self, full_results):
        bundle = full_results["canonical_bundle"]
        alpha = next(p for p in bundle.agent_profiles if p.agent_id == "agent_alpha")
        assert len(alpha.deception_flags) > 0

    def test_bundle_to_dict_serializable(self, full_results):
        bundle = full_results["canonical_bundle"]
        d = bundle.to_dict()
        s = json.dumps(d)
        assert len(s) > 100


# ---------------------------------------------------------------------------
# Stage 6 — Export files
# ---------------------------------------------------------------------------

class TestExportFiles:
    def test_all_six_files_exist(self, cne, full_results):
        expected = [
            "canonical_narrative.json",
            "canonical_narrative.md",
            "evidence_map.json",
            "agent_profiles.json",
            "chronozoom_layers.json",
            "contradictions_explainer.json",
        ]
        for fname in expected:
            p = cne.bundle_dir / fname
            assert p.exists(), f"Missing: {fname}"

    def test_canonical_json_valid(self, cne, full_results):
        p = cne.bundle_dir / "canonical_narrative.json"
        with open(p) as f:
            data = json.load(f)
        assert "narrative_layers" in data
        assert len(data["narrative_layers"]) == 6

    def test_markdown_contains_header(self, cne, full_results):
        p = cne.bundle_dir / "canonical_narrative.md"
        content = p.read_text(encoding="utf-8")
        assert "# CANONICAL NARRATIVE" in content

    def test_evidence_map_json_valid(self, cne, full_results):
        p = cne.bundle_dir / "evidence_map.json"
        with open(p) as f:
            data = json.load(f)
        assert "total_links" in data
        assert data["total_links"] == len(MOCK_EVIDENCE_LINKS)

    def test_chronozoom_json_has_events(self, cne, full_results):
        p = cne.bundle_dir / "chronozoom_layers.json"
        with open(p) as f:
            data = json.load(f)
        assert "narrative_events" in data


# ---------------------------------------------------------------------------
# CNEQueryInterface
# ---------------------------------------------------------------------------

class TestCNEQueryInterface:
    def test_get_narrative_markdown(self, cne, full_results):
        qi = CNEQueryInterface(cne.investigation_id)
        md = qi.get_narrative_markdown()
        assert md is not None
        assert "# CANONICAL NARRATIVE" in md

    def test_get_chronozoom_layers(self, cne, full_results):
        qi = CNEQueryInterface(cne.investigation_id)
        cz = qi.get_chronozoom_layers()
        assert cz is not None
        assert "narrative_events" in cz

    def test_get_contradictions_explainer(self, cne, full_results):
        qi = CNEQueryInterface(cne.investigation_id)
        ce = qi.get_contradictions_explainer()
        assert ce is not None
        assert "explanations" in ce

    def test_get_evidence_map(self, cne, full_results):
        qi = CNEQueryInterface(cne.investigation_id)
        em = qi.get_evidence_map()
        assert em is not None
        assert "total_links" in em

    def test_get_agent_profiles(self, cne, full_results):
        qi = CNEQueryInterface(cne.investigation_id)
        profiles = qi.get_agent_profiles()
        assert len(profiles) > 0

    def test_get_canonical_narrative_roundtrip(self, cne, full_results):
        qi = CNEQueryInterface(cne.investigation_id)
        bundle = qi.get_canonical_narrative()
        assert bundle is not None
        assert isinstance(bundle, CanonicalNarrativeBundle)
        assert bundle.confidence_justification.confidence_total == pytest.approx(
            MOCK_EQ_NARRATIVE["overall_confidence"]
        )


# ---------------------------------------------------------------------------
# Empty input handling
# ---------------------------------------------------------------------------

class TestEmptyInputs:
    def test_no_crash_empty_inputs(self, cne):
        results = cne.process_investigation()
        assert "canonical_bundle" in results
        bundle = results["canonical_bundle"]
        assert len(bundle.narrative_layers) == 6

    def test_empty_evidence_links(self, cne):
        results = cne.process_investigation(
            equilibrium_narrative=MOCK_EQ_NARRATIVE,
            evidence_links=[],
        )
        ev = results["evidence_weave"]
        assert ev["evidence_map"]["total_links"] == 0
