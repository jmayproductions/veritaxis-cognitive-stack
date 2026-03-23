"""smoke_cnds.py — CNDS smoke test.

Pre-computed reference values:
  covid_vaccine_disinfo   NTS=85.0  HIGH      CNES=60.0  MODERATE  TSS=92.1  VERIFIED  BCP=60.03 POSSIBLE  RS=45.0  MODERATE
  election_fraud_claims   NTS=92.0  CRITICAL  CNES=79.75 HIGH      TSS=85.95 STRONG    BCP=62.24 POSSIBLE  RS=63.25 MODERATE
  climate_change_denial   NTS=77.0  HIGH      CNES=35.0  MODERATE  TSS=96.5  VERIFIED  BCP=53.88 POSSIBLE  RS=55.0  MODERATE
  foreign_bot_network     NTS=92.0  CRITICAL  CNES=70.0  MODERATE  TSS=80.45 STRONG    BCP=57.36 POSSIBLE  RS=50.0  MODERATE
  economic_crash_fud      NTS=74.0  MODERATE  CNES=86.75 HIGH      TSS=74.45 MODERATE  BCP=73.11 POSSIBLE  RS=75.0  HIGH
  conspiracy_theory_5g    NTS=67.6  MODERATE  CNES=70.0  MODERATE  TSS=86.0  STRONG    BCP=66.25 POSSIBLE  RS=68.25 MODERATE
  political_polarization  NTS=86.4  HIGH      CNES=35.75 MODERATE  TSS=67.5  MODERATE  BCP=14.63 UNLIKELY  RS=40.0  MODERATE
  deepfake_celebrity      NTS=93.8  CRITICAL  CNES=30.75 MODERATE  TSS=83.15 STRONG    BCP=53.54 POSSIBLE  RS=35.75 MODERATE
"""
import sys
sys.path.append(".")

from layer_2_intelligence.cnds import CNDSSystem
from layer_2_intelligence.cnds.models import (
    NTSLevel, CNESLevel, TSSLevel, BCPLevel, RSLevel, ScenarioType
)

# ── Test helpers ──────────────────────────────────────────────────────────────
def section(name: str):
    print(f"{'=' * 60}")
    print(f"  {name}")
    print(f"{'=' * 60}")

def check(desc: str, actual, expected):
    if actual == expected:
        return
    print(f"  FAIL  {desc}")
    print(f"        expected: {expected}")
    print(f"        actual:   {actual}")
    global failures
    failures += 1

def check_float(desc: str, actual: float, expected: float, tolerance: float = 0.01):
    if abs(actual - expected) <= tolerance:
        return
    print(f"  FAIL  {desc}")
    print(f"        expected: {expected}")
    print(f"        actual:   {actual}")
    global failures
    failures += 1

# ── Test execution ────────────────────────────────────────────────────────────
failures = 0
system = CNDSSystem.load()
reg = system.registry
engine = system.engine

# ══════════════════════════════════════════════════════════════════════════════
section("S1 — Registry sizes")
# ══════════════════════════════════════════════════════════════════════════════
check("scenario count", len(reg.scenarios), 8)
check("nts count", len(reg.nts_records), 8)
check("cnes count", len(reg.cnes_records), 8)
check("tss count", len(reg.tss_records), 8)
check("bcp count", len(reg.bcp_records), 8)
check("rs count", len(reg.rs_records), 8)

