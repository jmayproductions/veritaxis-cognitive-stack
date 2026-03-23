"""smoke_gtrvs.py — GTRVS module smoke test (~130 tests)."""
import pytest
from layer_2_intelligence.gtrvs.models import (
    GTCSLevel, HSILevel, CDSLevel, EISLevel, CCTLevel,
    IntegrityLevel, TruthArchetype,
    ClaimRecord, GTCSRecord, HSIRecord, CDSRecord,
    EISRecord, CCTRecord, IntegrityRecord, GTIRRecord,
    GTRVSRegistry,
    _gtcs_level, _hsi_level, _cds_level, _eis_level, _cct_level,
    _integrity_level, _truth_archetype,
)
from layer_2_intelligence.gtrvs.data_loader import populate_gtrvs_registry
from layer_2_intelligence.gtrvs.scoring_engine import GTRVSEngine
from layer_2_intelligence.gtrvs import GTRVSSystem
from layer_2_intelligence.gtrvs.agents import (
    EvidenceArbiterAgent, ContradictionAgent, StabilityAgent,
    CoordinationAgent, TruthFusionAgent, UncertaintyAgent, VerdictAgent,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def registry():
    r = GTRVSRegistry()
    populate_gtrvs_registry(r)
    return r


@pytest.fixture(scope="module")
def engine(registry):
    return GTRVSEngine(registry)


@pytest.fixture(scope="module")
def system():
    s = GTRVSSystem()
    s.load()
    return s


# ── Section 1: Import & load (7 tests) ───────────────────────────────────────

def test_registry_loaded(registry):
    assert len(registry.claims) == 8

def test_all_gtcs_records(registry):
    assert len(registry.gtcs_records) == 8

def test_all_hsi_records(registry):
    assert len(registry.hsi_records) == 8

def test_all_cds_records(registry):
    assert len(registry.cds_records) == 8

def test_all_eis_records(registry):
    assert len(registry.eis_records) == 8

def test_all_cct_records(registry):
    assert len(registry.cct_records) == 8

def test_all_gtir_records(registry):
    assert len(registry.gtir_records) == 8


# ── Section 2: GTCSLevel boundaries (5-tier, 0–100) ─────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0,   GTCSLevel.UNVERIFIED),
    (25,  GTCSLevel.UNVERIFIED),
    (26,  GTCSLevel.LOW_CONFIDENCE),
    (50,  GTCSLevel.LOW_CONFIDENCE),
    (51,  GTCSLevel.MODERATE_CONFIDENCE),
    (74,  GTCSLevel.MODERATE_CONFIDENCE),
    (75,  GTCSLevel.HIGH_CONFIDENCE),
    (89,  GTCSLevel.HIGH_CONFIDENCE),
    (90,  GTCSLevel.VERIFIED),
    (100, GTCSLevel.VERIFIED),
])
def test_gtcs_boundaries(v, expected):
    assert _gtcs_level(v) == expected


# ── Section 3: HSILevel boundaries ───────────────────────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0,   HSILevel.FRAGILE),
    (25,  HSILevel.FRAGILE),
    (26,  HSILevel.UNSTABLE),
    (50,  HSILevel.UNSTABLE),
    (51,  HSILevel.STABLE),
    (74,  HSILevel.STABLE),
    (75,  HSILevel.ROBUST),
    (89,  HSILevel.ROBUST),
    (90,  HSILevel.ANCHORED),
    (100, HSILevel.ANCHORED),
])
def test_hsi_boundaries(v, expected):
    assert _hsi_level(v) == expected


# ── Section 4: CDSLevel boundaries (0–1 scale) ───────────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0.0,  CDSLevel.LOW_DENSITY),
    (0.25, CDSLevel.LOW_DENSITY),
    (0.26, CDSLevel.MODERATE_DENSITY),
    (0.50, CDSLevel.MODERATE_DENSITY),
    (0.51, CDSLevel.HIGH_DENSITY),
    (0.75, CDSLevel.HIGH_DENSITY),
    (0.76, CDSLevel.CRITICAL_DENSITY),
    (1.0,  CDSLevel.CRITICAL_DENSITY),
])
def test_cds_boundaries(v, expected):
    assert _cds_level(v) == expected


