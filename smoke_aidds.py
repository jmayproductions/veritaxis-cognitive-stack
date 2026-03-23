"""
smoke_aidds.py — AIDDS module smoke tests (stack position 24).

Pre-computed values:
  kremlin_media_op:       DPS=66.0   FFLI=67.5  NPS=85.25  MVS=62.5  ACI=77.25  threat=71.7
  gulf_war_incubator:     DPS=69.0   FFLI=85.0  NPS=65.75  MVS=72.5  ACI=83.0   threat=75.05
  sock_puppet_network:    DPS=55.0   FFLI=42.5  NPS=78.0   MVS=52.5  ACI=57.25  threat=57.05
  financial_pump_dump:    DPS=60.0   FFLI=32.5  NPS=57.0   MVS=62.5  ACI=53.0   threat=53.0
  intel_strategic_leak:   DPS=63.0   FFLI=62.5  NPS=41.75  MVS=77.5  ACI=86.25  threat=66.2
  info_blackout_op:       DPS=22.0   FFLI=20.0  NPS=28.0   MVS=82.5  ACI=48.0   threat=40.1
  religious_psy_op:       DPS=48.0   FFLI=52.5  NPS=63.0   MVS=57.5  ACI=67.25  threat=57.65
  grassroots_astroturf:   DPS=42.0   FFLI=27.5  NPS=72.0   MVS=42.5  ACI=38.0   threat=44.4
  system_threat_avg ≈ 58.144
"""
import pytest

from layer_2_intelligence.aidds import AIDDSSystem
from layer_2_intelligence.aidds.data_loader import build_registry
from layer_2_intelligence.aidds.models import (
    ACILevel, AdversarialDomain, AIDDSRegistry,
    DeceptionArchetype, DPSLevel, FFLILevel, MVSLevel, NPSLevel,
    TeamSide, ThreatLevel, ThreatScoreRecord,
    _aci_level, _dps_level, _ffli_level, _mvs_level, _nps_level, _threat_level,
)
from layer_2_intelligence.aidds.scoring_engine import AIDDSEngine


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def reg() -> AIDDSRegistry:
    return build_registry()


@pytest.fixture(scope="module")
def engine(reg: AIDDSRegistry) -> AIDDSEngine:
    return AIDDSEngine(reg)


@pytest.fixture(scope="module")
def system() -> AIDDSSystem:
    return AIDDSSystem().load()


# ═════════════════════════════════════════════════════════════════════════════
# 1. IMPORT / LOAD
# ═════════════════════════════════════════════════════════════════════════════

def test_import_aidds_system():
    from layer_2_intelligence.aidds import AIDDSSystem  # noqa: F401

def test_import_models():
    from layer_2_intelligence.aidds.models import DPSLevel, ThreatScoreRecord  # noqa: F401

def test_import_data_loader():
    from layer_2_intelligence.aidds.data_loader import build_registry  # noqa: F401

def test_import_scoring_engine():
    from layer_2_intelligence.aidds.scoring_engine import AIDDSEngine  # noqa: F401

def test_import_agents():
    from layer_2_intelligence.aidds.agents import DeceptionAgent, IntegrityAgent  # noqa: F401

def test_registry_has_8_operations(reg):
    assert len(reg) == 8

def test_system_loads(system):
    assert system is not None


# ═════════════════════════════════════════════════════════════════════════════
# 2. DPSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_dps_0():    assert _dps_level(0)   == DPSLevel.ORGANIC
def test_dps_25():   assert _dps_level(25)  == DPSLevel.ORGANIC
def test_dps_26():   assert _dps_level(26)  == DPSLevel.LOW_DECEPTION
def test_dps_50():   assert _dps_level(50)  == DPSLevel.LOW_DECEPTION
def test_dps_51():   assert _dps_level(51)  == DPSLevel.SUSPECTED
def test_dps_74():   assert _dps_level(74)  == DPSLevel.SUSPECTED
def test_dps_75():   assert _dps_level(75)  == DPSLevel.LIKELY_DECEPTIVE
def test_dps_89():   assert _dps_level(89)  == DPSLevel.LIKELY_DECEPTIVE
def test_dps_90():   assert _dps_level(90)  == DPSLevel.CONFIRMED_DECEPTIVE
def test_dps_100():  assert _dps_level(100) == DPSLevel.CONFIRMED_DECEPTIVE