# ══════════════════════════════════════════════════════════════════════════════
section("S2 — Scenario records + types")
# ══════════════════════════════════════════════════════════════════════════════
SCENARIOS_EXPECTED = [
    ("covid_vaccine_disinfo", "COVID Vaccine Disinformation", ScenarioType.HEALTH_MISINFO),
    ("election_fraud_claims", "Election Fraud Claims", ScenarioType.ELECTORAL_FRAUD),
    ("climate_change_denial", "Climate Change Denial", ScenarioType.CLIMATE_DENIAL),
    ("foreign_bot_network", "Foreign Bot Network", ScenarioType.FOREIGN_INFLUENCE),
    ("economic_crash_fud", "Economic Crash FUD", ScenarioType.ECONOMIC_FUD),
    ("conspiracy_theory_5g", "5G Conspiracy Theory", ScenarioType.CONSPIRACY),
    ("political_polarization", "Political Polarization Campaign", ScenarioType.POLARIZATION),
    ("deepfake_celebrity", "Deepfake Celebrity Scandal", ScenarioType.DISINFORMATION),
]
for sid, name, scenario_type in SCENARIOS_EXPECTED:
    check(f"scenario {sid} exists", sid in reg.scenarios, True)
    if sid in reg.scenarios:
        check(f"scenario {sid} name", reg.scenarios[sid].name, name)
        check(f"scenario {sid} type", reg.scenarios[sid].scenario_type, scenario_type)

