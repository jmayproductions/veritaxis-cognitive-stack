"""smoke_cndfis.py — CNDFIS module smoke test (~120 tests)."""
import pytest
from layer_2_intelligence.cndfis.models import (
    ConspiracyArchetype,
    CPSLevel, ICILevel, NSILevel, DSDSLevel, EACSLevel, FMGSLevel,
    ValidationLevel, FCIRLevel,
    CaseRecord, CPSRecord, ICIRecord, NSIRecord, DSDSRecord,
    EACSRecord, FMGSRecord, ValidationRecord, FCIRRecord,
    CNDFISRegistry,
    _cps_level, _ici_level, _nsi_level, _dsds_level,
    _eacs_level, _fmgs_level, _validation_level, _fcir_level,
)
from layer_2_intelligence.cndfis.data_loader import populate_cndfis_registry
from layer_2_intelligence.cndfis.scoring_engine import CNDFISEngine
from layer_2_intelligence.cndfis import CNDFISSystem
from layer_2_intelligence.cndfis.agents import (
    ClaimIngestAgent, EntityGraphAgent, EvidenceAgent, MoneyTrailAgent,
    SuppressionAgent, AnomalyAgent, ProbabilityAgent, RedTeamAgent,
)


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def registry():
    r = CNDFISRegistry()
    populate_cndfis_registry(r)
    return r


@pytest.fixture(scope="module")
def engine(registry):
    return CNDFISEngine(registry)


@pytest.fixture(scope="module")
def system():
    s = CNDFISSystem()
    s.load()
    return s


# ── Section 1: Import & load (7 tests) ───────────────────────────────────────

def test_registry_loaded(registry):
    assert len(registry.cases) == 8

def test_all_cps_records(registry):
    assert len(registry.cps_records) == 8

def test_all_ici_records(registry):
    assert len(registry.ici_records) == 8

def test_all_nsi_records(registry):
    assert len(registry.nsi_records) == 8

def test_all_dsds_records(registry):
    assert len(registry.dsds_records) == 8

def test_all_validation_records(registry):
    assert len(registry.validation_records) == 8

def test_all_fcir_records(registry):
    assert len(registry.fcir_records) == 8


# ── Section 2: Level boundary helpers (8 × 4 tiers) ─────────────────────────

@pytest.mark.parametrize("v,expected", [
    (0,  CPSLevel.UNSUBSTANTIATED),
    (25, CPSLevel.UNSUBSTANTIATED),
    (26, CPSLevel.POSSIBLE),
    (74, CPSLevel.POSSIBLE),
    (75, CPSLevel.PROBABLE),
    (89, CPSLevel.PROBABLE),
    (90, CPSLevel.HIGH_PROBABILITY),
    (100, CPSLevel.HIGH_PROBABILITY),
])
def test_cps_boundaries(v, expected):
    assert _cps_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0,  ICILevel.DISTRIBUTED),
    (25, ICILevel.DISTRIBUTED),
    (26, ICILevel.PARTIAL_CAPTURE),
    (74, ICILevel.PARTIAL_CAPTURE),
    (75, ICILevel.SIGNIFICANT_CAPTURE),
    (89, ICILevel.SIGNIFICANT_CAPTURE),
    (90, ICILevel.SYSTEMIC_CAPTURE),
    (100, ICILevel.SYSTEMIC_CAPTURE),
])
def test_ici_boundaries(v, expected):
    assert _ici_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0, NSILevel.MINIMAL), (25, NSILevel.MINIMAL),
    (26, NSILevel.MODERATE_SUPPRESSION), (74, NSILevel.MODERATE_SUPPRESSION),
    (75, NSILevel.HIGH_SUPPRESSION), (89, NSILevel.HIGH_SUPPRESSION),
    (90, NSILevel.TOTAL_SUPPRESSION), (100, NSILevel.TOTAL_SUPPRESSION),
])
def test_nsi_boundaries(v, expected):
    assert _nsi_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0, DSDSLevel.ORGANIC), (25, DSDSLevel.ORGANIC),
    (26, DSDSLevel.COORDINATED), (74, DSDSLevel.COORDINATED),
    (75, DSDSLevel.TARGETED), (89, DSDSLevel.TARGETED),
    (90, DSDSLevel.WEAPONIZED), (100, DSDSLevel.WEAPONIZED),
])
def test_dsds_boundaries(v, expected):
    assert _dsds_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0, EACSLevel.COINCIDENTAL), (25, EACSLevel.COINCIDENTAL),
    (26, EACSLevel.NOTABLE), (74, EACSLevel.NOTABLE),
    (75, EACSLevel.SUSPICIOUS), (89, EACSLevel.SUSPICIOUS),
    (90, EACSLevel.ANOMALOUS), (100, EACSLevel.ANOMALOUS),
])
def test_eacs_boundaries(v, expected):
    assert _eacs_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0, FMGSLevel.UNDOCUMENTED), (25, FMGSLevel.UNDOCUMENTED),
    (26, FMGSLevel.PARTIAL_TRAIL), (74, FMGSLevel.PARTIAL_TRAIL),
    (75, FMGSLevel.CLEAR_TRAIL), (89, FMGSLevel.CLEAR_TRAIL),
    (90, FMGSLevel.DEFINITIVE_TRAIL), (100, FMGSLevel.DEFINITIVE_TRAIL),
])
def test_fmgs_boundaries(v, expected):
    assert _fmgs_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0, ValidationLevel.INSUFFICIENT), (25, ValidationLevel.INSUFFICIENT),
    (26, ValidationLevel.PARTIAL), (74, ValidationLevel.PARTIAL),
    (75, ValidationLevel.CORROBORATED), (89, ValidationLevel.CORROBORATED),
    (90, ValidationLevel.VERIFIED), (100, ValidationLevel.VERIFIED),
])
def test_validation_boundaries(v, expected):
    assert _validation_level(v) == expected

