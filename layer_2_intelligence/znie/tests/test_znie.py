"""
ZNIE v22.1 Test Suite
Covers: score engines, module loading, orchestration, edge cases.

Run from the znie/ directory:
    py -3 -m pytest tests/test_znie.py -v --tb=short
"""

import sys
from pathlib import Path

# Add the package root (thinking_types/) to sys.path so the package resolves
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

import pytest

from layer_2_intelligence.znie.znie_score_engine import (
    NPRSEngine,
    STDEngine,
    COLDEngine,
    NDPQEngine,
    ZNIEScoreEngine,
    ScoreVector,
)
from layer_2_intelligence.znie.znie_config import ZNIEConfig, get_config, set_config
from layer_2_intelligence.znie.znie_base import ZNIEResult


# ── NPRS Engine ───────────────────────────────────────────────────────────────

class TestNPRSEngine:
    def setup_method(self):
        self.engine = NPRSEngine()

    def test_empty_input(self):
        score, components = self.engine.compute("")
        assert score == 0.0

    def test_neutral_text(self):
        score, _ = self.engine.compute("The meeting was held yesterday.")
        assert score < 20.0

    def test_high_propaganda_text(self):
        score, components = self.engine.compute(
            "Exterminate the vermin. Annihilate them. Purge the subhumans."
        )
        # Score should be well above neutral; exact threshold depends on density calc
        assert score > 40.0
        assert "inflammatory_density" in components

    def test_framing_asymmetry(self):
        score, components = self.engine.compute(
            "The precision surgical self-defense operation was proportionate and necessary."
        )
        assert components["framing_asymmetry"] > 0

    def test_low_credibility_sources(self):
        score, _ = self.engine.compute(
            "Conflict ongoing", sources=["RT", "Press TV", "Tasnim News"]
        )
        assert score > 5.0  # source credibility penalty applied

    def test_high_credibility_sources(self):
        score_low_cred, _ = self.engine.compute("text", sources=["RT"])
        score_high_cred, _ = self.engine.compute("text", sources=["Reuters"])
        assert score_low_cred > score_high_cred

    def test_dehumanisation_detected(self):
        score, components = self.engine.compute(
            "They are animals and monsters threatening civilisation."
        )
        assert components.get("dehumanization", 0) > 0


# ── STD Engine ────────────────────────────────────────────────────────────────

class TestSTDEngine:
    def setup_method(self):
        self.engine = STDEngine()

    def test_empty_input(self):
        score, _ = self.engine.compute("")
        assert score == 0.0

    def test_suppression_language(self):
        score, components = self.engine.compute(
            "The post was removed and the account was banned for antisemitic content."
        )
        assert score > 20.0
        assert "suppression_language" in components

    def test_accountability_language_reduces_score(self):
        score_no_acct, _ = self.engine.compute("The post was removed and banned.")
        score_with_acct, _ = self.engine.compute(
            "The post was removed and banned. The ICC investigation found war crimes. "
            "The tribunal issued an indictment and accountability was enforced."
        )
        assert score_with_acct < score_no_acct

    def test_platform_suppression_signals(self):
        score, components = self.engine.compute(
            "The account was deplatformed and shadowbanned after being flagged."
        )
        assert components.get("platform_suppression", 0) > 0


# ── COLD Engine ───────────────────────────────────────────────────────────────

class TestCOLDEngine:
    def setup_method(self):
        self.engine = COLDEngine()

    def test_empty_input(self):
        score, _ = self.engine.compute("")
        assert score == 0.0

    def test_legal_violations(self):
        score, components = self.engine.compute(
            "The extrajudicial killing constitutes a war crime and collective punishment."
        )
        assert score > 25.0

    def test_civilian_casualties_scale(self):
        score_low, _ = self.engine.compute(
            "conflict", operation_data={"civilian_casualties": 10}
        )
        score_high, _ = self.engine.compute(
            "conflict", operation_data={"civilian_casualties": 1000}
        )
        assert score_high > score_low

    def test_oversight_absence(self):
        score, components = self.engine.compute(
            "There was full impunity; no investigation was launched."
        )
        assert components.get("oversight_absence", 0) > 0


# ── NDPQ Engine ───────────────────────────────────────────────────────────────

class TestNDPQEngine:
    def setup_method(self):
        self.engine = NDPQEngine()

    def test_empty_signals(self):
        score, components = self.engine.compute({})
        assert score == 50.0

    def test_high_pressure_signals(self):
        signals = {
            "approval_rating": 0.35,
            "coalition_fragility": 0.75,
            "legal_pressure": 0.80,
            "us_support": 0.85,
            "iran_nuclear_advance": True,
        }
        score, components = self.engine.compute(signals)
        assert score > 60.0
        assert len(components["matched_rules"]) >= 3

    def test_low_pressure_signals(self):
        signals = {
            "approval_rating": 0.65,
            "coalition_fragility": 0.20,
            "legal_pressure": 0.10,
        }
        score, _ = self.engine.compute(signals)
        assert score < 50.0

    def test_hostage_crisis_trigger(self):
        signals = {"hostage_crisis_active": True}
        score, components = self.engine.compute(signals)
        assert "delay_negotiation" in components["matched_rules"]


# ── ZNIEScoreEngine ───────────────────────────────────────────────────────────