# ═════════════════════════════════════════════════════════════════════════════
# 3. FFLILevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_ffli_0():    assert _ffli_level(0)   == FFLILevel.NO_INDICATOR
def test_ffli_25():   assert _ffli_level(25)  == FFLILevel.NO_INDICATOR
def test_ffli_26():   assert _ffli_level(26)  == FFLILevel.WEAK
def test_ffli_50():   assert _ffli_level(50)  == FFLILevel.WEAK
def test_ffli_51():   assert _ffli_level(51)  == FFLILevel.MODERATE
def test_ffli_74():   assert _ffli_level(74)  == FFLILevel.MODERATE
def test_ffli_75():   assert _ffli_level(75)  == FFLILevel.STRONG
def test_ffli_89():   assert _ffli_level(89)  == FFLILevel.STRONG
def test_ffli_90():   assert _ffli_level(90)  == FFLILevel.DEFINITIVE
def test_ffli_100():  assert _ffli_level(100) == FFLILevel.DEFINITIVE


# ═════════════════════════════════════════════════════════════════════════════
# 4. NPSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_nps_0():    assert _nps_level(0)   == NPSLevel.CLEAN
def test_nps_25():   assert _nps_level(25)  == NPSLevel.CLEAN
def test_nps_26():   assert _nps_level(26)  == NPSLevel.LOW_POISONING
def test_nps_50():   assert _nps_level(50)  == NPSLevel.LOW_POISONING
def test_nps_51():   assert _nps_level(51)  == NPSLevel.MODERATE_POISONING
def test_nps_74():   assert _nps_level(74)  == NPSLevel.MODERATE_POISONING
def test_nps_75():   assert _nps_level(75)  == NPSLevel.HIGH_POISONING
def test_nps_89():   assert _nps_level(89)  == NPSLevel.HIGH_POISONING
def test_nps_90():   assert _nps_level(90)  == NPSLevel.SATURATED
def test_nps_100():  assert _nps_level(100) == NPSLevel.SATURATED


# ═════════════════════════════════════════════════════════════════════════════
# 5. MVSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_mvs_0():    assert _mvs_level(0)   == MVSLevel.MINIMAL
def test_mvs_25():   assert _mvs_level(25)  == MVSLevel.MINIMAL
def test_mvs_26():   assert _mvs_level(26)  == MVSLevel.LOW
def test_mvs_50():   assert _mvs_level(50)  == MVSLevel.LOW
def test_mvs_51():   assert _mvs_level(51)  == MVSLevel.MODERATE
def test_mvs_74():   assert _mvs_level(74)  == MVSLevel.MODERATE
def test_mvs_75():   assert _mvs_level(75)  == MVSLevel.HIGH
def test_mvs_89():   assert _mvs_level(89)  == MVSLevel.HIGH
def test_mvs_90():   assert _mvs_level(90)  == MVSLevel.CRITICAL
def test_mvs_100():  assert _mvs_level(100) == MVSLevel.CRITICAL


# ═════════════════════════════════════════════════════════════════════════════
# 6. ACILevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_aci_0():    assert _aci_level(0)   == ACILevel.PRIMITIVE
def test_aci_25():   assert _aci_level(25)  == ACILevel.PRIMITIVE
def test_aci_26():   assert _aci_level(26)  == ACILevel.LOW_COMPLEXITY
def test_aci_50():   assert _aci_level(50)  == ACILevel.LOW_COMPLEXITY
def test_aci_51():   assert _aci_level(51)  == ACILevel.MODERATE_COMPLEXITY
def test_aci_74():   assert _aci_level(74)  == ACILevel.MODERATE_COMPLEXITY
def test_aci_75():   assert _aci_level(75)  == ACILevel.ADVANCED
def test_aci_89():   assert _aci_level(89)  == ACILevel.ADVANCED
def test_aci_90():   assert _aci_level(90)  == ACILevel.SOPHISTICATED
def test_aci_100():  assert _aci_level(100) == ACILevel.SOPHISTICATED