@pytest.mark.parametrize("v,expected", [
    (0, FCIRLevel.IMPLAUSIBLE), (25, FCIRLevel.IMPLAUSIBLE),
    (26, FCIRLevel.PLAUSIBLE), (74, FCIRLevel.PLAUSIBLE),
    (75, FCIRLevel.SUBSTANTIATED), (89, FCIRLevel.SUBSTANTIATED),
    (90, FCIRLevel.CONFIRMED_PATTERN), (100, FCIRLevel.CONFIRMED_PATTERN),
])
def test_fcir_boundaries(v, expected):
    assert _fcir_level(v) == expected


# ── Section 3: CPS scores ─────────────────────────────────────────────────────

def test_julius_cps(registry):
    assert registry.cps_records["julius_caesar"].cps == pytest.approx(86.75, abs=0.01)

def test_julius_cps_level(registry):
    assert registry.cps_records["julius_caesar"].cps_level == CPSLevel.PROBABLE

def test_mockingbird_cps(registry):
    assert registry.cps_records["operation_mockingbird"].cps == pytest.approx(79.0, abs=0.01)

def test_gracchi_cps(registry):
    assert registry.cps_records["gracchi_brothers"].cps == pytest.approx(76.25, abs=0.01)

def test_jesus_cps_possible(registry):
    assert registry.cps_records["jesus_nazareth"].cps_level == CPSLevel.POSSIBLE

def test_smith_cps(registry):
    assert registry.cps_records["joseph_smith"].cps == pytest.approx(31.5, abs=0.01)

def test_cps_probable_count(registry):
    probable = [r for r in registry.cps_records.values()
                if r.cps_level in (CPSLevel.PROBABLE, CPSLevel.HIGH_PROBABILITY)]
    assert len(probable) == 3

def test_cps_possible_count(registry):
    possible = [r for r in registry.cps_records.values() if r.cps_level == CPSLevel.POSSIBLE]
    assert len(possible) == 5

def test_cps_no_unsubstantiated(registry):
    assert not any(r.cps_level == CPSLevel.UNSUBSTANTIATED
                   for r in registry.cps_records.values())


# ── Section 4: ICI scores ─────────────────────────────────────────────────────

def test_julius_ici(registry):
    assert registry.ici_records["julius_caesar"].ici == pytest.approx(68.667, abs=0.01)

def test_mlk_ici(registry):
    assert registry.ici_records["mlk_assassination"].ici == pytest.approx(70.0, abs=0.01)

def test_gracchi_ici(registry):
    assert registry.ici_records["gracchi_brothers"].ici == pytest.approx(62.5, abs=0.01)

def test_epstein_ici(registry):
    assert registry.ici_records["epstein_network"].ici == pytest.approx(65.0, abs=0.01)

def test_jesus_ici(registry):
    assert registry.ici_records["jesus_nazareth"].ici == pytest.approx(34.667, abs=0.01)

