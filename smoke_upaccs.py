"""
smoke_upaccs.py — UPACCS module smoke tests (stack position 23).

Expected values (pre-computed):
  sat_img_2020 : CCIS=93.5  PCS=87.083  RI=86.0   TAS=4.55   trust≈86.586
  fin_wire_xfer: CCIS=97.5  PCS=100.0   RI=91.0   TAS=2.0    trust≈95.167
  sm_disinfo   : CCIS=10.75 PCS=6.0     RI=8.75   TAS=73.75  trust=0.0
  class_memo   : CCIS=27.5  PCS=20.0    RI=22.5   TAS=58.25  trust=0.0
  court_test   : CCIS=88.75 PCS=92.0    RI=78.75  TAS=7.55   trust=82.725
  ml_bias_out  : CCIS=62.5  PCS=50.0    RI=52.5   TAS=29.85  trust=40.075
  blockchain_tx: CCIS=99.5  PCS=100.0   RI=95.5   TAS=0.2    trust≈98.233
  anon_tip     : CCIS=14.25 PCS=16.0    RI=11.25  TAS=88.9   trust=0.0
"""
import pytest

from layer_2_intelligence.upaccs import UPACCSSystem
from layer_2_intelligence.upaccs.data_loader import build_registry
from layer_2_intelligence.upaccs.models import (
    ArtifactType,
    CCISLevel,
    PCSLevel,
    ProvenanceFailureArchetype,
    RILevel,
    TASLevel,
    TrustScoreLevel,
    TrustScoreRecord,
    UPACCSRegistry,
    _ccis_level,
    _pcs_level,
    _ri_level,
    _tas_level,
    _trust_level,
)
from layer_2_intelligence.upaccs.scoring_engine import UPACCSEngine


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def reg() -> UPACCSRegistry:
    return build_registry()


@pytest.fixture(scope="module")
def engine(reg: UPACCSRegistry) -> UPACCSEngine:
    return UPACCSEngine(reg)


@pytest.fixture(scope="module")
def system() -> UPACCSSystem:
    return UPACCSSystem().load()


# ═════════════════════════════════════════════════════════════════════════════
# 1. IMPORT / LOAD
# ═════════════════════════════════════════════════════════════════════════════

def test_import_upaccs_system():
    from layer_2_intelligence.upaccs import UPACCSSystem  # noqa: F401

def test_import_models():
    from layer_2_intelligence.upaccs.models import (  # noqa: F401
        ArtifactType, CCISLevel, TrustScoreRecord
    )

def test_import_data_loader():
    from layer_2_intelligence.upaccs.data_loader import build_registry  # noqa: F401

def test_import_scoring_engine():
    from layer_2_intelligence.upaccs.scoring_engine import UPACCSEngine  # noqa: F401

def test_import_agents():
    from layer_2_intelligence.upaccs.agents import (  # noqa: F401
        IngestProvenanceAgent, SignatureAgent
    )

def test_registry_has_8_artifacts(reg):
    assert len(reg) == 8

def test_system_loads_without_error(system):
    assert system is not None


# ═════════════════════════════════════════════════════════════════════════════
# 2. CCISLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_ccis_level_0():    assert _ccis_level(0)   == CCISLevel.BROKEN
def test_ccis_level_25():   assert _ccis_level(25)  == CCISLevel.BROKEN
def test_ccis_level_26():   assert _ccis_level(26)  == CCISLevel.WEAK
def test_ccis_level_50():   assert _ccis_level(50)  == CCISLevel.WEAK
def test_ccis_level_51():   assert _ccis_level(51)  == CCISLevel.MODERATE
def test_ccis_level_74():   assert _ccis_level(74)  == CCISLevel.MODERATE
def test_ccis_level_75():   assert _ccis_level(75)  == CCISLevel.STRONG
def test_ccis_level_89():   assert _ccis_level(89)  == CCISLevel.STRONG
def test_ccis_level_90():   assert _ccis_level(90)  == CCISLevel.PRISTINE
def test_ccis_level_100():  assert _ccis_level(100) == CCISLevel.PRISTINE


