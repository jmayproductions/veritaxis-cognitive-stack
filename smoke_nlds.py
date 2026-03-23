"""smoke_nlds.py — NLDS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.nlds import NLDSSystem
from layer_2_intelligence.nlds.models import LifecycleStage, HLLevel, DRLevel, RPLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = NLDSSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("7 narratives",   len(r.narratives)  == 7)
chk("7 hl_records",   len(r.hl_records)  == 7)
chk("7 dr_records",   len(r.dr_records)  == 7)
chk("7 rp_records",   len(r.rp_records)  == 7)

sec("S2: Narrative records + stage")
chk("ai_threat EMERGENCE",         r.narratives["ai_threat_narrative"].stage        == LifecycleStage.EMERGENCE)
chk("climate_emergency GROWTH",    r.narratives["climate_emergency"].stage           == LifecycleStage.GROWTH)
chk("great_replacement GROWTH",    r.narratives["great_replacement_theory"].stage   == LifecycleStage.GROWTH)
chk("covid_lab_leak PEAK",         r.narratives["covid_lab_leak"].stage              == LifecycleStage.PEAK)
chk("qanon DECLINE",               r.narratives["qanon_narrative"].stage            == LifecycleStage.DECLINE)
chk("russiagate RESIDUAL",         r.narratives["russiagate_narrative"].stage        == LifecycleStage.RESIDUAL)
chk("stolen_election RESIDUAL",    r.narratives["stolen_election_2020"].stage       == LifecycleStage.RESIDUAL)
chk("1 EMERGENCE stage",           len(s.narratives_by_stage(LifecycleStage.EMERGENCE)) == 1)
chk("2 GROWTH stages",             len(s.narratives_by_stage(LifecycleStage.GROWTH)) == 2)
chk("2 RESIDUAL stages",           len(s.narratives_by_stage(LifecycleStage.RESIDUAL)) == 2)

sec("S3: HL — Half-Life Score")
# ai_threat=(82+85+88)/3=85.0 PERSISTENT; climate=(78+82+80)/3=80.0 PERSISTENT
# qanon=(35+38+32)/3=35.0 TRANSIENT; stolen=(75+78+72)/3=75.0 SUSTAINED (boundary)
chk("ai_threat hl=85.0",           abs(r.hl_records["ai_threat_narrative"].hl    - 85.0)  < 0.01)
chk("climate hl=80.0",             abs(r.hl_records["climate_emergency"].hl       - 80.0)  < 0.01)
chk("qanon hl=35.0",               abs(r.hl_records["qanon_narrative"].hl        - 35.0)  < 0.01)
chk("stolen hl=75.0",              abs(r.hl_records["stolen_election_2020"].hl   - 75.0)  < 0.01)
chk("russiagate hl=55.67",         abs(r.hl_records["russiagate_narrative"].hl   - 55.67) < 0.01)
chk("ai_threat hl=PERSISTENT",     r.hl_records["ai_threat_narrative"].hl_level   == HLLevel.PERSISTENT)
chk("climate hl=PERSISTENT",       r.hl_records["climate_emergency"].hl_level      == HLLevel.PERSISTENT)
chk("qanon hl=TRANSIENT",          r.hl_records["qanon_narrative"].hl_level       == HLLevel.TRANSIENT)
chk("stolen hl=SUSTAINED",         r.hl_records["stolen_election_2020"].hl_level  == HLLevel.SUSTAINED)
chk("2 PERSISTENT narratives",     len(s.persistent_narratives()) == 2)
chk("0 EPHEMERAL HL",              sum(1 for x in r.hl_records.values() if x.hl_level==HLLevel.EPHEMERAL) == 0)

sec("S4: DR — Decay Rate")
# qanon=(72+78+75)/3=75.0 FAST (boundary); ai_threat=(15+18+12)/3=15.0 SLOW
# covid_lab_leak=(25+28+22)/3=25.0 SLOW (boundary)
chk("qanon dr=75.0",               abs(r.dr_records["qanon_narrative"].dr        - 75.0)  < 0.01)
chk("ai_threat dr=15.0",           abs(r.dr_records["ai_threat_narrative"].dr    - 15.0)  < 0.01)
chk("covid_lab_leak dr=25.0",      abs(r.dr_records["covid_lab_leak"].dr          - 25.0)  < 0.01)
chk("great_replacement dr=34.33",  abs(r.dr_records["great_replacement_theory"].dr- 34.33) < 0.01)
chk("qanon dr=FAST",               r.dr_records["qanon_narrative"].dr_level       == DRLevel.FAST)
chk("ai_threat dr=SLOW",           r.dr_records["ai_threat_narrative"].dr_level   == DRLevel.SLOW)
chk("covid_lab_leak dr=SLOW",      r.dr_records["covid_lab_leak"].dr_level        == DRLevel.SLOW)
chk("0 RAPID_DECAY narratives",    len(s.rapid_decay_narratives()) == 0)
chk("3 SLOW DR",                   sum(1 for x in r.dr_records.values() if x.dr_level==DRLevel.SLOW) == 3)

sec("S5: RP — Reactivation Probability")
# stolen=(85+88+82)/3=85.0 VERY_HIGH; covid=(80+82+78)/3=80.0 VERY_HIGH; ai_threat=(78+82+80)/3=80.0 VERY_HIGH
# russiagate=(48+52+45)/3=48.33 MODERATE
chk("stolen rp=85.0",              abs(r.rp_records["stolen_election_2020"].rp   - 85.0)  < 0.01)
chk("covid_lab_leak rp=80.0",      abs(r.rp_records["covid_lab_leak"].rp          - 80.0)  < 0.01)
chk("ai_threat rp=80.0",           abs(r.rp_records["ai_threat_narrative"].rp    - 80.0)  < 0.01)
chk("russiagate rp=48.33",         abs(r.rp_records["russiagate_narrative"].rp   - 48.33) < 0.01)
chk("stolen rp=VERY_HIGH",         r.rp_records["stolen_election_2020"].rp_level  == RPLevel.VERY_HIGH)
chk("covid_lab_leak rp=VERY_HIGH", r.rp_records["covid_lab_leak"].rp_level        == RPLevel.VERY_HIGH)
chk("ai_threat rp=VERY_HIGH",      r.rp_records["ai_threat_narrative"].rp_level   == RPLevel.VERY_HIGH)
chk("russiagate rp=MODERATE",      r.rp_records["russiagate_narrative"].rp_level  == RPLevel.MODERATE)
chk("3 VERY_HIGH RP",              len(s.very_high_rp_narratives()) == 3)
chk("3 HIGH RP",                   sum(1 for x in r.rp_records.values() if x.rp_level==RPLevel.HIGH) == 3)

sec("S6: Rankings")
rank_hl = s.rank_by_hl()
rank_dr = s.rank_by_dr()
rank_rp = s.rank_by_rp()
chk("rank_by_hl returns 7",        len(rank_hl) == 7)
chk("hl rank[0]=ai_threat",        rank_hl[0][0] == "ai_threat_narrative")
chk("hl rank[-1]=qanon",           rank_hl[-1][0] == "qanon_narrative")
chk("dr rank[0]=qanon",            rank_dr[0][0]  == "qanon_narrative")
chk("rp rank[0]=stolen_election",  rank_rp[0][0]  == "stolen_election_2020")
chk("hl descending",   all(rank_hl[i][1] >= rank_hl[i+1][1] for i in range(6)))
chk("rp descending",   all(rank_rp[i][1] >= rank_rp[i+1][1] for i in range(6)))

sec("S7: Stage counts")
sc = s.stage_counts()
chk("stage_counts has Emergence",  "Emergence" in sc)
chk("Emergence count=1",           sc.get("Emergence", 0) == 1)
chk("Growth count=2",              sc.get("Growth", 0)    == 2)
chk("Peak count=1",                sc.get("Peak", 0)      == 1)
chk("Decline count=1",             sc.get("Decline", 0)   == 1)
chk("Residual count=2",            sc.get("Residual", 0)  == 2)

sec("S8: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agents",                         len(results) == 3)
chk("lifecycle agent",                  "lifecycle"    in rmap)
chk("decay agent",                      "decay"        in rmap)
chk("reactivation agent",              "reactivation" in rmap)
chk("lifecycle persistent_count=2",    rmap["lifecycle"]["persistent_count"] == 2)
chk("lifecycle top=ai_threat",         rmap["lifecycle"]["top"] == "ai_threat_narrative")
chk("decay rapid_decay_count=0",       rmap["decay"]["rapid_decay_count"] == 0)
chk("decay fast_or_rapid=1",          rmap["decay"]["fast_or_rapid_count"] == 1)
chk("decay slow_count=3",             rmap["decay"]["slow_count"] == 3)
chk("reactivation very_high_count=3", rmap["reactivation"]["very_high_count"] == 3)
chk("reactivation high_or_vh>=6",     rmap["reactivation"]["high_or_very_high_count"] >= 6)

sec("S9: NLDS Report")
rep = s.nlds_report()
chk("report_type=NLDR",                rep["report_type"] == "NLDR")
chk("module=nlds",                     rep["module"] == "nlds")
chk("narrative_count=7",               rep["narrative_count"] == 7)
chk("2 persistent_narratives",         len(rep["persistent_narratives"]) == 2)
chk("0 rapid_decay_narratives",        len(rep["rapid_decay_narratives"]) == 0)
chk("3 very_high_rp_narratives",       len(rep["very_high_rp_narratives"]) == 3)
chk("stage_counts in report",          "stage_counts" in rep)
chk("top_by_hl has 3",                 len(rep["top_by_hl"]) == 3)
chk("top_by_rp[0]=stolen_election",    rep["top_by_rp"][0]["narrative_id"] == "stolen_election_2020")

sec("S10: Veritaxis + Accessors")
ve = s.veritaxis_entry()
chk("module_id=nlds",                  ve["module_id"] == "nlds")
chk("stack_position=13",               ve["stack_position"] == 13)
chk("algorithms=3",                    ve["algorithms"] == 3)
chk("output=NLDR",                     ve["output"] == "NLDR")
chk("ngids in integration",            "ngids" in ve["integration"])
chk("cmes in integration",             "cmes"  in ve["integration"])
val = s.validate_all()
chk("hl persistent_count=2",           val["hl"]["persistent_count"] == 2)
chk("rp very_high_count=3",            val["rp"]["very_high_count"] == 3)
chk("accessor narrative()",            s.narrative("ai_threat_narrative").stage == LifecycleStage.EMERGENCE)

T = PASS + FAIL
print(f"\n{'='*50}\n  NLDS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