# ── Section 5: EISLevel boundaries ───────────────────────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0,   EISLevel.COMPROMISED),
    (25,  EISLevel.COMPROMISED),
    (26,  EISLevel.WEAK),
    (50,  EISLevel.WEAK),
    (51,  EISLevel.MODERATE),
    (74,  EISLevel.MODERATE),
    (75,  EISLevel.STRONG),
    (89,  EISLevel.STRONG),
    (90,  EISLevel.PRISTINE),
    (100, EISLevel.PRISTINE),
])
def test_eis_boundaries(v, expected):
    assert _eis_level(v) == expected


# ── Section 6: CCTLevel boundaries ───────────────────────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0,   CCTLevel.COINCIDENTAL),
    (24,  CCTLevel.COINCIDENTAL),
    (25,  CCTLevel.AMBIGUOUS),
    (49,  CCTLevel.AMBIGUOUS),
    (50,  CCTLevel.SUGGESTIVE),
    (74,  CCTLevel.SUGGESTIVE),
    (75,  CCTLevel.COORDINATED),
    (100, CCTLevel.COORDINATED),
])
def test_cct_boundaries(v, expected):
    assert _cct_level(v) == expected


# ── Section 7: IntegrityLevel boundaries ─────────────────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0,   IntegrityLevel.COMPROMISED),
    (25,  IntegrityLevel.COMPROMISED),
    (26,  IntegrityLevel.LOW),
    (50,  IntegrityLevel.LOW),
    (51,  IntegrityLevel.MODERATE),
    (74,  IntegrityLevel.MODERATE),
    (75,  IntegrityLevel.HIGH),
    (89,  IntegrityLevel.HIGH),
    (90,  IntegrityLevel.PRISTINE),
    (100, IntegrityLevel.PRISTINE),
])
def test_integrity_boundaries(v, expected):
    assert _integrity_level(v) == expected


# ── Section 8: TruthArchetype logic ──────────────────────────────────────────

def test_archetype_verified_true():
    assert _truth_archetype(80.0, 0.1) == TruthArchetype.VERIFIED_TRUE

def test_archetype_verified_true_high():
    assert _truth_archetype(100.0, 0.0) == TruthArchetype.VERIFIED_TRUE

def test_archetype_likely_true():
    assert _truth_archetype(55.0, 0.3) == TruthArchetype.LIKELY_TRUE

def test_archetype_uncertain():
    assert _truth_archetype(35.0, 0.4) == TruthArchetype.UNCERTAIN

def test_archetype_likely_false():
    assert _truth_archetype(15.0, 0.4) == TruthArchetype.LIKELY_FALSE

def test_archetype_disproven_cds():
    assert _truth_archetype(0.0, 0.5) == TruthArchetype.DISPROVEN

def test_archetype_disproven_cds_high():
    assert _truth_archetype(14.9, 0.9) == TruthArchetype.DISPROVEN

def test_archetype_insufficient_data():
    assert _truth_archetype(0.0, 0.3) == TruthArchetype.INSUFFICIENT_DATA

def test_archetype_insufficient_low_cds():
    assert _truth_archetype(10.0, 0.49) == TruthArchetype.INSUFFICIENT_DATA


# ── Section 9: GTCS scores ───────────────────────────────────────────────────

def test_moon_gtcs(registry):
    assert registry.gtcs_records["moon_landing_1969"].gtcs == pytest.approx(87.333, abs=0.01)

def test_moon_gtcs_level(registry):
    assert registry.gtcs_records["moon_landing_1969"].gtcs_level == GTCSLevel.HIGH_CONFIDENCE

def test_flat_earth_gtcs_zero(registry):
    assert registry.gtcs_records["flat_earth_theory"].gtcs == pytest.approx(0.0, abs=0.001)

