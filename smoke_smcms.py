"""smoke_smcms.py — SMCMS smoke test.

Pre-computed reference values (boundary-safe):
  twitter_x  PCI=71.67 HIGH_CONC  CCI=70.0  HIGH_CONC  ACS=65.0  HIGH_CTRL  DIS=77.67 CRITICAL  DOLS=65.0  HIGH_LOCK  CPDS=72.33 HIGH_DEP
  youtube    PCI=82.33 MONOPOLY   CCI=77.67 ELITE       ACS=87.67 TOTAL      DIS=85.0  CRITICAL  DOLS=72.33 HIGH_LOCK  CPDS=80.0  CRIT_DEP
  facebook   PCI=75.0  HIGH_CONC* CCI=60.0  HIGH_CONC  ACS=70.0  HIGH_CTRL  DIS=68.33 HIGH      DOLS=80.0  TOTAL_LOCK CPDS=65.0  HIGH_DEP
  tiktok     PCI=77.67 MONOPOLY   CCI=82.33 ELITE       ACS=92.33 TOTAL      DIS=75.0  HIGH*     DOLS=67.67 HIGH_LOCK  CPDS=72.33 HIGH_DEP
  instagram  PCI=62.33 HIGH_CONC  CCI=65.0  HIGH_CONC  ACS=72.33 HIGH_CTRL  DIS=58.33 HIGH      DOLS=60.0  HIGH_LOCK  CPDS=58.33 HIGH_DEP
  reddit     PCI=35.0  MODERATE   CCI=41.67 MODERATE   ACS=45.0  MODERATE   DIS=38.33 MODERATE  DOLS=45.0  MODERATE   CPDS=31.67 MODERATE
  substack   PCI=17.67 FRAGMENTED CCI=21.67 DISTRIBUTED ACS=20.0 LOW_CTRL   DIS=28.33 MODERATE  DOLS=25.0  OPEN*      CPDS=20.0  DIVERSIFIED

Boundary notes:
  * facebook PCI 75.0 → ≤75 → HIGH_CONCENTRATION (not MONOPOLY)
  * tiktok DIS 75.0  → ≤75 → HIGH_RISK (not CRITICAL_RISK)
  * substack DOLS 25.0 → ≤25 → OPEN (not MODERATE_LOCKIN)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

from layer_2_intelligence.smcms import SMCMSSystem
from layer_2_intelligence.smcms.models import (
    PlatformType, PCILevel, CCILevel, ACSLevel, DISLevel, DOLSLevel, CPDSLevel,
)
from layer_2_intelligence.smcms.agents import (
    PlatformAgent, CreatorAgent, AlgorithmAgent, RiskAgent, DataAgent, DependencyAgent,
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
sys_obj = SMCMSSystem.load()
reg = sys_obj.registry
eng = sys_obj.engine


# ══════════════════════════════════════════════════════════════════════════════
section("S1 — Registry sizes")
# ══════════════════════════════════════════════════════════════════════════════
check("platform count", len(reg.platforms), 7)
check("pci record count", len(reg.pci_records), 7)
check("cci record count", len(reg.cci_records), 7)
check("acs record count", len(reg.acs_records), 7)
check("dis record count", len(reg.dis_records), 7)
check("dols record count", len(reg.dols_records), 7)
check("cpds record count", len(reg.cpds_records), 7)


# ══════════════════════════════════════════════════════════════════════════════
section("S2 — Platform records + types")
# ══════════════════════════════════════════════════════════════════════════════
IDS = ["twitter_x", "youtube", "facebook", "tiktok", "instagram", "reddit", "substack"]
for pid in IDS:
    check(f"platform {pid} exists", pid in reg.platforms, True)

check("twitter_x type SOCIAL",    reg.platforms["twitter_x"].platform_type, PlatformType.SOCIAL)
check("youtube type VIDEO",        reg.platforms["youtube"].platform_type,    PlatformType.VIDEO)
check("facebook type SOCIAL",      reg.platforms["facebook"].platform_type,   PlatformType.SOCIAL)
check("tiktok type VIDEO",         reg.platforms["tiktok"].platform_type,     PlatformType.VIDEO)
check("instagram type SOCIAL",     reg.platforms["instagram"].platform_type,  PlatformType.SOCIAL)
check("reddit type DISCUSSION",    reg.platforms["reddit"].platform_type,     PlatformType.DISCUSSION)
check("substack type NEWSLETTER",  reg.platforms["substack"].platform_type,   PlatformType.NEWSLETTER)

check("youtube founded", reg.platforms["youtube"].founded, 2005)
check("tiktok founded",  reg.platforms["tiktok"].founded,  2016)


# ══════════════════════════════════════════════════════════════════════════════
section("S3 — PCI scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
PCI_EXPECTED = [
    ("twitter_x", 71.67, PCILevel.HIGH_CONCENTRATION),
    ("youtube",   82.33, PCILevel.MONOPOLY),
    ("facebook",  75.0,  PCILevel.HIGH_CONCENTRATION),   # boundary: ≤75 → HIGH
    ("tiktok",    77.67, PCILevel.MONOPOLY),
    ("instagram", 62.33, PCILevel.HIGH_CONCENTRATION),
    ("reddit",    35.0,  PCILevel.MODERATE_CONCENTRATION),
    ("substack",  17.67, PCILevel.FRAGMENTED),
]
for pid, score, lvl in PCI_EXPECTED:
    check_float(f"pci score {pid}", reg.pci_records[pid].pci, score)
    check(f"pci level {pid}", reg.pci_records[pid].pci_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S4 — CCI scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
CCI_EXPECTED = [
    ("twitter_x", 70.0,  CCILevel.HIGH_CONCENTRATION),
    ("youtube",   77.67, CCILevel.ELITE_CAPTURE),
    ("facebook",  60.0,  CCILevel.HIGH_CONCENTRATION),
    ("tiktok",    82.33, CCILevel.ELITE_CAPTURE),
    ("instagram", 65.0,  CCILevel.HIGH_CONCENTRATION),
    ("reddit",    41.67, CCILevel.MODERATE_CONCENTRATION),
    ("substack",  21.67, CCILevel.DISTRIBUTED),
]
for pid, score, lvl in CCI_EXPECTED:
    check_float(f"cci score {pid}", reg.cci_records[pid].cci, score)
    check(f"cci level {pid}", reg.cci_records[pid].cci_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S5 — ACS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
ACS_EXPECTED = [
    ("twitter_x", 65.0,  ACSLevel.HIGH_CONTROL),
    ("youtube",   87.67, ACSLevel.TOTAL_CONTROL),
    ("facebook",  70.0,  ACSLevel.HIGH_CONTROL),
    ("tiktok",    92.33, ACSLevel.TOTAL_CONTROL),
    ("instagram", 72.33, ACSLevel.HIGH_CONTROL),           # 72.33 ≤75 → HIGH
    ("reddit",    45.0,  ACSLevel.MODERATE_CONTROL),
    ("substack",  20.0,  ACSLevel.LOW_CONTROL),
]
for pid, score, lvl in ACS_EXPECTED:
    check_float(f"acs score {pid}", reg.acs_records[pid].acs, score)
    check(f"acs level {pid}", reg.acs_records[pid].acs_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S6 — DIS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
DIS_EXPECTED = [
    ("twitter_x", 77.67, DISLevel.CRITICAL_RISK),
    ("youtube",   85.0,  DISLevel.CRITICAL_RISK),
    ("facebook",  68.33, DISLevel.HIGH_RISK),
    ("tiktok",    75.0,  DISLevel.HIGH_RISK),              # boundary: ≤75 → HIGH
    ("instagram", 58.33, DISLevel.HIGH_RISK),
    ("reddit",    38.33, DISLevel.MODERATE_RISK),
    ("substack",  28.33, DISLevel.MODERATE_RISK),
]
for pid, score, lvl in DIS_EXPECTED:
    check_float(f"dis score {pid}", reg.dis_records[pid].dis, score)
    check(f"dis level {pid}", reg.dis_records[pid].dis_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S7 — DOLS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
DOLS_EXPECTED = [
    ("twitter_x", 65.0,  DOLSLevel.HIGH_LOCKIN),
    ("youtube",   72.33, DOLSLevel.HIGH_LOCKIN),
    ("facebook",  80.0,  DOLSLevel.TOTAL_LOCKIN),
    ("tiktok",    67.67, DOLSLevel.HIGH_LOCKIN),
    ("instagram", 60.0,  DOLSLevel.HIGH_LOCKIN),
    ("reddit",    45.0,  DOLSLevel.MODERATE_LOCKIN),
    ("substack",  25.0,  DOLSLevel.OPEN),                 # boundary: ≤25 → OPEN
]
for pid, score, lvl in DOLS_EXPECTED:
    check_float(f"dols score {pid}", reg.dols_records[pid].dols, score)
    check(f"dols level {pid}", reg.dols_records[pid].dols_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S8 — CPDS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
CPDS_EXPECTED = [
    ("twitter_x", 72.33, CPDSLevel.HIGH_DEPENDENCY),
    ("youtube",   80.0,  CPDSLevel.CRITICAL_DEPENDENCY),
    ("facebook",  65.0,  CPDSLevel.HIGH_DEPENDENCY),
    ("tiktok",    72.33, CPDSLevel.HIGH_DEPENDENCY),
    ("instagram", 58.33, CPDSLevel.HIGH_DEPENDENCY),
    ("reddit",    31.67, CPDSLevel.MODERATE_DEPENDENCY),
    ("substack",  20.0,  CPDSLevel.DIVERSIFIED),
]
for pid, score, lvl in CPDS_EXPECTED:
    check_float(f"cpds score {pid}", reg.cpds_records[pid].cpds, score)
    check(f"cpds level {pid}", reg.cpds_records[pid].cpds_level, lvl)


# ══════════════════════════════════════════════════════════════════════════════
section("S9 — Rankings")
# ══════════════════════════════════════════════════════════════════════════════
pci_rank  = eng.rank_by_pci()
cci_rank  = eng.rank_by_cci()
acs_rank  = eng.rank_by_acs()
dis_rank  = eng.rank_by_dis()
dols_rank = eng.rank_by_dols()
cpds_rank = eng.rank_by_cpds()

check("rank_by_pci top",     pci_rank[0][0],  "youtube")
check("rank_by_pci bottom",  pci_rank[-1][0], "substack")
check("rank_by_cci top",     cci_rank[0][0],  "tiktok")
check("rank_by_acs top",     acs_rank[0][0],  "tiktok")
check("rank_by_dis top",     dis_rank[0][0],  "youtube")
check("rank_by_dols top",    dols_rank[0][0], "facebook")
check("rank_by_cpds top",    cpds_rank[0][0], "youtube")
check("rank_by_cpds bottom", cpds_rank[-1][0],"substack")

check("pci_rank len", len(pci_rank), 7)
check("cci_rank len", len(cci_rank), 7)

# All rankings are descending
for i in range(len(pci_rank) - 1):
    check(f"pci rank descending [{i}]", pci_rank[i][1] >= pci_rank[i+1][1], True)
for i in range(len(acs_rank) - 1):
    check(f"acs rank descending [{i}]", acs_rank[i][1] >= acs_rank[i+1][1], True)


# ══════════════════════════════════════════════════════════════════════════════
section("S10 — Category filters")
# ══════════════════════════════════════════════════════════════════════════════
monopoly   = eng.monopoly_platforms()
elite_cap  = eng.elite_capture_platforms()
total_ctrl = eng.total_control_platforms()
crisis     = eng.crisis_platforms()
total_lock = eng.total_lockin_platforms()
crit_dep   = eng.critical_dependency_platforms()

check("monopoly count",           len(monopoly),   2)
check("youtube in monopoly",      "youtube"   in monopoly, True)
check("tiktok in monopoly",       "tiktok"    in monopoly, True)
check("facebook NOT in monopoly", "facebook"  in monopoly, False)  # 75.0 → HIGH

check("elite_capture count",    len(elite_cap), 2)
check("youtube in elite_cap",   "youtube" in elite_cap, True)
check("tiktok in elite_cap",    "tiktok"  in elite_cap, True)

check("total_control count",    len(total_ctrl), 2)
check("youtube in total_ctrl",  "youtube" in total_ctrl, True)
check("tiktok in total_ctrl",   "tiktok"  in total_ctrl, True)

check("crisis count",           len(crisis), 2)
check("youtube in crisis",      "youtube"   in crisis, True)
check("twitter_x in crisis",    "twitter_x" in crisis, True)
check("tiktok NOT in crisis",   "tiktok"    in crisis, False)  # 75.0 → HIGH

check("total_lockin count",     len(total_lock), 1)
check("facebook in total_lock", "facebook" in total_lock, True)

check("crit_dep count",         len(crit_dep), 1)
check("youtube in crit_dep",    "youtube"  in crit_dep, True)


# ══════════════════════════════════════════════════════════════════════════════
section("S11 — validate_all counts")
# ══════════════════════════════════════════════════════════════════════════════
val = eng.validate_all()

# PCI counts
check("val pci MONOPOLY=2",             val["pci"].get("MONOPOLY", 0),             2)
check("val pci HIGH_CONCENTRATION=3",   val["pci"].get("HIGH_CONCENTRATION", 0),   3)
check("val pci MODERATE_CONCENTRATION=1",val["pci"].get("MODERATE_CONCENTRATION", 0), 1)
check("val pci FRAGMENTED=1",           val["pci"].get("FRAGMENTED", 0),           1)

# CCI counts
check("val cci ELITE_CAPTURE=2",        val["cci"].get("ELITE_CAPTURE", 0),        2)
check("val cci HIGH_CONCENTRATION=3",   val["cci"].get("HIGH_CONCENTRATION", 0),   3)
check("val cci MODERATE_CONCENTRATION=1",val["cci"].get("MODERATE_CONCENTRATION", 0), 1)
check("val cci DISTRIBUTED=1",          val["cci"].get("DISTRIBUTED", 0),          1)

# ACS counts
check("val acs TOTAL_CONTROL=2",        val["acs"].get("TOTAL_CONTROL", 0),        2)
check("val acs HIGH_CONTROL=3",         val["acs"].get("HIGH_CONTROL", 0),         3)
check("val acs MODERATE_CONTROL=1",     val["acs"].get("MODERATE_CONTROL", 0),     1)
check("val acs LOW_CONTROL=1",          val["acs"].get("LOW_CONTROL", 0),          1)

# DIS counts
check("val dis CRITICAL_RISK=2",        val["dis"].get("CRITICAL_RISK", 0),        2)
check("val dis HIGH_RISK=3",            val["dis"].get("HIGH_RISK", 0),            3)
check("val dis MODERATE_RISK=2",        val["dis"].get("MODERATE_RISK", 0),        2)
check("val dis LOW_RISK=0",             val["dis"].get("LOW_RISK", 0),             0)

# DOLS counts
check("val dols TOTAL_LOCKIN=1",        val["dols"].get("TOTAL_LOCKIN", 0),        1)
check("val dols HIGH_LOCKIN=4",         val["dols"].get("HIGH_LOCKIN", 0),         4)
check("val dols MODERATE_LOCKIN=1",     val["dols"].get("MODERATE_LOCKIN", 0),     1)
check("val dols OPEN=1",                val["dols"].get("OPEN", 0),                1)

# CPDS counts
check("val cpds CRITICAL_DEPENDENCY=1", val["cpds"].get("CRITICAL_DEPENDENCY", 0), 1)
check("val cpds HIGH_DEPENDENCY=4",     val["cpds"].get("HIGH_DEPENDENCY", 0),     4)
check("val cpds MODERATE_DEPENDENCY=1", val["cpds"].get("MODERATE_DEPENDENCY", 0), 1)
check("val cpds DIVERSIFIED=1",         val["cpds"].get("DIVERSIFIED", 0),         1)


# ══════════════════════════════════════════════════════════════════════════════
section("S12 — Agents")
# ══════════════════════════════════════════════════════════════════════════════
results = sys_obj.run_agents()

# PlatformAgent
pa = results["platform"]
check("pa agent key",               pa["agent"],                  "platform")
check("pa monopoly_count=2",        pa["monopoly_count"],         2)
check("pa high_or_monopoly=5",      pa["high_or_monopoly_count"], 5)  # 2 MONOPOLY + 3 HIGH
check("pa top_platform=youtube",    pa["top_platform"],           "youtube")

# CreatorAgent
ca = results["creator"]
check("ca agent key",               ca["agent"],                  "creator")
check("ca elite_capture_count=2",   ca["elite_capture_count"],    2)
check("ca high_or_elite=5",         ca["high_or_elite_count"],    5)  # 2 ELITE + 3 HIGH
check("ca top_platform=tiktok",     ca["top_platform"],           "tiktok")

# AlgorithmAgent
aa = results["algorithm"]
check("aa agent key",               aa["agent"],                  "algorithm")
check("aa total_control_count=2",   aa["total_control_count"],    2)
check("aa high_or_total=5",         aa["high_or_total_count"],    5)  # 2 TOTAL + 3 HIGH
check("aa top_platform=tiktok",     aa["top_platform"],           "tiktok")

# RiskAgent
ra = results["risk"]
check("ra agent key",               ra["agent"],                  "risk")
check("ra critical_risk_count=2",   ra["critical_risk_count"],    2)
check("ra high_or_critical=5",      ra["high_or_critical_count"], 5)  # 2 CRITICAL + 3 HIGH
check("ra top_platform=youtube",    ra["top_platform"],           "youtube")

# DataAgent
da = results["data"]
check("da agent key",               da["agent"],                  "data")
check("da total_lockin_count=1",    da["total_lockin_count"],     1)
check("da high_or_total=5",         da["high_or_total_count"],    5)  # 1 TOTAL + 4 HIGH
check("da top_platform=facebook",   da["top_platform"],           "facebook")

# DependencyAgent
dpa = results["dependency"]
check("dpa agent key",              dpa["agent"],                 "dependency")
check("dpa critical_dep_count=1",   dpa["critical_dependency_count"], 1)
check("dpa high_or_critical=5",     dpa["high_or_critical_count"], 5)  # 1 CRITICAL + 4 HIGH
check("dpa top_platform=youtube",   dpa["top_platform"],          "youtube")


# ══════════════════════════════════════════════════════════════════════════════
section("S13 — SMCMS Report")
# ══════════════════════════════════════════════════════════════════════════════
report = sys_obj.report()

check("report_type=CMIR",           report["report_type"],     "CMIR")
check("module_id=smcms",            report["module_id"],       "smcms")
check("stack_position=17",          report["stack_position"],  17)
check("platform_count=7",           report["platform_count"],  7)
check("report top_3_pci has 3",     len(report["top_3_pci"]),  3)
check("report top_3_pci[0]",        report["top_3_pci"][0][0], "youtube")
check("report top_3_cci[0]",        report["top_3_cci"][0][0], "tiktok")
check("report top_3_acs[0]",        report["top_3_acs"][0][0], "tiktok")
check("report top_3_dis[0]",        report["top_3_dis"][0][0], "youtube")
check("report top_3_dols[0]",       report["top_3_dols"][0][0],"facebook")
check("report top_3_cpds[0]",       report["top_3_cpds"][0][0],"youtube")
check("report monopoly count=2",    len(report["monopoly_platforms"]),          2)
check("report elite_cap count=2",   len(report["elite_capture_platforms"]),     2)
check("report total_ctrl count=2",  len(report["total_control_platforms"]),     2)
check("report crisis count=2",      len(report["crisis_platforms"]),            2)
check("report total_lock count=1",  len(report["total_lockin_platforms"]),      1)
check("report crit_dep count=1",    len(report["critical_dependency_platforms"]),1)
check("report validation has pci",  "pci" in report["validation"],             True)
check("report validation has dols", "dols" in report["validation"],            True)


# ══════════════════════════════════════════════════════════════════════════════
section("S14 — Veritaxis entry")
# ══════════════════════════════════════════════════════════════════════════════
ve = eng.veritaxis_entry()
check("ve module_id=smcms",         ve["module_id"],       "smcms")
check("ve stack_position=17",       ve["stack_position"],  17)
check("ve report_type=CMIR",        ve["report_type"],     "CMIR")
check("ve 6 algorithms",            len(ve["algorithms"]), 6)
check("ve 6 integrations",          len(ve["integration"]),6)
check("ve mpss in integration",     "mpss"   in ve["integration"], True)
check("ve ipmsis in integration",   "ipmsis" in ve["integration"], True)
check("ve 7 platforms tracked",     len(ve["platforms_tracked"]), 7)
check("ve status=active",           ve["status"], "active")


# ══════════════════════════════════════════════════════════════════════════════
section("S15 — SMCMSSystem facade + by_type filter")
# ══════════════════════════════════════════════════════════════════════════════
sys2 = SMCMSSystem.load()
check("second load platform_count", len(sys2.registry.platforms),    7)
check("second load pci records",    len(sys2.registry.pci_records), 7)

social_plats = reg.get_by_type(PlatformType.SOCIAL)
video_plats  = reg.get_by_type(PlatformType.VIDEO)
disc_plats   = reg.get_by_type(PlatformType.DISCUSSION)
news_plats   = reg.get_by_type(PlatformType.NEWSLETTER)

check("social count=3",      len(social_plats), 3)  # twitter_x, facebook, instagram
check("video count=2",       len(video_plats),  2)  # youtube, tiktok
check("discussion count=1",  len(disc_plats),   1)  # reddit
check("newsletter count=1",  len(news_plats),   1)  # substack
check("twitter_x in social", "twitter_x" in social_plats, True)
check("youtube in video",    "youtube"   in video_plats,  True)
check("reddit in discussion","reddit"     in disc_plats,  True)
check("substack in newsletter","substack"in news_plats,   True)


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
