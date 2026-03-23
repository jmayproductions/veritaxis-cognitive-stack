"""
smoke_dcds.py — DCDS Comprehensive Smoke Test
Run from: s:\Stack Template\module_bench\thinking_module\thinking_types
  python smoke_dcds.py
"""
import sys
sys.path.insert(0, ".")

from layer_2_intelligence.dcds import DCDSSystem
from layer_2_intelligence.dcds.models import (
    DCLLevel, EISSLevel, BGILevel, PEPSLevel,
    DisasterCapitalismArchetype, BenefitChannel,
)

PASS = 0
FAIL = 0


def check(label: str, condition: bool, detail: str = "") -> None:
    global PASS, FAIL
    if condition:
        print(f"  [PASS] {label}")
        PASS += 1
    else:
        print(f"  [FAIL] {label}" + (f" — {detail}" if detail else ""))
        FAIL += 1


# ── Bootstrap ──────────────────────────────────────────────────────────────
m = DCDSSystem()
m.load(verbose=False)
reg = m.registry

# ── 1. Registry Sizes ──────────────────────────────────────────────────────
print("\n── 1. Registry Sizes ──────────────────────────────────────────────────")
check("events == 9",               len(reg.events)               == 9)
check("eiss_records == 9",         len(reg.eiss_records)         == 9)
check("bgi_records == 9",          len(reg.bgi_records)          == 9)
check("peps_records == 9",         len(reg.peps_records)         == 9)
check("dcl_records == 9",          len(reg.dcl_records)          == 9)
check("beneficiary_records == 9",  len(reg.beneficiary_records)  == 9)
check("archetype_records == 9",    len(reg.archetype_records)    == 9)
check("audit_records == 9",        len(reg.audit_records)        == 9)

# ── 2. Agent Swarm ─────────────────────────────────────────────────────────
print("\n── 2. Agent Swarm ──────────────────────────────────────────────────────")
EXPECTED_KEYS = [
    "event_impact", "beneficiary", "positioning",
    "black_swan_fusion", "narrative_audit", "dcl_scoring",
]
check("6 agents present", len(m.agents) == 6)
for key in EXPECTED_KEYS:
    present = key in m.agents
    check(f"agent '{key}' present", present)
    if present:
        desc = m.agents[key].describe()
        check(f"agent '{key}' describe() has 'agent' key", "agent" in desc)

# ── 3. EISS Scoring ────────────────────────────────────────────────────────
print("\n── 3. EISS Event Impact & Shock Score ─────────────────────────────────")
nap_eiss = m.eiss("napoleonic_wars")
ff_eiss  = m.eiss("franz_ferdinand_assassination")
nine11   = m.eiss("911_attacks")
amrev    = m.eiss("american_revolution")

check("napoleonic_wars EISS > 85",             nap_eiss.eiss_score > 85,
      f"got {nap_eiss.eiss_score}")
check("franz_ferdinand EISS > 90",             ff_eiss.eiss_score  > 90,
      f"got {ff_eiss.eiss_score}")
check("911_attacks EISS > 90",                 nine11.eiss_score   > 90,
      f"got {nine11.eiss_score}")
check("american_revolution EISS > 70",         amrev.eiss_score    > 70,
      f"got {amrev.eiss_score}")
check("napoleonic_wars EISS level == SYSTEMIC",
      nap_eiss.eiss_level == EISSLevel.SYSTEMIC, f"got {nap_eiss.eiss_level}")
check("american_revolution EISS level == ELEVATED",
      amrev.eiss_level == EISSLevel.ELEVATED,    f"got {amrev.eiss_level}")

ranked_eiss = m.rank_by_eiss()
check("rank_by_eiss()[0] == franz_ferdinand or 911",
      ranked_eiss[0][0] in ("franz_ferdinand_assassination", "911_attacks"),
      f"got {ranked_eiss[0][0]}")

high_impact = m.high_impact_events(80.0)
check("napoleonic_wars in high_impact(80)",   "napoleonic_wars" in high_impact)
check("911_attacks in high_impact(80)",       "911_attacks"     in high_impact)
check("american_revolution NOT in high_impact(90)",
      "american_revolution" not in m.high_impact_events(90.0))