def test_flat_earth_gtcs_unverified(registry):
    assert registry.gtcs_records["flat_earth_theory"].gtcs_level == GTCSLevel.UNVERIFIED

def test_mkultra_gtcs(registry):
    assert registry.gtcs_records["mkultra_program"].gtcs == pytest.approx(83.333, abs=0.01)

def test_iraq_gtcs_zero(registry):
    assert registry.gtcs_records["iraq_wmd_2003"].gtcs == pytest.approx(0.0, abs=0.001)

def test_epstein_gtcs(registry):
    assert registry.gtcs_records["epstein_network"].gtcs == pytest.approx(57.667, abs=0.01)

def test_covid_gtcs(registry):
    assert registry.gtcs_records["covid_lab_leak"].gtcs == pytest.approx(37.667, abs=0.01)

def test_jfk_gtcs(registry):
    assert registry.gtcs_records["jfk_single_bullet"].gtcs == pytest.approx(18.667, abs=0.01)

def test_northwoods_gtcs(registry):
    assert registry.gtcs_records["operation_northwoods"].gtcs == pytest.approx(83.0, abs=0.01)

def test_high_confidence_gtcs_count(registry):
    count = sum(1 for r in registry.gtcs_records.values()
                if r.gtcs_level == GTCSLevel.HIGH_CONFIDENCE)
    assert count == 3

def test_unverified_gtcs_count(registry):
    count = sum(1 for r in registry.gtcs_records.values()
                if r.gtcs_level == GTCSLevel.UNVERIFIED)
    assert count == 3

def test_no_verified_gtcs(registry):
    assert not any(r.gtcs_level == GTCSLevel.VERIFIED for r in registry.gtcs_records.values())


# ── Section 10: HSI scores ────────────────────────────────────────────────────

def test_moon_hsi(registry):
    assert registry.hsi_records["moon_landing_1969"].hsi == pytest.approx(91.667, abs=0.01)

def test_moon_hsi_anchored(registry):
    assert registry.hsi_records["moon_landing_1969"].hsi_level == HSILevel.ANCHORED

def test_northwoods_hsi_anchored(registry):
    assert registry.hsi_records["operation_northwoods"].hsi_level == HSILevel.ANCHORED

def test_northwoods_hsi_value(registry):
    assert registry.hsi_records["operation_northwoods"].hsi == pytest.approx(90.0, abs=0.01)

def test_mkultra_hsi_robust(registry):
    assert registry.hsi_records["mkultra_program"].hsi_level == HSILevel.ROBUST

def test_jfk_hsi_fragile(registry):
    assert registry.hsi_records["jfk_single_bullet"].hsi_level == HSILevel.FRAGILE

def test_jfk_hsi_value(registry):
    assert registry.hsi_records["jfk_single_bullet"].hsi == pytest.approx(25.0, abs=0.01)

def test_anchored_count(registry):
    count = sum(1 for r in registry.hsi_records.values() if r.hsi_level == HSILevel.ANCHORED)
    assert count == 2

def test_unstable_count(registry):
    count = sum(1 for r in registry.hsi_records.values() if r.hsi_level == HSILevel.UNSTABLE)
    assert count == 3


# ── Section 11: CDS scores ────────────────────────────────────────────────────

def test_moon_cds(registry):
    assert registry.cds_records["moon_landing_1969"].cds == pytest.approx(0.05, abs=0.001)

def test_moon_cds_low(registry):
    assert registry.cds_records["moon_landing_1969"].cds_level == CDSLevel.LOW_DENSITY

def test_flat_earth_cds_critical(registry):
    assert registry.cds_records["flat_earth_theory"].cds_level == CDSLevel.CRITICAL_DENSITY

def test_flat_earth_cds_value(registry):
    assert registry.cds_records["flat_earth_theory"].cds == pytest.approx(0.9, abs=0.001)

def test_iraq_cds_critical(registry):
    assert registry.cds_records["iraq_wmd_2003"].cds_level == CDSLevel.CRITICAL_DENSITY

