"""smoke_sibnd.py — SIBND smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.sibnd import SIBNDSystem
from layer_2_intelligence.sibnd.models import NetworkOrigin, BPSLevel, CILevel, NDLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = SIBNDSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("6 networks",      len(r.networks)     == 6)
chk("6 bps_records",   len(r.bps_records)  == 6)
chk("6 ci_records",    len(r.ci_records)   == 6)
chk("6 nd_records",    len(r.nd_records)   == 6)

sec("S2: Network records")
chk("ira_2016 exists",               "ira_2016"             in r.networks)
chk("anti_ukraine_telegram exists",  "anti_ukraine_telegram" in r.networks)
chk("climate_denial_bots exists",    "climate_denial_bots"  in r.networks)
chk("ira_2016 STATE_SPONSORED",      r.networks["ira_2016"].origin            == NetworkOrigin.STATE_SPONSORED)
chk("pro_china STATE_SPONSORED",     r.networks["pro_china_twitter"].origin   == NetworkOrigin.STATE_SPONSORED)
chk("anti_ukraine STATE_SPONSORED",  r.networks["anti_ukraine_telegram"].origin == NetworkOrigin.STATE_SPONSORED)
chk("election_astroturf DOMESTIC",   r.networks["election_astroturf"].origin  == NetworkOrigin.DOMESTIC)
chk("covid_disinfo COMMERCIAL",      r.networks["covid_disinfo"].origin       == NetworkOrigin.COMMERCIAL)
chk("climate_denial UNKNOWN",        r.networks["climate_denial_bots"].origin == NetworkOrigin.UNKNOWN)
chk("3 state sponsored",             len(r.get_state_sponsored()) == 3)

sec("S3: BPS — Bot Probability Score")
# ira=(88+82+90)/3=86.67, anti_ukraine=(82+85+78)/3=81.67, climate=(55+58+60)/3=57.67
chk("ira_2016 bps=86.67",            abs(r.bps_records["ira_2016"].bps             - 86.67) < 0.01)
chk("anti_ukraine bps=81.67",        abs(r.bps_records["anti_ukraine_telegram"].bps - 81.67) < 0.01)
chk("climate bps=57.67",             abs(r.bps_records["climate_denial_bots"].bps  - 57.67) < 0.01)
chk("election bps=65.67",            abs(r.bps_records["election_astroturf"].bps   - 65.67) < 0.01)
chk("ira_2016 bps=CONFIRMED_BOT",    r.bps_records["ira_2016"].bps_level             == BPSLevel.CONFIRMED_BOT)
chk("anti_ukraine bps=CONFIRMED_BOT",r.bps_records["anti_ukraine_telegram"].bps_level== BPSLevel.CONFIRMED_BOT)
chk("climate bps=MODERATE_BOT",      r.bps_records["climate_denial_bots"].bps_level  == BPSLevel.MODERATE_BOT)
chk("election bps=HIGH_BOT",         r.bps_records["election_astroturf"].bps_level   == BPSLevel.HIGH_BOT)
chk("2 CONFIRMED_BOT total",         len(r.get_confirmed_bots()) == 2)
chk("0 ORGANIC networks",            sum(1 for r2 in r.bps_records.values() if r2.bps_level==BPSLevel.ORGANIC) == 0)

sec("S4: CI — Coordination Index")
# ira=(85+88+82)/3=85.0, anti_ukraine=(80+82+85)/3=82.33, climate=(50+55+48)/3=51.0
chk("ira_2016 ci=85.0",              abs(r.ci_records["ira_2016"].ci             - 85.0)  < 0.01)
chk("anti_ukraine ci=82.33",         abs(r.ci_records["anti_ukraine_telegram"].ci - 82.33) < 0.01)
chk("climate ci=51.0",               abs(r.ci_records["climate_denial_bots"].ci  - 51.0)  < 0.01)
chk("pro_china ci=73.33",            abs(r.ci_records["pro_china_twitter"].ci    - 73.33) < 0.01)
chk("ira_2016 ci=HIGHLY_COORDINATED",r.ci_records["ira_2016"].ci_level             == CILevel.HIGHLY_COORDINATED)
chk("anti_ukraine ci=HIGHLY_COORD",  r.ci_records["anti_ukraine_telegram"].ci_level == CILevel.HIGHLY_COORDINATED)
chk("climate ci=MODERATE",           r.ci_records["climate_denial_bots"].ci_level  == CILevel.MODERATE)
chk("pro_china ci=HIGH",             r.ci_records["pro_china_twitter"].ci_level    == CILevel.HIGH)
chk("2 HIGHLY_COORDINATED total",    len(r.get_highly_coordinated()) == 2)

sec("S5: ND — Network Density")
# anti_ukraine=(80+85+78)/3=81.0 HIGHLY_DENSE; ira=(72+78+75)/3=75.0 DENSE (boundary)
chk("anti_ukraine nd=81.0",          abs(r.nd_records["anti_ukraine_telegram"].nd - 81.0) < 0.01)
chk("ira_2016 nd=75.0",              abs(r.nd_records["ira_2016"].nd             - 75.0) < 0.01)
chk("climate nd=45.0",               abs(r.nd_records["climate_denial_bots"].nd  - 45.0) < 0.01)
chk("anti_ukraine nd=HIGHLY_DENSE",  r.nd_records["anti_ukraine_telegram"].nd_level == NDLevel.HIGHLY_DENSE)
chk("ira_2016 nd=DENSE",             r.nd_records["ira_2016"].nd_level             == NDLevel.DENSE)
chk("climate nd=MODERATE",           r.nd_records["climate_denial_bots"].nd_level  == NDLevel.MODERATE)
chk("1 HIGHLY_DENSE total",          len(r.get_highly_dense()) == 1)
chk("highly_dense=anti_ukraine",     r.get_highly_dense()[0].network_id == "anti_ukraine_telegram")

sec("S6: Rankings")
rank_bps = s.rank_by_bps()
rank_ci  = s.rank_by_ci()
rank_nd  = s.rank_by_nd()
chk("rank_by_bps returns 6",         len(rank_bps) == 6)
chk("rank_by_ci returns 6",          len(rank_ci)  == 6)
chk("rank_by_nd returns 6",          len(rank_nd)  == 6)
chk("bps rank[0]=ira_2016",          rank_bps[0][0] == "ira_2016")
chk("bps rank[-1]=climate",          rank_bps[-1][0] == "climate_denial_bots")
chk("ci rank[0]=ira_2016",           rank_ci[0][0]  == "ira_2016")
chk("nd rank[0]=anti_ukraine",       rank_nd[0][0]  == "anti_ukraine_telegram")
chk("bps descending",  all(rank_bps[i][1] >= rank_bps[i+1][1] for i in range(5)))
chk("ci descending",   all(rank_ci[i][1]  >= rank_ci[i+1][1]  for i in range(5)))
chk("nd descending",   all(rank_nd[i][1]  >= rank_nd[i+1][1]  for i in range(5)))

sec("S7: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agent results",                    len(results) == 3)
chk("bot_detection agent",                "bot_detection"   in rmap)
chk("coordination agent",                 "coordination"    in rmap)
chk("network_density agent",              "network_density" in rmap)
chk("bot_detection confirmed_count=2",    rmap["bot_detection"]["confirmed_count"] == 2)
chk("bot_detection high_or_above=5",      rmap["bot_detection"]["high_or_above_count"] == 5)
chk("coordination hc_count=2",           rmap["coordination"]["highly_coordinated_count"] == 2)
chk("network_density highly_dense=1",    rmap["network_density"]["highly_dense_count"] == 1)
chk("network_density state_spon=3",      rmap["network_density"]["state_sponsored_count"] == 3)

sec("S8: SIBND Report")
rep = s.sibnd_report()
chk("report_type=CIAB",                   rep["report_type"] == "CIAB")
chk("module=sibnd",                        rep["module"] == "sibnd")
chk("network_count=6",                     rep["network_count"] == 6)
chk("2 confirmed_bot_networks",            len(rep["confirmed_bot_networks"]) == 2)
chk("2 highly_coordinated",               len(rep["highly_coordinated"]) == 2)
chk("1 highly_dense",                      len(rep["highly_dense"]) == 1)
chk("state_sponsored_count=3",            rep["state_sponsored_count"] == 3)
chk("top_by_bps has 3",                   len(rep["top_by_bps"]) == 3)
chk("top_by_bps[0]=ira_2016",             rep["top_by_bps"][0]["network_id"] == "ira_2016")

sec("S9: Veritaxis entry")
ve = s.veritaxis_entry()
chk("module_id=sibnd",                     ve["module_id"] == "sibnd")
chk("stack_position=10",                   ve["stack_position"] == 10)
chk("algorithms=3",                        ve["algorithms"] == 3)
chk("agents=3",                            ve["agents"] == 3)
chk("output=CIAB",                         ve["output"] == "CIAB")
chk("bsews in integration",               "bsews" in ve["integration"])
chk("cmes in integration",                "cmes"  in ve["integration"])

sec("S10: Validate + Accessors")
val = s.validate_all()
chk("bps in validate",                     "bps" in val)
chk("ci in validate",                      "ci"  in val)
chk("nd in validate",                      "nd"  in val)
chk("bps confirmed_count=2",              val["bps"]["confirmed_count"] == 2)
chk("ci hc_count=2",                      val["ci"]["highly_coordinated_count"] == 2)
chk("nd highly_dense_count=1",            val["nd"]["highly_dense_count"] == 1)
chk("accessor network()",                  s.network("ira_2016").name == "IRA 2016 US Election Operation")
chk("accessor bps()",                      s.bps("ira_2016").bps > 80)
chk("all bps in [0,100]",                 all(0 <= rec.bps <= 100 for rec in r.bps_records.values()))
chk("all ci in [0,100]",                  all(0 <= rec.ci  <= 100 for rec in r.ci_records.values()))

T = PASS + FAIL
print(f"\n{'='*50}\n  SIBND Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