# ═════════════════════════════════════════════════════════════════════════════
# 3. PCSLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_pcs_level_0():    assert _pcs_level(0)   == PCSLevel.INCOMPLETE
def test_pcs_level_25():   assert _pcs_level(25)  == PCSLevel.INCOMPLETE
def test_pcs_level_26():   assert _pcs_level(26)  == PCSLevel.PARTIAL
def test_pcs_level_50():   assert _pcs_level(50)  == PCSLevel.PARTIAL
def test_pcs_level_51():   assert _pcs_level(51)  == PCSLevel.SUBSTANTIAL
def test_pcs_level_74():   assert _pcs_level(74)  == PCSLevel.SUBSTANTIAL
def test_pcs_level_75():   assert _pcs_level(75)  == PCSLevel.COMPLETE
def test_pcs_level_89():   assert _pcs_level(89)  == PCSLevel.COMPLETE
def test_pcs_level_90():   assert _pcs_level(90)  == PCSLevel.VERIFIED
def test_pcs_level_100():  assert _pcs_level(100) == PCSLevel.VERIFIED


# ═════════════════════════════════════════════════════════════════════════════
# 4. RILevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_ri_level_0():    assert _ri_level(0)   == RILevel.NON_REPRODUCIBLE
def test_ri_level_25():   assert _ri_level(25)  == RILevel.NON_REPRODUCIBLE
def test_ri_level_26():   assert _ri_level(26)  == RILevel.LOW
def test_ri_level_50():   assert _ri_level(50)  == RILevel.LOW
def test_ri_level_51():   assert _ri_level(51)  == RILevel.MODERATE
def test_ri_level_74():   assert _ri_level(74)  == RILevel.MODERATE
def test_ri_level_75():   assert _ri_level(75)  == RILevel.HIGH
def test_ri_level_89():   assert _ri_level(89)  == RILevel.HIGH
def test_ri_level_90():   assert _ri_level(90)  == RILevel.DETERMINISTIC
def test_ri_level_100():  assert _ri_level(100) == RILevel.DETERMINISTIC


# ═════════════════════════════════════════════════════════════════════════════
# 5. TASLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_tas_level_0():    assert _tas_level(0)   == TASLevel.CLEAN
def test_tas_level_25():   assert _tas_level(25)  == TASLevel.CLEAN
def test_tas_level_26():   assert _tas_level(26)  == TASLevel.LOW_ANOMALY
def test_tas_level_50():   assert _tas_level(50)  == TASLevel.LOW_ANOMALY
def test_tas_level_51():   assert _tas_level(51)  == TASLevel.MODERATE_ANOMALY
def test_tas_level_74():   assert _tas_level(74)  == TASLevel.MODERATE_ANOMALY
def test_tas_level_75():   assert _tas_level(75)  == TASLevel.HIGH_ANOMALY
def test_tas_level_89():   assert _tas_level(89)  == TASLevel.HIGH_ANOMALY
def test_tas_level_90():   assert _tas_level(90)  == TASLevel.CRITICAL
def test_tas_level_100():  assert _tas_level(100) == TASLevel.CRITICAL


# ═════════════════════════════════════════════════════════════════════════════
# 6. TrustScoreLevel BOUNDARY TESTS
# ═════════════════════════════════════════════════════════════════════════════

def test_trust_level_0():    assert _trust_level(0)   == TrustScoreLevel.UNTRUSTED
def test_trust_level_25():   assert _trust_level(25)  == TrustScoreLevel.UNTRUSTED
def test_trust_level_26():   assert _trust_level(26)  == TrustScoreLevel.LOW
def test_trust_level_50():   assert _trust_level(50)  == TrustScoreLevel.LOW
def test_trust_level_51():   assert _trust_level(51)  == TrustScoreLevel.MODERATE
def test_trust_level_74():   assert _trust_level(74)  == TrustScoreLevel.MODERATE
def test_trust_level_75():   assert _trust_level(75)  == TrustScoreLevel.TRUSTED
def test_trust_level_89():   assert _trust_level(89)  == TrustScoreLevel.TRUSTED
def test_trust_level_90():   assert _trust_level(90)  == TrustScoreLevel.VERIFIED
def test_trust_level_100():  assert _trust_level(100) == TrustScoreLevel.VERIFIED


# ═════════════════════════════════════════════════════════════════════════════
# 7. CCIS SCORES — per artifact
# ═════════════════════════════════════════════════════════════════════════════

def test_ccis_sat_img(reg):
    r = reg.ccis_records["sat_img_2020"]
    assert r.ccis == pytest.approx(93.5)
    assert r.ccis_level == CCISLevel.PRISTINE