def test_jfk_cds_high(registry):
    assert registry.cds_records["jfk_single_bullet"].cds_level == CDSLevel.HIGH_DENSITY

def test_jfk_cds_value(registry):
    assert registry.cds_records["jfk_single_bullet"].cds == pytest.approx(0.5143, abs=0.001)

def test_critical_cds_count(registry):
    count = sum(1 for r in registry.cds_records.values()
                if r.cds_level == CDSLevel.CRITICAL_DENSITY)
    assert count == 2

def test_low_density_cds_count(registry):
    count = sum(1 for r in registry.cds_records.values()
                if r.cds_level == CDSLevel.LOW_DENSITY)
    assert count == 3


# ── Section 12: EIS scores ────────────────────────────────────────────────────

def test_moon_eis(registry):
    assert registry.eis_records["moon_landing_1969"].eis == pytest.approx(95.0, abs=0.01)

def test_moon_eis_pristine(registry):
    assert registry.eis_records["moon_landing_1969"].eis_level == EISLevel.PRISTINE

def test_northwoods_eis(registry):
    assert registry.eis_records["operation_northwoods"].eis == pytest.approx(91.25, abs=0.01)

def test_mkultra_eis(registry):
    assert registry.eis_records["mkultra_program"].eis == pytest.approx(90.75, abs=0.01)

def test_flat_earth_eis_compromised(registry):
    assert registry.eis_records["flat_earth_theory"].eis_level == EISLevel.COMPROMISED

def test_flat_earth_eis_value(registry):
    assert registry.eis_records["flat_earth_theory"].eis == pytest.approx(4.25, abs=0.01)

def test_pristine_eis_count(registry):
    count = sum(1 for r in registry.eis_records.values() if r.eis_level == EISLevel.PRISTINE)
    assert count == 3

def test_compromised_eis_count(registry):
    count = sum(1 for r in registry.eis_records.values() if r.eis_level == EISLevel.COMPROMISED)
    assert count == 3

def test_no_strong_eis(registry):
    assert not any(r.eis_level == EISLevel.STRONG for r in registry.eis_records.values())


# ── Section 13: CCT scores ────────────────────────────────────────────────────

def test_moon_cct_coincidental(registry):
    assert registry.cct_records["moon_landing_1969"].cct_level == CCTLevel.COINCIDENTAL

def test_moon_cct_value(registry):
    assert registry.cct_records["moon_landing_1969"].cct == pytest.approx(6.0, abs=0.01)

def test_mkultra_cct_coordinated(registry):
    assert registry.cct_records["mkultra_program"].cct_level == CCTLevel.COORDINATED

def test_mkultra_cct_value(registry):
    assert registry.cct_records["mkultra_program"].cct == pytest.approx(81.667, abs=0.01)

def test_epstein_cct_coordinated(registry):
    assert registry.cct_records["epstein_network"].cct_level == CCTLevel.COORDINATED

def test_northwoods_cct_coordinated(registry):
    assert registry.cct_records["operation_northwoods"].cct_level == CCTLevel.COORDINATED

def test_jfk_cct_ambiguous(registry):
    assert registry.cct_records["jfk_single_bullet"].cct_level == CCTLevel.AMBIGUOUS

def test_coordinated_cct_count(registry):
    count = sum(1 for r in registry.cct_records.values() if r.cct_level == CCTLevel.COORDINATED)
    assert count == 3

def test_coincidental_cct_count(registry):
    count = sum(1 for r in registry.cct_records.values() if r.cct_level == CCTLevel.COINCIDENTAL)
    assert count == 3

def test_no_suggestive_cct(registry):
    assert not any(r.cct_level == CCTLevel.SUGGESTIVE for r in registry.cct_records.values())


# ── Section 14: Integrity scores ──────────────────────────────────────────────

def test_moon_integrity(registry):
    assert registry.integrity_records["moon_landing_1969"].integrity_score == pytest.approx(95.0, abs=0.01)

def test_moon_integrity_pristine(registry):
    assert registry.integrity_records["moon_landing_1969"].integrity_level == IntegrityLevel.PRISTINE

