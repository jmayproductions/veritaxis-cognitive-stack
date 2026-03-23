"""smoke_iocss.py — IOCSS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.iocss import IOCSSSystem
from layer_2_intelligence.iocss.models import InfoContextType, IDLevel, CLLevel, SNRLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = IOCSSSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("6 environments", len(r.environments) == 6)
chk("6 id_records",   len(r.id_records)   == 6)
chk("6 cl_records",   len(r.cl_records)   == 6)
chk("6 snr_records",  len(r.snr_records)  == 6)

sec("S2: Environment records + context types")
chk("covid_peak=HEALTH_CRISIS",    r.environments["covid_peak_2020"].context_type          == InfoContextType.HEALTH_CRISIS)
chk("ukraine=CONFLICT",            r.environments["ukraine_2022_cycle"].context_type        == InfoContextType.CONFLICT)
chk("election=ELECTORAL",          r.environments["election_2024_cycle"].context_type       == InfoContextType.ELECTORAL)
chk("ai_hype=TECH_HYPE",          r.environments["ai_hype_2023"].context_type             == InfoContextType.TECH_HYPE)
chk("financial=FINANCIAL",         r.environments["financial_crisis_2022"].context_type    == InfoContextType.FINANCIAL)
chk("outrage=SOCIAL_MEDIA",        r.environments["social_media_outrage_loop"].context_type == InfoContextType.SOCIAL_MEDIA)
chk("1 HEALTH_CRISIS",             len(s.environments_by_context(InfoContextType.HEALTH_CRISIS)) == 1)
chk("1 SOCIAL_MEDIA",              len(s.environments_by_context(InfoContextType.SOCIAL_MEDIA)) == 1)
chk("1 FINANCIAL",                 len(s.environments_by_context(InfoContextType.FINANCIAL)) == 1)

sec("S3: ID — Information Density")
# outrage=(88+90+85)/3=87.67 CRITICAL; covid=(85+88+82)/3=85.0 CRITICAL
# ukraine=(78+80+75)/3=77.67 CRITICAL; election=(72+75+70)/3=72.33 HIGH
# ai_hype=(65+68+62)/3=65.0 HIGH; financial=(55+58+52)/3=55.0 HIGH
chk("outrage id=87.67",     abs(r.id_records["social_media_outrage_loop"].id_score - 87.67) < 0.01)
chk("covid id=85.0",        abs(r.id_records["covid_peak_2020"].id_score           - 85.0)  < 0.01)
chk("ukraine id=77.67",     abs(r.id_records["ukraine_2022_cycle"].id_score        - 77.67) < 0.01)
chk("election id=72.33",    abs(r.id_records["election_2024_cycle"].id_score       - 72.33) < 0.01)
chk("ai_hype id=65.0",      abs(r.id_records["ai_hype_2023"].id_score              - 65.0)  < 0.01)
chk("financial id=55.0",    abs(r.id_records["financial_crisis_2022"].id_score     - 55.0)  < 0.01)
chk("outrage id=CRITICAL",  r.id_records["social_media_outrage_loop"].id_level     == IDLevel.CRITICAL)
chk("covid id=CRITICAL",    r.id_records["covid_peak_2020"].id_level               == IDLevel.CRITICAL)
chk("ukraine id=CRITICAL",  r.id_records["ukraine_2022_cycle"].id_level            == IDLevel.CRITICAL)
chk("election id=HIGH",     r.id_records["election_2024_cycle"].id_level           == IDLevel.HIGH)
chk("ai_hype id=HIGH",      r.id_records["ai_hype_2023"].id_level                  == IDLevel.HIGH)
chk("financial id=HIGH",    r.id_records["financial_crisis_2022"].id_level         == IDLevel.HIGH)
chk("3 CRITICAL ID",        len(r.get_critical_density()) == 3)
chk("3 HIGH ID",            sum(1 for v in r.id_records.values() if v.id_level==IDLevel.HIGH) == 3)

sec("S4: CL — Cognitive Load")
# covid=(82+85+80)/3=82.33 OVERWHELMING; outrage=(78+80+75)/3=77.67 OVERWHELMING
# ukraine=(72+75+70)/3=72.33 HIGH (boundary ≤75); election=(65+68+62)/3=65.0 HIGH
# ai_hype=(55+58+52)/3=55.0 HIGH; financial=(45+48+42)/3=45.0 MODERATE
chk("covid cl=82.33",        abs(r.cl_records["covid_peak_2020"].cl_score          - 82.33) < 0.01)
chk("outrage cl=77.67",      abs(r.cl_records["social_media_outrage_loop"].cl_score - 77.67) < 0.01)
chk("ukraine cl=72.33",      abs(r.cl_records["ukraine_2022_cycle"].cl_score       - 72.33) < 0.01)
chk("election cl=65.0",      abs(r.cl_records["election_2024_cycle"].cl_score      - 65.0)  < 0.01)
chk("ai_hype cl=55.0",       abs(r.cl_records["ai_hype_2023"].cl_score             - 55.0)  < 0.01)
chk("financial cl=45.0",     abs(r.cl_records["financial_crisis_2022"].cl_score    - 45.0)  < 0.01)
chk("covid cl=OVERWHELMING", r.cl_records["covid_peak_2020"].cl_level              == CLLevel.OVERWHELMING)
chk("outrage cl=OVERWHELMING", r.cl_records["social_media_outrage_loop"].cl_level  == CLLevel.OVERWHELMING)
chk("ukraine cl=HIGH",       r.cl_records["ukraine_2022_cycle"].cl_level           == CLLevel.HIGH)
chk("election cl=HIGH",      r.cl_records["election_2024_cycle"].cl_level          == CLLevel.HIGH)
chk("ai_hype cl=HIGH",       r.cl_records["ai_hype_2023"].cl_level                 == CLLevel.HIGH)
chk("financial cl=MODERATE", r.cl_records["financial_crisis_2022"].cl_level        == CLLevel.MODERATE)
chk("2 OVERWHELMING CL",     len(r.get_overwhelming_cl()) == 2)
chk("3 HIGH CL",             sum(1 for v in r.cl_records.values() if v.cl_level==CLLevel.HIGH) == 3)
chk("1 MODERATE CL",         sum(1 for v in r.cl_records.values() if v.cl_level==CLLevel.MODERATE) == 1)

sec("S5: SNR — Signal-to-Noise Ratio")
# financial=(58+55+62)/3=58.33 HIGH; ukraine=(35+38+32)/3=35.0 MODERATE
# ai_hype=(42+45+40)/3=42.33 MODERATE; election=(25+22+28)/3=25.0 LOW (boundary)
# covid=(22+20+25)/3=22.33 LOW; outrage=(12+10+15)/3=12.33 LOW
chk("financial snr=58.33",    abs(r.snr_records["financial_crisis_2022"].snr_score    - 58.33) < 0.01)
chk("ai_hype snr=42.33",      abs(r.snr_records["ai_hype_2023"].snr_score             - 42.33) < 0.01)
chk("ukraine snr=35.0",       abs(r.snr_records["ukraine_2022_cycle"].snr_score       - 35.0)  < 0.01)
chk("election snr=25.0",      abs(r.snr_records["election_2024_cycle"].snr_score      - 25.0)  < 0.01)
chk("covid snr=22.33",        abs(r.snr_records["covid_peak_2020"].snr_score          - 22.33) < 0.01)
chk("outrage snr=12.33",      abs(r.snr_records["social_media_outrage_loop"].snr_score - 12.33) < 0.01)
chk("financial snr=HIGH",     r.snr_records["financial_crisis_2022"].snr_level         == SNRLevel.HIGH)
chk("ai_hype snr=MODERATE",   r.snr_records["ai_hype_2023"].snr_level                  == SNRLevel.MODERATE)
chk("ukraine snr=MODERATE",   r.snr_records["ukraine_2022_cycle"].snr_level            == SNRLevel.MODERATE)
chk("election snr=LOW",       r.snr_records["election_2024_cycle"].snr_level           == SNRLevel.LOW)
chk("covid snr=LOW",          r.snr_records["covid_peak_2020"].snr_level               == SNRLevel.LOW)
chk("outrage snr=LOW",        r.snr_records["social_media_outrage_loop"].snr_level     == SNRLevel.LOW)
chk("3 LOW SNR",              len(r.get_low_snr()) == 3)
chk("1 HIGH SNR",             sum(1 for v in r.snr_records.values() if v.snr_level==SNRLevel.HIGH) == 1)
chk("0 CLEAR SNR",            sum(1 for v in r.snr_records.values() if v.snr_level==SNRLevel.CLEAR) == 0)

sec("S6: Rankings")
ri = s.rank_by_id()
rc = s.rank_by_cl()
rs = s.rank_by_snr()
chk("rank_by_id returns 6",    len(ri) == 6)
chk("id rank[0]=outrage",      ri[0][0] == "social_media_outrage_loop")
chk("cl rank[0]=covid",        rc[0][0] == "covid_peak_2020")
chk("snr rank[0]=financial",   rs[0][0] == "financial_crisis_2022")     # best SNR
chk("snr rank[-1]=outrage",    rs[-1][0] == "social_media_outrage_loop") # worst SNR
chk("id descending",           all(ri[i][1] >= ri[i+1][1] for i in range(5)))
chk("cl descending",           all(rc[i][1] >= rc[i+1][1] for i in range(5)))

sec("S7: Saturation environments")
sat = s.saturation_environments()
# CRITICAL density AND OVERWHELMING CL → covid_peak + social_media_outrage
chk("2 saturation environments",    len(sat) == 2)
chk("covid_peak in saturation",     "covid_peak_2020" in sat)
chk("outrage in saturation",        "social_media_outrage_loop" in sat)
chk("financial NOT in saturation",  "financial_crisis_2022" not in sat)

sec("S8: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agents",                         len(results) == 3)
chk("density agent",                    "density"       in rmap)
chk("cognitive_load agent",             "cognitive_load" in rmap)
chk("signal_noise agent",               "signal_noise"  in rmap)
chk("density critical=3",               rmap["density"]["critical_id_count"] == 3)
chk("density top=outrage",              rmap["density"]["top_env"] == "social_media_outrage_loop")
chk("cognitive overwhelming=2",         rmap["cognitive_load"]["overwhelming_count"] == 2)
chk("cognitive high_or_over=5",         rmap["cognitive_load"]["high_or_overwhelming_count"] == 5)
chk("signal low_snr=3",                 rmap["signal_noise"]["low_snr_count"] == 3)
chk("signal best_snr=financial",        rmap["signal_noise"]["best_snr_env"] == "financial_crisis_2022")
chk("signal worst_snr=outrage",         rmap["signal_noise"]["worst_snr_env"] == "social_media_outrage_loop")

sec("S9: IOCSS Report")
rep = s.iocss_report()
chk("report_type=IOSR",            rep["report_type"] == "IOSR")
chk("module=iocss",                rep["module"] == "iocss")
chk("env_count=6",                 rep["env_count"] == 6)
chk("critical_density=3",          rep["critical_density_count"] == 3)
chk("overwhelming_cl=2",           rep["overwhelming_cl_count"] == 2)
chk("low_snr=3",                   rep["low_snr_count"] == 3)
chk("top_by_id has 3",             len(rep["top_by_id"]) == 3)
chk("top_by_id[0]=outrage",        rep["top_by_id"][0]["env_id"] == "social_media_outrage_loop")
chk("top_by_snr[0]=financial",     rep["top_by_snr"][0]["env_id"] == "financial_crisis_2022")

sec("S10: Veritaxis + Accessors")
ve = s.veritaxis_entry()
chk("module_id=iocss",             ve["module_id"] == "iocss")
chk("stack_position=16",           ve["stack_position"] == 16)
chk("algorithms=3",                ve["algorithms"] == 3)
chk("output=IOSR",                 ve["output"] == "IOSR")
chk("cmes in integration",         "cmes"  in ve["integration"])
chk("bsews in integration",        "bsews" in ve["integration"])
val = s.validate_all()
chk("val id critical=3",           val["id"]["critical_count"] == 3)
chk("val cl overwhelming=2",       val["cl"]["overwhelming_count"] == 2)
chk("val snr low=3",               val["snr"]["low_count"] == 3)
chk("val snr best=financial",      val["snr"]["best_snr_env"] == "financial_crisis_2022")
chk("accessor environment()",      s.environment("covid_peak_2020").context_type == InfoContextType.HEALTH_CRISIS)

T = PASS + FAIL
print(f"\n{'='*50}\n  IOCSS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