def test_ccis_fin_wire(reg):
    r = reg.ccis_records["fin_wire_xfer"]
    assert r.ccis == pytest.approx(97.5)
    assert r.ccis_level == CCISLevel.PRISTINE

def test_ccis_sm_disinfo(reg):
    r = reg.ccis_records["sm_disinfo"]
    assert r.ccis == pytest.approx(10.75)
    assert r.ccis_level == CCISLevel.BROKEN

def test_ccis_class_memo(reg):
    r = reg.ccis_records["class_memo"]
    assert r.ccis == pytest.approx(27.5)
    assert r.ccis_level == CCISLevel.WEAK

def test_ccis_court_test(reg):
    r = reg.ccis_records["court_test"]
    assert r.ccis == pytest.approx(88.75)
    assert r.ccis_level == CCISLevel.STRONG

def test_ccis_ml_bias(reg):
    r = reg.ccis_records["ml_bias_out"]
    assert r.ccis == pytest.approx(62.5)
    assert r.ccis_level == CCISLevel.MODERATE

def test_ccis_blockchain(reg):
    r = reg.ccis_records["blockchain_tx"]
    assert r.ccis == pytest.approx(99.5)
    assert r.ccis_level == CCISLevel.PRISTINE

def test_ccis_anon_tip(reg):
    r = reg.ccis_records["anon_tip"]
    assert r.ccis == pytest.approx(14.25)
    assert r.ccis_level == CCISLevel.BROKEN


# ═════════════════════════════════════════════════════════════════════════════
# 8. PCS SCORES — per artifact
# ═════════════════════════════════════════════════════════════════════════════

def test_pcs_sat_img(reg):
    r = reg.pcs_records["sat_img_2020"]
    assert r.pcs == pytest.approx(87.083, abs=0.01)
    assert r.pcs_level == PCSLevel.COMPLETE

def test_pcs_fin_wire(reg):
    r = reg.pcs_records["fin_wire_xfer"]
    assert r.pcs == pytest.approx(100.0)
    assert r.pcs_level == PCSLevel.VERIFIED

def test_pcs_sm_disinfo(reg):
    r = reg.pcs_records["sm_disinfo"]
    assert r.pcs == pytest.approx(6.0)
    assert r.pcs_level == PCSLevel.INCOMPLETE

def test_pcs_class_memo(reg):
    r = reg.pcs_records["class_memo"]
    assert r.pcs == pytest.approx(20.0)
    assert r.pcs_level == PCSLevel.INCOMPLETE

def test_pcs_court_test(reg):
    r = reg.pcs_records["court_test"]
    assert r.pcs == pytest.approx(92.0)
    assert r.pcs_level == PCSLevel.VERIFIED

def test_pcs_ml_bias(reg):
    r = reg.pcs_records["ml_bias_out"]
    assert r.pcs == pytest.approx(50.0)
    assert r.pcs_level == PCSLevel.PARTIAL

def test_pcs_blockchain(reg):
    r = reg.pcs_records["blockchain_tx"]
    assert r.pcs == pytest.approx(100.0)
    assert r.pcs_level == PCSLevel.VERIFIED

def test_pcs_anon_tip(reg):
    r = reg.pcs_records["anon_tip"]
    assert r.pcs == pytest.approx(16.0)
    assert r.pcs_level == PCSLevel.INCOMPLETE


# ═════════════════════════════════════════════════════════════════════════════
# 9. RI SCORES — per artifact
# ═════════════════════════════════════════════════════════════════════════════

def test_ri_sat_img(reg):
    r = reg.ri_records["sat_img_2020"]
    assert r.ri == pytest.approx(86.0)
    assert r.ri_level == RILevel.HIGH

def test_ri_fin_wire(reg):
    r = reg.ri_records["fin_wire_xfer"]
    assert r.ri == pytest.approx(91.0)
    assert r.ri_level == RILevel.DETERMINISTIC

def test_ri_sm_disinfo(reg):
    r = reg.ri_records["sm_disinfo"]
    assert r.ri == pytest.approx(8.75)
    assert r.ri_level == RILevel.NON_REPRODUCIBLE

def test_ri_class_memo(reg):
    r = reg.ri_records["class_memo"]
    assert r.ri == pytest.approx(22.5)
    assert r.ri_level == RILevel.NON_REPRODUCIBLE

def test_ri_court_test(reg):
    r = reg.ri_records["court_test"]
    assert r.ri == pytest.approx(78.75)
    assert r.ri_level == RILevel.HIGH