def test_northwoods_integrity(registry):
    assert registry.integrity_records["operation_northwoods"].integrity_score == pytest.approx(94.0, abs=0.01)

def test_mkultra_integrity(registry):
    assert registry.integrity_records["mkultra_program"].integrity_score == pytest.approx(92.0, abs=0.01)

def test_covid_integrity_high(registry):
    assert registry.integrity_records["covid_lab_leak"].integrity_level == IntegrityLevel.HIGH

def test_covid_integrity_value(registry):
    assert registry.integrity_records["covid_lab_leak"].integrity_score == pytest.approx(78.0, abs=0.01)

def test_flat_earth_integrity_compromised(registry):
    assert registry.integrity_records["flat_earth_theory"].integrity_level == IntegrityLevel.COMPROMISED

def test_pristine_integrity_count(registry):
    count = sum(1 for r in registry.integrity_records.values()
                if r.integrity_level == IntegrityLevel.PRISTINE)
    assert count == 3

def test_no_low_integrity(registry):
    assert not any(r.integrity_level == IntegrityLevel.LOW
                   for r in registry.integrity_records.values())


# ── Section 15: GTIR archetypes ───────────────────────────────────────────────

def test_moon_verified_true(registry):
    assert registry.gtir_records["moon_landing_1969"].archetype == TruthArchetype.VERIFIED_TRUE

def test_mkultra_verified_true(registry):
    assert registry.gtir_records["mkultra_program"].archetype == TruthArchetype.VERIFIED_TRUE

def test_northwoods_verified_true(registry):
    assert registry.gtir_records["operation_northwoods"].archetype == TruthArchetype.VERIFIED_TRUE

def test_flat_earth_disproven(registry):
    assert registry.gtir_records["flat_earth_theory"].archetype == TruthArchetype.DISPROVEN

def test_iraq_disproven(registry):
    assert registry.gtir_records["iraq_wmd_2003"].archetype == TruthArchetype.DISPROVEN

def test_epstein_likely_true(registry):
    assert registry.gtir_records["epstein_network"].archetype == TruthArchetype.LIKELY_TRUE

def test_covid_uncertain(registry):
    assert registry.gtir_records["covid_lab_leak"].archetype == TruthArchetype.UNCERTAIN

def test_jfk_likely_false(registry):
    assert registry.gtir_records["jfk_single_bullet"].archetype == TruthArchetype.LIKELY_FALSE

def test_verified_true_count(registry):
    count = sum(1 for r in registry.gtir_records.values()
                if r.archetype == TruthArchetype.VERIFIED_TRUE)
    assert count == 3

def test_disproven_count(registry):
    count = sum(1 for r in registry.gtir_records.values()
                if r.archetype == TruthArchetype.DISPROVEN)
    assert count == 2

def test_no_insufficient_data(registry):
    assert not any(r.archetype == TruthArchetype.INSUFFICIENT_DATA
                   for r in registry.gtir_records.values())


# ── Section 16: Engine rankings ───────────────────────────────────────────────

def test_gtcs_rank_first(engine):
    assert engine.rank_by_gtcs()[0][0] == "moon_landing_1969"

def test_gtcs_rank_second(engine):
    assert engine.rank_by_gtcs()[1][0] == "mkultra_program"

def test_hsi_rank_first(engine):
    assert engine.rank_by_hsi()[0][0] == "moon_landing_1969"

def test_hsi_rank_last(engine):
    assert engine.rank_by_hsi()[-1][0] == "jfk_single_bullet"

def test_eis_rank_first(engine):
    assert engine.rank_by_eis()[0][0] == "moon_landing_1969"

def test_cct_rank_first(engine):
    assert engine.rank_by_cct()[0][0] == "operation_northwoods"

def test_cds_rank_asc_first(engine):
    # Ascending: least contradictions = moon (0.05)
    assert engine.rank_by_cds()[0][0] == "moon_landing_1969"

def test_rankings_length(engine):
    assert len(engine.rank_by_gtcs()) == 8


