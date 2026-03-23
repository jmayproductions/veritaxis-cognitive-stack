"""smoke_cdnas.py — CDNAS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.cdnas import CDNASSystem
from layer_2_intelligence.cdnas.models import CultureRegion, ARLevel, CCTSLevel, LILevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = CDNASSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("6 pairs",       len(r.pairs)        == 6)
chk("6 ar_records",  len(r.ar_records)   == 6)
chk("6 ccts_records",len(r.ccts_records) == 6)
chk("6 li_records",  len(r.li_records)   == 6)

sec("S2: Pair records")
chk("ukraine_war_western exists",    "ukraine_war_western"    in r.pairs)
chk("populism_latam exists",         "populism_latam"         in r.pairs)
chk("ukraine_war_western WESTERN",   r.pairs["ukraine_war_western"].target_region    == CultureRegion.WESTERN)
chk("ukraine_global_south GLOBAL",   r.pairs["ukraine_war_global_south"].target_region == CultureRegion.GLOBAL_SOUTH)
chk("us_election_latam LATAM",       r.pairs["us_election_latam"].target_region      == CultureRegion.LATAM)
chk("ai_risk_europe EUROPE",         r.pairs["ai_risk_europe"].target_region         == CultureRegion.EUROPE)
chk("climate_africa AFRICA",         r.pairs["climate_africa"].target_region         == CultureRegion.AFRICA)
chk("populism_latam LATAM",          r.pairs["populism_latam"].target_region         == CultureRegion.LATAM)
chk("2 LATAM pairs",                 len(s.pairs_by_region(CultureRegion.LATAM)) == 2)
chk("1 WESTERN pair",                len(s.pairs_by_region(CultureRegion.WESTERN)) == 1)

sec("S3: AR — Adoption Rate")
# ukraine_western=(78+82+75)/3=78.33 RAPID; global_south=(45+48+42)/3=45.0 MODERATE
# populism_latam=(72+78+75)/3=75.0 HIGH (boundary)
chk("ukraine_western ar=78.33",      abs(r.ar_records["ukraine_war_western"].ar    - 78.33) < 0.01)
chk("global_south ar=45.0",          abs(r.ar_records["ukraine_war_global_south"].ar - 45.0) < 0.01)
chk("climate_africa ar=35.0",        abs(r.ar_records["climate_africa"].ar          - 35.0) < 0.01)
chk("populism_latam ar=75.0",        abs(r.ar_records["populism_latam"].ar          - 75.0) < 0.01)
chk("ukraine_western ar=RAPID",      r.ar_records["ukraine_war_western"].ar_level    == ARLevel.RAPID)
chk("global_south ar=MODERATE",      r.ar_records["ukraine_war_global_south"].ar_level == ARLevel.MODERATE)
chk("populism_latam ar=HIGH",        r.ar_records["populism_latam"].ar_level         == ARLevel.HIGH)
chk("1 RAPID adoption total",        len(s.rapid_adoption_pairs()) == 1)
chk("rapid=ukraine_war_western",     "ukraine_war_western" in s.rapid_adoption_pairs())
chk("2 MODERATE AR",                 sum(1 for x in r.ar_records.values() if x.ar_level==ARLevel.MODERATE) == 2)

sec("S4: CCTS — Cross-Cultural Transfer Score")
# ukraine_western=(85+80+78)/3=81.0 SEAMLESS; ai_risk_europe=(75+78+72)/3=75.0 HIGH (boundary)
# climate_africa=(48+45+52)/3=48.33 MODERATE
chk("ukraine_western ccts=81.0",     abs(r.ccts_records["ukraine_war_western"].ccts - 81.0) < 0.01)
chk("ai_risk_europe ccts=75.0",      abs(r.ccts_records["ai_risk_europe"].ccts      - 75.0) < 0.01)
chk("climate_africa ccts=48.33",     abs(r.ccts_records["climate_africa"].ccts      - 48.33) < 0.01)
chk("ukraine_western ccts=SEAMLESS", r.ccts_records["ukraine_war_western"].ccts_level == CCTSLevel.SEAMLESS)
chk("ai_risk_europe ccts=HIGH",      r.ccts_records["ai_risk_europe"].ccts_level     == CCTSLevel.HIGH)
chk("climate_africa ccts=MODERATE",  r.ccts_records["climate_africa"].ccts_level     == CCTSLevel.MODERATE)
chk("1 SEAMLESS total",              len(s.seamless_transfer_pairs()) == 1)
chk("seamless=ukraine_war_western",  "ukraine_war_western" in s.seamless_transfer_pairs())

sec("S5: LI — Localization Index")
# populism_latam=(78+82+80)/3=80.0 DEEP; climate_africa=(30+28+25)/3=27.67 MODERATE
chk("populism_latam li=80.0",        abs(r.li_records["populism_latam"].li          - 80.0)  < 0.01)
chk("ukraine_western li=72.33",      abs(r.li_records["ukraine_war_western"].li     - 72.33) < 0.01)
chk("climate_africa li=27.67",       abs(r.li_records["climate_africa"].li          - 27.67) < 0.01)
chk("global_south li=39.0",          abs(r.li_records["ukraine_war_global_south"].li - 39.0)  < 0.01)
chk("populism_latam li=DEEP",        r.li_records["populism_latam"].li_level          == LILevel.DEEP)
chk("ukraine_western li=HIGH",       r.li_records["ukraine_war_western"].li_level     == LILevel.HIGH)
chk("climate_africa li=MODERATE",    r.li_records["climate_africa"].li_level          == LILevel.MODERATE)
chk("global_south li=MODERATE",      r.li_records["ukraine_war_global_south"].li_level == LILevel.MODERATE)
chk("1 DEEP total",                  len(s.deep_localization_pairs()) == 1)
chk("deep=populism_latam",           "populism_latam" in s.deep_localization_pairs())

sec("S6: Rankings")
rank_ar   = s.rank_by_ar()
rank_ccts = s.rank_by_ccts()
rank_li   = s.rank_by_li()
chk("rank_by_ar returns 6",    len(rank_ar)   == 6)
chk("rank_by_ccts returns 6",  len(rank_ccts) == 6)
chk("rank_by_li returns 6",    len(rank_li)   == 6)
chk("ar rank[0]=ukraine_western",   rank_ar[0][0]   == "ukraine_war_western")
chk("ccts rank[0]=ukraine_western", rank_ccts[0][0] == "ukraine_war_western")
chk("li rank[0]=populism_latam",    rank_li[0][0]   == "populism_latam")
chk("ar descending",   all(rank_ar[i][1]   >= rank_ar[i+1][1]   for i in range(5)))
chk("ccts descending", all(rank_ccts[i][1] >= rank_ccts[i+1][1] for i in range(5)))
chk("li descending",   all(rank_li[i][1]   >= rank_li[i+1][1]   for i in range(5)))

sec("S7: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agents",                      len(results) == 3)
chk("adoption agent",                "adoption"     in rmap)
chk("transfer agent",                "transfer"     in rmap)
chk("localization agent",            "localization" in rmap)
chk("adoption rapid_count=1",        rmap["adoption"]["rapid_count"] == 1)
chk("adoption top=ukraine_western",  rmap["adoption"]["top"] == "ukraine_war_western")
chk("transfer seamless_count=1",     rmap["transfer"]["seamless_count"] == 1)
chk("transfer high_or_seamless>=4",  rmap["transfer"]["high_or_seamless_count"] >= 4)
chk("localization deep_count=1",     rmap["localization"]["deep_count"] == 1)

sec("S8: CDNAS Report")
rep = s.cdnas_report()
chk("report_type=CDAR",              rep["report_type"] == "CDAR")
chk("module=cdnas",                  rep["module"] == "cdnas")
chk("pair_count=6",                  rep["pair_count"] == 6)
chk("1 rapid_adoption",              len(rep["rapid_adoption"]) == 1)
chk("1 seamless_transfer",           len(rep["seamless_transfer"]) == 1)
chk("1 deep_localization",           len(rep["deep_localization"]) == 1)
chk("top_by_ar has 3",               len(rep["top_by_ar"]) == 3)
chk("top_by_ccts[0]=ukraine_western",rep["top_by_ccts"][0]["pair_id"] == "ukraine_war_western")

sec("S9: Veritaxis entry")
ve = s.veritaxis_entry()
chk("module_id=cdnas",               ve["module_id"] == "cdnas")
chk("stack_position=12",             ve["stack_position"] == 12)
chk("algorithms=3",                  ve["algorithms"] == 3)
chk("agents=3",                      ve["agents"] == 3)
chk("output=CDAR",                   ve["output"] == "CDAR")
chk("cmes in integration",           "cmes"  in ve["integration"])
chk("ngids in integration",          "ngids" in ve["integration"])

sec("S10: Validate + Accessors")
val = s.validate_all()
chk("ar in validate",                "ar"   in val)
chk("ccts in validate",              "ccts" in val)
chk("li in validate",                "li"   in val)
chk("ar rapid_count=1",              val["ar"]["rapid_count"] == 1)
chk("ccts seamless_count=1",         val["ccts"]["seamless_count"] == 1)
chk("li deep_count=1",               val["li"]["deep_count"] == 1)
chk("accessor pair()",               s.pair("ukraine_war_western").target_region == CultureRegion.WESTERN)
chk("all ar in [0,100]",             all(0 <= rec.ar <= 100 for rec in r.ar_records.values()))

T = PASS + FAIL
print(f"\n{'='*50}\n  CDNAS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