# ── 4. BGI Scoring ─────────────────────────────────────────────────────────
print("\n── 4. BGI Beneficiary Gain Index ───────────────────────────────────────")
nap_bgi = m.bgi("napoleonic_wars")
nine_bgi = m.bgi("911_attacks")
amrev_bgi = m.bgi("american_revolution")

check("napoleonic_wars BGI > 70",       nap_bgi.bgi_score  > 70,  f"got {nap_bgi.bgi_score}")
check("911_attacks BGI > 70",           nine_bgi.bgi_score > 70,  f"got {nine_bgi.bgi_score}")
check("american_revolution BGI > 55",   amrev_bgi.bgi_score > 55, f"got {amrev_bgi.bgi_score}")
check("napoleonic_wars BGI level == SIGNIFICANT",
      nap_bgi.bgi_level == BGILevel.SIGNIFICANT, f"got {nap_bgi.bgi_level}")

extreme = m.extreme_beneficiaries(70.0)
check("napoleonic_wars in extreme_beneficiaries", "napoleonic_wars" in extreme)
check("911_attacks in extreme_beneficiaries",     "911_attacks"     in extreme)

ranked_bgi = m.rank_by_bgi()
check("rank_by_bgi()[0] is napoleonic_wars",
      ranked_bgi[0][0] == "napoleonic_wars", f"got {ranked_bgi[0][0]}")

# ── 5. PEPS Scoring ────────────────────────────────────────────────────────
print("\n── 5. PEPS Pre-Event Positioning Score ─────────────────────────────────")
nap_peps = m.peps("napoleonic_wars")
ff_peps  = m.peps("franz_ferdinand_assassination")
nine_peps = m.peps("911_attacks")
amrev_peps = m.peps("american_revolution")

check("napoleonic_wars PEPS > 80",      nap_peps.peps_score  > 80, f"got {nap_peps.peps_score}")
check("franz_ferdinand PEPS > 60",      ff_peps.peps_score   > 60, f"got {ff_peps.peps_score}")
check("911_attacks PEPS > 50",          nine_peps.peps_score > 50, f"got {nine_peps.peps_score}")
check("american_revolution PEPS > 50",  amrev_peps.peps_score > 50, f"got {amrev_peps.peps_score}")
check("napoleonic_wars PEPS level == CRITICAL",
      nap_peps.peps_level == PEPSLevel.CRITICAL, f"got {nap_peps.peps_level}")
check("franz_ferdinand PEPS level == HIGH",
      ff_peps.peps_level == PEPSLevel.HIGH, f"got {ff_peps.peps_level}")

high_pos = m.high_positioning(60.0)
check("napoleonic_wars in high_positioning",   "napoleonic_wars"              in high_pos)
check("franz_ferdinand in high_positioning",   "franz_ferdinand_assassination" in high_pos)

ranked_peps = m.rank_by_peps()
check("rank_by_peps()[0] == napoleonic_wars",
      ranked_peps[0][0] == "napoleonic_wars", f"got {ranked_peps[0][0]}")

# ── 6. DCL Scoring ─────────────────────────────────────────────────────────
print("\n── 6. DCL Disaster Capitalism Likelihood ───────────────────────────────")
nap_dcl  = m.dcl("napoleonic_wars")
nine_dcl = m.dcl("911_attacks")
ff_dcl   = m.dcl("franz_ferdinand_assassination")
amrev_dcl = m.dcl("american_revolution")
foc_dcl  = m.dcl("fall_of_constantinople")

check("napoleonic_wars DCL > 80",      nap_dcl.dcl_score  > 80,  f"got {nap_dcl.dcl_score}")
check("911_attacks DCL > 70",          nine_dcl.dcl_score > 70,  f"got {nine_dcl.dcl_score}")
check("franz_ferdinand DCL > 70",      ff_dcl.dcl_score   > 70,  f"got {ff_dcl.dcl_score}")
check("american_revolution DCL > 50",  amrev_dcl.dcl_score > 50, f"got {amrev_dcl.dcl_score}")
check("fall_of_constantinople DCL > 60", foc_dcl.dcl_score > 60, f"got {foc_dcl.dcl_score}")