# ═════════════════════════════════════════════════════════════════════════════
# 7. ThreatLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_threat_0():    assert _threat_level(0)   == ThreatLevel.NEGLIGIBLE
def test_threat_25():   assert _threat_level(25)  == ThreatLevel.NEGLIGIBLE
def test_threat_26():   assert _threat_level(26)  == ThreatLevel.LOW
def test_threat_50():   assert _threat_level(50)  == ThreatLevel.LOW
def test_threat_51():   assert _threat_level(51)  == ThreatLevel.MODERATE
def test_threat_74():   assert _threat_level(74)  == ThreatLevel.MODERATE
def test_threat_75():   assert _threat_level(75)  == ThreatLevel.HIGH
def test_threat_89():   assert _threat_level(89)  == ThreatLevel.HIGH
def test_threat_90():   assert _threat_level(90)  == ThreatLevel.CRITICAL
def test_threat_100():  assert _threat_level(100) == ThreatLevel.CRITICAL


# ═════════════════════════════════════════════════════════════════════════════
# 8. DPS SCORES — per operation
# ═════════════════════════════════════════════════════════════════════════════

def test_dps_kremlin(reg):
    r = reg.dps_records["kremlin_media_op"]
    assert r.dps == pytest.approx(66.0)
    assert r.dps_level == DPSLevel.SUSPECTED

def test_dps_gulf_war(reg):
    r = reg.dps_records["gulf_war_incubator"]
    assert r.dps == pytest.approx(69.0)
    assert r.dps_level == DPSLevel.SUSPECTED

def test_dps_sock_puppet(reg):
    r = reg.dps_records["sock_puppet_network"]
    assert r.dps == pytest.approx(55.0)
    assert r.dps_level == DPSLevel.SUSPECTED

def test_dps_financial(reg):
    r = reg.dps_records["financial_pump_dump"]
    assert r.dps == pytest.approx(60.0)
    assert r.dps_level == DPSLevel.SUSPECTED

def test_dps_intel_leak(reg):
    r = reg.dps_records["intel_strategic_leak"]
    assert r.dps == pytest.approx(63.0)
    assert r.dps_level == DPSLevel.SUSPECTED

def test_dps_blackout(reg):
    r = reg.dps_records["info_blackout_op"]
    assert r.dps == pytest.approx(22.0)
    assert r.dps_level == DPSLevel.ORGANIC

def test_dps_religious(reg):
    r = reg.dps_records["religious_psy_op"]
    assert r.dps == pytest.approx(48.0)
    assert r.dps_level == DPSLevel.LOW_DECEPTION

def test_dps_astroturf(reg):
    r = reg.dps_records["grassroots_astroturf"]
    assert r.dps == pytest.approx(42.0)
    assert r.dps_level == DPSLevel.LOW_DECEPTION


# ═════════════════════════════════════════════════════════════════════════════
# 9. FFLI SCORES — per operation
# ═════════════════════════════════════════════════════════════════════════════

def test_ffli_kremlin(reg):
    r = reg.ffli_records["kremlin_media_op"]
    assert r.ffli == pytest.approx(67.5)
    assert r.ffli_level == FFLILevel.MODERATE

def test_ffli_gulf_war(reg):
    r = reg.ffli_records["gulf_war_incubator"]
    assert r.ffli == pytest.approx(85.0)
    assert r.ffli_level == FFLILevel.STRONG

def test_ffli_blackout(reg):
    r = reg.ffli_records["info_blackout_op"]
    assert r.ffli == pytest.approx(20.0)
    assert r.ffli_level == FFLILevel.NO_INDICATOR

def test_ffli_astroturf(reg):
    r = reg.ffli_records["grassroots_astroturf"]
    assert r.ffli == pytest.approx(27.5)
    assert r.ffli_level == FFLILevel.WEAK


# ═════════════════════════════════════════════════════════════════════════════
# 10. NPS SCORES — per operation
# ═════════════════════════════════════════════════════════════════════════════

def test_nps_kremlin(reg):
    r = reg.nps_records["kremlin_media_op"]
    assert r.nps == pytest.approx(85.25)
    assert r.nps_level == NPSLevel.HIGH_POISONING