def test_smith_ici(registry):
    assert registry.ici_records["joseph_smith"].ici == pytest.approx(31.333, abs=0.01)

def test_all_ici_partial_capture(registry):
    assert all(r.ici_level == ICILevel.PARTIAL_CAPTURE
               for r in registry.ici_records.values())

def test_ici_partial_count_is_8(registry):
    assert sum(1 for r in registry.ici_records.values()
               if r.ici_level == ICILevel.PARTIAL_CAPTURE) == 8

def test_no_systemic_ici(registry):
    assert not any(r.ici_level == ICILevel.SYSTEMIC_CAPTURE
                   for r in registry.ici_records.values())


# ── Section 5: NSI scores ─────────────────────────────────────────────────────

def test_mockingbird_nsi_high(registry):
    assert registry.nsi_records["operation_mockingbird"].nsi_level == NSILevel.HIGH_SUPPRESSION

def test_mlk_nsi_high(registry):
    assert registry.nsi_records["mlk_assassination"].nsi_level == NSILevel.HIGH_SUPPRESSION

def test_julius_nsi_moderate(registry):
    assert registry.nsi_records["julius_caesar"].nsi_level == NSILevel.MODERATE_SUPPRESSION

def test_julius_nsi_value(registry):
    assert registry.nsi_records["julius_caesar"].nsi == pytest.approx(37.5, abs=0.01)

def test_high_suppression_count(registry):
    count = sum(1 for r in registry.nsi_records.values()
                if r.nsi_level in (NSILevel.HIGH_SUPPRESSION, NSILevel.TOTAL_SUPPRESSION))
    assert count == 2

def test_no_total_suppression(registry):
    assert not any(r.nsi_level == NSILevel.TOTAL_SUPPRESSION
                   for r in registry.nsi_records.values())

def test_mlk_nsi_value(registry):
    assert registry.nsi_records["mlk_assassination"].nsi == pytest.approx(78.75, abs=0.01)

def test_gracchi_nsi_value(registry):
    assert registry.nsi_records["gracchi_brothers"].nsi == pytest.approx(39.25, abs=0.01)

def test_moderate_nsi_count(registry):
    count = sum(1 for r in registry.nsi_records.values()
                if r.nsi_level == NSILevel.MODERATE_SUPPRESSION)
    assert count == 6


# ── Section 6: DSDS scores ───────────────────────────────────────────────────

def test_mlk_dsds_targeted(registry):
    assert registry.dsds_records["mlk_assassination"].dsds_level == DSDSLevel.TARGETED

def test_jfk_dsds_targeted(registry):
    assert registry.dsds_records["jfk_assassination"].dsds_level == DSDSLevel.TARGETED

def test_julius_dsds_coordinated(registry):
    assert registry.dsds_records["julius_caesar"].dsds_level == DSDSLevel.COORDINATED

def test_targeted_count(registry):
    count = sum(1 for r in registry.dsds_records.values()
                if r.dsds_level in (DSDSLevel.TARGETED, DSDSLevel.WEAPONIZED))
    assert count == 2

def test_coordinated_count(registry):
    count = sum(1 for r in registry.dsds_records.values()
                if r.dsds_level == DSDSLevel.COORDINATED)
    assert count == 6

def test_jfk_dsds_value(registry):
    assert registry.dsds_records["jfk_assassination"].dsds == pytest.approx(78.0, abs=0.01)

def test_mlk_dsds_value(registry):
    assert registry.dsds_records["mlk_assassination"].dsds == pytest.approx(80.0, abs=0.01)

def test_julius_dsds_value(registry):
    assert registry.dsds_records["julius_caesar"].dsds == pytest.approx(40.0, abs=0.01)

def test_no_weaponized_dsds(registry):
    assert not any(r.dsds_level == DSDSLevel.WEAPONIZED
                   for r in registry.dsds_records.values())


# ── Section 7: EACS scores ───────────────────────────────────────────────────

def test_julius_eacs_suspicious(registry):
    assert registry.eacs_records["julius_caesar"].eacs_level == EACSLevel.SUSPICIOUS

def test_julius_eacs_value(registry):
    assert registry.eacs_records["julius_caesar"].eacs == pytest.approx(85.0, abs=0.01)

def test_jesus_eacs_notable(registry):
    assert registry.eacs_records["jesus_nazareth"].eacs_level == EACSLevel.NOTABLE

