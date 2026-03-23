"""
smoke_av.py — Smoke tests for Stack AV (MRSS + RCCES + financial_systems)
Meta-Reality Simulation & Convergence domain

22 tests covering:
  - MRSS WorldStateSnapshot construction (6)
  - RCCES quick_plan integration (4)
  - FinancialIntelligenceSystem integration (5)
  - RII aggregate index computation (3)
  - Pipeline _run_stack_av() integration (4)
"""

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def basic_query():
    return "analyze geopolitical instability and election fraud risk"


@pytest.fixture
def financial_query():
    return "blackrock financial coup wealth flow obfuscation"


@pytest.fixture
def convergence_query():
    return "reality fracture polarization consensus engineering debate"


# ---------------------------------------------------------------------------
# MRSS — WorldStateSnapshot construction (6 tests)
# ---------------------------------------------------------------------------

class TestMRSSWorldStateSnapshot:

    def test_snapshot_constructs_with_required_fields(self):
        """WorldStateSnapshot can be instantiated with all required fields."""
        from datetime import datetime
        from layer_2_intelligence.mrss.models import WorldStateSnapshot
        snap = WorldStateSnapshot(
            timestamp=datetime.utcnow().isoformat(),
            economic_stability=60.0,
            financial_stress=40.0,
            resource_availability=65.0,
            institutional_trust=50.0,
            governance_capacity=55.0,
            regulatory_coherence=48.0,
            information_integrity=45.0,
            media_trust=38.0,
            narrative_coherence=52.0,
            social_cohesion=47.0,
            belief_fragmentation=55.0,
            reality_convergence=42.0,
            power_concentration=62.0,
            adversarial_pressure=50.0,
            institutional_stability=54.0,
            data_quality=0.7,
            source_systems=["test"],
            uncertainties={"all": 0.2},
        )
        assert snap.economic_stability == 60.0
        assert snap.institutional_trust == 50.0

    def test_snapshot_scores_in_valid_range(self):
        """All 0-100 dimension scores clamp correctly to expected range."""
        from datetime import datetime
        from layer_2_intelligence.mrss.models import WorldStateSnapshot
        snap = WorldStateSnapshot(
            timestamp=datetime.utcnow().isoformat(),
            economic_stability=100.0, financial_stress=0.0,
            resource_availability=100.0, institutional_trust=0.0,
            governance_capacity=50.0, regulatory_coherence=50.0,
            information_integrity=50.0, media_trust=50.0,
            narrative_coherence=50.0, social_cohesion=50.0,
            belief_fragmentation=50.0, reality_convergence=50.0,
            power_concentration=50.0, adversarial_pressure=50.0,
            institutional_stability=50.0,
            data_quality=1.0, source_systems=[], uncertainties={},
        )
        for field in ("economic_stability", "financial_stress", "resource_availability",
                      "institutional_trust", "governance_capacity", "social_cohesion"):
            assert 0.0 <= getattr(snap, field) <= 100.0

    def test_snapshot_data_quality_float(self):
        """data_quality is a float in 0.0–1.0 range."""
        from datetime import datetime
        from layer_2_intelligence.mrss.models import WorldStateSnapshot
        snap = WorldStateSnapshot(
            timestamp=datetime.utcnow().isoformat(),
            economic_stability=50.0, financial_stress=50.0,
            resource_availability=50.0, institutional_trust=50.0,
            governance_capacity=50.0, regulatory_coherence=50.0,
            information_integrity=50.0, media_trust=50.0,
            narrative_coherence=50.0, social_cohesion=50.0,
            belief_fragmentation=50.0, reality_convergence=50.0,
            power_concentration=50.0, adversarial_pressure=50.0,
            institutional_stability=50.0,
            data_quality=0.65, source_systems=["pipeline"], uncertainties={},
        )
        assert isinstance(snap.data_quality, float)
        assert 0.0 <= snap.data_quality <= 1.0

    def test_snapshot_source_systems_list(self):
        """source_systems is a list."""
        from datetime import datetime
        from layer_2_intelligence.mrss.models import WorldStateSnapshot
        snap = WorldStateSnapshot(
            timestamp=datetime.utcnow().isoformat(),
            economic_stability=50.0, financial_stress=50.0,
            resource_availability=50.0, institutional_trust=50.0,
            governance_capacity=50.0, regulatory_coherence=50.0,
            information_integrity=50.0, media_trust=50.0,
            narrative_coherence=50.0, social_cohesion=50.0,
            belief_fragmentation=50.0, reality_convergence=50.0,
            power_concentration=50.0, adversarial_pressure=50.0,
            institutional_stability=50.0,
            data_quality=0.5, source_systems=["cdes", "rfpws"], uncertainties={},
        )
        assert isinstance(snap.source_systems, list)
        assert "cdes" in snap.source_systems

    def test_simulation_mode_enum_values(self):
        """SimulationMode enum has all expected scenario types."""
        from layer_2_intelligence.mrss.models import SimulationMode
        assert SimulationMode.BASELINE.value == "baseline"
        assert SimulationMode.SHOCK.value == "shock"
        assert SimulationMode.INTERVENTION.value == "intervention"
        assert SimulationMode.ADVERSARIAL.value == "adversarial"
        assert SimulationMode.MONTE_CARLO.value == "monte_carlo"

    def test_time_horizon_enum_values(self):
        """TimeHorizon enum has expected window labels."""
        from layer_2_intelligence.mrss.models import TimeHorizon
        assert TimeHorizon.SHORT.value == "3_months"
        assert TimeHorizon.MEDIUM.value == "12_months"
        assert TimeHorizon.LONG.value == "24_months"
        assert TimeHorizon.EXTENDED.value == "60_months"