check("napoleonic_wars DCL level == SYSTEMIC",
      nap_dcl.dcl_level == DCLLevel.SYSTEMIC,  f"got {nap_dcl.dcl_level}")
check("911_attacks DCL level == ELEVATED",
      nine_dcl.dcl_level == DCLLevel.ELEVATED, f"got {nine_dcl.dcl_level}")
check("american_revolution DCL level == ELEVATED",
      amrev_dcl.dcl_level == DCLLevel.ELEVATED, f"got {amrev_dcl.dcl_level}")

ranked_dcl = m.rank_by_dcl()
check("rank_by_dcl()[0] == napoleonic_wars",
      ranked_dcl[0][0] == "napoleonic_wars", f"got {ranked_dcl[0][0]}")

systemic = m.systemic_events()
check("napoleonic_wars in systemic_events",     "napoleonic_wars" in systemic)
check("911_attacks NOT in systemic_events",     "911_attacks"     not in systemic)

elevated = m.elevated_events()
check("911_attacks in elevated_events",         "911_attacks"     in elevated)
check("american_revolution in elevated_events", "american_revolution" in elevated)

alerts = m.get_dcl_alerts()
check("alerts['systemic'] non-empty",           len(alerts.get("systemic", [])) >= 1)
check("alerts['elevated'] non-empty",           len(alerts.get("elevated", [])) >= 1)
check("napoleonic_wars in alerts['systemic']",  "napoleonic_wars" in alerts.get("systemic", []))

# ── 7. Archetypes ──────────────────────────────────────────────────────────
print("\n── 7. Archetype Classification ─────────────────────────────────────────")
check("napoleonic_wars → WAR_PROFIT_CYCLE",
      m.archetype("napoleonic_wars").archetype == DisasterCapitalismArchetype.WAR_PROFIT_CYCLE,
      f"got {m.archetype('napoleonic_wars').archetype}")
check("franz_ferdinand → SECURITY_EXPANSION_LOOP",
      m.archetype("franz_ferdinand_assassination").archetype == DisasterCapitalismArchetype.SECURITY_EXPANSION_LOOP,
      f"got {m.archetype('franz_ferdinand_assassination').archetype}")
check("911_attacks → NARRATIVE_CONSOLIDATION",
      m.archetype("911_attacks").archetype == DisasterCapitalismArchetype.NARRATIVE_CONSOLIDATION,
      f"got {m.archetype('911_attacks').archetype}")
check("american_revolution → DEBT_EXPANSION_SHOCK",
      m.archetype("american_revolution").archetype == DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK,
      f"got {m.archetype('american_revolution').archetype}")
check("fall_of_constantinople → ASSET_FIRE_SALE",
      m.archetype("fall_of_constantinople").archetype == DisasterCapitalismArchetype.ASSET_FIRE_SALE,
      f"got {m.archetype('fall_of_constantinople').archetype}")

war_profit = m.by_archetype(DisasterCapitalismArchetype.WAR_PROFIT_CYCLE)
check("WAR_PROFIT_CYCLE contains napoleonic_wars", "napoleonic_wars" in war_profit)

# ── 8. Beneficiary Records ─────────────────────────────────────────────────
print("\n── 8. Beneficiary Records ──────────────────────────────────────────────")
nap_ben  = m.beneficiary("napoleonic_wars")
nine_ben = m.beneficiary("911_attacks")

check("napoleonic entity == rothschild_network",
      nap_ben.entity_id == "rothschild_network")
check("911 entity == defense_sector",
      nine_ben.entity_id == "defense_sector")
check("911 has NARRATIVE_CONTROL channel",
      BenefitChannel.NARRATIVE_CONTROL in nine_ben.benefit_channels)
