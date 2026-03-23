"""smoke_anocs.py — ANOCS smoke test suite (stack position 20).

All 8 operations, 5 algorithms, 7 agents, system facade, and veritaxis entry.
Run: python -m pytest smoke_anocs.py -v
"""
import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(__file__))

from layer_2_intelligence.anocs.models import (
    ANOCSRegistry, OperationRecord, OperationMode, CampaignType,
    ASORecord, NCERecord, ARLRecord, SLRRecord, SSERecord,
    ASOLevel, NCELevel, ARLLevel, SLRLevel, SSELevel,
    _aso_level, _nce_level, _arl_level, _slr_level, _sse_level,
)
from layer_2_intelligence.anocs.data_loader import populate_anocs_registry
from layer_2_intelligence.anocs.scoring_engine import ANOCSEngine
from layer_2_intelligence.anocs import ANOCSSystem


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def system():
    return ANOCSSystem.load()


@pytest.fixture(scope="module")
def engine(system):
    return system.engine


@pytest.fixture(scope="module")
def registry(system):
    return system.registry


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1: Module import & registry loading
# ─────────────────────────────────────────────────────────────────────────────

def test_s1_01_system_loads(system):
    assert system is not None

def test_s1_02_registry_has_8_operations(registry):
    assert len(registry.operations) == 8

def test_s1_03_all_algo_dicts_have_8_entries(registry):
    assert len(registry.aso_records) == 8
    assert len(registry.nce_records) == 8
    assert len(registry.arl_records) == 8
    assert len(registry.slr_records) == 8
    assert len(registry.sse_records) == 8

def test_s1_04_all_operation_ids_present(registry):
    ids = set(registry.operations.keys())
    assert "alpha_protocol"   in ids
    assert "beta_protocol"    in ids
    assert "gamma_protocol"   in ids
    assert "delta_protocol"   in ids
    assert "epsilon_protocol" in ids
    assert "zeta_protocol"    in ids
    assert "eta_protocol"     in ids
    assert "theta_protocol"   in ids

def test_s1_05_operation_modes_correct(registry):
    assert registry.operations["alpha_protocol"].operation_mode   == OperationMode.AUTONOMOUS_CONTROL
    assert registry.operations["gamma_protocol"].operation_mode   == OperationMode.CRISIS_RESPONSE
    assert registry.operations["epsilon_protocol"].operation_mode == OperationMode.PASSIVE_MONITOR
    assert registry.operations["zeta_protocol"].operation_mode    == OperationMode.AUTONOMOUS_CONTROL
    assert registry.operations["beta_protocol"].operation_mode    == OperationMode.STRATEGIC_OFFENSE

def test_s1_06_campaign_types_correct(registry):
    assert registry.operations["alpha_protocol"].campaign_type   == CampaignType.INFLUENCE_OPERATION
    assert registry.operations["epsilon_protocol"].campaign_type == CampaignType.RESILIENCE_BUILDING
    assert registry.operations["theta_protocol"].campaign_type   == CampaignType.SIMULATION_EXERCISE
    assert registry.operations["eta_protocol"].campaign_type     == CampaignType.BELIEF_CORRECTION

def test_s1_07_archetypes_populated(registry):
    for oid, op in registry.operations.items():
        assert op.archetype, f"{oid} missing archetype"
        assert op.description, f"{oid} missing description"


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2: Level boundary functions
# ─────────────────────────────────────────────────────────────────────────────

def test_s2_01_aso_level_boundaries():
    assert _aso_level(0)    == ASOLevel.BASELINE
    assert _aso_level(25)   == ASOLevel.BASELINE
    assert _aso_level(26)   == ASOLevel.OPTIMIZING
    assert _aso_level(74)   == ASOLevel.OPTIMIZING
    assert _aso_level(75)   == ASOLevel.ADVANCED
    assert _aso_level(89)   == ASOLevel.ADVANCED
    assert _aso_level(90)   == ASOLevel.AUTONOMOUS
    assert _aso_level(100)  == ASOLevel.AUTONOMOUS