def test_ri_ml_bias(reg):
    r = reg.ri_records["ml_bias_out"]
    assert r.ri == pytest.approx(52.5)
    assert r.ri_level == RILevel.MODERATE

def test_ri_blockchain(reg):
    r = reg.ri_records["blockchain_tx"]
    assert r.ri == pytest.approx(95.5)
    assert r.ri_level == RILevel.DETERMINISTIC

def test_ri_anon_tip(reg):
    r = reg.ri_records["anon_tip"]
    assert r.ri == pytest.approx(11.25)
    assert r.ri_level == RILevel.NON_REPRODUCIBLE


# ═════════════════════════════════════════════════════════════════════════════
# 10. ELD SCORES — depth and normalised score
# ═════════════════════════════════════════════════════════════════════════════

def test_eld_sm_disinfo(reg):
    r = reg.eld_records["sm_disinfo"]
    assert r.eld_depth == pytest.approx(1.0)
    assert r.eld_score == pytest.approx(10.0)

def test_eld_anon_tip(reg):
    r = reg.eld_records["anon_tip"]
    assert r.eld_depth == pytest.approx(1.5)
    assert r.eld_score == pytest.approx(15.0)

def test_eld_blockchain(reg):
    r = reg.eld_records["blockchain_tx"]
    assert r.eld_depth == pytest.approx(2.0)
    assert r.eld_score == pytest.approx(20.0)

def test_eld_sat_img(reg):
    r = reg.eld_records["sat_img_2020"]
    assert r.eld_depth == pytest.approx(3.5)
    assert r.eld_score == pytest.approx(35.0)

def test_eld_court_test(reg):
    r = reg.eld_records["court_test"]
    assert r.eld_depth == pytest.approx(4.5)
    assert r.eld_score == pytest.approx(45.0)

def test_eld_class_memo(reg):
    r = reg.eld_records["class_memo"]
    assert r.eld_depth == pytest.approx(8.0)
    assert r.eld_score == pytest.approx(80.0)


# ═════════════════════════════════════════════════════════════════════════════
# 11. TAS SCORES — per artifact
# ═════════════════════════════════════════════════════════════════════════════

def test_tas_blockchain(reg):
    r = reg.tas_records["blockchain_tx"]
    assert r.tas == pytest.approx(0.2)
    assert r.tas_level == TASLevel.CLEAN

def test_tas_fin_wire(reg):
    r = reg.tas_records["fin_wire_xfer"]
    assert r.tas == pytest.approx(2.0)
    assert r.tas_level == TASLevel.CLEAN

def test_tas_sat_img(reg):
    r = reg.tas_records["sat_img_2020"]
    assert r.tas == pytest.approx(4.55)
    assert r.tas_level == TASLevel.CLEAN

def test_tas_court_test(reg):
    r = reg.tas_records["court_test"]
    assert r.tas == pytest.approx(7.55)
    assert r.tas_level == TASLevel.CLEAN

def test_tas_ml_bias(reg):
    r = reg.tas_records["ml_bias_out"]
    assert r.tas == pytest.approx(29.85)
    assert r.tas_level == TASLevel.LOW_ANOMALY

def test_tas_class_memo(reg):
    r = reg.tas_records["class_memo"]
    assert r.tas == pytest.approx(58.25)
    assert r.tas_level == TASLevel.MODERATE_ANOMALY

def test_tas_sm_disinfo(reg):
    r = reg.tas_records["sm_disinfo"]
    assert r.tas == pytest.approx(73.75)
    assert r.tas_level == TASLevel.MODERATE_ANOMALY

def test_tas_anon_tip(reg):
    r = reg.tas_records["anon_tip"]
    assert r.tas == pytest.approx(88.9)
    assert r.tas_level == TASLevel.HIGH_ANOMALY


# ═════════════════════════════════════════════════════════════════════════════
# 12. TRUST SCORES — per artifact
# ═════════════════════════════════════════════════════════════════════════════

def test_trust_sat_img(reg):
    r = reg.trust_records["sat_img_2020"]
    assert r.trust_score == pytest.approx(86.586, abs=0.01)
    assert r.trust_level == TrustScoreLevel.TRUSTED

def test_trust_fin_wire(reg):
    r = reg.trust_records["fin_wire_xfer"]
    assert r.trust_score == pytest.approx(95.167, abs=0.01)
    assert r.trust_level == TrustScoreLevel.VERIFIED