def test_nps_gulf_war(reg):
    r = reg.nps_records["gulf_war_incubator"]
    assert r.nps == pytest.approx(65.75)
    assert r.nps_level == NPSLevel.MODERATE_POISONING

def test_nps_sock_puppet(reg):
    r = reg.nps_records["sock_puppet_network"]
    assert r.nps == pytest.approx(78.0)
    assert r.nps_level == NPSLevel.HIGH_POISONING

def test_nps_intel_leak(reg):
    r = reg.nps_records["intel_strategic_leak"]
    assert r.nps == pytest.approx(41.75)
    assert r.nps_level == NPSLevel.LOW_POISONING

def test_nps_blackout(reg):
    r = reg.nps_records["info_blackout_op"]
    assert r.nps == pytest.approx(28.0)
    assert r.nps_level == NPSLevel.LOW_POISONING


# ═════════════════════════════════════════════════════════════════════════════
# 11. MVS SCORES — per operation
# ═════════════════════════════════════════════════════════════════════════════

def test_mvs_kremlin(reg):
    r = reg.mvs_records["kremlin_media_op"]
    assert r.mvs == pytest.approx(62.5)
    assert r.mvs_level == MVSLevel.MODERATE

def test_mvs_blackout(reg):
    r = reg.mvs_records["info_blackout_op"]
    assert r.mvs == pytest.approx(82.5)
    assert r.mvs_level == MVSLevel.HIGH

def test_mvs_intel_leak(reg):
    r = reg.mvs_records["intel_strategic_leak"]
    assert r.mvs == pytest.approx(77.5)
    assert r.mvs_level == MVSLevel.HIGH

def test_mvs_astroturf(reg):
    r = reg.mvs_records["grassroots_astroturf"]
    assert r.mvs == pytest.approx(42.5)
    assert r.mvs_level == MVSLevel.LOW


# ═════════════════════════════════════════════════════════════════════════════
# 12. ACI SCORES — per operation
# ═════════════════════════════════════════════════════════════════════════════

def test_aci_kremlin(reg):
    r = reg.aci_records["kremlin_media_op"]
    assert r.aci == pytest.approx(77.25)
    assert r.aci_level == ACILevel.ADVANCED

def test_aci_gulf_war(reg):
    r = reg.aci_records["gulf_war_incubator"]
    assert r.aci == pytest.approx(83.0)
    assert r.aci_level == ACILevel.ADVANCED

def test_aci_intel_leak(reg):
    r = reg.aci_records["intel_strategic_leak"]
    assert r.aci == pytest.approx(86.25)
    assert r.aci_level == ACILevel.ADVANCED

def test_aci_astroturf(reg):
    r = reg.aci_records["grassroots_astroturf"]
    assert r.aci == pytest.approx(38.0)
    assert r.aci_level == ACILevel.LOW_COMPLEXITY

def test_aci_blackout(reg):
    r = reg.aci_records["info_blackout_op"]
    assert r.aci == pytest.approx(48.0)
    assert r.aci_level == ACILevel.LOW_COMPLEXITY


# ═════════════════════════════════════════════════════════════════════════════
# 13. THREAT SCORES — per operation
# ═════════════════════════════════════════════════════════════════════════════

def test_threat_kremlin(reg):
    r = reg.threat_records["kremlin_media_op"]
    assert r.threat_score == pytest.approx(71.7)
    assert r.threat_level == ThreatLevel.MODERATE

def test_threat_gulf_war(reg):
    r = reg.threat_records["gulf_war_incubator"]
    assert r.threat_score == pytest.approx(75.05)
    assert r.threat_level == ThreatLevel.HIGH

def test_threat_sock_puppet(reg):
    r = reg.threat_records["sock_puppet_network"]
    assert r.threat_score == pytest.approx(57.05)
    assert r.threat_level == ThreatLevel.MODERATE

def test_threat_financial(reg):
    r = reg.threat_records["financial_pump_dump"]
    assert r.threat_score == pytest.approx(53.0)
    assert r.threat_level == ThreatLevel.MODERATE

def test_threat_intel_leak(reg):
    r = reg.threat_records["intel_strategic_leak"]
    assert r.threat_score == pytest.approx(66.2)
    assert r.threat_level == ThreatLevel.MODERATE