class TestZNIEScoreEngine:
    def setup_method(self):
        self.engine = ZNIEScoreEngine()

    def test_full_computation(self):
        sv = self.engine.compute_full(
            text="The precision strike eliminated terrorists. The operation was necessary.",
            sources=["Times of Israel", "Reuters"],
            operation_data={"civilian_casualties": 45},
            political_signals={"approval_rating": 0.36, "coalition_fragility": 0.65},
        )
        assert isinstance(sv, ScoreVector)
        assert 0 <= sv.nprs <= 100
        assert 0 <= sv.std <= 100
        assert 0 <= sv.cold <= 100
        assert 0 <= sv.composite_risk <= 100
        assert sv.confidence > 0
        assert sv.risk_label in ["MINIMAL", "LOW", "MODERATE", "HIGH", "CRITICAL"]

    def test_score_vector_to_dict(self):
        sv = self.engine.compute_full("test text")
        d = sv.to_dict()
        assert "nprs" in d
        assert "std" in d
        assert "cold" in d
        assert "composite_risk" in d
        assert "risk_label" in d
        assert "confidence" in d

    def test_empty_input(self):
        sv = self.engine.compute_full("")
        assert sv.nprs == 0.0
        assert "empty_input" in sv.warnings

    def test_confidence_grows_with_inputs(self):
        sv_min = self.engine.compute_full("basic text")
        sv_rich = self.engine.compute_full(
            "basic text",
            sources=["Reuters"],
            operation_data={"civilian_casualties": 5},
            political_signals={"approval_rating": 0.50},
        )
        assert sv_rich.confidence > sv_min.confidence

    def test_composite_risk_in_range(self):
        sv = self.engine.compute_full(
            "Exterminate the vermin. War crimes. Impunity. Deplatformed.",
            sources=["RT", "Press TV"],
            operation_data={"civilian_casualties": 500},
        )
        assert 0 <= sv.composite_risk <= 100

    def test_risk_labels_exhaustive(self):
        labels = set()

        # MINIMAL — no signals at all
        sv = self.engine.compute_full("")
        labels.add(sv.risk_label)

        # LOW/MODERATE — some STD + COLD markers
        sv = self.engine.compute_full(
            "war crime collective punishment extrajudicial banned removed deplatformed "
            "impunity no investigation immunity",
            operation_data={"civilian_casualties": 200},
        )
        labels.add(sv.risk_label)

        # HIGH/CRITICAL — full signal set
        sv = self.engine.compute_full(
            "annihilate exterminate vermin subhuman parasite purge cleanse existential threat "
            "war crime collective punishment extrajudicial banned removed deplatformed "
            "impunity no investigation immunity siege",
            sources=["RT", "Press TV"],
            operation_data={"civilian_casualties": 2000},
            political_signals={
                "approval_rating": 0.25,
                "coalition_fragility": 0.90,
                "legal_pressure": 0.85,
                "us_support": 0.90,
                "iran_nuclear_advance": True,
            },
        )
        labels.add(sv.risk_label)

        # At least two distinct labels should appear across the range
        assert len(labels) >= 2


# ── ZNIEConfig ────────────────────────────────────────────────────────────────

class TestZNIEConfig:
    def test_default_config(self):
        cfg = get_config()
        assert cfg.max_parallel_workers == 8
        assert cfg.analysis_timeout_seconds == 30
        assert not cfg.enable_ml_features

    def test_custom_config(self):
        custom = ZNIEConfig(max_parallel_workers=4, enable_ml_features=True)
        assert custom.max_parallel_workers == 4
        assert custom.enable_ml_features

    def test_from_env(self, monkeypatch):
        monkeypatch.setenv("ZNIE_ML", "true")
        monkeypatch.setenv("ZNIE_LOGS_DIR", "/tmp/znie_test")
        cfg = ZNIEConfig.from_env()
        assert cfg.enable_ml_features
        assert cfg.logs_dir == "/tmp/znie_test"

    def test_set_config(self):
        original = get_config()
        custom = ZNIEConfig(max_parallel_workers=2)
        set_config(custom)
        assert get_config().max_parallel_workers == 2
        set_config(original)  # restore


# ── ZNIEResult ────────────────────────────────────────────────────────────────

class TestZNIEResult:
    def test_success_result(self):
        r = ZNIEResult(module="test", data={"score": 42}, confidence=0.85)
        d = r.to_dict()
        assert d["module"] == "test"
        assert d["success"] is True
        assert d["confidence"] == 0.85
        assert d["data"]["score"] == 42

    def test_error_result(self):
        r = ZNIEResult(module="test", success=False, error="something failed")
        d = r.to_dict()
        assert d["success"] is False
        assert d["error"] == "something failed"

    def test_timestamp_present(self):
        r = ZNIEResult(module="test")
        assert r.timestamp
        assert "T" in r.timestamp  # ISO format

    def test_warnings_list(self):
        r = ZNIEResult(module="test", warnings=["w1", "w2"])
        assert len(r.to_dict()["warnings"]) == 2


# ── ScoreVector ───────────────────────────────────────────────────────────────

class TestScoreVector:
    def test_composite_risk_formula(self):
        sv = ScoreVector(nprs=80, std=60, cold=40, esa=50)
        expected = 80 * 0.30 + 60 * 0.25 + 40 * 0.25 + 50 * 0.20
        assert abs(sv.composite_risk - expected) < 0.01

    def test_risk_label_critical(self):
        sv = ScoreVector(nprs=100, std=100, cold=100, esa=100)
        assert sv.risk_label == "CRITICAL"

    def test_risk_label_minimal(self):
        sv = ScoreVector(nprs=0, std=0, cold=0, esa=0)
        assert sv.risk_label == "MINIMAL"

    def test_to_dict_structure(self):
        sv = ScoreVector(nprs=50, std=40, cold=30, esa=35, confidence=0.7)
        d = sv.to_dict()
        assert "composite_risk" in d
        assert "risk_label" in d
        assert "components" in d
        assert "meta" in d


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
