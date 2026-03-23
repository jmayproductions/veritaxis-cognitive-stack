"""smoke_actor_cognition.py — Actor Cognition module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def causality():
    from layer_2_intelligence.actor_cognition import CausalityEngine
    return CausalityEngine()


@pytest.fixture(scope="module")
def intention():
    from layer_2_intelligence.actor_cognition import IntentionMotivationEngine
    return IntentionMotivationEngine(investigation_dir="test_inv")


@pytest.fixture(scope="module")
def deception():
    from layer_2_intelligence.actor_cognition import DeceptionManipulationEngine
    return DeceptionManipulationEngine(investigation_dir="test_inv")


@pytest.fixture(scope="module")
def agenda():
    from layer_2_intelligence.actor_cognition import AgendaInfluenceEngine
    return AgendaInfluenceEngine(investigation_dir="test_inv")


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_causality_loads(self, causality):
        assert causality is not None

    def test_intention_loads(self, intention):
        assert intention is not None

    def test_deception_loads(self, deception):
        assert deception is not None

    def test_agenda_loads(self, agenda):
        assert agenda is not None


# ── CausalityEngine ──────────────────────────────────────────────────

class TestCausality:
    def test_has_granger(self, causality):
        assert hasattr(causality, "test_granger_causality")

    def test_has_scm(self, causality):
        assert hasattr(causality, "build_structural_causal_model")

    def test_has_counterfactual(self, causality):
        assert hasattr(causality, "compute_counterfactual_reasoning_pearl")

    def test_has_attribution(self, causality):
        assert hasattr(causality, "compute_causal_attribution_scores")

    def test_has_intervention(self, causality):
        assert hasattr(causality, "model_intervention_propagation")

    def test_has_mediation(self, causality):
        assert hasattr(causality, "analyze_mediation_pathways")

    def test_has_bayesian(self, causality):
        assert hasattr(causality, "quantify_causal_strength_bayesian")

    def test_granger_callable(self, causality):
        ts_cause  = [(0.0, 1.0), (1.0, 1.2), (2.0, 0.8), (3.0, 1.5)]
        ts_effect = [(0.0, 0.5), (1.0, 0.7), (2.0, 0.3), (3.0, 1.1)]
        result = causality.test_granger_causality(ts_cause, ts_effect)
        assert result is not None
        assert isinstance(result, dict)

    def test_scm_callable(self, causality):
        result = causality.build_structural_causal_model(["event_A", "event_B", "event_C"])
        assert result is not None
        assert isinstance(result, dict)


# ── IntentionMotivationEngine ────────────────────────────────────────

class TestIntention:
    def test_has_methods(self, intention):
        meths = [m for m in dir(intention) if not m.startswith("_") and callable(getattr(intention, m))]
        assert len(meths) >= 1

    def test_investigation_id(self, intention):
        assert hasattr(intention, "investigation_dir")


# ── DeceptionManipulationEngine ──────────────────────────────────────

class TestDeception:
    def test_has_methods(self, deception):
        meths = [m for m in dir(deception) if not m.startswith("_") and callable(getattr(deception, m))]
        assert len(meths) >= 1

    def test_investigation_id(self, deception):
        assert hasattr(deception, "investigation_dir")


# ── AgendaInfluenceEngine ────────────────────────────────────────────

class TestAgenda:
    def test_has_methods(self, agenda):
        meths = [m for m in dir(agenda) if not m.startswith("_") and callable(getattr(agenda, m))]
        assert len(meths) >= 1

    def test_investigation_id(self, agenda):
        assert hasattr(agenda, "investigation_dir")


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_causal_edge_dataclass(self):
        from layer_2_intelligence.actor_cognition import CausalEdge, CausationType
        edge = CausalEdge(edge_id="e3", cause_event_id="X", effect_event_id="Y",
                          causation_type=CausationType.PROBABILISTIC, strength=0.9,
                          confidence=0.8, evidence=["evidence_A"])
        assert edge.cause_event_id == "X"
        assert edge.strength == 0.9

    def test_causation_type_enum(self):
        from layer_2_intelligence.actor_cognition import CausationType
        assert hasattr(CausationType, "PROBABILISTIC")

    def test_agency_score_dataclass(self):
        from layer_2_intelligence.actor_cognition import AgencyScore
        assert AgencyScore is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
