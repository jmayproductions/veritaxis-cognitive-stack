"""smoke_narrative_intelligence.py — Narrative Intelligence module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def mvnre():
    from layer_2_intelligence.narrative_intelligence import MultiViewNarrativeRenderingEngine
    return MultiViewNarrativeRenderingEngine(investigation_id="test_investigation")


@pytest.fixture(scope="module")
def cne():
    from layer_2_intelligence.narrative_intelligence import CanonicalNarrativeEngine
    return CanonicalNarrativeEngine(investigation_id="test_investigation")


@pytest.fixture(scope="module")
def mvnre_result(mvnre):
    return mvnre.process_investigation(
        canonical_narrative={"claim": "State actor disrupted election", "confidence": 0.85},
        narrative_layers=[{"layer": "strategic", "claim": "Destabilize democracy"}],
        evidence_map={"e1": "Signal intercept", "e2": "Document leak"},
        contradiction_map=[{"claim_a": "Interference denied", "claim_b": "Evidence confirmed"}],
    )


@pytest.fixture(scope="module")
def cne_result(cne):
    return cne.process_investigation(
        equilibrium_narrative={"state": "contested", "confidence": 0.7},
        evidence_links=[{"evidence_id": "e1", "supports": "interference"}],
        role_maps={"actor_1": "state_proxie"},
        intention_profiles=[{"actor": "actor_1", "intent": "destabilize"}],
    )


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_mvnre_loads(self, mvnre):
        assert mvnre is not None

    def test_cne_loads(self, cne):
        assert cne is not None

    def test_mvnre_investigation_id(self, mvnre):
        assert hasattr(mvnre, "investigation_id")
        assert mvnre.investigation_id == "test_investigation"

    def test_cne_investigation_id(self, cne):
        assert hasattr(cne, "investigation_id")
        assert cne.investigation_id == "test_investigation"

    def test_separate_instances(self):
        from layer_2_intelligence.narrative_intelligence import (
            MultiViewNarrativeRenderingEngine, CanonicalNarrativeEngine
        )
        a = MultiViewNarrativeRenderingEngine(investigation_id="inv_A")
        b = CanonicalNarrativeEngine(investigation_id="inv_B")
        assert a.investigation_id != b.investigation_id


# ── MultiViewNarrativeRenderingEngine ────────────────────────────────

class TestMVNRE:
    def test_process_investigation_returns_dict(self, mvnre_result):
        assert isinstance(mvnre_result, dict)

    def test_process_investigation_not_empty(self, mvnre_result):
        assert len(mvnre_result) > 0

    def test_empty_call_returns_dict(self, mvnre):
        result = mvnre.process_investigation()
        assert isinstance(result, dict)

    def test_with_views_to_generate(self, mvnre):
        result = mvnre.process_investigation(
            canonical_narrative={"claim": "Test", "confidence": 0.9},
            views_to_generate=["strategic", "tactical"],
        )
        assert isinstance(result, dict)

    def test_deception_signals(self, mvnre):
        result = mvnre.process_investigation(
            deception_signals=[{"signal": "coordinated timing", "severity": 0.8}],
        )
        assert isinstance(result, dict)


# ── CanonicalNarrativeEngine ─────────────────────────────────────────

class TestCNE:
    def test_process_investigation_returns_dict(self, cne_result):
        assert isinstance(cne_result, dict)

    def test_process_investigation_not_empty(self, cne_result):
        assert len(cne_result) > 0

    def test_empty_call_returns_dict(self, cne):
        result = cne.process_investigation()
        assert isinstance(result, dict)

    def test_with_deception_flags(self, cne):
        result = cne.process_investigation(
            deception_flags=[{"actor": "actor_1", "method": "false_flag"}],
        )
        assert isinstance(result, dict)

    def test_with_tension_curves(self, cne):
        result = cne.process_investigation(
            tension_curves=[(0.1, 0.3), (0.4, 0.7), (0.9, 0.95)],
        )
        assert isinstance(result, dict)

    def test_with_conflict_fields(self, cne):
        result = cne.process_investigation(
            conflict_fields=[{"domain": "information", "intensity": 0.75}],
        )
        assert isinstance(result, dict)


# ── Module Exports ────────────────────────────────────────────────────

class TestExports:
    def test_mvnre_importable(self):
        from layer_2_intelligence.narrative_intelligence import MultiViewNarrativeRenderingEngine
        assert MultiViewNarrativeRenderingEngine is not None

    def test_cne_importable(self):
        from layer_2_intelligence.narrative_intelligence import CanonicalNarrativeEngine
        assert CanonicalNarrativeEngine is not None

    def test_export_count(self):
        import layer_2_intelligence.narrative_intelligence as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 10

    def test_module_has_narrative_exports(self):
        import layer_2_intelligence.narrative_intelligence as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        narrative_related = [e for e in exports if "narrative" in e.lower() or "Narrative" in e]
        assert len(narrative_related) >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