check("napoleonic has DEBT_EXPANSION channel",
      BenefitChannel.DEBT_EXPANSION in nap_ben.benefit_channels)
check("911 has ≥ 4 corroboration sources",
      len(nine_ben.corroboration_sources) >= 4)
check("napoleonic has ≥ 3 corroboration sources",
      len(nap_ben.corroboration_sources) >= 3)

# ── 9. Pattern Audit ───────────────────────────────────────────────────────
print("\n── 9. Pattern Audit ────────────────────────────────────────────────────")
check("no failed audits",           len(m.failed_audits()) == 0)
check("all audit_passed",           all(r.audit_passed for r in reg.audit_records.values()))
check("911 corroboration_count >= 5",
      m.audit("911_attacks").corroboration_count >= 5)
check("napoleonic corroboration_count >= 4",
      m.audit("napoleonic_wars").corroboration_count >= 4)
check("american_revolution corroboration >= 2",
      m.audit("american_revolution").corroboration_count >= 2)
check("all corroboration >= 2",
      all(r.corroboration_count >= 2 for r in reg.audit_records.values()))
check("911 has NARRATIVE_CONSOLIDATION marker",
      "NARRATIVE_CONSOLIDATION" in m.audit("911_attacks").pattern_markers)
check("napoleonic has WAR_PROFIT_CYCLE marker",
      "WAR_PROFIT_CYCLE" in m.audit("napoleonic_wars").pattern_markers)

# ── 10. Registry Helpers ───────────────────────────────────────────────────
print("\n── 10. Registry Helper Methods ─────────────────────────────────────────")
check("registry.get_systemic_events contains napoleonic",
      "napoleonic_wars" in reg.get_systemic_events())
check("registry.get_elevated_events contains 911",
      "911_attacks" in reg.get_elevated_events())

# ── 11. Narrative Audit Agent ─────────────────────────────────────────────
print("\n── 11. Narrative Audit Agent ───────────────────────────────────────────")
narr_agent = m.agents["narrative_audit"]
reports = narr_agent._reports
check("911 suppression_detected == True",
      reports["911_attacks"].suppression_detected, f"slm={reports['911_attacks'].slm_score}")
check("911 SLM score >= 60",
      reports["911_attacks"].slm_score >= 60, f"got {reports['911_attacks'].slm_score}")
check("american_revolution suppression_detected == False",
      not reports["american_revolution"].suppression_detected,
      f"slm={reports['american_revolution'].slm_score}")

# ── 12. DCL Agent Reports ─────────────────────────────────────────────────
print("\n── 12. DCL Scoring Agent Reports ───────────────────────────────────────")
dcl_agent = m.agents["dcl_scoring"]
nap_rep = dcl_agent._reports["napoleonic_wars"]
check("napoleonic DCLReport has 5 component scores",  len(nap_rep.component_scores) == 5)
check("napoleonic DCLReport archetype == WAR_PROFIT_CYCLE",
      nap_rep.archetype == DisasterCapitalismArchetype.WAR_PROFIT_CYCLE)
check("napoleonic DCLReport level == SYSTEMIC", nap_rep.dcl_level == DCLLevel.SYSTEMIC)
check("napoleonic interpretation contains 'systemic'",
      "systemic" in nap_rep.interpretation.lower())

# ── 13. Veritaxis Registry Entry ──────────────────────────────────────────
print("\n── 13. Veritaxis Registry Entry ────────────────────────────────────────")
meta = m.to_veritaxis_registry_entry()
check("module_id == 'dcds'",              meta["module_id"] == "dcds")
check("6 agents in entry",               len(meta["agents"]) == 6)
check("'bsews' in integration_targets",  "bsews" in meta["integration_targets"])
check("'ngids' in integration_targets",  "ngids" in meta["integration_targets"])
check("'msis' in integration_targets",   "msis"  in meta["integration_targets"])
check("'ceks' in integration_targets",   "ceks"  in meta["integration_targets"])
check("dcl_thresholds correct",
      meta["dcl_thresholds"] == {"moderate": 21, "elevated": 51, "systemic": 81})