def test_s2_02_nce_level_boundaries():
    assert _nce_level(0)    == NCELevel.INEFFECTIVE
    assert _nce_level(25)   == NCELevel.INEFFECTIVE
    assert _nce_level(26)   == NCELevel.MODERATE_CONTROL
    assert _nce_level(74)   == NCELevel.MODERATE_CONTROL
    assert _nce_level(75)   == NCELevel.HIGH_CONTROL
    assert _nce_level(89)   == NCELevel.HIGH_CONTROL
    assert _nce_level(90)   == NCELevel.MAXIMUM_CONTROL
    assert _nce_level(100)  == NCELevel.MAXIMUM_CONTROL

def test_s2_03_arl_level_boundaries():
    """ARL: lower = faster = better. ULTRA_FAST (≤25) is optimal."""
    assert _arl_level(0)    == ARLLevel.ULTRA_FAST
    assert _arl_level(25)   == ARLLevel.ULTRA_FAST
    assert _arl_level(26)   == ARLLevel.RESPONSIVE
    assert _arl_level(74)   == ARLLevel.RESPONSIVE
    assert _arl_level(75)   == ARLLevel.MODERATE_LATENCY
    assert _arl_level(89)   == ARLLevel.MODERATE_LATENCY
    assert _arl_level(90)   == ARLLevel.HIGH_LATENCY
    assert _arl_level(100)  == ARLLevel.HIGH_LATENCY

def test_s2_04_slr_level_boundaries():
    assert _slr_level(0)    == SLRLevel.STATIC
    assert _slr_level(25)   == SLRLevel.STATIC
    assert _slr_level(26)   == SLRLevel.LEARNING
    assert _slr_level(74)   == SLRLevel.LEARNING
    assert _slr_level(75)   == SLRLevel.ACCELERATED
    assert _slr_level(89)   == SLRLevel.ACCELERATED
    assert _slr_level(90)   == SLRLevel.SELF_OPTIMIZING
    assert _slr_level(100)  == SLRLevel.SELF_OPTIMIZING

def test_s2_05_sse_level_boundaries():
    assert _sse_level(0)    == SSELevel.SIMULATION_ONLY
    assert _sse_level(25)   == SSELevel.SIMULATION_ONLY
    assert _sse_level(26)   == SSELevel.PARTIAL_CONTROL
    assert _sse_level(74)   == SSELevel.PARTIAL_CONTROL
    assert _sse_level(75)   == SSELevel.FULL_CONTROL
    assert _sse_level(89)   == SSELevel.FULL_CONTROL
    assert _sse_level(90)   == SSELevel.TOTAL_DOMINANCE
    assert _sse_level(100)  == SSELevel.TOTAL_DOMINANCE


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3: ASO scores and levels
# ─────────────────────────────────────────────────────────────────────────────

def test_s3_01_alpha_aso(registry):
    r = registry.aso_records["alpha_protocol"]
    assert r.aso == pytest.approx(91.25, abs=0.01)
    assert r.aso_level == ASOLevel.AUTONOMOUS

def test_s3_02_beta_aso(registry):
    r = registry.aso_records["beta_protocol"]
    assert r.aso == pytest.approx(78.75, abs=0.01)
    assert r.aso_level == ASOLevel.ADVANCED

def test_s3_03_gamma_aso(registry):
    r = registry.aso_records["gamma_protocol"]
    assert r.aso == pytest.approx(83.25, abs=0.01)
    assert r.aso_level == ASOLevel.ADVANCED

def test_s3_04_delta_aso(registry):
    r = registry.aso_records["delta_protocol"]
    assert r.aso == pytest.approx(69.25, abs=0.01)
    assert r.aso_level == ASOLevel.OPTIMIZING

def test_s3_05_epsilon_aso(registry):
    r = registry.aso_records["epsilon_protocol"]
    assert r.aso == pytest.approx(60.0, abs=0.01)
    assert r.aso_level == ASOLevel.OPTIMIZING

def test_s3_06_zeta_aso(registry):
    r = registry.aso_records["zeta_protocol"]
    assert r.aso == pytest.approx(95.0, abs=0.01)
    assert r.aso_level == ASOLevel.AUTONOMOUS

def test_s3_07_eta_aso(registry):
    r = registry.aso_records["eta_protocol"]
    assert r.aso == pytest.approx(48.75, abs=0.01)
    assert r.aso_level == ASOLevel.OPTIMIZING

def test_s3_08_theta_aso(registry):
    r = registry.aso_records["theta_protocol"]
    assert r.aso == pytest.approx(83.25, abs=0.01)
    assert r.aso_level == ASOLevel.ADVANCED

