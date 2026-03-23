"""smoke_cibfs.py — CIBFS smoke test.

Pre-computed reference values (boundary-safe):
  tribal_identity    CPS=82.5  DEEP    IAS=88.75 TOTAL  EAI=79.2  HIGH    BRLS=85.0  CLOSED  CDR=92.33 TOTAL BIS=78.75 STRONG
  fear_based_voter   CPS=75.0  STRONG* IAS=65.0  HIGH   EAI=87.8  EXTREME BRLS=72.5  STRONG  CDR=75.0  HIGH*  BIS=68.75 MODERATE
  authority_trust    CPS=68.75 MODERATE IAS=58.75 MODERATE EAI=45.6 MODERATE BRLS=67.5 MODERATE CDR=85.0 TOTAL  BIS=72.5 MODERATE
  rebellion_youth    CPS=72.5  MODERATE IAS=35.0  MODERATE EAI=82.4 EXTREME BRLS=55.0 MODERATE CDR=42.33 MODERATE BIS=65.0 MODERATE
  narrative_immersion CPS=90.0 DEEP   IAS=78.75 STRONG  EAI=72.8  MODERATE BRLS=88.75 CLOSED CDR=87.67 TOTAL BIS=85.0 BEHAVIORAL
  hope_mobilization  CPS=58.75 MODERATE IAS=72.5 MODERATE EAI=68.4 MODERATE BRLS=62.5 MODERATE CDR=55.0 MODERATE BIS=75.0 MODERATE*
  outrage_cycle      CPS=77.5  STRONG  IAS=45.0  MODERATE EAI=91.6 EXTREME BRLS=75.0 STRONG*  CDR=68.33 MODERATE BIS=82.5 STRONG

Boundary notes:
  * fear_based_voter CPS 75.0 → ≤75 → STRONG (not DEEP_INTEGRATION)
  * fear_based_voter CDR 75.0 → ≤75 → HIGH_RESISTANCE (not TOTAL_RESISTANCE)
  * hope_mobilization BIS 75.0 → ≤75 → MODERATE_INFLUENCE (not STRONG_INFLUENCE)
  * outrage_cycle BRLS 75.0 → ≤75 → STRONG_LOOP (not CLOSED_LOOP)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from layer_2_intelligence.cibfs import CIBFSSystem
from layer_2_intelligence.cibfs.models import (
    CognitionType, CPSLevel, IASLevel, EAILevel, BRLSLevel, CDRLevel, BISLevel,
)
from layer_2_intelligence.cibfs.agents import (
    PenetrationAgent, IdentityAgent, EmotionAgent, ReinforcementAgent, ResistanceAgent, BehaviorAgent,
)

PASS = 0
FAIL = 0

def check(label: str, actual, expected):
    global PASS, FAIL
    ok = actual == expected
    if ok:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL  {label}")
        print(f"        expected: {expected!r}")
        print(f"        actual:   {actual!r}")

def close_enough(a: float, b: float, tol: float = 0.01) -> bool:
    return abs(a - b) <= tol

def check_float(label: str, actual: float, expected: float, tol: float = 0.01):
    global PASS, FAIL
    ok = close_enough(actual, expected, tol)
    if ok:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL  {label}")
        print(f"        expected: {expected} ± {tol}")
        print(f"        actual:   {actual}")

def section(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


# ── Load ──────────────────────────────────────────────────────────────────────
sys_obj = CIBFSSystem.load()
reg = sys_obj.registry
eng = sys_obj.engine


# ══════════════════════════════════════════════════════════════════════════════
section("S1 — Registry sizes")
# ══════════════════════════════════════════════════════════════════════════════
check("subject count", len(reg.subjects), 7)
check("cps record count", len(reg.cps_records), 7)
check("ias record count", len(reg.ias_records), 7)
check("eai record count", len(reg.eai_records), 7)
check("brls record count", len(reg.brls_records), 7)
check("cdr record count", len(reg.cdr_records), 7)
check("bis record count", len(reg.bis_records), 7)


# ══════════════════════════════════════════════════════════════════════════════
section("S2 — Subject records + types")
# ══════════════════════════════════════════════════════════════════════════════
SIDS = ["tribal_identity", "fear_based_voter", "authority_trust", "rebellion_youth", 
        "narrative_immersion", "hope_mobilization", "outrage_cycle"]
for sid in SIDS:
    check(f"subject {sid} exists", sid in reg.subjects, True)

check("tribal_identity type",    reg.subjects["tribal_identity"].cognition_type,    CognitionType.TRIBAL)
check("fear_based_voter type",   reg.subjects["fear_based_voter"].cognition_type,   CognitionType.FEAR_BASED)
check("authority_trust type",    reg.subjects["authority_trust"].cognition_type,    CognitionType.AUTHORITY)
check("rebellion_youth type",    reg.subjects["rebellion_youth"].cognition_type,    CognitionType.REBELLION)
check("narrative_immersion type", reg.subjects["narrative_immersion"].cognition_type, CognitionType.IMMERSION)
check("hope_mobilization type",  reg.subjects["hope_mobilization"].cognition_type,  CognitionType.MOBILIZATION)
check("outrage_cycle type",      reg.subjects["outrage_cycle"].cognition_type,      CognitionType.OUTRAGE)


# ══════════════════════════════════════════════════════════════════════════════
section("S3 — CPS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
CPS_EXPECTED = [
    ("tribal_identity",     82.5,  CPSLevel.DEEP_INTEGRATION),  # 82+ → DEEP_INTEGRATION
    ("fear_based_voter",    75.0,  CPSLevel.STRONG),            # 75-81 → STRONG
    ("authority_trust",     68.75, CPSLevel.MODERATE),          # 26-74 → MODERATE
    ("rebellion_youth",     72.5,  CPSLevel.MODERATE),          # 26-74 → MODERATE
    ("narrative_immersion", 90.0,  CPSLevel.DEEP_INTEGRATION),  # 82+ → DEEP_INTEGRATION
    ("hope_mobilization",   58.75, CPSLevel.MODERATE),          # 26-74 → MODERATE
    ("outrage_cycle",       77.5,  CPSLevel.STRONG),            # 75-81 → STRONG
]
for sid, score, lvl in CPS_EXPECTED:
    check_float(f"cps score {sid}", reg.cps_records[sid].cps, score)
    check(f"cps level {sid}", reg.cps_records[sid].cps_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S4 — IAS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
IAS_EXPECTED = [
    ("tribal_identity",     88.75, IASLevel.TOTAL_ALIGNMENT),     # 82+ → TOTAL_ALIGNMENT
    ("fear_based_voter",    65.0,  IASLevel.MODERATE_ALIGNMENT), # 26-74 → MODERATE_ALIGNMENT (changed from HIGH)
    ("authority_trust",     58.75, IASLevel.MODERATE_ALIGNMENT),
    ("rebellion_youth",     35.0,  IASLevel.MODERATE_ALIGNMENT),
    ("narrative_immersion", 78.75, IASLevel.HIGH_ALIGNMENT),     # 75-81 → HIGH_ALIGNMENT
    ("hope_mobilization",   72.5,  IASLevel.MODERATE_ALIGNMENT), # 26-74 → MODERATE_ALIGNMENT
    ("outrage_cycle",       45.0,  IASLevel.MODERATE_ALIGNMENT),
]
for sid, score, lvl in IAS_EXPECTED:
    check_float(f"ias score {sid}", reg.ias_records[sid].ias, score)
    check(f"ias level {sid}", reg.ias_records[sid].ias_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S5 — EAI scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
EAI_EXPECTED = [
    ("tribal_identity",     79.2,  EAILevel.HIGH_ACTIVATION),
    ("fear_based_voter",    87.8,  EAILevel.EXTREME_ACTIVATION),
    ("authority_trust",     45.6,  EAILevel.MODERATE_ACTIVATION),
    ("rebellion_youth",     82.4,  EAILevel.EXTREME_ACTIVATION),
    ("narrative_immersion", 72.8,  EAILevel.MODERATE_ACTIVATION),
    ("hope_mobilization",   68.4,  EAILevel.MODERATE_ACTIVATION),
    ("outrage_cycle",       91.6,  EAILevel.EXTREME_ACTIVATION),
]
for sid, score, lvl in EAI_EXPECTED:
    check_float(f"eai score {sid}", reg.eai_records[sid].eai, score)
    check(f"eai level {sid}", reg.eai_records[sid].eai_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S6 — BRLS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
BRLS_EXPECTED = [
    ("tribal_identity",     85.0,  BRLSLevel.CLOSED_LOOP),
    ("fear_based_voter",    72.5,  BRLSLevel.MODERATE_LOOP),
    ("authority_trust",     67.5,  BRLSLevel.MODERATE_LOOP),
    ("rebellion_youth",     55.0,  BRLSLevel.MODERATE_LOOP),
    ("narrative_immersion", 88.75, BRLSLevel.CLOSED_LOOP),
    ("hope_mobilization",   62.5,  BRLSLevel.MODERATE_LOOP),
    ("outrage_cycle",       75.0,  BRLSLevel.STRONG_LOOP),      # boundary: ≤75 → STRONG
]
for sid, score, lvl in BRLS_EXPECTED:
    check_float(f"brls score {sid}", reg.brls_records[sid].brls, score)
    check(f"brls level {sid}", reg.brls_records[sid].brls_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S7 — CDR scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
CDR_EXPECTED = [
    ("tribal_identity",     92.33, CDRLevel.TOTAL_RESISTANCE),
    ("fear_based_voter",    75.0,  CDRLevel.HIGH_RESISTANCE),   # boundary: ≤75 → HIGH
    ("authority_trust",     85.0,  CDRLevel.TOTAL_RESISTANCE),
    ("rebellion_youth",     42.33, CDRLevel.MODERATE_RESISTANCE),
    ("narrative_immersion", 87.67, CDRLevel.TOTAL_RESISTANCE),
    ("hope_mobilization",   55.0,  CDRLevel.MODERATE_RESISTANCE),
    ("outrage_cycle",       68.33, CDRLevel.MODERATE_RESISTANCE),
]
for sid, score, lvl in CDR_EXPECTED:
    check_float(f"cdr score {sid}", reg.cdr_records[sid].cdr, score)
    check(f"cdr level {sid}", reg.cdr_records[sid].cdr_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S8 — BIS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
BIS_EXPECTED = [
    ("tribal_identity",     78.75, BISLevel.STRONG_INFLUENCE),
    ("fear_based_voter",    68.75, BISLevel.MODERATE_INFLUENCE),
    ("authority_trust",     72.5,  BISLevel.MODERATE_INFLUENCE),
    ("rebellion_youth",     65.0,  BISLevel.MODERATE_INFLUENCE),
    ("narrative_immersion", 85.0,  BISLevel.BEHAVIORAL_LOCK),
    ("hope_mobilization",   75.0,  BISLevel.MODERATE_INFLUENCE), # boundary: ≤75 → MODERATE
    ("outrage_cycle",       82.5,  BISLevel.STRONG_INFLUENCE),
]
for sid, score, lvl in BIS_EXPECTED:
    check_float(f"bis score {sid}", reg.bis_records[sid].bis, score)
    check(f"bis level {sid}", reg.bis_records[sid].bis_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S9 — Rankings")
# ══════════════════════════════════════════════════════════════════════════════
cps_rank  = eng.rank_by_cps()
ias_rank  = eng.rank_by_ias()
eai_rank  = eng.rank_by_eai()
brls_rank = eng.rank_by_brls()
cdr_rank  = eng.rank_by_cdr()
bis_rank  = eng.rank_by_bis()

check("rank_by_cps top",     cps_rank[0][0],  "narrative_immersion")
check("rank_by_cps bottom",  cps_rank[-1][0], "hope_mobilization")
check("rank_by_ias top",     ias_rank[0][0],  "tribal_identity")
check("rank_by_eai top",     eai_rank[0][0],  "outrage_cycle")
check("rank_by_brls top",    brls_rank[0][0], "narrative_immersion")
check("rank_by_cdr top",     cdr_rank[0][0],  "tribal_identity")
check("rank_by_bis top",     bis_rank[0][0],  "narrative_immersion")

check("cps_rank len", len(cps_rank), 7)
check("ias_rank len", len(ias_rank), 7)

# All rankings are descending
for i in range(len(cps_rank) - 1):
    check(f"cps rank descending [{i}]", cps_rank[i][1] >= cps_rank[i+1][1], True)
for i in range(len(eai_rank) - 1):
    check(f"eai rank descending [{i}]", eai_rank[i][1] >= eai_rank[i+1][1], True)


# ══════════════════════════════════════════════════════════════════════════════
section("S10 — Category filters")
# ══════════════════════════════════════════════════════════════════════════════
deep_pen   = eng.deep_penetration_subjects()
total_align = eng.total_alignment_subjects()
extreme_act = eng.extreme_activation_subjects()
closed_loop = eng.closed_loop_subjects()
total_resist = eng.total_resistance_subjects()
behav_lock  = eng.behavioral_lock_subjects()
crisis      = eng.crisis_subjects()

check("deep_penetration count",     len(deep_pen), 2)
check("narrative in deep_pen",      "narrative_immersion" in deep_pen, True)
check("tribal in deep_pen",         "tribal_identity" in deep_pen, True)
check("fear NOT in deep_pen",       "fear_based_voter" in deep_pen, False)  # 75.0 → STRONG

check("total_alignment count",      len(total_align), 1)
check("tribal in total_align",      "tribal_identity" in total_align, True)

check("extreme_activation count",   len(extreme_act), 3)
check("outrage in extreme_act",     "outrage_cycle" in extreme_act, True)
check("fear in extreme_act",        "fear_based_voter" in extreme_act, True)
check("rebellion in extreme_act",   "rebellion_youth" in extreme_act, True)

check("closed_loop count",          len(closed_loop), 2)
check("narrative in closed_loop",   "narrative_immersion" in closed_loop, True)
check("tribal in closed_loop",      "tribal_identity" in closed_loop, True)
check("outrage NOT in closed_loop", "outrage_cycle" in closed_loop, False)  # 75.0 → STRONG

check("total_resistance count",     len(total_resist), 3)
check("tribal in total_resist",     "tribal_identity" in total_resist, True)
check("narrative in total_resist",  "narrative_immersion" in total_resist, True)
check("authority in total_resist",  "authority_trust" in total_resist, True)
check("fear NOT in total_resist",   "fear_based_voter" in total_resist, False)  # 75.0 → HIGH

check("behavioral_lock count",      len(behav_lock), 1)
check("narrative in behav_lock",    "narrative_immersion" in behav_lock, True)

check("crisis count",               len(crisis), 1)  # extreme_act AND total_resist = tribal
check("tribal in crisis",           "tribal_identity" in crisis, True)


# ══════════════════════════════════════════════════════════════════════════════
section("S11 — validate_all counts")
# ══════════════════════════════════════════════════════════════════════════════
val = eng.validate_all()

# CPS counts
check("val cps DEEP_INTEGRATION=2",   val["cps"].get("DEEP_INTEGRATION", 0),   2)
check("val cps STRONG=2",             val["cps"].get("STRONG", 0),             2)
check("val cps MODERATE=3",           val["cps"].get("MODERATE", 0),           3)
check("val cps WEAK=0",               val["cps"].get("WEAK", 0),               0)

# IAS counts
check("val ias TOTAL_ALIGNMENT=1",    val["ias"].get("TOTAL_ALIGNMENT", 0),    1)
check("val ias HIGH_ALIGNMENT=1",     val["ias"].get("HIGH_ALIGNMENT", 0),     1)
check("val ias MODERATE_ALIGNMENT=5", val["ias"].get("MODERATE_ALIGNMENT", 0), 5)
check("val ias LOW_ALIGNMENT=0",      val["ias"].get("LOW_ALIGNMENT", 0),      0)

# EAI counts
check("val eai EXTREME_ACTIVATION=3", val["eai"].get("EXTREME_ACTIVATION", 0), 3)
check("val eai HIGH_ACTIVATION=1",    val["eai"].get("HIGH_ACTIVATION", 0),    1)
check("val eai MODERATE_ACTIVATION=3", val["eai"].get("MODERATE_ACTIVATION", 0), 3)
check("val eai LOW_ACTIVATION=0",     val["eai"].get("LOW_ACTIVATION", 0),     0)

# BRLS counts
check("val brls CLOSED_LOOP=2",       val["brls"].get("CLOSED_LOOP", 0),       2)
check("val brls STRONG_LOOP=1",       val["brls"].get("STRONG_LOOP", 0),       1)
check("val brls MODERATE_LOOP=4",     val["brls"].get("MODERATE_LOOP", 0),     4)
check("val brls WEAK_LOOP=0",         val["brls"].get("WEAK_LOOP", 0),         0)

# CDR counts
check("val cdr TOTAL_RESISTANCE=3",   val["cdr"].get("TOTAL_RESISTANCE", 0),   3)
check("val cdr HIGH_RESISTANCE=1",    val["cdr"].get("HIGH_RESISTANCE", 0),    1)
check("val cdr MODERATE_RESISTANCE=3", val["cdr"].get("MODERATE_RESISTANCE", 0), 3)
check("val cdr LOW_RESISTANCE=0",     val["cdr"].get("LOW_RESISTANCE", 0),     0)

# BIS counts
check("val bis BEHAVIORAL_LOCK=1",    val["bis"].get("BEHAVIORAL_LOCK", 0),    1)
check("val bis STRONG_INFLUENCE=2",   val["bis"].get("STRONG_INFLUENCE", 0),   2)
check("val bis MODERATE_INFLUENCE=4", val["bis"].get("MODERATE_INFLUENCE", 0), 4)
check("val bis WEAK_INFLUENCE=0",     val["bis"].get("WEAK_INFLUENCE", 0),     0)


# ══════════════════════════════════════════════════════════════════════════════
section("S12 — Agents")
# ══════════════════════════════════════════════════════════════════════════════
results = sys_obj.run_agents()

# PenetrationAgent
pa = results["penetration"]
check("pa agent key",              pa["agent"],                  "penetration")
check("pa deep_penetration=2",     pa["deep_penetration_count"], 2)
check("pa strong_or_deep=4",       pa["strong_or_deep_count"],   4)  # 2 DEEP + 2 STRONG
check("pa top=narrative",          pa["top_subject"],            "narrative_immersion")

# IdentityAgent
ia = results["identity"]
check("ia agent key",              ia["agent"],                  "identity")
check("ia total_alignment=1",      ia["total_alignment_count"],  1)
check("ia high_or_total=2",        ia["high_or_total_count"],    2)  # 1 TOTAL + 1 HIGH
check("ia top=tribal",             ia["top_subject"],            "tribal_identity")

# EmotionAgent
ea = results["emotion"]
check("ea agent key",              ea["agent"],                  "emotion")
check("ea extreme_activation=3",   ea["extreme_activation_count"], 3)
check("ea high_or_extreme=4",      ea["high_or_extreme_count"],   4)  # 3 EXTREME + 1 HIGH
check("ea top=outrage",            ea["top_subject"],             "outrage_cycle")

# ReinforcementAgent
ra = results["reinforcement"]
check("ra agent key",              ra["agent"],                  "reinforcement")
check("ra closed_loop=2",          ra["closed_loop_count"],      2)
check("ra strong_or_closed=3",     ra["strong_or_closed_count"], 3)  # 2 CLOSED + 1 STRONG
check("ra top=narrative",          ra["top_subject"],            "narrative_immersion")

# ResistanceAgent
resa = results["resistance"]
check("resa agent key",            resa["agent"],                "resistance")
check("resa total_resistance=3",   resa["total_resistance_count"], 3)
check("resa high_or_total=4",      resa["high_or_total_count"],   4)  # 3 TOTAL + 1 HIGH
check("resa top=tribal",           resa["top_subject"],           "tribal_identity")

# BehaviorAgent
ba = results["behavior"]
check("ba agent key",              ba["agent"],                  "behavior")
check("ba behavioral_lock=1",      ba["behavioral_lock_count"],  1)
check("ba strong_or_lock=3",       ba["strong_or_lock_count"],   3)  # 1 LOCK + 2 STRONG
check("ba top=narrative",          ba["top_subject"],            "narrative_immersion")


# ══════════════════════════════════════════════════════════════════════════════
section("S13 — CIBFS Report")
# ══════════════════════════════════════════════════════════════════════════════
report = sys_obj.report()

check("report_type=CIBR",           report["report_type"],       "CIBR")
check("module_id=cibfs",            report["module_id"],         "cibfs")
check("stack_position=18",          report["stack_position"],    18)
check("subject_count=7",            report["subject_count"],     7)
check("report top_3_cps has 3",     len(report["top_3_cps"]),    3)
check("report top_3_cps[0]",        report["top_3_cps"][0][0],   "narrative_immersion")
check("report top_3_ias[0]",        report["top_3_ias"][0][0],   "tribal_identity")
check("report top_3_eai[0]",        report["top_3_eai"][0][0],   "outrage_cycle")
check("report top_3_brls[0]",       report["top_3_brls"][0][0],  "narrative_immersion")
check("report top_3_cdr[0]",        report["top_3_cdr"][0][0],   "tribal_identity")
check("report top_3_bis[0]",        report["top_3_bis"][0][0],   "narrative_immersion")
check("report deep_pen count=2",    len(report["deep_penetration_subjects"]),     2)
check("report total_align count=1", len(report["total_alignment_subjects"]),      1)
check("report extreme_act count=3", len(report["extreme_activation_subjects"]),   3)
check("report closed_loop count=2", len(report["closed_loop_subjects"]),          2)
check("report total_resist count=3", len(report["total_resistance_subjects"]),    3)
check("report behav_lock count=1",  len(report["behavioral_lock_subjects"]),      1)
check("report crisis count=1",      len(report["crisis_subjects"]),               1)
check("report validation has cps",  "cps" in report["validation"],              True)
check("report validation has bis",  "bis" in report["validation"],              True)


# ══════════════════════════════════════════════════════════════════════════════
section("S14 — Veritaxis entry")
# ══════════════════════════════════════════════════════════════════════════════
ve = eng.veritaxis_entry()
check("ve module_id=cibfs",         ve["module_id"],       "cibfs")
check("ve stack_position=18",       ve["stack_position"],  18)
check("ve report_type=CIBR",        ve["report_type"],     "CIBR")
check("ve 6 algorithms",            len(ve["algorithms"]), 6)
check("ve 6 integrations",          len(ve["integration"]),6)
check("ve smcms in integration",    "smcms"  in ve["integration"], True)
check("ve ngids in integration",    "ngids"  in ve["integration"], True)
check("ve 7 subjects tracked",      len(ve["subjects_tracked"]), 7)
check("ve status=active",           ve["status"], "active")


# ══════════════════════════════════════════════════════════════════════════════
section("S15 — CIBFSSystem facade + by_type filter")
# ══════════════════════════════════════════════════════════════════════════════
sys2 = CIBFSSystem.load()
check("second load subject_count",  len(sys2.registry.subjects),     7)
check("second load cps records",    len(sys2.registry.cps_records),  7)

tribal_subs = reg.get_by_type(CognitionType.TRIBAL)
fear_subs   = reg.get_by_type(CognitionType.FEAR_BASED)
auth_subs   = reg.get_by_type(CognitionType.AUTHORITY)
reb_subs    = reg.get_by_type(CognitionType.REBELLION)
imm_subs    = reg.get_by_type(CognitionType.IMMERSION)
mob_subs    = reg.get_by_type(CognitionType.MOBILIZATION)
out_subs    = reg.get_by_type(CognitionType.OUTRAGE)

check("tribal count=1",             len(tribal_subs), 1)
check("fear count=1",               len(fear_subs),   1)  
check("authority count=1",          len(auth_subs),   1)
check("rebellion count=1",          len(reb_subs),    1)
check("immersion count=1",          len(imm_subs),    1)
check("mobilization count=1",       len(mob_subs),    1)
check("outrage count=1",            len(out_subs),    1)
check("tribal in tribal",           "tribal_identity"    in tribal_subs, True)
check("fear in fear_based",         "fear_based_voter"   in fear_subs, True)
check("authority in authority",     "authority_trust"    in auth_subs, True)
check("rebellion in rebellion",     "rebellion_youth"    in reb_subs, True)
check("immersion in immersion",     "narrative_immersion" in imm_subs, True)
check("mobilization in mobilization", "hope_mobilization" in mob_subs, True)
check("outrage in outrage",         "outrage_cycle"      in out_subs, True)


# ══════════════════════════════════════════════════════════════════════════════
section("FINAL RESULTS")
# ══════════════════════════════════════════════════════════════════════════════
total = PASS + FAIL
print(f"\n  PASS: {PASS}/{total}")
if FAIL:
    print(f"  FAIL: {FAIL}/{total}")
else:
    print("  ALL PASS ✓")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"