check("status == 'production'",          meta["status"] == "production")
check("7 algorithms listed",             len(meta["algorithms"]) == 7)
check("governance has 4 entries",        len(meta["governance"]) == 4)
check("'probabilistic_only' in governance",
      "probabilistic_only" in meta["governance"])
check("6 archetypes listed",             len(meta["archetypes"]) == 6)
check("6 event_types listed",            len(meta["event_types"]) == 6)

# ── 14. Extended Historical Events ───────────────────────────────────────
print("\n── 14. Extended Historical Events ──────────────────────────────────────")

# EISS levels
check("medici EISS level == ELEVATED",
      m.eiss("medici_vatican_banking_era").eiss_level == EISSLevel.ELEVATED,
      f"got {m.eiss('medici_vatican_banking_era').eiss_level}")
check("lincoln EISS level == SYSTEMIC",
      m.eiss("lincoln_assassination").eiss_level == EISSLevel.SYSTEMIC,
      f"got {m.eiss('lincoln_assassination').eiss_level}")
check("titanic EISS level == MODERATE",
      m.eiss("titanic_1912").eiss_level == EISSLevel.MODERATE,
      f"got {m.eiss('titanic_1912').eiss_level}")
check("jfk EISS level == ELEVATED",
      m.eiss("jfk_assassination").eiss_level == EISSLevel.ELEVATED,
      f"got {m.eiss('jfk_assassination').eiss_level}")

# DCL levels
check("medici DCL level == ELEVATED",
      m.dcl("medici_vatican_banking_era").dcl_level == DCLLevel.ELEVATED,
      f"got {m.dcl('medici_vatican_banking_era').dcl_level}")
check("lincoln DCL level == ELEVATED",
      m.dcl("lincoln_assassination").dcl_level == DCLLevel.ELEVATED,
      f"got {m.dcl('lincoln_assassination').dcl_level}")
check("titanic DCL level == MODERATE",
      m.dcl("titanic_1912").dcl_level == DCLLevel.MODERATE,
      f"got {m.dcl('titanic_1912').dcl_level}")
check("jfk DCL level == ELEVATED",
      m.dcl("jfk_assassination").dcl_level == DCLLevel.ELEVATED,
      f"got {m.dcl('jfk_assassination').dcl_level}")

# PEPS levels
check("medici PEPS level == HIGH",
      m.peps("medici_vatican_banking_era").peps_level == PEPSLevel.HIGH)
check("lincoln PEPS level == HIGH",
      m.peps("lincoln_assassination").peps_level == PEPSLevel.HIGH)
check("titanic PEPS level == MODERATE",
      m.peps("titanic_1912").peps_level == PEPSLevel.MODERATE)
check("jfk PEPS level == HIGH",
      m.peps("jfk_assassination").peps_level == PEPSLevel.HIGH)

# Archetype classifications
check("medici → DEBT_EXPANSION_SHOCK",
      m.archetype("medici_vatican_banking_era").archetype == DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK,
      f"got {m.archetype('medici_vatican_banking_era').archetype}")
check("lincoln → DEBT_EXPANSION_SHOCK",
      m.archetype("lincoln_assassination").archetype == DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK,
      f"got {m.archetype('lincoln_assassination').archetype}")
check("titanic → REGULATORY_RESET",
      m.archetype("titanic_1912").archetype == DisasterCapitalismArchetype.REGULATORY_RESET,
      f"got {m.archetype('titanic_1912').archetype}")
check("jfk → SECURITY_EXPANSION_LOOP",
      m.archetype("jfk_assassination").archetype == DisasterCapitalismArchetype.SECURITY_EXPANSION_LOOP,
      f"got {m.archetype('jfk_assassination').archetype}")

# DEBT_EXPANSION_SHOCK archetype group
debt_group = m.by_archetype(DisasterCapitalismArchetype.DEBT_EXPANSION_SHOCK)
check("medici in DEBT_EXPANSION_SHOCK group",    "medici_vatican_banking_era" in debt_group)
check("lincoln in DEBT_EXPANSION_SHOCK group",   "lincoln_assassination"      in debt_group)
check("american_revolution in DEBT_EXPANSION_SHOCK group",
      "american_revolution" in debt_group)