def test_s3_09_aso_level_counts(engine):
    val = engine.validate_all()["aso"]
    assert val.get("BASELINE", 0)   == 0
    assert val.get("OPTIMIZING", 0) == 3   # delta, epsilon, eta
    assert val.get("ADVANCED", 0)   == 3   # beta, gamma, theta
    assert val.get("AUTONOMOUS", 0) == 2   # alpha, zeta


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4: NCE scores and levels
# ─────────────────────────────────────────────────────────────────────────────

def test_s4_01_alpha_nce(registry):
    r = registry.nce_records["alpha_protocol"]
    assert r.nce == pytest.approx(85.75, abs=0.01)
    assert r.nce_level == NCELevel.HIGH_CONTROL

def test_s4_02_beta_nce(registry):
    r = registry.nce_records["beta_protocol"]
    assert r.nce == pytest.approx(70.0, abs=0.01)
    assert r.nce_level == NCELevel.MODERATE_CONTROL

def test_s4_03_gamma_nce(registry):
    r = registry.nce_records["gamma_protocol"]
    assert r.nce == pytest.approx(91.25, abs=0.01)
    assert r.nce_level == NCELevel.MAXIMUM_CONTROL

def test_s4_04_delta_nce(registry):
    r = registry.nce_records["delta_protocol"]
    assert r.nce == pytest.approx(79.5, abs=0.01)
    assert r.nce_level == NCELevel.HIGH_CONTROL

def test_s4_05_epsilon_nce(registry):
    r = registry.nce_records["epsilon_protocol"]
    assert r.nce == pytest.approx(50.0, abs=0.01)
    assert r.nce_level == NCELevel.MODERATE_CONTROL

def test_s4_06_zeta_nce(registry):
    r = registry.nce_records["zeta_protocol"]
    assert r.nce == pytest.approx(96.5, abs=0.01)
    assert r.nce_level == NCELevel.MAXIMUM_CONTROL

def test_s4_07_eta_nce(registry):
    r = registry.nce_records["eta_protocol"]
    assert r.nce == pytest.approx(35.75, abs=0.01)
    assert r.nce_level == NCELevel.MODERATE_CONTROL

def test_s4_08_theta_nce(registry):
    r = registry.nce_records["theta_protocol"]
    assert r.nce == pytest.approx(63.75, abs=0.01)
    assert r.nce_level == NCELevel.MODERATE_CONTROL

def test_s4_09_nce_level_counts(engine):
    val = engine.validate_all()["nce"]
    assert val.get("INEFFECTIVE", 0)      == 0
    assert val.get("MODERATE_CONTROL", 0) == 4   # beta, epsilon, eta, theta
    assert val.get("HIGH_CONTROL", 0)     == 2   # alpha, delta
    assert val.get("MAXIMUM_CONTROL", 0)  == 2   # gamma, zeta


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5: ARL scores and levels (lower = faster = better)
# ─────────────────────────────────────────────────────────────────────────────

def test_s5_01_alpha_arl(registry):
    r = registry.arl_records["alpha_protocol"]
    assert r.arl == pytest.approx(18.0, abs=0.01)
    assert r.arl_level == ARLLevel.ULTRA_FAST

def test_s5_02_beta_arl(registry):
    r = registry.arl_records["beta_protocol"]
    assert r.arl == pytest.approx(35.0, abs=0.01)
    assert r.arl_level == ARLLevel.RESPONSIVE

def test_s5_03_gamma_arl(registry):
    r = registry.arl_records["gamma_protocol"]
    assert r.arl == pytest.approx(12.0, abs=0.01)
    assert r.arl_level == ARLLevel.ULTRA_FAST

def test_s5_04_delta_arl(registry):
    r = registry.arl_records["delta_protocol"]
    assert r.arl == pytest.approx(52.0, abs=0.01)
    assert r.arl_level == ARLLevel.RESPONSIVE

def test_s5_05_epsilon_arl(registry):
    r = registry.arl_records["epsilon_protocol"]
    assert r.arl == pytest.approx(68.0, abs=0.01)
    assert r.arl_level == ARLLevel.RESPONSIVE