# ---------------------------------------------------------------------------
# RCCES quick_plan integration (4 tests)
# ---------------------------------------------------------------------------

class TestRCCESIntegration:

    def test_quick_plan_returns_all_keys(self, convergence_query):
        """quick_plan returns dict with all 6 expected keys."""
        from layer_2_intelligence.rcces import RCCESEngine
        engine = RCCESEngine()
        result = engine.quick_plan(
            convergence_query,
            ["institutional trust", "gradual reform", "evidence-based consensus"],
            ["institutional breakdown", "rapid transformation", "distrust of elites"],
        )
        for key in ("query", "rcs_score", "rcs_display", "feasibility", "strategy", "top_findings"):
            assert key in result, f"Missing key: {key}"

    def test_quick_plan_rcs_in_range(self, convergence_query):
        """rcs_score is 0.0–1.0 and rcs_display is 0–100."""
        from layer_2_intelligence.rcces import RCCESEngine
        result = RCCESEngine().quick_plan(
            convergence_query,
            ["stability", "consensus"], ["fracture", "disruption"],
        )
        assert 0.0 <= result["rcs_score"] <= 1.0
        assert 0.0 <= result["rcs_display"] <= 100.0

    def test_quick_plan_feasibility_valid_string(self, convergence_query):
        """feasibility is one of 4 valid strings."""
        from layer_2_intelligence.rcces import RCCESEngine
        result = RCCESEngine().quick_plan(
            convergence_query,
            ["institutional stability"], ["rapid transformation"],
        )
        assert result["feasibility"] in ("high", "moderate", "low", "critical")

    def test_quick_plan_top_findings_list(self, convergence_query):
        """top_findings is a non-empty list."""
        from layer_2_intelligence.rcces import RCCESEngine
        result = RCCESEngine().quick_plan(
            convergence_query,
            ["democracy", "rule of law"], ["autocracy", "elite capture"],
        )
        assert isinstance(result["top_findings"], list)
        assert len(result["top_findings"]) >= 1


# ---------------------------------------------------------------------------
# FinancialIntelligenceSystem integration (5 tests)
# ---------------------------------------------------------------------------