def test_trust_sm_disinfo(reg):
    r = reg.trust_records["sm_disinfo"]
    assert r.trust_score == pytest.approx(0.0)
    assert r.trust_level == TrustScoreLevel.UNTRUSTED

def test_trust_class_memo(reg):
    r = reg.trust_records["class_memo"]
    assert r.trust_score == pytest.approx(0.0)
    assert r.trust_level == TrustScoreLevel.UNTRUSTED

def test_trust_court_test(reg):
    r = reg.trust_records["court_test"]
    assert r.trust_score == pytest.approx(82.725)
    assert r.trust_level == TrustScoreLevel.TRUSTED

def test_trust_ml_bias(reg):
    r = reg.trust_records["ml_bias_out"]
    assert r.trust_score == pytest.approx(40.075)
    assert r.trust_level == TrustScoreLevel.LOW

def test_trust_blockchain(reg):
    r = reg.trust_records["blockchain_tx"]
    assert r.trust_score == pytest.approx(98.233, abs=0.01)
    assert r.trust_level == TrustScoreLevel.VERIFIED

def test_trust_anon_tip(reg):
    r = reg.trust_records["anon_tip"]
    assert r.trust_score == pytest.approx(0.0)
    assert r.trust_level == TrustScoreLevel.UNTRUSTED


# ═════════════════════════════════════════════════════════════════════════════
# 13. RANKINGS
# ═════════════════════════════════════════════════════════════════════════════

def test_rank_by_ccis_top(engine):
    ranked = engine.rank_by_ccis()
    assert ranked[0] == "blockchain_tx"   # 99.5
    assert ranked[1] == "fin_wire_xfer"   # 97.5
    assert ranked[2] == "sat_img_2020"    # 93.5

def test_rank_by_ccis_bottom(engine):
    ranked = engine.rank_by_ccis()
    assert ranked[-1] == "sm_disinfo"     # 10.75

def test_rank_by_pcs_top(engine):
    ranked = engine.rank_by_pcs()
    assert ranked[0] in ("fin_wire_xfer", "blockchain_tx")  # both 100.0
    assert ranked[2] == "court_test"      # 92.0

def test_rank_by_ri_top(engine):
    ranked = engine.rank_by_ri()
    assert ranked[0] == "blockchain_tx"   # 95.5
    assert ranked[1] == "fin_wire_xfer"   # 91.0

def test_rank_by_eld_ascending(engine):
    ranked = engine.rank_by_eld()
    assert ranked[0] == "sm_disinfo"      # depth 1.0
    assert ranked[-1] == "class_memo"     # depth 8.0

def test_rank_by_tas_ascending(engine):
    ranked = engine.rank_by_tas()
    assert ranked[0] == "blockchain_tx"   # TAS 0.2
    assert ranked[-1] == "anon_tip"       # TAS 88.9

def test_rank_by_trust_top(engine):
    ranked = engine.rank_by_trust()
    assert ranked[0] == "blockchain_tx"   # 98.233
    assert ranked[1] == "fin_wire_xfer"   # 95.167

def test_rank_by_trust_length(engine):
    assert len(engine.rank_by_trust()) == 8


# ═════════════════════════════════════════════════════════════════════════════
# 14. FILTERS
# ═════════════════════════════════════════════════════════════════════════════

def test_pristine_ccis(engine):
    pristine = set(engine.pristine_ccis_artifacts())
    assert "blockchain_tx" in pristine
    assert "fin_wire_xfer" in pristine
    assert "sat_img_2020" in pristine
    assert len(pristine) == 3

def test_high_anomaly(engine):
    flagged = engine.high_anomaly_artifacts()
    assert "anon_tip" in flagged
    assert "sm_disinfo" not in flagged    # 73.75 = MODERATE_ANOMALY

def test_incomplete_provenance(engine):
    incomplete = set(engine.incomplete_provenance_artifacts())
    assert "sm_disinfo" in incomplete    # INCOMPLETE
    assert "class_memo" in incomplete    # INCOMPLETE
    assert "anon_tip" in incomplete      # INCOMPLETE
    assert "ml_bias_out" in incomplete   # PARTIAL
    assert len(incomplete) == 4

def test_deterministic(engine):
    det = set(engine.deterministic_artifacts())
    assert "blockchain_tx" in det
    assert "fin_wire_xfer" in det
    assert len(det) == 2