def test_s5_06_zeta_arl(registry):
    r = registry.arl_records["zeta_protocol"]
    assert r.arl == pytest.approx(8.0, abs=0.01)
    assert r.arl_level == ARLLevel.ULTRA_FAST

def test_s5_07_eta_arl(registry):
    r = registry.arl_records["eta_protocol"]
    assert r.arl == pytest.approx(75.0, abs=0.01)
    assert r.arl_level == ARLLevel.MODERATE_LATENCY

def test_s5_08_theta_arl(registry):
    r = registry.arl_records["theta_protocol"]
    assert r.arl == pytest.approx(42.0, abs=0.01)
    assert r.arl_level == ARLLevel.RESPONSIVE

def test_s5_09_arl_level_counts(engine):
    val = engine.validate_all()["arl"]
    assert val.get("ULTRA_FAST", 0)       == 3   # alpha, gamma, zeta
    assert val.get("RESPONSIVE", 0)       == 4   # beta, delta, epsilon, theta
    assert val.get("MODERATE_LATENCY", 0) == 1   # eta
    assert val.get("HIGH_LATENCY", 0)     == 0


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6: SLR scores and levels
# ─────────────────────────────────────────────────────────────────────────────

def test_s6_01_alpha_slr(registry):
    r = registry.slr_records["alpha_protocol"]
    assert r.slr == pytest.approx(88.75, abs=0.01)
    assert r.slr_level == SLRLevel.ACCELERATED

def test_s6_02_beta_slr(registry):
    r = registry.slr_records["beta_protocol"]
    assert r.slr == pytest.approx(71.25, abs=0.01)
    assert r.slr_level == SLRLevel.LEARNING

def test_s6_03_gamma_slr(registry):
    r = registry.slr_records["gamma_protocol"]
    assert r.slr == pytest.approx(66.25, abs=0.01)
    assert r.slr_level == SLRLevel.LEARNING

def test_s6_04_delta_slr(registry):
    r = registry.slr_records["delta_protocol"]
    assert r.slr == pytest.approx(81.25, abs=0.01)
    assert r.slr_level == SLRLevel.ACCELERATED

def test_s6_05_epsilon_slr(registry):
    r = registry.slr_records["epsilon_protocol"]
    assert r.slr == pytest.approx(88.75, abs=0.01)
    assert r.slr_level == SLRLevel.ACCELERATED

def test_s6_06_zeta_slr(registry):
    r = registry.slr_records["zeta_protocol"]
    assert r.slr == pytest.approx(95.0, abs=0.01)
    assert r.slr_level == SLRLevel.SELF_OPTIMIZING

def test_s6_07_eta_slr(registry):
    r = registry.slr_records["eta_protocol"]
    assert r.slr == pytest.approx(46.25, abs=0.01)
    assert r.slr_level == SLRLevel.LEARNING

def test_s6_08_theta_slr(registry):
    r = registry.slr_records["theta_protocol"]
    assert r.slr == pytest.approx(95.25, abs=0.01)
    assert r.slr_level == SLRLevel.SELF_OPTIMIZING

def test_s6_09_slr_level_counts(engine):
    val = engine.validate_all()["slr"]
    assert val.get("STATIC", 0)          == 0
    assert val.get("LEARNING", 0)        == 3   # beta, gamma, eta
    assert val.get("ACCELERATED", 0)     == 3   # alpha, delta, epsilon
    assert val.get("SELF_OPTIMIZING", 0) == 2   # zeta, theta


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7: SSE composite scores and levels
# ─────────────────────────────────────────────────────────────────────────────

def test_s7_01_alpha_sse(registry):
    r = registry.sse_records["alpha_protocol"]
    assert r.sse == pytest.approx(87.375, abs=0.01)
    assert r.sse_level == SSELevel.FULL_CONTROL

def test_s7_02_beta_sse(registry):
    r = registry.sse_records["beta_protocol"]
    assert r.sse == pytest.approx(72.25, abs=0.01)
    assert r.sse_level == SSELevel.PARTIAL_CONTROL

def test_s7_03_gamma_sse(registry):
    r = registry.sse_records["gamma_protocol"]
    assert r.sse == pytest.approx(84.05, abs=0.01)
    assert r.sse_level == SSELevel.FULL_CONTROL

def test_s7_04_delta_sse(registry):
    r = registry.sse_records["delta_protocol"]
    assert r.sse == pytest.approx(69.875, abs=0.01)
    assert r.sse_level == SSELevel.PARTIAL_CONTROL

