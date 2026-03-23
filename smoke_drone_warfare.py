"""smoke_drone_warfare.py — Drone Warfare module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def drone_warfare_engine():
    from layer_2_intelligence.drone_warfare import DroneWarfareSystemicAnalysisEngine
    return DroneWarfareSystemicAnalysisEngine()


@pytest.fixture(scope="module")
def bda_engine():
    from layer_2_intelligence.drone_warfare import BattleDamageAssessmentEngine
    return BattleDamageAssessmentEngine()


@pytest.fixture(scope="module")
def swarm_analyzer():
    from layer_2_intelligence.drone_warfare import SwarmTacticsAnalyzer
    return SwarmTacticsAnalyzer()


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_drone_warfare_engine_loads(self, drone_warfare_engine):
        assert drone_warfare_engine is not None

    def test_bda_engine_loads(self, bda_engine):
        assert bda_engine is not None

    def test_swarm_analyzer_loads(self, swarm_analyzer):
        assert swarm_analyzer is not None


# ── DroneWarfareSystemicAnalysisEngine ────────────────────────────────

class TestDroneWarfareEngine:
    def test_has_analyze_method(self, drone_warfare_engine):
        assert hasattr(drone_warfare_engine, "analyze")
        assert callable(drone_warfare_engine.analyze)

    def test_analyze_requires_incidents_and_theater(self, drone_warfare_engine):
        # analyze(incidents, theater) signature
        import inspect
        sig = inspect.signature(drone_warfare_engine.analyze)
        params = list(sig.parameters.keys())
        assert "incidents" in params
        assert "theater" in params


# ── BattleDamageAssessmentEngine ──────────────────────────────────────

class TestBDAEngine:
    def test_has_methods(self, bda_engine):
        methods = [m for m in dir(bda_engine) if not m.startswith("_") and callable(getattr(bda_engine, m))]
        assert len(methods) >= 1


# ── SwarmTacticsAnalyzer ──────────────────────────────────────────────

class TestSwarmAnalyzer:
    def test_has_methods(self, swarm_analyzer):
        methods = [m for m in dir(swarm_analyzer) if not m.startswith("_") and callable(getattr(swarm_analyzer, m))]
        assert len(methods) >= 1


# ── Module Exports ────────────────────────────────────────────────────

class TestExports:
    def test_drone_warfare_engine_importable(self):
        from layer_2_intelligence.drone_warfare import DroneWarfareSystemicAnalysisEngine
        assert DroneWarfareSystemicAnalysisEngine is not None

    def test_bda_engine_importable(self):
        from layer_2_intelligence.drone_warfare import BattleDamageAssessmentEngine
        assert BattleDamageAssessmentEngine is not None

    def test_swarm_tactics_importable(self):
        from layer_2_intelligence.drone_warfare import SwarmTacticsAnalyzer
        assert SwarmTacticsAnalyzer is not None

    def test_unified_liveops_importable(self):
        from layer_2_intelligence.drone_warfare import UnifiedLiveOpsIntelligenceSystem
        assert UnifiedLiveOpsIntelligenceSystem is not None

    def test_export_count(self):
        import layer_2_intelligence.drone_warfare as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