def test_trusted_artifacts(engine):
    trusted = set(engine.trusted_artifacts())
    assert "blockchain_tx" in trusted
    assert "fin_wire_xfer" in trusted
    assert "sat_img_2020" in trusted
    assert "court_test" in trusted
    assert "sm_disinfo" not in trusted

def test_untrusted_artifacts(engine):
    untrusted = set(engine.untrusted_artifacts())
    assert "sm_disinfo" in untrusted
    assert "class_memo" in untrusted
    assert "anon_tip" in untrusted
    assert len(untrusted) == 3

def test_by_artifact_type_raw_signal(engine):
    raw = set(engine.by_artifact_type(ArtifactType.RAW_SIGNAL))
    assert raw == {"sat_img_2020", "anon_tip"}

def test_by_artifact_type_evidence(engine):
    ev = set(engine.by_artifact_type(ArtifactType.EVIDENCE_ARTIFACT))
    assert ev == {"fin_wire_xfer", "court_test"}

def test_by_failure_archetype_missing_origin(engine):
    flagged = engine.by_failure_archetype(ProvenanceFailureArchetype.MISSING_ORIGIN)
    assert flagged == ["sm_disinfo"]

def test_by_failure_archetype_access_drift(engine):
    flagged = engine.by_failure_archetype(ProvenanceFailureArchetype.ACCESS_DRIFT)
    assert flagged == ["anon_tip"]


# ═════════════════════════════════════════════════════════════════════════════
# 15. VALIDATE_ALL — level distribution
# ═════════════════════════════════════════════════════════════════════════════

def test_validate_ccis_dist(engine):
    dist = engine.validate_all()["ccis"]
    assert dist["broken"]   == 2   # sm_disinfo, anon_tip
    assert dist["weak"]     == 1   # class_memo
    assert dist["moderate"] == 1   # ml_bias_out
    assert dist["strong"]   == 1   # court_test
    assert dist["pristine"] == 3   # sat, fin, blockchain

def test_validate_pcs_dist(engine):
    dist = engine.validate_all()["pcs"]
    assert dist["incomplete"]  == 3   # sm_disinfo, class_memo, anon_tip
    assert dist["partial"]     == 1   # ml_bias_out
    assert dist["substantial"] == 0
    assert dist["complete"]    == 1   # sat_img_2020
    assert dist["verified"]    == 3   # fin, court, blockchain

def test_validate_ri_dist(engine):
    dist = engine.validate_all()["ri"]
    assert dist["non_reproducible"] == 3   # sm, class, anon
    assert dist["deterministic"]    == 2   # fin, blockchain

def test_validate_tas_dist(engine):
    dist = engine.validate_all()["tas"]
    assert dist["clean"]            == 4   # blockchain, fin, sat, court
    assert dist["low_anomaly"]      == 1   # ml_bias_out
    assert dist["moderate_anomaly"] == 2   # sm_disinfo, class_memo
    assert dist["high_anomaly"]     == 1   # anon_tip
    assert dist["critical"]         == 0


# ═════════════════════════════════════════════════════════════════════════════
# 16. REPORT
# ═════════════════════════════════════════════════════════════════════════════

def test_report_keys(engine):
    r = engine.generate_upaccs_report()
    assert "system_trust_score" in r
    assert "total_artifacts" in r
    assert "top_trusted_artifacts" in r
    assert "lowest_trusted_artifacts" in r
    assert "validation" in r

def test_report_total_artifacts(engine):
    r = engine.generate_upaccs_report()
    assert r["total_artifacts"] == 8

def test_report_top_trusted(engine):
    r = engine.generate_upaccs_report()
    assert r["top_trusted_artifacts"][0] == "blockchain_tx"

def test_report_system_trust_score(engine):
    r = engine.generate_upaccs_report()
    assert r["system_trust_score"] == pytest.approx(50.348, abs=0.1)

def test_report_pristine_ccis_count(engine):
    r = engine.generate_upaccs_report()
    assert len(r["pristine_ccis"]) == 3

def test_report_deterministic_count(engine):
    r = engine.generate_upaccs_report()
    assert len(r["deterministic"]) == 2


# ═════════════════════════════════════════════════════════════════════════════
# 17. VERITAXIS ENTRY
# ═════════════════════════════════════════════════════════════════════════════

def test_veritaxis_module_name(engine):
    v = engine.veritaxis_entry()
    assert v["module"] == "UPACCS"

def test_veritaxis_stack_position(engine):
    v = engine.veritaxis_entry()
    assert v["stack_position"] == 23