# ── Section 17: Engine filters ────────────────────────────────────────────────

def test_verified_true_count_engine(engine):
    assert len(engine.verified_true_cases()) == 3

def test_moon_in_verified(engine):
    assert "moon_landing_1969" in engine.verified_true_cases()

def test_disproven_count_engine(engine):
    assert len(engine.disproven_cases()) == 2

def test_uncertain_count_engine(engine):
    assert len(engine.uncertain_cases()) == 1
    assert "covid_lab_leak" in engine.uncertain_cases()

def test_likely_true_count_engine(engine):
    assert len(engine.likely_true_cases()) == 1
    assert "epstein_network" in engine.likely_true_cases()

def test_likely_false_count_engine(engine):
    assert len(engine.likely_false_cases()) == 1

def test_insufficient_data_empty(engine):
    assert len(engine.insufficient_data_cases()) == 0

def test_high_integrity_count(engine):
    assert len(engine.high_integrity_cases()) == 4

def test_critical_contradiction_count(engine):
    assert len(engine.critical_contradiction_cases()) == 2

def test_coordinated_cases_count(engine):
    assert len(engine.coordinated_cases()) == 3

def test_anchored_stability_count(engine):
    assert len(engine.anchored_stability_cases()) == 2

def test_pristine_evidence_count(engine):
    assert len(engine.pristine_evidence_cases()) == 3


# ── Section 18: validate_all ──────────────────────────────────────────────────

def test_validate_all_keys(engine):
    result = engine.validate_all()
    assert set(result.keys()) == {"gtcs", "hsi", "cds", "eis", "cct", "integrity", "archetype"}

def test_validate_all_archetype_distribution(engine):
    dist = engine.validate_all()["archetype"]
    # validate_all uses enum .name (uppercase)
    assert dist.get("VERIFIED_TRUE") == 3
    assert dist.get("DISPROVEN") == 2
    assert dist.get("UNCERTAIN") == 1
    assert dist.get("LIKELY_TRUE") == 1
    assert dist.get("LIKELY_FALSE") == 1

def test_validate_all_cds_critical(engine):
    assert engine.validate_all()["cds"].get("CRITICAL_DENSITY") == 2


# ── Section 19: system_reality_score ─────────────────────────────────────────

def test_system_reality_score_range(engine):
    srs = engine.system_reality_score()
    assert 0 <= srs <= 100

def test_system_reality_score_value(engine):
    # (87.333+0+83.333+0+57.667+37.667+18.667+83)/8 ≈ 45.958
    srs = engine.system_reality_score()
    assert srs == pytest.approx(45.958, abs=0.1)


# ── Section 20: Report ────────────────────────────────────────────────────────

def test_report_module(engine):
    assert engine.generate_gtrvs_report()["module"] == "GTRVS"

def test_report_stack_position(engine):
    assert engine.generate_gtrvs_report()["stack_position"] == 22

def test_report_total_claims(engine):
    assert engine.generate_gtrvs_report()["total_claims"] == 8

def test_report_top_truth_case(engine):
    assert engine.generate_gtrvs_report()["top_truth_case"] == "moon_landing_1969"

def test_report_verified_true_list(engine):
    assert len(engine.generate_gtrvs_report()["verified_true"]) == 3

def test_report_has_rankings(engine):
    report = engine.generate_gtrvs_report()
    assert "by_gtcs" in report["rankings"]
    assert "by_cds_asc" in report["rankings"]


# ── Section 21: Veritaxis entry ───────────────────────────────────────────────

def test_veritaxis_position_22(engine):
    assert engine.veritaxis_entry()["stack_position"] == 22

def test_veritaxis_final_output(engine):
    assert engine.veritaxis_entry()["final_output"] == "Total Reality Intelligence Engine (TRIE)"

def test_veritaxis_algorithms_count(engine):
    assert len(engine.veritaxis_entry()["algorithms"]) == 6

def test_veritaxis_agent_count(engine):
    assert len(engine.veritaxis_entry()["agents"]) == 7

