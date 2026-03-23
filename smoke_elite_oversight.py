"""smoke_elite_oversight.py — Elite Oversight module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def elite_analyzer():
    from layer_2_intelligence.elite_oversight import EliteOversightAnalyzer
    return EliteOversightAnalyzer()


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_analyzer_loads(self, elite_analyzer):
        assert elite_analyzer is not None


# ── EliteOversightAnalyzer ────────────────────────────────────────────

class TestEliteAnalyzer:
    def test_has_analyze_actor(self, elite_analyzer):
        assert hasattr(elite_analyzer, "analyze_actor")
        assert callable(elite_analyzer.analyze_actor)

    def test_analyze_actor_signature(self, elite_analyzer):
        import inspect
        sig = inspect.signature(elite_analyzer.analyze_actor)
        params = list(sig.parameters.keys())
        assert "profile" in params
        assert "lea_profile" in params
        assert "hto_network" in params
        assert "suppression_events" in params


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_analyzer_importable(self):
        from layer_2_intelligence.elite_oversight import EliteOversightAnalyzer
        assert EliteOversightAnalyzer is not None

    def test_export_count(self):
        import layer_2_intelligence.elite_oversight as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 5


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