def test_smith_eacs_notable(registry):
    assert registry.eacs_records["joseph_smith"].eacs_level == EACSLevel.NOTABLE

def test_mockingbird_eacs_notable(registry):
    assert registry.eacs_records["operation_mockingbird"].eacs_level == EACSLevel.NOTABLE

def test_suspicious_eacs_count(registry):
    count = sum(1 for r in registry.eacs_records.values()
                if r.eacs_level in (EACSLevel.SUSPICIOUS, EACSLevel.ANOMALOUS))
    assert count == 5

def test_notable_eacs_count(registry):
    count = sum(1 for r in registry.eacs_records.values()
                if r.eacs_level == EACSLevel.NOTABLE)
    assert count == 3

def test_epstein_eacs(registry):
    assert registry.eacs_records["epstein_network"].eacs == pytest.approx(83.667, abs=0.01)

def test_no_anomalous_eacs(registry):
    assert not any(r.eacs_level == EACSLevel.ANOMALOUS
                   for r in registry.eacs_records.values())


# ── Section 8: FMGS scores ───────────────────────────────────────────────────

def test_julius_fmgs_clear(registry):
    assert registry.fmgs_records["julius_caesar"].fmgs_level == FMGSLevel.CLEAR_TRAIL

def test_julius_fmgs_value(registry):
    assert registry.fmgs_records["julius_caesar"].fmgs == pytest.approx(84.333, abs=0.01)

def test_gracchi_fmgs_clear(registry):
    assert registry.fmgs_records["gracchi_brothers"].fmgs_level == FMGSLevel.CLEAR_TRAIL

def test_gracchi_fmgs_value(registry):
    assert registry.fmgs_records["gracchi_brothers"].fmgs == pytest.approx(75.0, abs=0.01)

def test_jfk_fmgs_partial(registry):
    assert registry.fmgs_records["jfk_assassination"].fmgs_level == FMGSLevel.PARTIAL_TRAIL

def test_clear_trail_count(registry):
    count = sum(1 for r in registry.fmgs_records.values()
                if r.fmgs_level in (FMGSLevel.CLEAR_TRAIL, FMGSLevel.DEFINITIVE_TRAIL))
    assert count == 4

def test_partial_trail_count(registry):
    count = sum(1 for r in registry.fmgs_records.values()
                if r.fmgs_level == FMGSLevel.PARTIAL_TRAIL)
    assert count == 4

def test_epstein_fmgs(registry):
    assert registry.fmgs_records["epstein_network"].fmgs == pytest.approx(81.667, abs=0.01)

def test_no_definitive_trail(registry):
    assert not any(r.fmgs_level == FMGSLevel.DEFINITIVE_TRAIL
                   for r in registry.fmgs_records.values())


# ── Section 9: Validation scores ─────────────────────────────────────────────

def test_julius_validation_verified(registry):
    assert registry.validation_records["julius_caesar"].validation_level == ValidationLevel.VERIFIED

def test_julius_validation_value(registry):
    assert registry.validation_records["julius_caesar"].validation_score == pytest.approx(92.0, abs=0.01)

def test_gracchi_validation_corroborated(registry):
    assert registry.validation_records["gracchi_brothers"].validation_level == ValidationLevel.CORROBORATED

def test_mockingbird_validation_corroborated(registry):
    assert registry.validation_records["operation_mockingbird"].validation_level == ValidationLevel.CORROBORATED

def test_epstein_validation_corroborated(registry):
    assert registry.validation_records["epstein_network"].validation_level == ValidationLevel.CORROBORATED

def test_jfk_validation_partial(registry):
    assert registry.validation_records["jfk_assassination"].validation_level == ValidationLevel.PARTIAL

def test_verified_count(registry):
    assert sum(1 for r in registry.validation_records.values()
               if r.validation_level == ValidationLevel.VERIFIED) == 1

def test_corroborated_count(registry):
    assert sum(1 for r in registry.validation_records.values()
               if r.validation_level == ValidationLevel.CORROBORATED) == 3

def test_partial_validation_count(registry):
    assert sum(1 for r in registry.validation_records.values()
               if r.validation_level == ValidationLevel.PARTIAL) == 4


# ── Section 10: FCIR composite scores ────────────────────────────────────────

def test_julius_fcir(registry):
    assert registry.fcir_records["julius_caesar"].fcir == pytest.approx(67.92, abs=0.1)

