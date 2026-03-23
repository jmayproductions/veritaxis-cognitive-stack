"""smoke_pfeme.py — PFEME smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.pfeme import PFEMESystem
from layer_2_intelligence.pfeme.models import NarrativeType, EILevel, PSLevel, FBLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = PFEMESystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("7 narratives",    len(r.narratives)  == 7)
chk("7 ei_records",    len(r.ei_records)  == 7)
chk("7 ps_records",    len(r.ps_records)  == 7)
chk("7 fb_records",    len(r.fb_records)  == 7)

sec("S2: Narrative records")
chk("jan6_insurrection exists",       "jan6_insurrection_framing"    in r.narratives)
chk("climate_hope_content exists",    "climate_hope_content"         in r.narratives)
chk("jan6_insurrection POLITICAL",    r.narratives["jan6_insurrection_framing"].narrative_type    == NarrativeType.POLITICAL)
chk("climate_hope ENVIRONMENTAL",     r.narratives["climate_hope_content"].narrative_type         == NarrativeType.ENVIRONMENTAL)
chk("immigration_crisis SOCIAL",      r.narratives["immigration_crisis_coverage"].narrative_type  == NarrativeType.SOCIAL)
chk("inflation_fear ECONOMIC",        r.narratives["inflation_fear_framing"].narrative_type       == NarrativeType.ECONOMIC)
chk("covid_mandate HEALTH_POLICY",    r.narratives["covid_mandate_anger"].narrative_type          == NarrativeType.HEALTH_POLICY)
chk("3 POLITICAL narratives",         len(s.narratives_by_type(NarrativeType.POLITICAL)) == 3)
chk("1 ENVIRONMENTAL narrative",      len(s.narratives_by_type(NarrativeType.ENVIRONMENTAL)) == 1)

sec("S3: EI — Emotional Intensity")
# jan6_insurrection=(78+82+80)/3=80.0 EXTREME; covid_mandate=(75+80+78)/3=77.67 EXTREME
# climate_hope=(28+32+30)/3=30.0 MODERATE; immigration=(72+78+75)/3=75.0 HIGH (boundary)
chk("jan6_insurrection ei=80.0",       abs(r.ei_records["jan6_insurrection_framing"].ei   - 80.0)  < 0.01)
chk("covid_mandate ei=77.67",          abs(r.ei_records["covid_mandate_anger"].ei          - 77.67) < 0.01)
chk("climate_hope ei=30.0",            abs(r.ei_records["climate_hope_content"].ei         - 30.0)  < 0.01)
chk("immigration ei=75.0",             abs(r.ei_records["immigration_crisis_coverage"].ei  - 75.0)  < 0.01)
chk("jan6_insurrection ei=EXTREME",    r.ei_records["jan6_insurrection_framing"].ei_level  == EILevel.EXTREME)
chk("covid_mandate ei=EXTREME",        r.ei_records["covid_mandate_anger"].ei_level         == EILevel.EXTREME)
chk("climate_hope ei=MODERATE",        r.ei_records["climate_hope_content"].ei_level        == EILevel.MODERATE)
chk("immigration ei=HIGH (boundary)",  r.ei_records["immigration_crisis_coverage"].ei_level == EILevel.HIGH)
chk("2 EXTREME EI total",              len(s.extreme_intensity_narratives()) == 2)

sec("S4: PS — Polarization Score")
# jan6_insurrection=(85+88+82)/3=85.0 EXTREME; trump_persecution=(80+85+82)/3=82.33 EXTREME
# covid_mandate=(78+82+80)/3=80.0 EXTREME; climate_hope=(22+25+20)/3=22.33 LOW
chk("jan6_insurrection ps=85.0",       abs(r.ps_records["jan6_insurrection_framing"].ps    - 85.0)  < 0.01)
chk("trump_persecution ps=82.33",      abs(r.ps_records["trump_persecution_narrative"].ps  - 82.33) < 0.01)
chk("covid_mandate ps=80.0",           abs(r.ps_records["covid_mandate_anger"].ps           - 80.0)  < 0.01)
chk("climate_hope ps=22.33",           abs(r.ps_records["climate_hope_content"].ps          - 22.33) < 0.01)
chk("jan6_insurrection ps=EXTREME",    r.ps_records["jan6_insurrection_framing"].ps_level   == PSLevel.EXTREME)
chk("trump_persecution ps=EXTREME",    r.ps_records["trump_persecution_narrative"].ps_level == PSLevel.EXTREME)
chk("climate_hope ps=LOW",             r.ps_records["climate_hope_content"].ps_level        == PSLevel.LOW)
chk("immigration ps=HIGH",             r.ps_records["immigration_crisis_coverage"].ps_level == PSLevel.HIGH)
chk("3 EXTREME PS total",              len(s.extreme_polarization_narratives()) == 3)
chk("1 LOW PS total",                  sum(1 for r2 in r.ps_records.values() if r2.ps_level==PSLevel.LOW) == 1)

sec("S5: FB — Framing Bias")
# jan6_insurrection=(75+78+80)/3=77.67 EXTREME; covid_mandate=(72+75+78)/3=75.0 HIGH (boundary)
# jan6_rally=(45+50+52)/3=49.0 MODERATE; climate_hope=(20+25+22)/3=22.33 LOW
chk("jan6_insurrection fb=77.67",      abs(r.fb_records["jan6_insurrection_framing"].fb   - 77.67) < 0.01)
chk("covid_mandate fb=75.0",           abs(r.fb_records["covid_mandate_anger"].fb          - 75.0)  < 0.01)
chk("jan6_rally fb=49.0",              abs(r.fb_records["jan6_rally_coverage"].fb          - 49.0)  < 0.01)
chk("climate_hope fb=22.33",           abs(r.fb_records["climate_hope_content"].fb         - 22.33) < 0.01)
chk("jan6_insurrection fb=EXTREME",    r.fb_records["jan6_insurrection_framing"].fb_level  == FBLevel.EXTREME)
chk("covid_mandate fb=HIGH",           r.fb_records["covid_mandate_anger"].fb_level         == FBLevel.HIGH)
chk("jan6_rally fb=MODERATE",          r.fb_records["jan6_rally_coverage"].fb_level         == FBLevel.MODERATE)
chk("climate_hope fb=LOW",             r.fb_records["climate_hope_content"].fb_level        == FBLevel.LOW)
chk("1 EXTREME FB total",              len(s.extreme_framing_narratives()) == 1)
chk("extreme_framing=jan6_insurrection","jan6_insurrection_framing" in s.extreme_framing_narratives())

sec("S6: Rankings")
rank_ei = s.rank_by_ei()
rank_ps = s.rank_by_ps()
rank_fb = s.rank_by_fb()
chk("rank_by_ei returns 7",            len(rank_ei) == 7)
chk("rank_by_ps returns 7",            len(rank_ps) == 7)
chk("rank_by_fb returns 7",            len(rank_fb) == 7)
chk("ei rank[0]=jan6_insurrection",    rank_ei[0][0] == "jan6_insurrection_framing")
chk("ei rank[-1]=climate_hope",        rank_ei[-1][0] == "climate_hope_content")
chk("ps rank[0]=jan6_insurrection",    rank_ps[0][0] == "jan6_insurrection_framing")
chk("fb rank[0]=jan6_insurrection",    rank_fb[0][0] == "jan6_insurrection_framing")
chk("ei descending", all(rank_ei[i][1] >= rank_ei[i+1][1] for i in range(6)))
chk("ps descending", all(rank_ps[i][1] >= rank_ps[i+1][1] for i in range(6)))

sec("S7: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agents",                         len(results) == 3)
chk("emotion agent",                    "emotion"      in rmap)
chk("polarization agent",              "polarization" in rmap)
chk("framing agent",                   "framing"      in rmap)
chk("emotion extreme_count=2",         rmap["emotion"]["extreme_count"] == 2)
chk("polarization extreme_count=3",    rmap["polarization"]["extreme_count"] == 3)
chk("polarization low_count=1",        rmap["polarization"]["low_polarization_count"] == 1)
chk("framing extreme_count=1",         rmap["framing"]["extreme_count"] == 1)
chk("framing high_or_extreme>=5",      rmap["framing"]["high_or_extreme_count"] >= 5)
chk("emotion top=jan6_insurrection",   rmap["emotion"]["top"] == "jan6_insurrection_framing")

sec("S8: PFEME Report")
rep = s.pfeme_report()
chk("report_type=EFAR",                rep["report_type"] == "EFAR")
chk("module=pfeme",                    rep["module"] == "pfeme")
chk("narrative_count=7",               rep["narrative_count"] == 7)
chk("2 extreme_intensity",             len(rep["extreme_intensity"]) == 2)
chk("3 extreme_polarization",          len(rep["extreme_polarization"]) == 3)
chk("1 extreme_framing",               len(rep["extreme_framing"]) == 1)
chk("top_by_ei has 3",                 len(rep["top_by_ei"]) == 3)

sec("S9: Veritaxis entry")
ve = s.veritaxis_entry()
chk("module_id=pfeme",                 ve["module_id"] == "pfeme")
chk("stack_position=11",               ve["stack_position"] == 11)
chk("algorithms=3",                    ve["algorithms"] == 3)
chk("agents=3",                        ve["agents"] == 3)
chk("output=EFAR",                     ve["output"] == "EFAR")
chk("msis in integration",             "msis"   in ve["integration"])
chk("ipmsis in integration",           "ipmsis" in ve["integration"])

sec("S10: Validate + Accessors")
val = s.validate_all()
chk("ei in validate",                  "ei" in val)
chk("ps in validate",                  "ps" in val)
chk("fb in validate",                  "fb" in val)
chk("ei extreme_count=2",              val["ei"]["extreme_count"] == 2)
chk("ps extreme_count=3",              val["ps"]["extreme_count"] == 3)
chk("fb extreme_count=1",              val["fb"]["extreme_count"] == 1)
chk("accessor narrative()",            s.narrative("climate_hope_content").narrative_type == NarrativeType.ENVIRONMENTAL)
chk("accessor ei()",                   s.ei("jan6_insurrection_framing").ei > 75)
chk("all ei in [0,100]",               all(0 <= rec.ei <= 100 for rec in r.ei_records.values()))

T = PASS + FAIL
print(f"\n{'='*50}\n  PFEME Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
