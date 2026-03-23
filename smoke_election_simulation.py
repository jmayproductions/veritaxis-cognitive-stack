"""smoke_election_simulation.py — Election Simulation module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def election_engine():
    from layer_2_intelligence.election_simulation import ElectionSimulationEngine
    return ElectionSimulationEngine()


@pytest.fixture(scope="module")
def election_engine_seeded():
    from layer_2_intelligence.election_simulation import ElectionSimulationEngine
    return ElectionSimulationEngine(seed=42)


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_engine_loads(self, election_engine):
        assert election_engine is not None

    def test_engine_with_seed(self, election_engine_seeded):
        assert election_engine_seeded is not None


# ── ElectionSimulationEngine ──────────────────────────────────────────

class TestElectionEngine:
    def test_has_full_scenario(self, election_engine):
        assert hasattr(election_engine, "full_scenario")
        assert callable(election_engine.full_scenario)

    def test_full_scenario_signature(self, election_engine):
        import inspect
        sig = inspect.signature(election_engine.full_scenario)
        params = list(sig.parameters.keys())
        assert "candidates" in params
        assert "system" in params
        assert "societal" in params
        assert "steps" in params


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_engine_importable(self):
        from layer_2_intelligence.election_simulation import ElectionSimulationEngine
        assert ElectionSimulationEngine is not None

    def test_election_system_importable(self):
        from layer_2_intelligence.election_simulation import ElectionSystem
        assert ElectionSystem is not None

    def test_export_count(self):
        import layer_2_intelligence.election_simulation as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