def test_veritaxis_truth_archetypes_count(engine):
    assert len(engine.veritaxis_entry()["truth_archetypes"]) == 6


# ── Section 22: Facade (GTRVSSystem) ─────────────────────────────────────────

def test_facade_load(system):
    assert system is not None

def test_facade_report_module(system):
    assert system.report()["module"] == "GTRVS"

def test_facade_veritaxis_position(system):
    assert system.veritaxis_entry()["stack_position"] == 22

def test_facade_agents_count(system):
    assert len(system.agents()) == 7

def test_facade_run_agents_keys(system):
    result = system.run_agents()
    expected = {"evidence_arbiter", "contradiction", "stability",
                "coordination", "truth_fusion", "uncertainty", "verdict"}
    assert expected == set(result.keys())

def test_facade_by_archetype_verified(system):
    cases = system.by_archetype(TruthArchetype.VERIFIED_TRUE)
    assert len(cases) == 3

def test_facade_system_reality_score(system):
    srs = system.system_reality_score()
    assert srs == pytest.approx(45.958, abs=0.1)

def test_facade_registry_claims(system):
    assert len(system.registry.claims) == 8


# ── Section 23: Agent outputs ─────────────────────────────────────────────────

def test_evidence_arbiter_pristine(registry):
    agent = EvidenceArbiterAgent(registry)
    result = agent.run()
    assert len(result["pristine_evidence_cases"]) == 3

def test_contradiction_agent_critical(registry):
    agent = ContradictionAgent(registry)
    result = agent.run()
    assert len(result["critical_contradiction_cases"]) == 2
    assert result["high_or_critical_cases"].__len__() == 3

def test_stability_agent_anchored(registry):
    agent = StabilityAgent(registry)
    result = agent.run()
    assert len(result["anchored_cases"]) == 2
    assert len(result["fragile_cases"]) == 1

def test_coordination_agent_coordinated(registry):
    agent = CoordinationAgent(registry)
    result = agent.run()
    assert len(result["coordinated_cases"]) == 3
    assert len(result["coincidental_cases"]) == 3

def test_truth_fusion_agent_top(registry):
    agent = TruthFusionAgent(registry)
    result = agent.run()
    assert result["top_claim"] == "moon_landing_1969"
    assert result["verified_count"] == 3

def test_uncertainty_agent_high_up(registry):
    agent = UncertaintyAgent(registry)
    result = agent.run()
    # covid_lab (UP=30) and jfk (UP=25) both >= 25
    assert result["high_uncertainty_count"] == 2
    assert result["uncertain_verdict_cases"] == ["covid_lab_leak"]

def test_verdict_agent_distribution(registry):
    agent = VerdictAgent(registry)
    result = agent.run()
    assert result["verified_count"] == 3
    assert result["disproven_count"] == 2
    assert result["dominant_archetype"] == "verified_true"


# ── Section 24: GTIRRecord direct construction ───────────────────────────────

def test_gtir_record_verified():
    rec = GTIRRecord(gtcs=85.0, hsi=90.0, cds=0.05, eis=92.0, cct=80.0, integrity_score=92.0)
    assert rec.archetype == TruthArchetype.VERIFIED_TRUE
    assert rec.gtcs_level == GTCSLevel.HIGH_CONFIDENCE
    assert rec.hsi_level == HSILevel.ANCHORED

def test_gtir_record_disproven():
    rec = GTIRRecord(gtcs=0.0, hsi=30.0, cds=0.85, eis=10.0, cct=5.0, integrity_score=15.0)
    assert rec.archetype == TruthArchetype.DISPROVEN
    assert rec.cds_level == CDSLevel.CRITICAL_DENSITY

def test_gtir_record_uncertain():
    rec = GTIRRecord(gtcs=40.0, hsi=40.0, cds=0.4, eis=45.0, cct=45.0, integrity_score=78.0)
    assert rec.archetype == TruthArchetype.UNCERTAIN
    assert rec.integrity_level == IntegrityLevel.HIGH