def test_threat_blackout(reg):
    r = reg.threat_records["info_blackout_op"]
    assert r.threat_score == pytest.approx(40.1)
    assert r.threat_level == ThreatLevel.LOW

def test_threat_religious(reg):
    r = reg.threat_records["religious_psy_op"]
    assert r.threat_score == pytest.approx(57.65)
    assert r.threat_level == ThreatLevel.MODERATE

def test_threat_astroturf(reg):
    r = reg.threat_records["grassroots_astroturf"]
    assert r.threat_score == pytest.approx(44.4)
    assert r.threat_level == ThreatLevel.LOW


# ═════════════════════════════════════════════════════════════════════════════
# 14. RANKINGS
# ═════════════════════════════════════════════════════════════════════════════

def test_rank_by_dps_top(engine):
    ranked = engine.rank_by_dps()
    assert ranked[0] == "gulf_war_incubator"   # 69.0
    assert ranked[1] == "kremlin_media_op"     # 66.0

def test_rank_by_dps_bottom(engine):
    ranked = engine.rank_by_dps()
    assert ranked[-1] == "info_blackout_op"    # 22.0

def test_rank_by_ffli_top(engine):
    ranked = engine.rank_by_ffli()
    assert ranked[0] == "gulf_war_incubator"   # 85.0

def test_rank_by_nps_top(engine):
    ranked = engine.rank_by_nps()
    assert ranked[0] == "kremlin_media_op"     # 85.25
    assert ranked[1] == "sock_puppet_network"  # 78.0

def test_rank_by_mvs_top(engine):
    ranked = engine.rank_by_mvs()
    assert ranked[0] == "info_blackout_op"     # 82.5
    assert ranked[1] == "intel_strategic_leak" # 77.5

def test_rank_by_aci_top(engine):
    ranked = engine.rank_by_aci()
    assert ranked[0] == "intel_strategic_leak" # 86.25
    assert ranked[1] == "gulf_war_incubator"   # 83.0

def test_rank_by_threat_top(engine):
    ranked = engine.rank_by_threat()
    assert ranked[0] == "gulf_war_incubator"   # 75.05
    assert ranked[1] == "kremlin_media_op"     # 71.7

def test_rank_by_threat_bottom(engine):
    ranked = engine.rank_by_threat()
    assert ranked[-1] == "info_blackout_op"    # 40.1


# ═════════════════════════════════════════════════════════════════════════════
# 15. FILTERS
# ═════════════════════════════════════════════════════════════════════════════

def test_high_dps_count(engine):
    ops = engine.high_dps_operations()
    assert len(ops) == 5  # kremlin, gulf_war, sock_puppet, financial, intel_leak

def test_organic_dps(engine):
    ops = engine.organic_dps_operations()
    assert ops == ["info_blackout_op"]

def test_confirmed_deceptive_empty(engine):
    ops = engine.confirmed_deceptive_operations()
    assert len(ops) == 0   # max DPS in dataset is 69 — none reach 90+

def test_advanced_aci(engine):
    ops = set(engine.advanced_aci_operations())
    assert "kremlin_media_op" in ops      # 77.25 ADVANCED
    assert "gulf_war_incubator" in ops    # 83.0 ADVANCED
    assert "intel_strategic_leak" in ops  # 86.25 ADVANCED
    assert len(ops) == 3

def test_high_threat_ops(engine):
    ops = engine.high_threat_operations()
    assert ops == ["gulf_war_incubator"]  # only 75.05 >= 75

def test_low_threat_ops(engine):
    ops = set(engine.low_threat_operations())
    assert "info_blackout_op" in ops      # 40.1
    assert "grassroots_astroturf" in ops  # 44.4
    assert len(ops) == 2

def test_by_archetype_false_flag(engine):
    ops = engine.by_archetype(DeceptionArchetype.FALSE_FLAG)
    assert ops == ["gulf_war_incubator"]

def test_by_archetype_controlled_opposition(engine):
    ops = set(engine.by_archetype(DeceptionArchetype.CONTROLLED_OPPOSITION))
    assert ops == {"sock_puppet_network", "grassroots_astroturf"}