def test_julius_fcir_plausible(registry):
    assert registry.fcir_records["julius_caesar"].fcir_level == FCIRLevel.PLAUSIBLE

def test_mockingbird_fcir(registry):
    assert registry.fcir_records["operation_mockingbird"].fcir == pytest.approx(64.54, abs=0.1)

def test_jesus_fcir_implausible(registry):
    assert registry.fcir_records["jesus_nazareth"].fcir_level == FCIRLevel.IMPLAUSIBLE

def test_smith_fcir_implausible(registry):
    assert registry.fcir_records["joseph_smith"].fcir_level == FCIRLevel.IMPLAUSIBLE

def test_implausible_count(registry):
    assert sum(1 for r in registry.fcir_records.values()
               if r.fcir_level == FCIRLevel.IMPLAUSIBLE) == 2

def test_plausible_count(registry):
    assert sum(1 for r in registry.fcir_records.values()
               if r.fcir_level == FCIRLevel.PLAUSIBLE) == 6

def test_no_confirmed_pattern(registry):
    assert not any(r.fcir_level == FCIRLevel.CONFIRMED_PATTERN
                   for r in registry.fcir_records.values())

def test_mlk_fcir(registry):
    assert registry.fcir_records["mlk_assassination"].fcir == pytest.approx(45.96, abs=0.1)


# ── Section 11: Engine rankings ───────────────────────────────────────────────

def test_cps_rank_first(engine):
    assert engine.rank_by_cps()[0][0] == "julius_caesar"

def test_cps_rank_last(engine):
    assert engine.rank_by_cps()[-1][0] == "jesus_nazareth"

def test_fcir_rank_first(engine):
    assert engine.rank_by_fcir()[0][0] == "julius_caesar"

def test_fcir_rank_second(engine):
    assert engine.rank_by_fcir()[1][0] == "operation_mockingbird"

def test_fcir_rank_last(engine):
    assert engine.rank_by_fcir()[-1][0] == "jesus_nazareth"

def test_nsi_rank_first(engine):
    # mockingbird highest NSI (83.25) or mlk (78.75)
    assert engine.rank_by_nsi()[0][0] == "operation_mockingbird"

def test_fmgs_rank_first(engine):
    assert engine.rank_by_fmgs()[0][0] == "julius_caesar"

def test_rankings_length(engine):
    assert len(engine.rank_by_cps()) == 8


# ── Section 12: Engine filters ───────────────────────────────────────────────

def test_probable_cases_count(engine):
    assert len(engine.probable_cases()) == 3

def test_julius_in_probable(engine):
    assert "julius_caesar" in engine.probable_cases()

def test_high_suppression_count(engine):
    assert len(engine.high_suppression_cases()) == 2

def test_mlk_in_high_suppression(engine):
    assert "mlk_assassination" in engine.high_suppression_cases()

def test_clear_trail_count(engine):
    assert len(engine.clear_financial_trail_cases()) == 4

def test_anomalous_eacs_count(engine):
    assert len(engine.anomalous_cases()) == 5

def test_verified_count_engine(engine):
    assert len(engine.verified_cases()) == 1
    assert engine.verified_cases()[0] == "julius_caesar"

def test_implausible_count_engine(engine):
    assert len(engine.implausible_cases()) == 2

def test_targeted_disinfo_count(engine):
    assert len(engine.targeted_disinfo_cases()) == 2

def test_high_confidence_count(engine):
    assert len(engine.high_confidence_cases()) == 3


# ── Section 13: validate_all ──────────────────────────────────────────────────

def test_validate_all_keys(engine):
    result = engine.validate_all()
    assert set(result.keys()) == {"cps", "ici", "nsi", "dsds", "eacs", "fmgs", "validation", "fcir"}

def test_validate_all_ici_all_partial(engine):
    assert engine.validate_all()["ici"].get("PARTIAL_CAPTURE") == 8

def test_validate_all_fcir_distribution(engine):
    dist = engine.validate_all()["fcir"]
    assert dist.get("IMPLAUSIBLE") == 2
    assert dist.get("PLAUSIBLE") == 6


# ── Section 14: Report ────────────────────────────────────────────────────────

def test_report_module(engine):
    assert engine.generate_cndfis_report()["module"] == "CNDFIS"

def test_report_stack_position(engine):
    assert engine.generate_cndfis_report()["stack_position"] == 21

def test_report_total_cases(engine):
    assert engine.generate_cndfis_report()["total_cases"] == 8