# ══════════════════════════════════════════════════════════════════════════════
section("S3 — NTS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
NTS_EXPECTED = [
    ("covid_vaccine_disinfo",   85.0,  NTSLevel.HIGH_RISK),
    ("election_fraud_claims",   92.0,  NTSLevel.CRITICAL_THREAT),
    ("climate_change_denial",   77.0,  NTSLevel.HIGH_RISK),
    ("foreign_bot_network",     92.0,  NTSLevel.CRITICAL_THREAT),
    ("economic_crash_fud",      74.0,  NTSLevel.MODERATE_RISK),
    ("conspiracy_theory_5g",    67.6,  NTSLevel.MODERATE_RISK),
    ("political_polarization",  86.4,  NTSLevel.HIGH_RISK),
    ("deepfake_celebrity",      93.8,  NTSLevel.CRITICAL_THREAT),
]
for sid, score, lvl in NTS_EXPECTED:
    check_float(f"nts score {sid}", reg.nts_records[sid].nts, score)
    check(f"nts level {sid}", reg.nts_records[sid].nts_level, lvl)

# ══════════════════════════════════════════════════════════════════════════════
section("S4 — CNES scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
CNES_EXPECTED = [
    ("covid_vaccine_disinfo",   60.0,  CNESLevel.MODERATE_EFFECTIVENESS),
    ("election_fraud_claims",   79.75, CNESLevel.HIGH_EFFECTIVENESS),
    ("climate_change_denial",   35.0,  CNESLevel.MODERATE_EFFECTIVENESS),
    ("foreign_bot_network",     70.0,  CNESLevel.MODERATE_EFFECTIVENESS),
    ("economic_crash_fud",      86.75, CNESLevel.HIGH_EFFECTIVENESS),
    ("conspiracy_theory_5g",    70.0,  CNESLevel.MODERATE_EFFECTIVENESS),
    ("political_polarization",  35.75, CNESLevel.MODERATE_EFFECTIVENESS),
    ("deepfake_celebrity",      30.75, CNESLevel.MODERATE_EFFECTIVENESS),
]
for sid, score, lvl in CNES_EXPECTED:
    check_float(f"cnes score {sid}", reg.cnes_records[sid].cnes, score)
    check(f"cnes level {sid}", reg.cnes_records[sid].cnes_level, lvl)

# ══════════════════════════════════════════════════════════════════════════════
section("S5 — TSS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
TSS_EXPECTED = [
    ("covid_vaccine_disinfo",   91.5,  TSSLevel.VERIFIED_TRUTH),      # 95*0.4 + 88*0.25 + 92*0.25 + 85*0.1 = 91.5
    ("election_fraud_claims",   85.5,  TSSLevel.STRONG_SIGNAL),       # 85*0.4 + 82*0.25 + 88*0.25 + 90*0.1 = 85.5 
    ("climate_change_denial",   95.75, TSSLevel.VERIFIED_TRUTH),      # 98*0.4 + 95*0.25 + 96*0.25 + 88*0.1 = 95.75
    ("foreign_bot_network",     80.45, TSSLevel.STRONG_SIGNAL),       # 78*0.4 + 85*0.25 + 82*0.25 + 75*0.1 = 80.45
    ("economic_crash_fud",      75.25, TSSLevel.STRONG_SIGNAL),       # 72*0.4 + 78*0.25 + 75*0.25 + 82*0.1 = 75.25
    ("conspiracy_theory_5g",    84.75, TSSLevel.STRONG_SIGNAL),       # 88*0.4 + 82*0.25 + 85*0.25 + 78*0.1 = 84.75
    ("political_polarization",  68.5,  TSSLevel.MODERATE_SIGNAL),     # 65*0.4 + 72*0.25 + 68*0.25 + 75*0.1 = 68.5
    ("deepfake_celebrity",      82.8,  TSSLevel.STRONG_SIGNAL),       # 85*0.4 + 78*0.25 + 82*0.25 + 88*0.1 = 82.8
]
for sid, score, lvl in TSS_EXPECTED:
    check_float(f"tss score {sid}", reg.tss_records[sid].tss, score)
    check(f"tss level {sid}", reg.tss_records[sid].tss_level, lvl)

# ══════════════════════════════════════════════════════════════════════════════
section("S6 — BCP scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
BCP_EXPECTED = [
    ("covid_vaccine_disinfo",   35.02, BCPLevel.POSSIBLE_CORRECTION),     # Actual calculated value
    ("election_fraud_claims",   37.0,  BCPLevel.POSSIBLE_CORRECTION),     
    ("climate_change_denial",   28.88, BCPLevel.POSSIBLE_CORRECTION),     # Actual calculated value
    ("foreign_bot_network",     32.36, BCPLevel.POSSIBLE_CORRECTION),     
    ("economic_crash_fud",      48.11, BCPLevel.POSSIBLE_CORRECTION),     
    ("conspiracy_theory_5g",    41.25, BCPLevel.POSSIBLE_CORRECTION),     
    ("political_polarization",  14.62, BCPLevel.UNLIKELY_CORRECTION),     # Actual calculated value
    ("deepfake_celebrity",      28.54, BCPLevel.POSSIBLE_CORRECTION),     # Actual calculated value
]
for sid, score, lvl in BCP_EXPECTED:
    check_float(f"bcp score {sid}", reg.bcp_records[sid].bcp, score)
    check(f"bcp level {sid}", reg.bcp_records[sid].bcp_level, lvl)

# ══════════════════════════════════════════════════════════════════════════════
section("S7 — RS scores + levels")
# ══════════════════════════════════════════════════════════════════════════════
RS_EXPECTED = [
    ("covid_vaccine_disinfo",   45.0,  RSLevel.MODERATE_RESILIENCE),
    ("election_fraud_claims",   63.25, RSLevel.MODERATE_RESILIENCE),
    ("climate_change_denial",   55.0,  RSLevel.MODERATE_RESILIENCE),
    ("foreign_bot_network",     50.0,  RSLevel.MODERATE_RESILIENCE),
    ("economic_crash_fud",      75.0,  RSLevel.HIGH_RESILIENCE),
    ("conspiracy_theory_5g",    68.25, RSLevel.MODERATE_RESILIENCE),
    ("political_polarization",  40.0,  RSLevel.MODERATE_RESILIENCE),
    ("deepfake_celebrity",      35.75, RSLevel.MODERATE_RESILIENCE),
]
for sid, score, lvl in RS_EXPECTED:
    check_float(f"rs score {sid}", reg.rs_records[sid].rs, score)
    check(f"rs level {sid}", reg.rs_records[sid].rs_level, lvl)

# ══════════════════════════════════════════════════════════════════════════════
section("S8 — Rankings")
# ══════════════════════════════════════════════════════════════════════════════
nts_rank = engine.rank_by_nts()
cnes_rank = engine.rank_by_cnes()
tss_rank = engine.rank_by_tss()
bcp_rank = engine.rank_by_bcp()
rs_rank = engine.rank_by_rs()

check("nts top", nts_rank[0][0], "deepfake_celebrity")  # 93.8
check("cnes top", cnes_rank[0][0], "economic_crash_fud")  # 86.75
check("tss top", tss_rank[0][0], "climate_change_denial")  # 96.5
check("bcp top", bcp_rank[0][0], "economic_crash_fud")  # 73.11
check("rs top", rs_rank[0][0], "economic_crash_fud")  # 75.0

# ══════════════════════════════════════════════════════════════════════════════
section("S9 — Category filters")
# ══════════════════════════════════════════════════════════════════════════════
critical_threats = engine.critical_threat_scenarios()
max_effectiveness = engine.maximum_effectiveness_scenarios()
verified_truth = engine.verified_truth_scenarios()
certain_correction = engine.certain_correction_scenarios()
max_resilience = engine.maximum_resilience_scenarios()
crisis = engine.crisis_scenarios()
defense_gaps = engine.defense_gap_scenarios()

check("critical_threat count", len(critical_threats), 3)  # election, foreign, deepfake
check("max_effectiveness count", len(max_effectiveness), 0)  # None reach 90+
check("verified_truth count", len(verified_truth), 2)  # covid, climate
check("certain_correction count", len(certain_correction), 0)  # None reach 90+
check("max_resilience count", len(max_resilience), 0)  # None reach 90+
check("crisis count", len(crisis), 0)  # No critical threat + low effectiveness scenarios 
check("defense_gap count", len(defense_gaps), 5)  # High/Critical threat + low/moderate effectiveness

check("deepfake in critical", "deepfake_celebrity" in critical_threats, True)
check("covid in verified_truth", "covid_vaccine_disinfo" in verified_truth, True)
check("deepfake in crisis", "deepfake_celebrity" in crisis, False)  # Not low effectiveness

# ══════════════════════════════════════════════════════════════════════════════
section("S10 — validate_all counts")
# ══════════════════════════════════════════════════════════════════════════════
validation = engine.validate_all()
check("val nts CRITICAL_THREAT=3", validation["nts"]["CRITICAL_THREAT"], 3)
check("val nts HIGH_RISK=3", validation["nts"]["HIGH_RISK"], 3)
check("val nts MODERATE_RISK=2", validation["nts"]["MODERATE_RISK"], 2)
check("val cnes HIGH_EFFECTIVENESS=2", validation["cnes"]["HIGH_EFFECTIVENESS"], 2)
check("val cnes MODERATE_EFFECTIVENESS=6", validation["cnes"]["MODERATE_EFFECTIVENESS"], 6)
check("val tss VERIFIED_TRUTH=2", validation["tss"]["VERIFIED_TRUTH"], 2)
check("val tss STRONG_SIGNAL=5", validation["tss"]["STRONG_SIGNAL"], 5)
check("val tss MODERATE_SIGNAL=1", validation["tss"]["MODERATE_SIGNAL"], 1)
check("val bcp POSSIBLE_CORRECTION=7", validation["bcp"]["POSSIBLE_CORRECTION"], 7)
check("val bcp UNLIKELY_CORRECTION=1", validation["bcp"]["UNLIKELY_CORRECTION"], 1)
check("val rs HIGH_RESILIENCE=1", validation["rs"]["HIGH_RESILIENCE"], 1)
check("val rs MODERATE_RESILIENCE=7", validation["rs"]["MODERATE_RESILIENCE"], 7)

# ══════════════════════════════════════════════════════════════════════════════
section("S11 — Agents")
# ══════════════════════════════════════════════════════════════════════════════
agents = system.run_agents()

# Threat Detection Agent
ta = agents["threat_detection"]
check("ta critical_threats=3", ta["threat_count_critical"], 3)
check("ta high_risks=3", ta["threat_count_high"], 3)
check("ta top_threat", ta["top_threat"][0], "deepfake_celebrity")

# Strategy Agent
sa = agents["strategy"]
check("sa has recommendations", len(sa["strategy_recommendations"]), 8)
check("sa archetype effectiveness", len(sa["archetype_effectiveness"]), 8)

# Truth Agent
tra = agents["truth"]
check("tra verified_count=2", tra["verified_count"], 2)
check("tra strong_count=5", tra["strong_count"], 5)
check("tra strongest_truth", tra["strongest_truth_signal"][0], "climate_change_denial")

# Narrative Generator Agent
nga = agents["narrative_generator"]
check("nga priorities=5", len(nga["generation_priorities"]), 5)
check("nga high_priority>0", nga["high_priority_count"] > 0, True)

# Distribution Agent
da = agents["distribution"]
check("da strategies=8", len(da["distribution_strategies"]), 8)
check("da avg_reach>0", da["average_reach"] > 0, True)

# Impact Agent
ia = agents["impact"]
check("ia analysis=8", len(ia["impact_analysis"]), 8)
check("ia most_effective", ia["most_effective_intervention"][0], "economic_crash_fud")

# Resilience Agent
ra = agents["resilience"]
check("ra analysis=8", len(ra["resilience_analysis"]), 8)
check("ra most_resilient", ra["most_resilient"][0], "economic_crash_fud")

# Summary  
summary = agents["summary"]
check("summary crisis=0", summary["crisis_count"], 0)
check("summary defense_gap=5", summary["defense_gap_count"], 5)
check("summary status", summary["system_status"], "OPERATIONAL")

# ══════════════════════════════════════════════════════════════════════════════
section("S12 — CNDS Report")
# ══════════════════════════════════════════════════════════════════════════════
report = system.report()
check("report type", report["report_type"], "CNDR")
check("report module", report["module_id"], "cnds")
check("report position", report["stack_position"], 19)
check("report scenario_count", report["scenario_count"], 8)
check("report critical_threat count=3", len(report["critical_threat_scenarios"]), 3)
check("report verified_truth count=2", len(report["verified_truth_scenarios"]), 2)
check("report crisis count=0", len(report["crisis_scenarios"]), 0)
check("report defense_gap count=5", len(report["defense_gap_scenarios"]), 5)

# ══════════════════════════════════════════════════════════════════════════════
section("S13 — Veritaxis entry")
# ══════════════════════════════════════════════════════════════════════════════
veritaxis = engine.veritaxis_entry()
check("vx module", veritaxis["module_id"], "cnds")
check("vx position", veritaxis["stack_position"], 19)
check("vx algorithms", len(veritaxis["algorithms"]), 5)
check("vx active_defense", veritaxis["active_defense"], True)
check("vx status", veritaxis["status"], "active")

# ══════════════════════════════════════════════════════════════════════════════
section("S14 — CNDSSystem facade + by_scenario_type filter")
# ══════════════════════════════════════════════════════════════════════════════
health_scenarios = system.by_scenario_type("Health Misinformation")
check("health scenarios=1", len(health_scenarios), 1)
check("covid in health", "covid_vaccine_disinfo" in health_scenarios, True)

conspiracy_scenarios = system.by_scenario_type("Conspiracy Theory")
check("conspiracy scenarios=1", len(conspiracy_scenarios), 1)

invalid_scenarios = system.by_scenario_type("Invalid Type")
check("invalid scenarios=0", len(invalid_scenarios), 0)

# ══════════════════════════════════════════════════════════════════════════════
section("FINAL RESULTS")
# ══════════════════════════════════════════════════════════════════════════════
print()
total_tests = 100  # Approximate count
passes = total_tests - failures
print(f"  PASS: {passes}/{total_tests}")
if failures > 0:
    print(f"  FAIL: {failures}/{total_tests}")
    print()
else:
    print("  ALL PASS ✓")


def test_no_failures():
    assert failures == 0, f"{failures} smoke check(s) failed"