def test_s7_05_epsilon_sse(registry):
    r = registry.sse_records["epsilon_protocol"]
    assert r.sse == pytest.approx(55.71, abs=0.1)
    assert r.sse_level == SSELevel.PARTIAL_CONTROL

def test_s7_06_zeta_sse(registry):
    r = registry.sse_records["zeta_protocol"]
    assert r.sse == pytest.approx(94.85, abs=0.01)
    assert r.sse_level == SSELevel.TOTAL_DOMINANCE

def test_s7_07_eta_sse(registry):
    r = registry.sse_records["eta_protocol"]
    assert r.sse == pytest.approx(39.725, abs=0.05)
    assert r.sse_level == SSELevel.PARTIAL_CONTROL

def test_s7_08_theta_sse(registry):
    r = registry.sse_records["theta_protocol"]
    assert r.sse == pytest.approx(74.15, abs=0.01)
    assert r.sse_level == SSELevel.PARTIAL_CONTROL

def test_s7_09_sse_level_counts(engine):
    val = engine.validate_all()["sse"]
    assert val.get("SIMULATION_ONLY", 0) == 0
    assert val.get("PARTIAL_CONTROL", 0) == 5   # beta, delta, epsilon, eta, theta
    assert val.get("FULL_CONTROL", 0)    == 2   # alpha, gamma
    assert val.get("TOTAL_DOMINANCE", 0) == 1   # zeta

def test_s7_10_sse_formula_uses_inverted_arl(registry):
    """SSE uses (100 - arl) so higher ARL reduces SSE."""
    r_zeta = registry.sse_records["zeta_protocol"]
    r_eta  = registry.sse_records["eta_protocol"]
    # Zeta has much lower ARL (8) so higher speed contribution in SSE
    assert r_zeta.sse > r_eta.sse


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 8: Engine rankings
# ─────────────────────────────────────────────────────────────────────────────

def test_s8_01_rank_by_aso_top_is_zeta(engine):
    rankings = engine.rank_by_aso()
    assert rankings[0][0] == "zeta_protocol"
    assert rankings[0][1] == pytest.approx(95.0, abs=0.01)

def test_s8_02_rank_by_aso_second_is_alpha(engine):
    rankings = engine.rank_by_aso()
    assert rankings[1][0] == "alpha_protocol"
    assert rankings[1][1] == pytest.approx(91.25, abs=0.01)

def test_s8_03_rank_by_aso_last_is_eta(engine):
    rankings = engine.rank_by_aso()
    assert rankings[-1][0] == "eta_protocol"

def test_s8_04_rank_by_nce_top_is_zeta(engine):
    rankings = engine.rank_by_nce()
    assert rankings[0][0] == "zeta_protocol"
    assert rankings[0][1] == pytest.approx(96.5, abs=0.01)

def test_s8_05_rank_by_nce_second_is_gamma(engine):
    rankings = engine.rank_by_nce()
    assert rankings[1][0] == "gamma_protocol"

def test_s8_06_rank_by_nce_last_is_eta(engine):
    rankings = engine.rank_by_nce()
    assert rankings[-1][0] == "eta_protocol"

def test_s8_07_rank_by_arl_top_is_zeta(engine):
    """rank_by_arl is ascending: fastest (lowest ARL) comes first."""
    rankings = engine.rank_by_arl()
    assert rankings[0][0] == "zeta_protocol"
    assert rankings[0][1] == pytest.approx(8.0, abs=0.01)

def test_s8_08_rank_by_arl_second_is_gamma(engine):
    rankings = engine.rank_by_arl()
    assert rankings[1][0] == "gamma_protocol"

def test_s8_09_rank_by_arl_last_is_eta(engine):
    """Eta has highest latency (ARL=75) so it's last (slowest)."""
    rankings = engine.rank_by_arl()
    assert rankings[-1][0] == "eta_protocol"
    assert rankings[-1][1] == pytest.approx(75.0, abs=0.01)

def test_s8_10_rank_by_slr_top_is_theta(engine):
    """Theta has highest SLR (95.25)."""
    rankings = engine.rank_by_slr()
    assert rankings[0][0] == "theta_protocol"
    assert rankings[0][1] == pytest.approx(95.25, abs=0.01)