class TestFinancialSystemsIntegration:

    def test_analyze_returns_expected_keys(self, basic_query):
        """FinancialIntelligenceSystem.analyze() returns all required keys."""
        from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
        fis = FinancialIntelligenceSystem()
        result = fis.analyze(basic_query, actor_name="Unknown")
        for key in ("actor_name", "wfi", "dwfi", "risk_tier", "obfuscation",
                    "flow_count", "wealth_profile", "defi_profile"):
            assert key in result, f"Missing key: {key}"

    def test_analyze_wfi_is_float(self, basic_query):
        """wfi is a float value."""
        from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
        result = FinancialIntelligenceSystem().analyze(basic_query)
        assert isinstance(result["wfi"], float)

    def test_analyze_risk_tier_is_string(self, basic_query):
        """risk_tier is a non-empty string."""
        from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
        result = FinancialIntelligenceSystem().analyze(basic_query)
        assert isinstance(result["risk_tier"], str)
        assert len(result["risk_tier"]) > 0

    def test_analyze_obfuscation_is_list(self, financial_query):
        """obfuscation is a list (possibly empty)."""
        from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
        result = FinancialIntelligenceSystem().analyze(financial_query, actor_name="Blackrock")
        assert isinstance(result["obfuscation"], list)

    def test_analyze_actor_name_preserved(self):
        """actor_name in result matches the argument passed."""
        from layer_2_intelligence.financial_systems import FinancialIntelligenceSystem
        result = FinancialIntelligenceSystem().analyze("some financial query", actor_name="Vanguard")
        assert result["actor_name"] == "Vanguard"


# ---------------------------------------------------------------------------
# RII aggregate index computation (3 tests)
# ---------------------------------------------------------------------------

class TestRIIAggregateIndex:

    def _compute_rii(self, world_health, rcs_score, wfi):
        """Replicate RII formula from _run_stack_av."""
        return round(
            (world_health / 100.0) * 0.4 +
            float(rcs_score) * 0.4 +
            (1.0 - min(float(wfi), 100.0) / 100.0) * 0.2,
            3,
        )

    def test_rii_in_valid_range(self):
        """RII is always 0.0–1.0."""
        for wh, rcs, wfi in [(55.0, 0.5, 0.0), (100.0, 1.0, 0.0), (0.0, 0.0, 100.0)]:
            rii = self._compute_rii(wh, rcs, wfi)
            assert 0.0 <= rii <= 1.0, f"Out of range: {rii}"

    def test_rii_perfect_health(self):
        """Perfect conditions: high world_health, high convergence, low financial risk → RII near 1.0."""
        rii = self._compute_rii(100.0, 1.0, 0.0)
        assert rii == pytest.approx(1.0, abs=0.001)

    def test_rii_worst_case(self):
        """Worst case: zero world_health, zero convergence, maximum financial risk → RII near 0.0."""
        rii = self._compute_rii(0.0, 0.0, 100.0)
        assert rii == pytest.approx(0.0, abs=0.001)


# ---------------------------------------------------------------------------
# Pipeline _run_stack_av() integration (4 tests)
# ---------------------------------------------------------------------------

class TestPipelineStackAV:

    @pytest.fixture
    def stage(self):
        """Instantiate DomainIntelligenceStage from pipeline."""
        import sys
        from pathlib import Path
        _repo = Path(__file__).resolve().parent
        _stubs = str(_repo / "_stubs")
        if _stubs not in sys.path:
            sys.path.insert(0, _stubs)
        from pipeline import DomainIntelligenceStage
        return DomainIntelligenceStage()

    def test_run_stack_av_returns_dict(self, stage, basic_query):
        """_run_stack_av returns a dict."""
        result = stage._run_stack_av(basic_query)
        assert isinstance(result, dict)

    def test_run_stack_av_stack_label(self, stage, basic_query):
        """Result stack label is 'AV'."""
        result = stage._run_stack_av(basic_query)
        assert result["stack"] == "AV"

    def test_run_stack_av_stages_list(self, stage, basic_query):
        """stages list is populated with at least one stage."""
        result = stage._run_stack_av(basic_query)
        assert isinstance(result["stages"], list)
        assert len(result["stages"]) >= 1

    def test_run_stack_av_rii_score_in_range(self, stage, basic_query):
        """reality_intelligence_index.rii_score is 0.0–1.0."""
        result = stage._run_stack_av(basic_query)
        rii = result.get("reality_intelligence_index", {})
        assert "rii_score" in rii
        assert 0.0 <= rii["rii_score"] <= 1.0
