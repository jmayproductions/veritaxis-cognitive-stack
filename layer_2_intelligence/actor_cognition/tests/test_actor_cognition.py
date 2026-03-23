"""
Actor Cognition Module — Test Suite
====================================
Covers all five engines from the omnicopilot spec:
  - CausalityEngine (S-tier: 7 algorithms)
  - IntentionMotivationEngine
  - DeceptionManipulationEngine
  - AgendaInfluenceEngine
  - RoleReasoningEngine (Section 40)
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from layer_2_intelligence.actor_cognition import (
    CausalityEngine, CausationType, CausalEdge,
    IntentionMotivationEngine,
    GoalHypothesis, BehaviorPattern, IntentionProfile,
    PlanCandidate, MotivationVector, IntentionConflict, IntentImpactVector,
    DeceptionManipulationEngine,
    LieDetection, HalfTruth, Omission, Misdirection,
    NarrativeAgenda, DeceptionCluster, PropagandaPattern, DeceptionTimeline,
    AgendaInfluenceEngine,
    AgendaProfile, InfluenceRelation, IdeologySignature, IncentiveStructure,
    CoordinationSignal, AgendaHypothesis, PowerStructure, AgendaEvolutionPoint,
    RoleReasoningEngine, RoleAssignment, RoleTransition, AgencyScore, IdentityDrift,
    InvestigationPipeline, InvestigationReport,
)


# ═══════════════════════════════════════════════════════════════════════════════
# FIXTURE — shared causality engine
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def causality_engine():
    engine = CausalityEngine(investigation_id="test_case")
    edges = [
        CausalEdge("e1", "event_a", "event_b", CausationType.PROBABILISTIC, 0.8),
        CausalEdge("e2", "event_b", "event_c", CausationType.LOGICAL, 0.7),
        CausalEdge("e3", "event_a", "event_c", CausationType.PHYSICAL, 0.3),
        CausalEdge("e4", "event_c", "event_d", CausationType.NARRATIVE, 0.9),
    ]
    for e in edges:
        engine.edges[e.edge_id] = e
    return engine


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION A: CausalEdge data structure
# ═══════════════════════════════════════════════════════════════════════════════

class TestCausalEdge:
    def test_creation(self):
        e = CausalEdge("x", "A", "B", CausationType.PROBABILISTIC, 0.75)
        assert e.edge_id == "x"
        assert e.cause_event_id == "A"
        assert e.strength == 0.75
        assert e.causation_type == CausationType.PROBABILISTIC

    def test_to_dict(self):
        e = CausalEdge("x", "A", "B", CausationType.NARRATIVE, 0.5)
        d = e.to_dict()
        assert d["causation_type"] == "narrative"
        assert d["strength"] == 0.5

    def test_causation_types(self):
        for ct in CausationType:
            assert ct.value  # all have string values


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION B: CausalityEngine — 7 S-tier algorithms
# ═══════════════════════════════════════════════════════════════════════════════

class TestCounterfactualReasoning:
    def test_basic(self, causality_engine):
        r = causality_engine.compute_counterfactual_reasoning_pearl(
            "event_b", {"action": "removed"}
        )
        assert r["counterfactual_valid"] is True
        assert r["event_id"] == "event_b"
        assert "affected_event_count" in r
        assert "probability_shifts" in r

    def test_blocking(self, causality_engine):
        r = causality_engine.compute_counterfactual_reasoning_pearl(
            "event_a", {"action": "blocked"}
        )
        assert r["counterfactual_valid"] is True

    def test_alternative_state(self, causality_engine):
        r = causality_engine.compute_counterfactual_reasoning_pearl(
            "event_c", {"state": "different", "value": 0.8}
        )
        assert r["counterfactual_valid"] is True
        assert "probability_shifts" in r


class TestCausalStrength:
    def test_basic(self, causality_engine):
        r = causality_engine.quantify_causal_strength_bayesian("event_a", "event_b")
        assert "causal_power" in r
        assert "causal_necessity" in r
        assert "causal_sufficiency" in r
        assert "prob_effect_given_cause" in r
        assert "prob_effect_given_not_cause" in r
        assert 0 <= r["prob_effect_given_cause"] <= 1
        assert 0 <= r["prob_effect_given_not_cause"] <= 1

    def test_probabilistic_contrast(self, causality_engine):
        r = causality_engine.quantify_causal_strength_bayesian("event_a", "event_c")
        assert "probabilistic_contrast" in r
        expected = r["prob_effect_given_cause"] - r["prob_effect_given_not_cause"]
        assert abs(r["probabilistic_contrast"] - expected) < 0.01

    def test_relationship_type(self, causality_engine):
        r = causality_engine.quantify_causal_strength_bayesian("event_a", "event_b")
        valid = {"necessary_and_sufficient", "necessary_but_not_sufficient",
                 "sufficient_but_not_necessary", "contributory", "weak_or_spurious"}
        assert r["relationship_type"] in valid

    def test_necessity_and_sufficiency(self, causality_engine):
        r = causality_engine.quantify_causal_strength_bayesian("event_c", "event_d")
        assert 0 <= r["causal_necessity"] <= 1
        assert r["causal_sufficiency"] == r["prob_effect_given_cause"]


class TestInterventionModeling:
    def test_basic(self, causality_engine):
        r = causality_engine.model_intervention_propagation(
            "event_a", {"value": "blocked"}, max_depth=3
        )
        assert r["intervention_event"] == "event_a"
        assert r["propagation_possible"] is True
        assert "total_affected_events" in r
        assert "propagation_trace" in r

    def test_cascade(self, causality_engine):
        r = causality_engine.model_intervention_propagation(
            "event_a", {"amplification": 2.0}, max_depth=5
        )
        assert "cascade_detected" in r
        assert "total_system_impact" in r

    def test_depth_limit(self, causality_engine):
        r = causality_engine.model_intervention_propagation(
            "event_a", {"value": 0}, max_depth=2
        )
        assert r["max_propagation_depth"] <= 2

    def test_magnitude_tracking(self, causality_engine):
        r = causality_engine.model_intervention_propagation(
            "event_a", {"magnitude": 1.0}, max_depth=4
        )
        assert "max_magnitude_reached" in r
        assert "avg_magnitude" in r
        assert r["max_magnitude_reached"] >= 0

    def test_dampening(self, causality_engine):
        r = causality_engine.model_intervention_propagation(
            "event_c", {"value": 0.1}, max_depth=3
        )
        assert "dampening_observed" in r


class TestStructuralCausalModels:
    def test_basic(self, causality_engine):
        r = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c", "event_d"]
        )
        assert r["event_count"] == 4
        assert "edge_count" in r
        assert "endogenous_variables" in r
        assert "exogenous_variables" in r

    def test_exogenous(self, causality_engine):
        r = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c"]
        )
        assert "event_a" in r["exogenous_variables"]
        assert r["exogenous_count"] >= 1

    def test_endogenous(self, causality_engine):
        r = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c"]
        )
        assert "event_b" in r["endogenous_variables"]
        assert "event_c" in r["endogenous_variables"]

    def test_structural_equations(self, causality_engine):
        r = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c"]
        )
        assert "structural_equations" in r
        assert len(r["structural_equations"]) > 0
        eq = r["structural_equations"][0]
        assert "target" in eq
        assert "parents" in eq
        assert "coefficients" in eq

    def test_markov_condition(self, causality_engine):
        r = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c", "event_d"]
        )
        assert "markov_condition_satisfied" in r
        assert isinstance(r["markov_condition_satisfied"], bool)

    def test_topological_order(self, causality_engine):
        r = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c", "event_d"]
        )
        assert "topological_order" in r
        if r["causal_flow"] == "acyclic":
            assert len(r["topological_order"]) == 4


class TestGrangerCausality:
    def test_basic(self, causality_engine):
        import math
        cause_ts = [(i, 10 + 0.5 * i) for i in range(30)]
        effect_ts = [(i, 5 + 0.3 * cause_ts[max(0, i-2)][1]) for i in range(30)]
        r = causality_engine.test_granger_causality(cause_ts, effect_ts, max_lag=5)
        assert "granger_causality" in r
        assert isinstance(r["granger_causality"], bool)

    def test_insufficient_data(self, causality_engine):
        cause_ts = [(i, i) for i in range(5)]
        effect_ts = [(i, i + 1) for i in range(5)]
        r = causality_engine.test_granger_causality(cause_ts, effect_ts, max_lag=2)
        assert r["granger_causality"] is False
        assert "reason" in r

    def test_predictive_improvement(self, causality_engine):
        cause_ts = [(i, 10 + 0.5 * i) for i in range(30)]
        effect_ts = [(i, 5 + 0.4 * cause_ts[max(0, i-2)][1]) for i in range(30)]
        r = causality_engine.test_granger_causality(cause_ts, effect_ts, max_lag=4)
        if r.get("predictive_improvement") is not None:
            assert r["predictive_improvement"] >= 0


class TestMediationAnalysis:
    def test_basic(self, causality_engine):
        r = causality_engine.analyze_mediation_pathways(
            "event_a", "event_c", ["event_b"]
        )
        assert "cause_event" in r
        assert "effect_event" in r
        assert "mediation_possible" in r

    def test_with_mediator(self, causality_engine):
        r = causality_engine.analyze_mediation_pathways(
            "event_a", "event_c", ["event_b"]
        )
        if r["mediation_possible"]:
            assert "total_effect" in r
            assert "direct_effect" in r
            assert "total_indirect_effect" in r
            assert "mediator_effects" in r

    def test_proportion(self, causality_engine):
        r = causality_engine.analyze_mediation_pathways(
            "event_a", "event_c", ["event_b"]
        )
        if r.get("proportion_mediated") is not None:
            assert 0 <= r["proportion_mediated"] <= 1

    def test_no_path(self, causality_engine):
        r = causality_engine.analyze_mediation_pathways(
            "event_d", "event_a", ["event_b", "event_c"]
        )
        assert r["mediation_possible"] is False


class TestCausalAttribution:
    def test_basic(self, causality_engine):
        r = causality_engine.compute_causal_attribution_scores("event_d")
        assert r["outcome_event"] == "event_d"
        assert "attribution_possible" in r

    def test_contributors(self, causality_engine):
        r = causality_engine.compute_causal_attribution_scores("event_c")
        if r["attribution_possible"]:
            assert "attributions" in r
            assert "contributor_count" in r
            assert r["contributor_count"] > 0

    def test_shapley_values(self, causality_engine):
        r = causality_engine.compute_causal_attribution_scores("event_d")
        if r.get("attributions"):
            for event, scores in r["attributions"].items():
                assert "shapley" in scores
                assert "total_attribution" in scores
                assert scores["shapley"] >= 0

    def test_top_contributor(self, causality_engine):
        r = causality_engine.compute_causal_attribution_scores("event_d")
        if r["attribution_possible"]:
            assert "top_contributor" in r
            assert "top_attribution_score" in r

    def test_gini(self, causality_engine):
        r = causality_engine.compute_causal_attribution_scores("event_c")
        if r.get("gini_coefficient") is not None:
            assert 0 <= r["gini_coefficient"] <= 1

    def test_path_based(self, causality_engine):
        r = causality_engine.compute_causal_attribution_scores("event_d")
        if r.get("attributions"):
            for _, scores in r["attributions"].items():
                assert "path_based" in scores


class TestCausalityIntegration:
    def test_full_pipeline(self, causality_engine):
        scm = causality_engine.build_structural_causal_model(
            ["event_a", "event_b", "event_c", "event_d"]
        )
        assert scm["event_count"] == 4

        strength = causality_engine.quantify_causal_strength_bayesian("event_a", "event_b")
        assert "causal_power" in strength

        intervention = causality_engine.model_intervention_propagation(
            "event_a", {"value": 0}
        )
        assert intervention["propagation_possible"]

        mediation = causality_engine.analyze_mediation_pathways(
            "event_a", "event_c", ["event_b"]
        )
        assert "mediation_possible" in mediation

    def test_all_methods_exist(self):
        engine = CausalityEngine(investigation_id="summary_test")
        for method in [
            "compute_counterfactual_reasoning_pearl",
            "quantify_causal_strength_bayesian",
            "model_intervention_propagation",
            "build_structural_causal_model",
            "test_granger_causality",
            "analyze_mediation_pathways",
            "compute_causal_attribution_scores",
        ]:
            assert hasattr(engine, method), f"Missing: {method}"


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION C: Intention & Motivation Engine
# ═══════════════════════════════════════════════════════════════════════════════

class TestGoalHypothesis:
    def test_creation(self):
        g = GoalHypothesis(
            goal_id="g1", entity_id="p1", goal_type="escape",
            goal_description="Flee", confidence=0.85,
            evidence_sources=["e1", "e2"], behavior_alignment=0.9,
            claim_alignment=0.6, emotional_alignment=0.8, causal_support=0.7,
            timestamp_range=(10.0, 25.0), hypothesis_ids=["H0"],
            intent_category="implied"
        )
        assert g.goal_type == "escape"
        assert g.confidence == 0.85
        assert g.intent_category == "implied"

    def test_to_dict(self):
        g = GoalHypothesis(
            goal_id="g2", entity_id="p2", goal_type="control",
            goal_description="", confidence=0.72,
            evidence_sources=[], behavior_alignment=0.8,
            claim_alignment=0.9, emotional_alignment=0.65, causal_support=0.85,
            timestamp_range=(5.0, 30.0), hypothesis_ids=["H0"],
            intent_category="explicit"
        )
        d = g.to_dict()
        assert d["goal_type"] == "control"
        assert d["timestamp_range"] == [5.0, 30.0]
        assert d["intent_category"] == "explicit"


class TestIntentionMotivationEngine:
    def test_initialization(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        assert (tmp_path / "inv" / "ime").exists()
        assert "escape" in ime.goal_types
        assert "control" in ime.goal_types
        assert "deceive" in ime.goal_types

    def test_goal_types_taxonomy(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        for goal in ["escape", "control", "obtain", "conceal", "influence",
                     "protect", "observe", "destroy", "cooperate", "deceive"]:
            assert goal in ime.goal_types
            assert "keywords" in ime.goal_types[goal]
            assert "urgency" in ime.goal_types[goal]

    def test_behavior_patterns(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        for p in ["approach", "retreat", "defensive", "aggressive",
                  "deceptive", "cooperative", "surveillance"]:
            assert p in ime.behavior_patterns
            assert "signals" in ime.behavior_patterns[p]

    def test_motivation_types(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        for m in ["fear", "guilt", "opportunism", "dominance", "manipulation",
                  "self_preservation", "loyalty", "revenge", "curiosity", "duty"]:
            assert m in ime.motivation_types

    def test_deception_markers(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        for mk in ["emotional_mismatch", "behavior_claim_conflict", "sudden_role_shift",
                   "inconsistent_causality", "narrative_misdirection", "false_calm"]:
            assert mk in ime.deception_markers

    def test_weights_sum(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        for key in ["behavior", "claims", "emotional", "causal", "narrative", "bias_correction"]:
            assert key in ime.weights
        total = sum(ime.weights.values())
        assert 0.95 <= total <= 1.05

    def test_process_investigation_signature(self, tmp_path):
        import inspect
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        sig = inspect.signature(ime.process_investigation)
        for p in ["role_data", "evidence_fabric", "causality_data",
                  "narrative_data", "kg_data", "timeline_data"]:
            assert p in sig.parameters

    def test_extract_entities(self, tmp_path):
        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        role = {"roles": [{"entity_id": "p1"}, {"entity_id": "p2"}]}
        kg   = {"entities": [{"entity_id": "p1"}, {"entity_id": "p3"}]}
        ents = ime._extract_entities(role, kg)
        assert "p1" in ents
        assert "p2" in ents
        assert "p3" in ents
        assert len(ents) == 3


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION D: Deception & Manipulation Engine
# ═══════════════════════════════════════════════════════════════════════════════

class TestLieDetection:
    def test_creation(self):
        lie = LieDetection(
            lie_id="l1", entity_id="p1", claim_id="c1",
            claim_content="I wasn't there",
            contradicting_evidence=["video_001", "audio_002"],
            lie_type="direct_lie", confidence=0.92,
            timestamp=45.2, severity=0.88, provenance=["tr001"]
        )
        assert lie.lie_type == "direct_lie"
        assert lie.confidence == 0.92
        assert len(lie.contradicting_evidence) == 2

    def test_to_dict(self):
        lie = LieDetection(
            lie_id="l2", entity_id="p2", claim_id="c2",
            claim_content="test", contradicting_evidence=["v1"],
            lie_type="fabrication", confidence=0.95,
            timestamp=60.0, severity=0.9, provenance=[]
        )
        d = lie.to_dict()
        assert d["lie_type"] == "fabrication"
        assert d["confidence"] == 0.95


class TestOmission:
    def test_to_dict_converts_tuple(self):
        omit = Omission(
            omission_id="o1", entity_id="p1",
            expected_statement="x", context_requiring_statement="y",
            omission_type="evasion", strategic_value=0.72,
            timestamp_range=(50.0, 75.0), evidence_of_knowledge=["phone"]
        )
        d = omit.to_dict()
        assert d["timestamp_range"] == [50.0, 75.0]
        assert isinstance(d["timestamp_range"], list)


class TestDeceptionCluster:
    def test_to_dict_converts_tuple(self):
        c = DeceptionCluster(
            cluster_id="cl1", entity_ids=["p1", "p2"],
            cluster_type="conspiracy", shared_narrative="s",
            contradiction_points=["w"], coordination_confidence=0.75,
            timeline_overlap=(40.0, 90.0)
        )
        d = c.to_dict()
        assert d["timeline_overlap"] == [40.0, 90.0]


class TestDeceptionManipulationEngine:
    def test_initialization(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        assert e.dme_dir.exists()
        assert e.dme_dir == (tmp_path / "inv" / "dme")

    def test_lie_types(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        for lt in ["direct_lie", "exaggeration", "fabrication", "minimization"]:
            assert lt in e.lie_types
            assert "severity" in e.lie_types[lt]
            assert "indicators" in e.lie_types[lt]

    def test_omission_types(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        for ot in ["silence", "deflection", "evasion", "partial_disclosure"]:
            assert ot in e.omission_types

    def test_misdirection_techniques(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        for t in ["topic_change", "blame_shift", "complexity_injection",
                  "emotional_appeal", "authority_invocation"]:
            assert t in e.misdirection_techniques

    def test_agenda_types(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        for at in ["self_exoneration", "blame_transfer", "narrative_control",
                   "reputation_management", "evidence_suppression"]:
            assert at in e.agenda_types

    def test_severity_thresholds(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        assert e.severity_thresholds["low"] == 0.3
        assert e.severity_thresholds["medium"] == 0.6
        assert e.severity_thresholds["high"] == 0.85

    def test_process_investigation_signature(self, tmp_path):
        import inspect
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        sig = inspect.signature(e.process_investigation)
        for p in ["intention_data", "role_data", "evidence_fabric",
                  "causality_data", "narrative_data", "kg_data",
                  "claims_data", "timeline_data", "nprs_data"]:
            assert p in sig.parameters

    def test_extract_entities(self, tmp_path):
        e = DeceptionManipulationEngine(str(tmp_path / "inv"))
        intention = {"intention_profiles": [{"entity_id": "p1"}, {"entity_id": "p2"}]}
        role = {"roles": [{"entity_id": "p2"}, {"entity_id": "p3"}]}
        kg   = {"entities": [{"entity_id": "p3"}, {"entity_id": "p4"}]}
        ents = e._extract_entities(intention, role, kg)
        assert len(ents) == 4
        for p in ["p1", "p2", "p3", "p4"]:
            assert p in ents


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION E: Agenda & Influence Engine
# ═══════════════════════════════════════════════════════════════════════════════

class TestCoordinationSignal:
    def test_to_dict_converts_tuple(self):
        sig = CoordinationSignal(
            signal_id="s1", entity_ids=["p1", "p2"],
            coordination_type="linguistic_mirror", signal_strength=0.88,
            temporal_overlap=(30.0, 60.0), evidence=["t001"], confidence=0.85
        )
        d = sig.to_dict()
        assert d["temporal_overlap"] == [30.0, 60.0]
        assert isinstance(d["temporal_overlap"], list)


class TestIdeologySignature:
    def test_politigon_axes(self):
        ideo = IdeologySignature(
            entity_id="p1",
            politigon_axes={"authority_liberty": -0.6, "tradition_progress": 0.4},
            value_laden_language=["order"], framing_patterns=["authority"],
            moral_assumptions=["hierarchy_natural"], behavior_indicators=["deference"],
            consistency=0.82, confidence=0.78
        )
        assert ideo.politigon_axes["authority_liberty"] == -0.6
        d = ideo.to_dict()
        assert d["politigon_axes"]["authority_liberty"] == -0.6


class TestAgendaInfluenceEngine:
    def test_initialization(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        assert e.aime_dir.exists()
        assert e.aime_dir == (tmp_path / "inv" / "aime")

    def test_agenda_types(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        for at in ["narrative_shaping", "blame_deflection", "power_consolidation",
                   "reputation_management", "evidence_suppression"]:
            assert at in e.agenda_types
            assert "description" in e.agenda_types[at]
            assert "signals" in e.agenda_types[at]
            assert isinstance(e.agenda_types[at]["signals"], list)

    def test_influence_types(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        for it in ["direct_influence", "indirect_influence",
                   "structural_power", "informational_control"]:
            assert it in e.influence_types

    def test_politigon_axes(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        for ax in ["authority_liberty", "tradition_progress",
                   "collectivism_individualism", "intervention_nonintervention",
                   "hierarchy_egalitarian"]:
            assert ax in e.politigon_axes
            assert e.politigon_axes[ax] == [-1.0, 1.0]

    def test_incentive_types(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        for it in ["material", "social", "ideological", "strategic", "threat_avoidance"]:
            assert it in e.incentive_types

    def test_coordination_types(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        for ct in ["synchronized_shift", "linguistic_mirror", "shared_timing",
                   "claim_convergence", "contradiction_alignment"]:
            assert ct in e.coordination_types

    def test_process_investigation_signature(self, tmp_path):
        import inspect
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        sig = inspect.signature(e.process_investigation)
        for p in ["deception_data", "intention_data", "role_data", "narrative_data",
                  "causality_data", "evidence_fabric", "kg_data", "timeline_data",
                  "claims_data", "nprs_data", "doe_data"]:
            assert p in sig.parameters

    def test_extract_entities(self, tmp_path):
        e = AgendaInfluenceEngine(str(tmp_path / "inv"))
        intention = {"intention_profiles": [{"entity_id": "p1"}, {"entity_id": "p2"}]}
        role = {"roles": [{"entity_id": "p2"}, {"entity_id": "p3"}]}
        kg   = {"entities": [{"entity_id": "p3"}, {"entity_id": "p4"}]}
        ents = e._extract_entities(intention, role, kg)
        assert len(ents) == 4
        for p in ["p1", "p2", "p3", "p4"]:
            assert p in ents


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION F: RoleReasoningEngine (Section 40)
# ═══════════════════════════════════════════════════════════════════════════════

class TestRoleDataStructures:
    def test_role_assignment_to_dict(self):
        ra = RoleAssignment(
            role_id="role_0001",
            role_type="agent",
            entity_id="ent_a",
            confidence=0.85,
            timestamp_range=(0.0, 50.0),
            supporting_evidence=["ev1"],
            causal_signals={"outdegree": 3},
            narrative_signals={"influence": 0.6},
            emotional_signals={},
            claim_refs=["c1"],
            hypothesis_membership=["h1"],
        )
        d = ra.to_dict()
        assert d["role_id"] == "role_0001"
        assert d["role_type"] == "agent"
        assert d["entity_id"] == "ent_a"
        assert d["timestamp_range"] == [0.0, 50.0]   # tuple → list
        assert d["supporting_evidence"] == ["ev1"]
        assert d["causal_signals"] == {"outdegree": 3}

    def test_role_transition_to_dict(self):
        rt = RoleTransition(
            transition_id="tr_001",
            entity_id="ent_a",
            from_role="bystander",
            to_role="agent",
            timestamp=42.0,
            trigger_events=["ev_x"],
            confidence=0.7,
            narrative_context="escalation",
        )
        d = rt.to_dict()
        assert d["transition_id"] == "tr_001"
        assert d["from_role"] == "bystander"
        assert d["to_role"] == "agent"
        assert d["trigger_events"] == ["ev_x"]

    def test_agency_score_to_dict(self):
        ag = AgencyScore(
            entity_id="ent_a",
            agency_score=0.75,
            causal_outdegree=8,
            narrative_influence=0.6,
            strategic_signals=["s1"],
            influence_vector={"dom": 0.5},
        )
        d = ag.to_dict()
        assert d["entity_id"] == "ent_a"
        assert d["agency_score"] == 0.75
        assert d["causal_outdegree"] == 8
        assert d["narrative_influence"] == 0.6

    def test_identity_drift_to_dict(self):
        id_ = IdentityDrift(
            drift_id="drift_001",
            entity_id="ent_a",
            drift_score=0.4,
            drift_reasons=["role change"],
            conflicting_evidence=["ce1"],
            linked_hypotheses=["h1"],
        )
        d = id_.to_dict()
        assert d["drift_id"] == "drift_001"
        assert d["drift_score"] == 0.4
        assert d["drift_reasons"] == ["role change"]


class TestRoleReasoningEngine:
    def test_initialization(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        assert rre.role_data_path.exists()
        assert rre.role_data_path == tmp_path / "inv" / "roles"

    def test_role_taxonomy_structure(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        for cat in ["primary_action", "social_ethical", "narrative"]:
            assert cat in rre.role_taxonomy
        # primary_action roles
        for r in ["agent", "target", "bystander", "instigator", "facilitator"]:
            assert r in rre.role_taxonomy["primary_action"]
        # social_ethical roles
        for r in ["protector", "oppressor", "collaborator", "whistleblower", "victim"]:
            assert r in rre.role_taxonomy["social_ethical"]
        # narrative roles
        for r in ["protagonist", "antagonist", "catalyst", "witness", "orchestrator"]:
            assert r in rre.role_taxonomy["narrative"]

    def test_weights_sum_to_one(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        total = sum(rre.weights.values())
        assert abs(total - 1.0) < 1e-9

    def test_classify_role_thresholds(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        assert rre._classify_role(0.90, {}, "e1") == "instigator"
        assert rre._classify_role(0.70, {}, "e1") == "agent"
        assert rre._classify_role(0.50, {}, "e1") == "facilitator"
        assert rre._classify_role(0.25, {}, "e1") == "bystander"
        assert rre._classify_role(0.10, {}, "e1") == "target"

    def test_compute_agency_no_edges(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        ag = rre._compute_agency("ent_x", {})
        assert ag.entity_id == "ent_x"
        assert ag.agency_score == 0.3       # default when outdegree=0
        assert ag.causal_outdegree == 0

    def test_compute_agency_with_edges(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        causality = {
            "edges": [
                {"cause_entity": "ent_x", "effect_entity": "ent_y"},
                {"cause_entity": "ent_x", "effect_entity": "ent_z"},
                {"cause_entity": "ent_y", "effect_entity": "ent_z"},
            ]
        }
        ag = rre._compute_agency("ent_x", causality)
        assert ag.causal_outdegree == 2
        assert ag.agency_score == pytest.approx(0.2, abs=0.01)

    def test_extract_entities_merges_sources(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        kg = {"entities": [{"entity_id": "p1"}, {"entity_id": "p2"}]}
        ef = {"entities": [{"entity_id": "p2"}, {"entity_id": "p3"}]}
        ents = rre._extract_entities(kg, ef)
        assert sorted(ents) == ["p1", "p2", "p3"]

    def test_assign_role_returns_assignment(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        causality = {"edges": [
            {"cause_entity": "actor_1", "effect_entity": "actor_2"} for _ in range(9)
        ]}
        assignment = rre.assign_role("actor_1", ["ev_a"], causality, {})
        assert assignment.entity_id == "actor_1"
        assert isinstance(assignment, RoleAssignment)
        assert assignment.role_type in [
            "agent", "target", "bystander", "instigator", "facilitator"
        ]
        assert 0.0 < assignment.confidence <= 0.95

    def test_process_investigation_output_structure(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        kg = {"entities": [{"entity_id": "e1"}, {"entity_id": "e2"}]}
        causality = {"edges": [
            {"cause_entity": "e1", "effect_entity": "e2"},
            {"cause_entity": "e1", "effect_entity": "e2"},
        ]}
        result = rre.process_investigation(
            evidence_fabric=kg,
            causality_data=causality,
            narrative_data={},
            kg_data=kg,
            timeline_data={},
        )
        assert "roles" in result
        assert "agency_scores" in result
        assert "transitions" in result
        assert "identity_drifts" in result
        assert result["entities_analyzed"] == 2
        assert len(result["roles"]) == 2

    def test_process_investigation_writes_json(self, tmp_path):
        rre = RoleReasoningEngine(tmp_path / "inv")
        kg = {"entities": [{"entity_id": "e1"}]}
        rre.process_investigation({}, {}, {}, kg, {})
        out = tmp_path / "inv" / "roles" / "roles.json"
        assert out.exists()
        import json
        data = json.loads(out.read_text(encoding="utf-8"))
        assert "roles" in data

    def test_role_data_feeds_downstream(self, tmp_path):
        """role_data['roles'] must be consumable by IME._extract_entities."""
        rre = RoleReasoningEngine(tmp_path / "inv")
        kg = {"entities": [{"entity_id": "actor_a"}, {"entity_id": "actor_b"}]}
        role_data = rre.process_investigation({}, {}, {}, kg, {})

        ime = IntentionMotivationEngine(str(tmp_path / "inv"))
        ents = ime._extract_entities(role_data, kg)
        assert "actor_a" in ents
        assert "actor_b" in ents


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION G: InvestigationPipeline
# ═══════════════════════════════════════════════════════════════════════════════

class TestInvestigationPipeline:
    @pytest.fixture
    def kg(self):
        return {"entities": [{"entity_id": "actor_1"}, {"entity_id": "actor_2"}]}

    @pytest.fixture
    def causality(self):
        return {"edges": [
            {"cause_entity": "actor_1", "effect_entity": "actor_2"},
            {"cause_entity": "actor_1", "effect_entity": "actor_2"},
            {"cause_entity": "actor_2", "effect_entity": "actor_1"},
        ]}

    def test_initialization(self, tmp_path):
        p = InvestigationPipeline(tmp_path / "case_001")
        assert p.investigation_dir.exists()
        assert isinstance(p.rre, RoleReasoningEngine)
        assert isinstance(p.ime, IntentionMotivationEngine)
        assert isinstance(p.dme, DeceptionManipulationEngine)
        assert isinstance(p.aime, AgendaInfluenceEngine)
        assert isinstance(p.ce, CausalityEngine)

    def test_run_returns_report(self, tmp_path, kg, causality):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg, causality_data=causality)
        assert isinstance(report, InvestigationReport)

    def test_pipeline_stages_ordered(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        assert report.pipeline_stages == [
            "NarrativeIntelligenceLayer",
            "EquilibriumNarrativeSynthesizer",
            "RoleReasoningEngine",
            "IntentionMotivationEngine",
            "DeceptionManipulationEngine",
            "AgendaInfluenceEngine",
            "CausalityEngine",
        ]

    def test_entities_analyzed(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        assert report.entities_analyzed == 2

    def test_role_data_has_roles(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        assert "roles" in report.role_data
        assert len(report.role_data["roles"]) == 2

    def test_intention_data_present(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        assert isinstance(report.intention_data, dict)
        assert "entities_analyzed" in report.intention_data

    def test_deception_data_present(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        assert isinstance(report.deception_data, dict)

    def test_agenda_data_present(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        assert isinstance(report.agenda_data, dict)
        assert "agenda_profiles" in report.agenda_data

    def test_causal_summary_structure(self, tmp_path, kg, causality):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg, causality_data=causality)
        cs = report.causal_summary
        assert "total_edges" in cs
        assert "internal_edges" in cs
        assert cs["total_edges"] == 3
        assert cs["internal_edges"] == 3

    def test_report_writes_json(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        p.run(kg_data=kg)
        out = tmp_path / "case_001" / "investigation_report.json"
        assert out.exists()
        import json
        data = json.loads(out.read_text(encoding="utf-8"))
        assert "role_data" in data
        assert "intention_data" in data
        assert "deception_data" in data
        assert "agenda_data" in data
        assert "causal_summary" in data

    def test_to_dict_all_keys(self, tmp_path, kg):
        p = InvestigationPipeline(tmp_path / "case_001")
        report = p.run(kg_data=kg)
        d = report.to_dict()
        for key in ["investigation_id", "entities_analyzed", "pipeline_stages",
                    "role_data", "intention_data", "deception_data",
                    "agenda_data", "causal_summary"]:
            assert key in d

    def test_run_with_causal_edges(self, tmp_path, kg):
        from layer_2_intelligence.actor_cognition import CausalEdge, CausationType
        p = InvestigationPipeline(tmp_path / "case_001")
        edges = [
            CausalEdge("e1", "actor_1", "actor_2", CausationType.PROBABILISTIC, 0.8),
        ]
        report = p.run(kg_data=kg, causal_edges=edges)
        assert report.causal_summary["causal_engine_edges_loaded"] == 1

    def test_empty_inputs_no_crash(self, tmp_path):
        p = InvestigationPipeline(tmp_path / "case_empty")
        report = p.run()
        assert report.entities_analyzed == 0
        assert report.pipeline_stages == [
            "NarrativeIntelligenceLayer", "EquilibriumNarrativeSynthesizer",
            "RoleReasoningEngine", "IntentionMotivationEngine",
            "DeceptionManipulationEngine", "AgendaInfluenceEngine", "CausalityEngine",
        ]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