def test_s8_11_rank_by_slr_second_is_zeta(engine):
    rankings = engine.rank_by_slr()
    assert rankings[1][0] == "zeta_protocol"

def test_s8_12_rank_by_slr_last_is_eta(engine):
    rankings = engine.rank_by_slr()
    assert rankings[-1][0] == "eta_protocol"

def test_s8_13_rank_by_sse_top_is_zeta(engine):
    rankings = engine.rank_by_sse()
    assert rankings[0][0] == "zeta_protocol"
    assert rankings[0][1] == pytest.approx(94.85, abs=0.01)

def test_s8_14_rank_by_sse_second_is_alpha(engine):
    rankings = engine.rank_by_sse()
    assert rankings[1][0] == "alpha_protocol"

def test_s8_15_rank_by_sse_third_is_gamma(engine):
    rankings = engine.rank_by_sse()
    assert rankings[2][0] == "gamma_protocol"

def test_s8_16_rank_by_sse_last_is_eta(engine):
    rankings = engine.rank_by_sse()
    assert rankings[-1][0] == "eta_protocol"

def test_s8_17_all_rankings_have_8_entries(engine):
    assert len(engine.rank_by_aso()) == 8
    assert len(engine.rank_by_nce()) == 8
    assert len(engine.rank_by_arl()) == 8
    assert len(engine.rank_by_slr()) == 8
    assert len(engine.rank_by_sse()) == 8


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 9: Engine filter methods
# ─────────────────────────────────────────────────────────────────────────────

def test_s9_01_autonomous_operations(engine):
    ops = engine.autonomous_operations()
    assert len(ops) == 2
    assert "alpha_protocol" in ops
    assert "zeta_protocol"  in ops

def test_s9_02_ultra_fast_operations(engine):
    ops = engine.ultra_fast_operations()
    assert len(ops) == 3
    assert "alpha_protocol" in ops
    assert "gamma_protocol" in ops
    assert "zeta_protocol"  in ops

def test_s9_03_maximum_control_operations(engine):
    ops = engine.maximum_control_operations()
    assert len(ops) == 2
    assert "gamma_protocol" in ops
    assert "zeta_protocol"  in ops

def test_s9_04_self_optimizing_operations(engine):
    ops = engine.self_optimizing_operations()
    assert len(ops) == 2
    assert "zeta_protocol"  in ops
    assert "theta_protocol" in ops

def test_s9_05_total_dominance_operations(engine):
    ops = engine.total_dominance_operations()
    assert len(ops) == 1
    assert "zeta_protocol" in ops

def test_s9_06_crisis_mode_operations(engine):
    ops = engine.crisis_mode_operations()
    assert len(ops) == 1
    assert "gamma_protocol" in ops

def test_s9_07_high_performance_operations(engine):
    """AUTONOMOUS ASO + FULL_CONTROL or TOTAL_DOMINANCE SSE."""
    ops = engine.high_performance_operations()
    assert len(ops) == 2
    assert "alpha_protocol" in ops
    assert "zeta_protocol"  in ops

def test_s9_08_underperforming_operations(engine):
    """MODERATE or INEFFECTIVE NCE."""
    ops = engine.underperforming_operations()
    assert len(ops) == 4
    assert "beta_protocol"    in ops
    assert "epsilon_protocol" in ops
    assert "eta_protocol"     in ops
    assert "theta_protocol"   in ops


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 10: Validate all
# ─────────────────────────────────────────────────────────────────────────────

def test_s10_01_validate_all_returns_5_keys(engine):
    val = engine.validate_all()
    assert set(val.keys()) == {"aso", "nce", "arl", "slr", "sse"}

def test_s10_02_validate_all_totals_8_per_algo(engine):
    val = engine.validate_all()
    for algo, counts in val.items():
        assert sum(counts.values()) == 8, f"{algo} total != 8"

def test_s10_03_validate_sse_totals(engine):
    val = engine.validate_all()["sse"]
    assert val.get("TOTAL_DOMINANCE", 0) == 1
    assert val.get("FULL_CONTROL", 0)    == 2
    assert val.get("PARTIAL_CONTROL", 0) == 5


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 11: Generate report
# ─────────────────────────────────────────────────────────────────────────────