def test_by_domain_media(engine):
    ops = set(engine.by_domain(AdversarialDomain.MEDIA))
    assert ops == {"kremlin_media_op", "sock_puppet_network"}

def test_by_domain_state(engine):
    ops = set(engine.by_domain(AdversarialDomain.STATE))
    assert ops == {"gulf_war_incubator", "info_blackout_op"}

def test_high_narrative_poisoning(engine):
    ops = set(engine.high_narrative_poisoning())
    assert "kremlin_media_op" in ops      # 85.25
    assert "sock_puppet_network" in ops   # 78.0
    assert len(ops) == 2

def test_strong_false_flags(engine):
    ops = engine.strong_false_flags()
    assert "gulf_war_incubator" in ops    # FFLI=85.0 STRONG


# ═════════════════════════════════════════════════════════════════════════════
# 16. VALIDATE_ALL — level distribution
# ═════════════════════════════════════════════════════════════════════════════

def test_validate_dps_dist(engine):
    dist = engine.validate_all()["dps"]
    assert dist["organic"]      == 1   # info_blackout_op
    assert dist["low_deception"] == 2  # religious, astroturf
    assert dist["suspected"]    == 5   # kremlin, gulf_war, sock_puppet, financial, intel_leak
    assert dist["likely_deceptive"] == 0
    assert dist["confirmed_deceptive"] == 0

def test_validate_ffli_dist(engine):
    dist = engine.validate_all()["ffli"]
    assert dist["no_indicator"] == 1   # info_blackout_op (20.0)
    assert dist["weak"]         == 3   # sock_puppet (42.5), financial (32.5), astroturf (27.5)
    assert dist["moderate"]     == 3   # kremlin (67.5), intel_leak (62.5), religious (52.5)
    assert dist["strong"]       == 1   # gulf_war (85.0)
    assert dist["definitive"]   == 0

def test_validate_threat_dist(engine):
    dist = engine.validate_all()["threat"]
    assert dist["negligible"] == 0
    assert dist["low"]        == 2    # blackout, astroturf
    assert dist["moderate"]   == 5    # kremlin, sock_puppet, financial, intel_leak, religious
    assert dist["high"]       == 1    # gulf_war
    assert dist["critical"]   == 0


# ═════════════════════════════════════════════════════════════════════════════
# 17. REPORT
# ═════════════════════════════════════════════════════════════════════════════

def test_report_keys(engine):
    r = engine.generate_aidds_report()
    assert "system_threat_score" in r
    assert "total_operations"    in r
    assert "highest_threat_operations" in r
    assert "validation"          in r

def test_report_total(engine):
    assert engine.generate_aidds_report()["total_operations"] == 8

def test_report_top_threat(engine):
    r = engine.generate_aidds_report()
    assert r["highest_threat_operations"][0] == "gulf_war_incubator"

def test_report_system_threat_score(engine):
    r = engine.generate_aidds_report()
    assert r["system_threat_score"] == pytest.approx(58.144, abs=0.05)

def test_report_high_dps_count(engine):
    r = engine.generate_aidds_report()
    assert len(r["high_dps"]) == 5

def test_report_high_np_count(engine):
    r = engine.generate_aidds_report()
    assert len(r["high_narrative_poisoning"]) == 2


# ═════════════════════════════════════════════════════════════════════════════
# 18. VERITAXIS ENTRY
# ═════════════════════════════════════════════════════════════════════════════

def test_veritaxis_module(engine):
    assert engine.veritaxis_entry()["module"] == "AIDDS"

def test_veritaxis_stack_position(engine):
    assert engine.veritaxis_entry()["stack_position"] == 24

def test_veritaxis_final_output(engine):
    assert engine.veritaxis_entry()["final_output"] == "Adversarial Truth Intelligence Engine (ATIE)"

def test_veritaxis_algorithms(engine):
    algos = set(engine.veritaxis_entry()["algorithms"])
    assert algos == {"DPS_adv", "FFLI", "NPS_adv", "MVS", "ACI", "ThreatScore"}

def test_veritaxis_team_sides(engine):
    sides = engine.veritaxis_entry()["team_sides"]
    assert "red" in sides
    assert "blue" in sides


# ═════════════════════════════════════════════════════════════════════════════
# 19. FACADE — AIDDSSystem
# ═════════════════════════════════════════════════════════════════════════════

