"""smoke_culturaxis.py — Culturaxis module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def detector():
    from layer_2_intelligence.culturaxis import CulturAxisDetector
    return CulturAxisDetector()


@pytest.fixture(scope="module")
def detection_result(detector):
    return detector.analyze_text("Test narrative about cultural shift and social change")


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_detector_loads(self, detector):
        assert detector is not None


# ── CulturAxisDetector ────────────────────────────────────────────────

class TestDetector:
    def test_analyze_text_returns_result(self, detection_result):
        assert detection_result is not None

    def test_result_has_risk_score(self, detection_result):
        assert hasattr(detection_result, "overall_risk_score")
        assert isinstance(detection_result.overall_risk_score, (int, float))

    def test_result_has_detected_fallacies(self, detection_result):
        assert hasattr(detection_result, "detected_fallacies")

    def test_result_has_text_length(self, detection_result):
        assert hasattr(detection_result, "text_length")
        assert detection_result.text_length > 0

    def test_empty_text(self, detector):
        result = detector.analyze_text("")
        assert result is not None

    def test_long_text(self, detector):
        long_text = " ".join(["cultural narrative"] * 50)
        result = detector.analyze_text(long_text)
        assert result.text_length >= len(long_text)


# ── Module Exports ───────────────────────────────────────────────────

class TestExports:
    def test_detector_importable(self):
        from layer_2_intelligence.culturaxis import CulturAxisDetector
        assert CulturAxisDetector is not None

    def test_engine_importable(self):
        from layer_2_intelligence.culturaxis import CulturAxisEngine
        assert CulturAxisEngine is not None

    def test_culturaxis_engine_importable(self):
        from layer_2_intelligence.culturaxis import CulturaxisEngine
        assert CulturaxisEngine is not None

    def test_export_count(self):
        import layer_2_intelligence.culturaxis as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