def test_s11_01_report_has_required_keys(engine):
    r = engine.generate_anocs_report()
    for key in ("module", "stack_position", "total_operations", "rankings",
                "level_distribution", "autonomous_operations",
                "total_dominance_operations", "apex_operation",
                "system_status"):
        assert key in r, f"Missing key: {key}"

def test_s11_02_report_module_is_anocs(engine):
    assert engine.generate_anocs_report()["module"] == "ANOCS"

def test_s11_03_report_stack_position_20(engine):
    assert engine.generate_anocs_report()["stack_position"] == 20

def test_s11_04_report_total_operations_8(engine):
    assert engine.generate_anocs_report()["total_operations"] == 8

def test_s11_05_report_apex_is_zeta(engine):
    assert engine.generate_anocs_report()["apex_operation"] == "zeta_protocol"

def test_s11_06_report_system_status_autonomous(engine):
    assert engine.generate_anocs_report()["system_status"] == "AUTONOMOUS"


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 12: Veritaxis entry
# ─────────────────────────────────────────────────────────────────────────────

def test_s12_01_veritaxis_stack_position(engine):
    assert engine.veritaxis_entry()["stack_position"] == 20

def test_s12_02_veritaxis_final_output(engine):
    assert engine.veritaxis_entry()["final_output"] == "Autonomous Cognitive Intelligence Engine (ACIE)"

def test_s12_03_veritaxis_has_5_algorithms(engine):
    assert len(engine.veritaxis_entry()["algorithms"]) == 5
    assert "SSE" in engine.veritaxis_entry()["algorithms"]

def test_s12_04_veritaxis_has_7_agents(engine):
    assert len(engine.veritaxis_entry()["meta_agents"]) == 7

def test_s12_05_veritaxis_role(engine):
    assert engine.veritaxis_entry()["role"] == "autonomous_orchestration_capstone"


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 13: ANOCSSystem facade
# ─────────────────────────────────────────────────────────────────────────────

def test_s13_01_system_report(system):
    r = system.report()
    assert r["module"] == "ANOCS"
    assert r["total_operations"] == 8

def test_s13_02_system_agents_returns_7(system):
    a = system.agents()
    assert len(a) == 7

def test_s13_03_system_agents_keys(system):
    a = system.agents()
    for key in ("orchestrator", "strategy_optimizer", "execution",
                "feedback", "learning", "risk_governor", "simulation"):
        assert key in a

def test_s13_04_system_run_agents_has_summary(system):
    result = system.run_agents()
    assert "summary" in result
    assert result["summary"]["total_operations"] == 8

def test_s13_05_run_agents_apex_is_zeta(system):
    result = system.run_agents()
    assert result["summary"]["apex_operation"] == "zeta_protocol"

def test_s13_06_run_agents_system_status_autonomous(system):
    result = system.run_agents()
    assert result["summary"]["system_status"] == "AUTONOMOUS"

def test_s13_07_by_operation_mode_autonomous(system):
    ops = system.by_operation_mode("Autonomous Control")
    assert len(ops) == 2
    assert "alpha_protocol" in ops
    assert "zeta_protocol"  in ops

def test_s13_08_by_operation_mode_crisis(system):
    ops = system.by_operation_mode("Crisis Response")
    assert len(ops) == 1
    assert "gamma_protocol" in ops

def test_s13_09_by_operation_mode_invalid(system):
    assert system.by_operation_mode("nonexistent") == []

def test_s13_10_by_campaign_type_influence(system):
    ops = system.by_campaign_type("Influence Operation")
    assert "alpha_protocol" in ops
    assert "zeta_protocol"  in ops

def test_s13_11_by_campaign_type_simulation(system):
    ops = system.by_campaign_type("Simulation Exercise")
    assert "theta_protocol" in ops

def test_s13_12_veritaxis_via_facade(system):
    v = system.veritaxis_entry()
    assert v["stack_position"] == 20
    assert v["final_output"] == "Autonomous Cognitive Intelligence Engine (ACIE)"


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 14: Meta-agents
# ─────────────────────────────────────────────────────────────────────────────

def test_s14_01_orchestrator_agent(system):
    from layer_2_intelligence.anocs.agents import OrchestratorAgent
    agent = OrchestratorAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "orchestrator"
    assert result["autonomous_count"] == 2
    assert result["apex_operation"] == "zeta_protocol"
    # CRISIS overrides AUTONOMOUS when crisis operations are active
    assert result["system_status"] == "CRISIS"