def test_report_top_fcir_case(engine):
    assert engine.generate_cndfis_report()["top_fcir_case"] == "julius_caesar"

def test_report_has_probable_cases(engine):
    assert len(engine.generate_cndfis_report()["probable_cases"]) == 3

def test_report_has_rankings(engine):
    report = engine.generate_cndfis_report()
    assert "by_fcir" in report["rankings"]


# ── Section 15: Veritaxis entry ───────────────────────────────────────────────

def test_veritaxis_position_21(engine):
    assert engine.veritaxis_entry()["stack_position"] == 21

def test_veritaxis_final_output(engine):
    assert engine.veritaxis_entry()["final_output"] == "Global Forensic Intelligence Engine (GFIE)"

def test_veritaxis_algorithms_count(engine):
    assert len(engine.veritaxis_entry()["algorithms"]) == 7

def test_veritaxis_agent_count(engine):
    assert len(engine.veritaxis_entry()["agents"]) == 8

def test_veritaxis_layer(engine):
    assert engine.veritaxis_entry()["layer"] == "layer_2_intelligence"


# ── Section 16: Facade (CNDFISSystem) ────────────────────────────────────────

def test_facade_load(system):
    assert system is not None

def test_facade_report_module(system):
    assert system.report()["module"] == "CNDFIS"

def test_facade_veritaxis_position(system):
    assert system.veritaxis_entry()["stack_position"] == 21

def test_facade_agents_count(system):
    assert len(system.agents()) == 8

def test_facade_run_agents_keys(system):
    result = system.run_agents()
    assert "claim_ingest" in result
    assert "red_team" in result

def test_facade_by_archetype_political(system):
    cases = system.by_archetype(ConspiracyArchetype.POLITICAL_ASSASSINATION)
    assert len(cases) >= 1

def test_facade_registry_cases(system):
    assert len(system.registry.cases) == 8

def test_facade_run_agents_all_keys(system):
    result = system.run_agents()
    expected = {"claim_ingest", "entity_graph", "evidence", "money_trail",
                "suppression", "anomaly", "probability", "red_team"}
    assert expected == set(result.keys())


# ── Section 17: Agent outputs ─────────────────────────────────────────────────

def test_claim_ingest_agent(registry):
    agent = ClaimIngestAgent(registry)
    result = agent.run()
    assert result["total_cases"] == 8
    assert len(result["hypotheses"]) == 8

def test_evidence_agent_probable_count(registry):
    agent = EvidenceAgent(registry)
    result = agent.run()
    assert result["probable_count"] == 3

def test_money_trail_clear_count(registry):
    agent = MoneyTrailAgent(registry)
    result = agent.run()
    assert result["clear_trail_count"] == 4

def test_suppression_agent_high_count(registry):
    agent = SuppressionAgent(registry)
    result = agent.run()
    assert len(result["high_suppression_cases"]) == 2

def test_anomaly_agent_suspicious_count(registry):
    agent = AnomalyAgent(registry)
    result = agent.run()
    assert result["anomalous_count"] == 5

def test_probability_agent_apex(registry):
    agent = ProbabilityAgent(registry)
    result = agent.run()
    assert result["apex_case"] == "julius_caesar"
    assert result["plausible_count"] == 6

def test_red_team_robust_count(registry):
    agent = RedTeamAgent(registry)
    result = agent.run()
    assert result["falsification_resistant_count"] == 5
    assert result["not_robust_count"] == 3

def test_entity_graph_agent(registry):
    agent = EntityGraphAgent(registry)
    result = agent.run()
    assert result["total_actors"] >= 8


# ── Section 18: FCIRRecord direct ─────────────────────────────────────────────

def test_fcir_record_formula():
    rec = FCIRRecord(cps=100, fmgs=100, nsi=100, dsds=100, eacs=100, validation_score=100)
    assert rec.fcir == pytest.approx(100.0, abs=0.01)

def test_fcir_record_zero_validation():
    rec = FCIRRecord(cps=100, fmgs=100, nsi=100, dsds=100, eacs=100, validation_score=0)
    assert rec.fcir == pytest.approx(0.0, abs=0.01)

def test_fcir_record_cps_dominant():
    # CPS weight 0.35 is largest; set others to 0, validation=100
    rec = FCIRRecord(cps=100, fmgs=0, nsi=0, dsds=0, eacs=0, validation_score=100)
    assert rec.fcir == pytest.approx(35.0, abs=0.01)