def test_facade_report_is_dict(system):
    assert isinstance(system.report(), dict)

def test_facade_system_threat_score(system):
    assert system.system_threat_score() == pytest.approx(58.144, abs=0.05)

def test_facade_veritaxis(system):
    v = system.veritaxis_entry()
    assert v["stack_position"] == 24
    assert v["final_output"] == "Adversarial Truth Intelligence Engine (ATIE)"

def test_facade_agents_keys(system):
    a = system.agents()
    assert set(a.keys()) == {
        "deception", "misdirection", "narrative_attack",
        "detection", "defense", "integrity",
    }

def test_facade_by_domain_intelligence(system):
    ops = system.by_domain(AdversarialDomain.INTELLIGENCE)
    assert ops == ["intel_strategic_leak"]

def test_facade_by_archetype_strategic_leak(system):
    ops = system.by_archetype(DeceptionArchetype.STRATEGIC_LEAK)
    assert ops == ["intel_strategic_leak"]

def test_facade_run_agents_keys(system):
    results = system.run_agents()
    assert set(results.keys()) == {
        "deception", "misdirection", "narrative_attack",
        "detection", "defense", "integrity",
    }

def test_facade_not_loaded_raises():
    s = AIDDSSystem()
    with pytest.raises(RuntimeError):
        s.report()


# ═════════════════════════════════════════════════════════════════════════════
# 20. AGENTS — individual runs
# ═════════════════════════════════════════════════════════════════════════════

def test_deception_agent_total(system):
    r = system.agents()["deception"].run()
    assert r["total_ops"] == 8
    assert r["side"] == TeamSide.RED.value

def test_deception_agent_high_dps(system):
    r = system.agents()["deception"].run()
    assert r["high_dps_count"] == 5

def test_misdirection_agent_top(system):
    r = system.agents()["misdirection"].run()
    assert r["ranked_by_mvs"][0] == "info_blackout_op"

def test_misdirection_agent_high_mvs(system):
    r = system.agents()["misdirection"].run()
    # info_blackout(82.5 HIGH), intel_leak(77.5 HIGH), gulf_war(72.5 MODERATE)
    assert "info_blackout_op" in r["high_mvs_ops"]
    assert "intel_strategic_leak" in r["high_mvs_ops"]

def test_narrative_attack_agent(system):
    r = system.agents()["narrative_attack"].run()
    assert r["ranked_by_nps"][0] == "kremlin_media_op"
    assert len(r["poisoned_ops"]) == 2

def test_detection_agent_flagged(system):
    r = system.agents()["detection"].run()
    assert r["flagged_count"] >= 4

def test_defense_agent_response(system):
    r = system.agents()["defense"].run()
    assert r["response_count"] == 1   # only gulf_war at HIGH
    assert r["priority_ops"][0]["op_id"] == "gulf_war_incubator"

def test_integrity_agent(system):
    r = system.agents()["integrity"].run()
    assert "info_blackout_op" in r["clean_ops"]
    assert len(r["suspected_ops"]) >= 3
    assert r["side"] == TeamSide.BLUE.value


# ═════════════════════════════════════════════════════════════════════════════
# 21. ThreatScoreRecord — direct construction
# ═════════════════════════════════════════════════════════════════════════════

def test_threat_record_mean():
    t = ThreatScoreRecord(op_id="x", dps=50.0, ffli=50.0, nps=50.0, mvs=50.0, aci=50.0)
    assert t.threat_score == pytest.approx(50.0)
    assert t.threat_level == ThreatLevel.LOW

def test_threat_record_high():
    t = ThreatScoreRecord(op_id="x", dps=80.0, ffli=80.0, nps=80.0, mvs=80.0, aci=80.0)
    assert t.threat_score == pytest.approx(80.0)
    assert t.threat_level == ThreatLevel.HIGH

def test_threat_record_negligible():
    t = ThreatScoreRecord(op_id="x", dps=10.0, ffli=10.0, nps=10.0, mvs=10.0, aci=10.0)
    assert t.threat_score == pytest.approx(10.0)
    assert t.threat_level == ThreatLevel.NEGLIGIBLE