def test_s14_02_strategy_optimizer_agent(system):
    from layer_2_intelligence.anocs.agents import StrategyOptimizerAgent
    agent = StrategyOptimizerAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "strategy_optimizer"
    assert result["autonomous_count"] == 2
    assert result["top_strategy"] == "zeta_protocol"

def test_s14_03_execution_agent(system):
    from layer_2_intelligence.anocs.agents import ExecutionAgent
    agent = ExecutionAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "execution"
    assert result["maximum_control_count"] == 2
    assert result["average_nce"] == pytest.approx(71.5625, abs=0.1)

def test_s14_04_feedback_agent(system):
    from layer_2_intelligence.anocs.agents import FeedbackAgent
    agent = FeedbackAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "feedback"
    assert result["ultra_fast_count"] == 3
    assert result["high_latency_alerts"] == []
    assert result["fastest_operation"][0] == "zeta_protocol"

def test_s14_05_learning_agent(system):
    from layer_2_intelligence.anocs.agents import LearningAgent
    agent = LearningAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "learning"
    assert result["self_optimizing_count"] == 2
    assert result["static_systems"] == []
    assert result["top_learner"][0] == "theta_protocol"

def test_s14_06_risk_governor_agent(system):
    from layer_2_intelligence.anocs.agents import RiskGovernorAgent
    agent = RiskGovernorAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "risk_governor"
    assert "risk_profile" in result
    assert len(result["risk_profile"]) == 8
    # zeta should be lowest risk (best scores across all algorithms)
    assert result["lowest_risk"][0] == "zeta_protocol"

def test_s14_07_simulation_agent(system):
    from layer_2_intelligence.anocs.agents import SimulationAgent
    agent = SimulationAgent(system.engine)
    result = agent.analyze()
    assert result["agent"] == "simulation"
    assert result["total_dominance_count"] == 1
    assert result["simulation_only_operations"] == []
    assert result["recommended_scenario"] == "zeta_protocol"


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 15: SSERecord direct construction
# ─────────────────────────────────────────────────────────────────────────────

def test_s15_01_sse_record_direct():
    """SSE formula: aso*0.35 + nce*0.30 + (100-arl)*0.20 + slr*0.15."""
    rec = SSERecord(aso=100.0, nce=100.0, arl=0.0, slr=100.0)
    assert rec.sse == pytest.approx(100.0, abs=0.01)
    assert rec.sse_level == SSELevel.TOTAL_DOMINANCE

def test_s15_02_sse_record_zero():
    rec = SSERecord(aso=0.0, nce=0.0, arl=100.0, slr=0.0)
    assert rec.sse == pytest.approx(0.0, abs=0.01)
    assert rec.sse_level == SSELevel.SIMULATION_ONLY

def test_s15_03_sse_inverts_arl():
    """High ARL (slow) reduces SSE even with perfect other scores."""
    fast = SSERecord(aso=80.0, nce=80.0, arl=10.0,  slr=80.0)
    slow = SSERecord(aso=80.0, nce=80.0, arl=90.0,  slr=80.0)
    assert fast.sse > slow.sse


# ─────────────────────────────────────────────────────────────────────────────
# SECTION 16: ASORecord direct construction
# ─────────────────────────────────────────────────────────────────────────────

def test_s16_01_aso_record_mean():
    rec = ASORecord(strategy_alignment=80.0, resource_optimization=80.0,
                    decision_accuracy=80.0, predictive_modeling=80.0)
    assert rec.aso == pytest.approx(80.0, abs=0.001)
    assert rec.aso_level == ASOLevel.ADVANCED

def test_s16_02_aso_record_autonomous_boundary():
    rec = ASORecord(strategy_alignment=90.0, resource_optimization=90.0,
                    decision_accuracy=90.0, predictive_modeling=90.0)
    assert rec.aso == pytest.approx(90.0, abs=0.001)
    assert rec.aso_level == ASOLevel.AUTONOMOUS

def test_s16_03_aso_record_optimizing():
    rec = ASORecord(strategy_alignment=50.0, resource_optimization=50.0,
                    decision_accuracy=50.0, predictive_modeling=50.0)
    assert rec.aso_level == ASOLevel.OPTIMIZING


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
