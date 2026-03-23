"""smoke_eslins.py — ESLINS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.eslins import ESLINSSystem
from layer_2_intelligence.eslins.models import SignalCategory, LSSLevel, ECSLevel, PNILevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = ESLINSSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("6 events",       len(r.events)       == 6)
chk("6 lss_records",  len(r.lss_records)  == 6)
chk("6 ecs_records",  len(r.ecs_records)  == 6)
chk("6 pni_records",  len(r.pni_records)  == 6)

sec("S2: Event records + categories")
chk("davos category=TECH",        r.events["davos_ai_consensus_2023"].category        == SignalCategory.TECH)
chk("fed_rate category=FINANCIAL", r.events["fed_rate_insider_signal"].category        == SignalCategory.FINANCIAL)
chk("ukraine category=GEOPOLITIC", r.events["ukraine_nato_private_briefings"].category == SignalCategory.GEOPOLITICAL)
chk("antitrust category=POLICY",   r.events["big_tech_antitrust_lobbying"].category    == SignalCategory.POLICY)
chk("cbdc category=FINANCIAL",     r.events["cbdc_elite_consensus"].category           == SignalCategory.FINANCIAL)
chk("event_201 category=HEALTH",   r.events["event_201_pandemic_signal"].category      == SignalCategory.HEALTH)
chk("2 FINANCIAL events",          len(s.events_by_category(SignalCategory.FINANCIAL)) == 2)
chk("1 HEALTH event",              len(s.events_by_category(SignalCategory.HEALTH))    == 1)

sec("S3: LSS — Leak Signal Strength")
# davos=(72+75+70)/3=72.33 HIGH; fed_rate=(82+85+80)/3=82.33 CRITICAL
# ukraine=(78+80+75)/3=77.67 CRITICAL; antitrust=(55+58+52)/3=55.0 HIGH
# cbdc=(68+70+65)/3=67.67 HIGH; event_201=(88+90+85)/3=87.67 CRITICAL
chk("event_201 lss=87.67",     abs(r.lss_records["event_201_pandemic_signal"].lss   - 87.67) < 0.01)
chk("fed_rate lss=82.33",      abs(r.lss_records["fed_rate_insider_signal"].lss     - 82.33) < 0.01)
chk("ukraine lss=77.67",       abs(r.lss_records["ukraine_nato_private_briefings"].lss - 77.67) < 0.01)
chk("davos lss=72.33",         abs(r.lss_records["davos_ai_consensus_2023"].lss    - 72.33) < 0.01)
chk("cbdc lss=67.67",          abs(r.lss_records["cbdc_elite_consensus"].lss        - 67.67) < 0.01)
chk("antitrust lss=55.0",      abs(r.lss_records["big_tech_antitrust_lobbying"].lss - 55.0)  < 0.01)
chk("event_201 lss=CRITICAL",  r.lss_records["event_201_pandemic_signal"].lss_level   == LSSLevel.CRITICAL)
chk("fed_rate lss=CRITICAL",   r.lss_records["fed_rate_insider_signal"].lss_level     == LSSLevel.CRITICAL)
chk("ukraine lss=CRITICAL",    r.lss_records["ukraine_nato_private_briefings"].lss_level == LSSLevel.CRITICAL)
chk("davos lss=HIGH",          r.lss_records["davos_ai_consensus_2023"].lss_level    == LSSLevel.HIGH)
chk("cbdc lss=HIGH",           r.lss_records["cbdc_elite_consensus"].lss_level        == LSSLevel.HIGH)
chk("antitrust lss=HIGH",      r.lss_records["big_tech_antitrust_lobbying"].lss_level == LSSLevel.HIGH)
chk("3 CRITICAL LSS",          len(r.get_critical_lss()) == 3)
chk("3 HIGH LSS",              sum(1 for v in r.lss_records.values() if v.lss_level==LSSLevel.HIGH) == 3)

sec("S4: ECS — Elite Consensus Score")
# davos=(85+88+82)/3=85.0 CRITICAL; fed=(65+68+62)/3=65.0 HIGH
# ukraine=(72+75+70)/3=72.33 HIGH; antitrust=(48+52+45)/3=48.33 MODERATE
# cbdc=(78+82+80)/3=80.0 CRITICAL; event_201=(82+85+80)/3=82.33 CRITICAL
chk("davos ecs=85.0",          abs(r.ecs_records["davos_ai_consensus_2023"].ecs    - 85.0)  < 0.01)
chk("event_201 ecs=82.33",     abs(r.ecs_records["event_201_pandemic_signal"].ecs  - 82.33) < 0.01)
chk("cbdc ecs=80.0",           abs(r.ecs_records["cbdc_elite_consensus"].ecs        - 80.0)  < 0.01)
chk("ukraine ecs=72.33",       abs(r.ecs_records["ukraine_nato_private_briefings"].ecs - 72.33) < 0.01)
chk("fed_rate ecs=65.0",       abs(r.ecs_records["fed_rate_insider_signal"].ecs    - 65.0)  < 0.01)
chk("antitrust ecs=48.33",     abs(r.ecs_records["big_tech_antitrust_lobbying"].ecs - 48.33) < 0.01)
chk("davos ecs=CRITICAL",      r.ecs_records["davos_ai_consensus_2023"].ecs_level  == ECSLevel.CRITICAL)
chk("cbdc ecs=CRITICAL",       r.ecs_records["cbdc_elite_consensus"].ecs_level      == ECSLevel.CRITICAL)
chk("event_201 ecs=CRITICAL",  r.ecs_records["event_201_pandemic_signal"].ecs_level == ECSLevel.CRITICAL)
chk("fed_rate ecs=HIGH",       r.ecs_records["fed_rate_insider_signal"].ecs_level  == ECSLevel.HIGH)
chk("ukraine ecs=HIGH",        r.ecs_records["ukraine_nato_private_briefings"].ecs_level == ECSLevel.HIGH)
chk("antitrust ecs=MODERATE",  r.ecs_records["big_tech_antitrust_lobbying"].ecs_level == ECSLevel.MODERATE)
chk("3 CRITICAL ECS",          len(r.get_critical_ecs()) == 3)
chk("2 HIGH ECS",              sum(1 for v in r.ecs_records.values() if v.ecs_level==ECSLevel.HIGH) == 2)

sec("S5: PNI — Pre-Narrative Indicator")
# davos=(78+80+75)/3=77.67 CRITICAL; fed=(70+72+68)/3=70.0 HIGH
# ukraine=(45+48+42)/3=45.0 MODERATE; antitrust=(38+40+35)/3=37.67 MODERATE
# cbdc=(55+58+52)/3=55.0 HIGH; event_201=(85+88+82)/3=85.0 CRITICAL
chk("event_201 pni=85.0",      abs(r.pni_records["event_201_pandemic_signal"].pni  - 85.0)  < 0.01)
chk("davos pni=77.67",         abs(r.pni_records["davos_ai_consensus_2023"].pni   - 77.67) < 0.01)
chk("fed_rate pni=70.0",       abs(r.pni_records["fed_rate_insider_signal"].pni   - 70.0)  < 0.01)
chk("cbdc pni=55.0",           abs(r.pni_records["cbdc_elite_consensus"].pni       - 55.0)  < 0.01)
chk("ukraine pni=45.0",        abs(r.pni_records["ukraine_nato_private_briefings"].pni - 45.0) < 0.01)
chk("antitrust pni=37.67",     abs(r.pni_records["big_tech_antitrust_lobbying"].pni - 37.67) < 0.01)
chk("event_201 pni=CRITICAL",  r.pni_records["event_201_pandemic_signal"].pni_level == PNILevel.CRITICAL)
chk("davos pni=CRITICAL",      r.pni_records["davos_ai_consensus_2023"].pni_level  == PNILevel.CRITICAL)
chk("fed_rate pni=HIGH",       r.pni_records["fed_rate_insider_signal"].pni_level  == PNILevel.HIGH)
chk("cbdc pni=HIGH",           r.pni_records["cbdc_elite_consensus"].pni_level      == PNILevel.HIGH)
chk("ukraine pni=MODERATE",    r.pni_records["ukraine_nato_private_briefings"].pni_level == PNILevel.MODERATE)
chk("antitrust pni=MODERATE",  r.pni_records["big_tech_antitrust_lobbying"].pni_level == PNILevel.MODERATE)
chk("2 CRITICAL PNI",          len(r.get_critical_pni()) == 2)
chk("2 HIGH PNI",              sum(1 for v in r.pni_records.values() if v.pni_level==PNILevel.HIGH) == 2)

sec("S6: Rankings")
rl = s.rank_by_lss()
re = s.rank_by_ecs()
rp = s.rank_by_pni()
chk("rank_by_lss returns 6",  len(rl) == 6)
chk("lss rank[0]=event_201",  rl[0][0] == "event_201_pandemic_signal")
chk("ecs rank[0]=davos",      re[0][0] == "davos_ai_consensus_2023")
chk("pni rank[0]=event_201",  rp[0][0] == "event_201_pandemic_signal")
chk("lss rank[-1]=antitrust", rl[-1][0] == "big_tech_antitrust_lobbying")
chk("lss descending",  all(rl[i][1] >= rl[i+1][1] for i in range(5)))
chk("ecs descending",  all(re[i][1] >= re[i+1][1] for i in range(5)))

sec("S7: Signal filters")
crit = s.critical_signals()
high_risk = s.high_risk_events()
# event_201 is CRITICAL on all three → three-way critical
chk("event_201 in three-way critical",  "event_201_pandemic_signal" in crit)
chk("at least 1 three-way critical",    len(crit) >= 1)
chk("high_risk has 4+ events",          len(high_risk) >= 4)
chk("event_201 in high_risk",           "event_201_pandemic_signal" in high_risk)

sec("S8: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agents",                         len(results) == 3)
chk("leak_detection agent",             "leak_detection" in rmap)
chk("consensus agent",                  "consensus"      in rmap)
chk("pre_narrative agent",              "pre_narrative"  in rmap)
chk("leak critical_lss_count=3",        rmap["leak_detection"]["critical_lss_count"] == 3)
chk("leak top_event=event_201",         rmap["leak_detection"]["top_event"] == "event_201_pandemic_signal")
chk("consensus critical_ecs_count=3",   rmap["consensus"]["critical_ecs_count"] == 3)
chk("consensus high_or_critical=5",     rmap["consensus"]["high_or_critical_count"] == 5)
chk("consensus top_event=davos",        rmap["consensus"]["top_event"] == "davos_ai_consensus_2023")
chk("pre_narrative critical_pni_count=2", rmap["pre_narrative"]["critical_pni_count"] == 2)

sec("S9: ESLINS Report")
rep = s.eslins_report()
chk("report_type=ELSR",        rep["report_type"] == "ELSR")
chk("module=eslins",           rep["module"] == "eslins")
chk("event_count=6",           rep["event_count"] == 6)
chk("critical_lss=3",          rep["critical_lss"] == 3)
chk("critical_ecs=3",          rep["critical_ecs"] == 3)
chk("critical_pni=2",          rep["critical_pni"] == 2)
chk("top_by_lss has 3",        len(rep["top_by_lss"]) == 3)
chk("top_by_ecs[0]=davos",     rep["top_by_ecs"][0]["event_id"] == "davos_ai_consensus_2023")

sec("S10: Veritaxis + Accessors")
ve = s.veritaxis_entry()
chk("module_id=eslins",         ve["module_id"] == "eslins")
chk("stack_position=14",        ve["stack_position"] == 14)
chk("algorithms=3",             ve["algorithms"] == 3)
chk("output=ELSR",              ve["output"] == "ELSR")
chk("pcpps in integration",     "pcpps" in ve["integration"])
chk("ngids in integration",     "ngids" in ve["integration"])
val = s.validate_all()
chk("val lss critical_count=3", val["lss"]["critical_count"] == 3)
chk("val ecs critical_count=3", val["ecs"]["critical_count"] == 3)
chk("val pni critical_count=2", val["pni"]["critical_count"] == 2)
chk("accessor event()",         s.event("event_201_pandemic_signal").category == SignalCategory.HEALTH)

T = PASS + FAIL
print(f"\n{'='*50}\n  ESLINS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
