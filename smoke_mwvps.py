"""smoke_mwvps.py — MWVPS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.mwvps import MWVPSSystem
from layer_2_intelligence.mwvps.models import MemeType, VCLevel, MRLevel, CPSLevel, CPLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = MWVPSSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("7 memes",      len(r.memes)       == 7)
chk("7 vc_records", len(r.vc_records)  == 7)
chk("7 mr_records", len(r.mr_records)  == 7)
chk("7 cps_records",len(r.cps_records) == 7)
chk("7 cp_records", len(r.cp_records)  == 7)

sec("S2: Meme records")
chk("stop_the_steal exists",   "stop_the_steal"   in r.memes)
chk("clown_world exists",      "clown_world"      in r.memes)
chk("occupy_wall_st exists",   "occupy_wall_st"   in r.memes)
chk("stop_the_steal POLITICAL",r.memes["stop_the_steal"].meme_type   == MemeType.POLITICAL)
chk("clown_world CULTURAL",    r.memes["clown_world"].meme_type      == MemeType.CULTURAL)
chk("dont_tread_on_me IDENTITY",r.memes["dont_tread_on_me"].meme_type== MemeType.IDENTITY)
chk("occupy_wall_st HISTORICAL",r.memes["occupy_wall_st"].meme_type  == MemeType.HISTORICAL)
chk("let_that_sink_in CONTEXTUAL",r.memes["let_that_sink_in"].meme_type==MemeType.CONTEXTUAL)
chk("2 POLITICAL memes",   len(s.memes_by_type(MemeType.POLITICAL))  == 2)
chk("2 IDENTITY memes",    len(s.memes_by_type(MemeType.IDENTITY))   == 2)

sec("S3: VC — Virality Coefficient")
# stop: (78+82+75)/3=78.33 EXTREME, clown: (72+78+82)/3=77.33 EXTREME
chk("stop_the_steal vc=78.33",        abs(r.vc_records["stop_the_steal"].vc   - 78.33) < 0.01)
chk("clown_world vc=77.33",           abs(r.vc_records["clown_world"].vc      - 77.33) < 0.01)
chk("occupy_wall_st vc=20.0",         abs(r.vc_records["occupy_wall_st"].vc   - 20.0)  < 0.01)
chk("stop_the_steal vc=EXTREME",      r.vc_records["stop_the_steal"].vc_level  == VCLevel.EXTREME)
chk("clown_world vc=EXTREME",         r.vc_records["clown_world"].vc_level     == VCLevel.EXTREME)
chk("dont_tread_on_me vc=MODERATE",   r.vc_records["dont_tread_on_me"].vc_level== VCLevel.MODERATE)
chk("occupy_wall_st vc=LOW",          r.vc_records["occupy_wall_st"].vc_level  == VCLevel.LOW)
chk("2 EXTREME memes",                len(s.extreme_memes()) == 2)
chk("rank_by_vc[0]=stop_the_steal",   s.rank_by_vc()[0][0]   == "stop_the_steal")

sec("S4: MR — Mutation Rate")
# clown: (88+85+90)/3=87.67 VIRAL; let_that_sink_in: (25+28+22)/3=25.0 LOW
chk("clown_world mr=87.67",           abs(r.mr_records["clown_world"].mr       - 87.67) < 0.01)
chk("let_that_sink_in mr=25.0",       abs(r.mr_records["let_that_sink_in"].mr  - 25.0)  < 0.01)
chk("clown_world mr=VIRAL",           r.mr_records["clown_world"].mr_level      == MRLevel.VIRAL)
chk("let_that_sink_in mr=LOW",        r.mr_records["let_that_sink_in"].mr_level == MRLevel.LOW)
chk("stop_the_steal mr=HIGH",         r.mr_records["stop_the_steal"].mr_level   == MRLevel.HIGH)
chk("dont_tread_on_me mr=MODERATE",   r.mr_records["dont_tread_on_me"].mr_level == MRLevel.MODERATE)
chk("1 VIRAL meme",                   len(s.viral_memes()) == 1)
chk("viral meme=clown_world",         "clown_world" in s.viral_memes())

sec("S5: CPS — Cross-Platform Spread")
# clown: (80+85+78)/3=81 UBIQUITOUS; occupy: (25+22+20)/3=22.33 CONTAINED
chk("clown_world cps=81.0",           abs(r.cps_records["clown_world"].cps     - 81.0)  < 0.01)
chk("occupy_wall_st cps≈22.33",       abs(r.cps_records["occupy_wall_st"].cps  - 22.33) < 0.01)
chk("clown_world cps=UBIQUITOUS",     r.cps_records["clown_world"].cps_level    == CPSLevel.UBIQUITOUS)
chk("occupy_wall_st cps=CONTAINED",   r.cps_records["occupy_wall_st"].cps_level == CPSLevel.CONTAINED)
chk("let_that_sink_in cps=SPREADING", r.cps_records["let_that_sink_in"].cps_level==CPSLevel.SPREADING)
chk("1 UBIQUITOUS meme",              len(s.ubiquitous_memes()) == 1)
chk("ubiquitous=clown_world",         "clown_world" in s.ubiquitous_memes())

sec("S6: CP — Cultural Penetration")
# stop: (65+58+60)/3=61.0 MAINSTREAM; dark_brandon: (50+55+48)/3=51.0 MAINSTREAM
chk("stop_the_steal cp=61.0",         abs(r.cp_records["stop_the_steal"].cp   - 61.0)  < 0.01)
chk("dark_brandon cp=51.0",           abs(r.cp_records["dark_brandon"].cp     - 51.0)  < 0.01)
chk("stop_the_steal cp=MAINSTREAM",   r.cp_records["stop_the_steal"].cp_level  == CPLevel.MAINSTREAM)
chk("dark_brandon cp=MAINSTREAM",     r.cp_records["dark_brandon"].cp_level    == CPLevel.MAINSTREAM)
chk("dont_tread_on_me cp=MAINSTREAM", r.cp_records["dont_tread_on_me"].cp_level== CPLevel.MAINSTREAM)
chk("clown_world cp=SUBCULTURAL",     r.cp_records["clown_world"].cp_level     == CPLevel.SUBCULTURAL)
chk("3 MAINSTREAM memes",             len(s.mainstream_memes()) == 3)
chk("0 DOMINANT memes",               len(r.get_dominant_memes()) == 0)

sec("S7: Rankings")
rank_vc  = s.rank_by_vc()
rank_mr  = s.rank_by_mr()
rank_cps = s.rank_by_cps()
rank_cp  = s.rank_by_cp()
chk("rank_by_vc returns 7",    len(rank_vc)  == 7)
chk("rank_by_mr returns 7",    len(rank_mr)  == 7)
chk("rank_by_cps returns 7",   len(rank_cps) == 7)
chk("rank_by_cp returns 7",    len(rank_cp)  == 7)
chk("vc rank[0]=stop_the_steal", rank_vc[0][0]  == "stop_the_steal")
chk("mr rank[0]=clown_world",    rank_mr[0][0]  == "clown_world")
chk("cps rank[0]=clown_world",   rank_cps[0][0] == "clown_world")
chk("vc descending",    all(rank_vc[i][1]  >= rank_vc[i+1][1]  for i in range(6)))
chk("cps descending",   all(rank_cps[i][1] >= rank_cps[i+1][1] for i in range(6)))

sec("S8: Agent outputs")
results = s.agent_results()
keys = {r2["agent"] for r2 in results}
chk("3 agent results",         len(results) == 3)
chk("virality agent",          "virality"   in keys)
chk("spread agent",            "spread"     in keys)
chk("penetration agent",       "penetration" in keys)
rmap = {r2["agent"]: r2 for r2 in results}
chk("virality extreme_count=2",rmap["virality"]["extreme_count"] == 2)
chk("spread viral_count=1",    rmap["spread"]["viral_mutation_count"] == 1)
chk("spread ubiq_count=1",     rmap["spread"]["ubiquitous_count"] == 1)
chk("penetration mainstream=3",rmap["penetration"]["mainstream_count"] == 3)
chk("penetration dominant=0",  rmap["penetration"]["dominant_count"] == 0)

sec("S9: MWVPS Report")
rep = s.mwvps_report()
chk("report_type=MPVR",        rep["report_type"] == "MPVR")
chk("module=mwvps",            rep["module"] == "mwvps")
chk("meme_count=7",            rep["meme_count"] == 7)
chk("2 extreme_virality",      len(rep["extreme_virality"]) == 2)
chk("1 viral_mutation",        len(rep["viral_mutation"]) == 1)
chk("1 ubiquitous_spread",     len(rep["ubiquitous_spread"]) == 1)
chk("top_by_vc has 3",         len(rep["top_by_vc"]) == 3)

sec("S10: Veritaxis entry")
ve = s.veritaxis_entry()
chk("module_id=mwvps",         ve["module_id"] == "mwvps")
chk("algorithms=4",            ve["algorithms"] == 4)
chk("agents=3",                ve["agents"] == 3)
chk("output=MPVR",             ve["output"] == "MPVR")
chk("msis in integration",     "msis" in ve["integration"])
chk("cmes in integration",     "cmes" in ve["integration"])

sec("S11: Validate + Accessors")
val = s.validate_all()
chk("vc in validate",          "vc" in val)
chk("mr in validate",          "mr" in val)
chk("cps in validate",         "cps" in val)
chk("cp in validate",          "cp" in val)
chk("vc extreme_count=2",      val["vc"]["extreme_count"] == 2)
chk("mr viral_count=1",        val["mr"]["viral_count"] == 1)
chk("accessor meme()",         s.meme("stop_the_steal").name == "Stop the Steal")
chk("accessor vc()",           s.vc("stop_the_steal").vc > 0)
chk("all vc in [0,100]",       all(0 <= r2.vc <= 100 for r2 in r.vc_records.values()))
chk("all mr in [0,100]",       all(0 <= r2.mr <= 100 for r2 in r.mr_records.values()))

T = PASS + FAIL
print(f"\n{'='*50}\n  MWVPS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