def test_veritaxis_final_output(engine):
    v = engine.veritaxis_entry()
    assert v["final_output"] == "Verifiable Intelligence Dossier (VID)"

def test_veritaxis_algorithms(engine):
    v = engine.veritaxis_entry()
    assert set(v["algorithms"]) == {"CCIS", "PCS", "RI", "ELD", "TAS", "TrustScore"}

def test_veritaxis_total_artifacts(engine):
    v = engine.veritaxis_entry()
    assert v["total_artifacts"] == 8


# ═════════════════════════════════════════════════════════════════════════════
# 18. FACADE — UPACCSSystem
# ═════════════════════════════════════════════════════════════════════════════

def test_facade_report_returns_dict(system):
    assert isinstance(system.report(), dict)

def test_facade_system_trust_score(system):
    assert system.system_trust_score() == pytest.approx(50.348, abs=0.1)

def test_facade_veritaxis_entry(system):
    v = system.veritaxis_entry()
    assert v["stack_position"] == 23
    assert v["final_output"] == "Verifiable Intelligence Dossier (VID)"

def test_facade_agents_keys(system):
    agents = system.agents()
    assert set(agents.keys()) == {"ingest", "lineage", "signature", "replay", "audit", "remediation"}

def test_facade_by_artifact_type_decision(system):
    decision = system.by_artifact_type(ArtifactType.DECISION)
    assert decision == ["class_memo"]

def test_facade_by_artifact_type_model_output(system):
    mo = set(system.by_artifact_type(ArtifactType.MODEL_OUTPUT))
    assert mo == {"ml_bias_out", "blockchain_tx"}

def test_facade_run_agents_returns_all(system):
    results = system.run_agents()
    assert set(results.keys()) == {"ingest", "lineage", "signature", "replay", "audit", "remediation"}

def test_facade_not_loaded_raises():
    s = UPACCSSystem()
    with pytest.raises(RuntimeError):
        s.report()


# ═════════════════════════════════════════════════════════════════════════════
# 19. AGENTS — individual runs
# ═════════════════════════════════════════════════════════════════════════════

def test_ingest_agent_total(system):
    r = system.agents()["ingest"].run()
    assert r["total_ingested"] == 8

def test_ingest_agent_by_type(system):
    r = system.agents()["ingest"].run()
    assert r["by_type"]["raw_signal"] == 2
    assert r["by_type"]["evidence_artifact"] == 2

def test_lineage_agent_runs(system):
    r = system.agents()["lineage"].run()
    assert r["artifacts_tracked"] == 8
    assert r["total_nodes"] > 0

def test_signature_agent_pristine(system):
    r = system.agents()["signature"].run()
    assert "blockchain_tx" in r["pristine"]
    assert "sm_disinfo" in r["broken"]

def test_replay_agent_deterministic(system):
    r = system.agents()["replay"].run()
    assert "blockchain_tx" in r["deterministic"]
    assert "sm_disinfo" in r["non_reproducible"]

def test_remediation_agent_output(system):
    r = system.agents()["remediation"].run()
    assert r["remediation_count"] >= 3
    # top priority should have highest remediation_score
    if r["priority_list"]:
        scores = [x["remediation_score"] for x in r["priority_list"]]
        assert scores == sorted(scores, reverse=True)


# ═════════════════════════════════════════════════════════════════════════════
# 20. TrustScoreRecord — direct construction
# ═════════════════════════════════════════════════════════════════════════════

def test_trust_score_record_formula():
    t = TrustScoreRecord(artifact_id="test", ccis=90.0, pcs=90.0, ri=90.0, tas=0.0)
    assert t.trust_score == pytest.approx(90.0)
    assert t.trust_level == TrustScoreLevel.VERIFIED

def test_trust_score_record_tas_penalty():
    t = TrustScoreRecord(artifact_id="test", ccis=60.0, pcs=60.0, ri=60.0, tas=100.0)
    # (60+60+60)/3 - 100*0.5 = 60 - 50 = 10 → UNTRUSTED
    assert t.trust_score == pytest.approx(10.0)
    assert t.trust_level == TrustScoreLevel.UNTRUSTED

def test_trust_score_record_floor_zero():
    t = TrustScoreRecord(artifact_id="test", ccis=0.0, pcs=0.0, ri=0.0, tas=100.0)
    assert t.trust_score == pytest.approx(0.0)