# SECURITY_EXPANSION_LOOP now contains both franz_ferdinand and jfk
sec_group = m.by_archetype(DisasterCapitalismArchetype.SECURITY_EXPANSION_LOOP)
check("jfk in SECURITY_EXPANSION_LOOP",          "jfk_assassination"             in sec_group)
check("franz_ferdinand in SECURITY_EXPANSION_LOOP",
      "franz_ferdinand_assassination" in sec_group)

# Titanic in REGULATORY_RESET
reg_group = m.by_archetype(DisasterCapitalismArchetype.REGULATORY_RESET)
check("titanic in REGULATORY_RESET",             "titanic_1912" in reg_group)

# elevated_events now includes new events (not titanic - MODERATE)
new_elevated = m.elevated_events()
check("medici in elevated_events",   "medici_vatican_banking_era" in new_elevated)
check("lincoln in elevated_events",  "lincoln_assassination"      in new_elevated)
check("jfk in elevated_events",      "jfk_assassination"          in new_elevated)
check("titanic NOT in elevated_events", "titanic_1912" not in new_elevated)

# Rankings still correct with 9 events
check("rank_by_dcl()[0] still napoleonic",
      m.rank_by_dcl()[0][0] == "napoleonic_wars",
      f"got {m.rank_by_dcl()[0][0]}")
check("rank_by_peps()[0] still napoleonic",
      m.rank_by_peps()[0][0] == "napoleonic_wars")
check("rank_by_bgi()[0] still napoleonic",
      m.rank_by_bgi()[0][0] == "napoleonic_wars")

# Narrative audit — jfk slm=62 ≥ 60 → suppression detected
jfk_narr = m.agents["narrative_audit"]._reports["jfk_assassination"]
check("jfk suppression_detected == True",
      jfk_narr.suppression_detected, f"slm={jfk_narr.slm_score}")
titanic_narr = m.agents["narrative_audit"]._reports["titanic_1912"]
check("titanic suppression_detected == False",
      not titanic_narr.suppression_detected, f"slm={titanic_narr.slm_score}")

# Beneficiary checks
check("jfk entity == cold_war_institutions",
      m.beneficiary("jfk_assassination").entity_id == "cold_war_institutions")
check("jfk has INSTITUTIONAL_EXPANSION channel",
      BenefitChannel.INSTITUTIONAL_EXPANSION in m.beneficiary("jfk_assassination").benefit_channels)
check("jfk has ≥ 4 corroboration sources",
      len(m.beneficiary("jfk_assassination").corroboration_sources) >= 4)
check("lincoln entity == post_civil_war_banking",
      m.beneficiary("lincoln_assassination").entity_id == "post_civil_war_banking")
check("lincoln has DEBT_EXPANSION channel",
      BenefitChannel.DEBT_EXPANSION in m.beneficiary("lincoln_assassination").benefit_channels)

# Audit records for new events
check("jfk corroboration >= 4",      m.audit("jfk_assassination").corroboration_count >= 4)
check("medici corroboration >= 3",   m.audit("medici_vatican_banking_era").corroboration_count >= 3)
check("lincoln corroboration >= 2",  m.audit("lincoln_assassination").corroboration_count >= 2)
check("jfk has SECURITY_EXPANSION_LOOP pattern marker",
      "SECURITY_EXPANSION_LOOP" in m.audit("jfk_assassination").pattern_markers)
check("lincoln has MONETARY_POLICY_CAPTURE marker",
      "MONETARY_POLICY_CAPTURE" in m.audit("lincoln_assassination").pattern_markers)
check("no new audit failures", len(m.failed_audits()) == 0)

# ── Summary ───────────────────────────────────────────────────────────────
print(f"\n{'='*60}")
print(f"  DCDS Smoke Test — PASS: {PASS}  FAIL: {FAIL}")
print(f"{'='*60}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
