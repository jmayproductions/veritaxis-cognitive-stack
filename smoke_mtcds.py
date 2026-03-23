"""smoke_mtcds.py — MTCDS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.mtcds import MTCDSSystem
from layer_2_intelligence.mtcds.models import MediaType, TSLevel, CDLevel, AMRLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = MTCDSSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("7 entities",    len(r.entities)    == 7)
chk("7 ts_records",  len(r.ts_records)  == 7)
chk("7 cd_records",  len(r.cd_records)  == 7)
chk("7 amr_records", len(r.amr_records) == 7)

sec("S2: Entity records + media types")
chk("cnn=BROADCAST",     r.entities["cnn"].media_type                == MediaType.BROADCAST)
chk("fox_news=BROADCAST", r.entities["fox_news"].media_type           == MediaType.BROADCAST)
chk("bbc=BROADCAST",     r.entities["bbc"].media_type                == MediaType.BROADCAST)
chk("reuters=WIRE",      r.entities["reuters"].media_type            == MediaType.WIRE)
chk("substack=DIGITAL",  r.entities["substack_independent"].media_type == MediaType.DIGITAL)
chk("twitter=SOCIAL",    r.entities["twitter_x_platform"].media_type == MediaType.SOCIAL)
chk("joe_rogan=PODCAST", r.entities["joe_rogan_podcast"].media_type  == MediaType.PODCAST)
chk("3 BROADCAST",       len(s.entities_by_type(MediaType.BROADCAST)) == 3)
chk("1 WIRE",            len(s.entities_by_type(MediaType.WIRE))      == 1)

sec("S3: TS — Trust Score")
# reuters=(80+82+78)/3=80.0 HIGH_TRUST; bbc=(72+75+70)/3=72.33 MODERATE_TRUST
# cnn=(52+48+55)/3=51.67 MODERATE_TRUST; substack=(58+55+52)/3=55.0 MODERATE_TRUST
# joe_rogan=(58+55+52)/3=55.0 MODERATE; fox_news=(38+35+42)/3=38.33 LOW_TRUST
# twitter_x=(28+25+32)/3=28.33 LOW_TRUST
chk("reuters ts=80.0",     abs(r.ts_records["reuters"].ts               - 80.0)  < 0.01)
chk("bbc ts=72.33",        abs(r.ts_records["bbc"].ts                   - 72.33) < 0.01)
chk("cnn ts=51.67",        abs(r.ts_records["cnn"].ts                   - 51.67) < 0.01)
chk("fox_news ts=38.33",   abs(r.ts_records["fox_news"].ts              - 38.33) < 0.01)
chk("twitter ts=28.33",    abs(r.ts_records["twitter_x_platform"].ts   - 28.33) < 0.01)
chk("reuters ts=HIGH_TRUST",  r.ts_records["reuters"].ts_level          == TSLevel.HIGH_TRUST)
chk("bbc ts=MODERATE_TRUST",  r.ts_records["bbc"].ts_level              == TSLevel.MODERATE_TRUST)
chk("cnn ts=MODERATE_TRUST",  r.ts_records["cnn"].ts_level              == TSLevel.MODERATE_TRUST)
chk("fox_news ts=LOW_TRUST",  r.ts_records["fox_news"].ts_level         == TSLevel.LOW_TRUST)
chk("twitter ts=LOW_TRUST",   r.ts_records["twitter_x_platform"].ts_level == TSLevel.LOW_TRUST)
chk("1 HIGH_TRUST",           len(r.get_high_trust()) == 1)
chk("2 LOW_OR_UNTRUSTED",     len(r.get_low_or_untrusted()) == 2)
chk("4 MODERATE_TRUST",       sum(1 for v in r.ts_records.values() if v.ts_level==TSLevel.MODERATE_TRUST) == 4)

sec("S4: CD — Credibility Drift")
# twitter=(78+80+75)/3=77.67 COLLAPSED; fox=(65+68+62)/3=65.0 SIGNIFICANT_DRIFT
# cnn=(55+52+58)/3=55.0 SIGNIFICANT_DRIFT; joe_rogan=(35+38+32)/3=35.0 DRIFTING
# bbc=(28+25+30)/3=27.67 DRIFTING; reuters=(15+18+12)/3=15.0 STABLE
# substack=(20+22+18)/3=20.0 STABLE
chk("twitter cd=77.67",       abs(r.cd_records["twitter_x_platform"].cd  - 77.67) < 0.01)
chk("fox_news cd=65.0",       abs(r.cd_records["fox_news"].cd            - 65.0)  < 0.01)
chk("cnn cd=55.0",            abs(r.cd_records["cnn"].cd                 - 55.0)  < 0.01)
chk("joe_rogan cd=35.0",      abs(r.cd_records["joe_rogan_podcast"].cd   - 35.0)  < 0.01)
chk("bbc cd=27.67",           abs(r.cd_records["bbc"].cd                 - 27.67) < 0.01)
chk("reuters cd=15.0",        abs(r.cd_records["reuters"].cd             - 15.0)  < 0.01)
chk("substack cd=20.0",       abs(r.cd_records["substack_independent"].cd - 20.0) < 0.01)
chk("twitter cd=COLLAPSED",   r.cd_records["twitter_x_platform"].cd_level  == CDLevel.COLLAPSED)
chk("fox_news cd=SIGNIFICANT", r.cd_records["fox_news"].cd_level          == CDLevel.SIGNIFICANT_DRIFT)
chk("cnn cd=SIGNIFICANT",     r.cd_records["cnn"].cd_level               == CDLevel.SIGNIFICANT_DRIFT)
chk("joe_rogan cd=DRIFTING",  r.cd_records["joe_rogan_podcast"].cd_level  == CDLevel.DRIFTING)
chk("bbc cd=DRIFTING",        r.cd_records["bbc"].cd_level               == CDLevel.DRIFTING)
chk("reuters cd=STABLE",      r.cd_records["reuters"].cd_level           == CDLevel.STABLE)
chk("substack cd=STABLE",     r.cd_records["substack_independent"].cd_level == CDLevel.STABLE)
chk("1 COLLAPSED",            len(r.get_collapsed()) == 1)
chk("2 STABLE",               len(r.get_stable()) == 2)
chk("2 SIGNIFICANT_DRIFT",    sum(1 for v in r.cd_records.values() if v.cd_level==CDLevel.SIGNIFICANT_DRIFT) == 2)

sec("S5: AMR — Audience Migration Rate")
# joe_rogan=(82+85+80)/3=82.33 CRITICAL; twitter=(72+75+70)/3=72.33 HIGH
# substack=(55+58+52)/3=55.0 HIGH; cnn=(42+45+40)/3=42.33 MODERATE
# fox_news=(38+40+35)/3=37.67 MODERATE; bbc=(22+25+20)/3=22.33 LOW; reuters=(15+18+12)/3=15.0 LOW
chk("joe_rogan amr=82.33",    abs(r.amr_records["joe_rogan_podcast"].amr    - 82.33) < 0.01)
chk("twitter amr=72.33",      abs(r.amr_records["twitter_x_platform"].amr   - 72.33) < 0.01)
chk("substack amr=55.0",      abs(r.amr_records["substack_independent"].amr - 55.0)  < 0.01)
chk("cnn amr=42.33",          abs(r.amr_records["cnn"].amr                  - 42.33) < 0.01)
chk("reuters amr=15.0",       abs(r.amr_records["reuters"].amr              - 15.0)  < 0.01)
chk("joe_rogan amr=CRITICAL", r.amr_records["joe_rogan_podcast"].amr_level   == AMRLevel.CRITICAL)
chk("twitter amr=HIGH",       r.amr_records["twitter_x_platform"].amr_level  == AMRLevel.HIGH)
chk("substack amr=HIGH",      r.amr_records["substack_independent"].amr_level == AMRLevel.HIGH)
chk("cnn amr=MODERATE",       r.amr_records["cnn"].amr_level                == AMRLevel.MODERATE)
chk("reuters amr=LOW",        r.amr_records["reuters"].amr_level            == AMRLevel.LOW)
chk("1 CRITICAL AMR",         len(r.get_critical_amr()) == 1)
chk("2 HIGH AMR",             sum(1 for v in r.amr_records.values() if v.amr_level==AMRLevel.HIGH) == 2)
chk("2 LOW AMR",              sum(1 for v in r.amr_records.values() if v.amr_level==AMRLevel.LOW) == 2)

sec("S6: Rankings")
rt = s.rank_by_ts()
rc = s.rank_by_cd()
ra = s.rank_by_amr()
chk("rank_by_ts returns 7",    len(rt) == 7)
chk("ts rank[0]=reuters",      rt[0][0] == "reuters")
chk("ts rank[-1]=twitter",     rt[-1][0] == "twitter_x_platform")
chk("cd rank[0]=twitter",      rc[0][0]  == "twitter_x_platform")
chk("amr rank[0]=joe_rogan",   ra[0][0]  == "joe_rogan_podcast")
chk("ts descending",           all(rt[i][1] >= rt[i+1][1] for i in range(6)))
chk("cd descending",           all(rc[i][1] >= rc[i+1][1] for i in range(6)))
chk("amr descending",          all(ra[i][1] >= ra[i+1][1] for i in range(6)))

sec("S7: Credibility crisis filter")
crisis = s.credibility_crisis_entities()
# LOW_TRUST: fox_news, twitter_x; SIGNIFICANT_DRIFT/COLLAPSED: cnn, fox_news, twitter_x
# fox_news = LOW_TRUST + SIGNIFICANT_DRIFT ✓; twitter_x = LOW_TRUST + COLLAPSED ✓
chk("at least 2 in crisis",       len(crisis) >= 2)
chk("fox_news in crisis",         "fox_news" in crisis)
chk("twitter_x in crisis",        "twitter_x_platform" in crisis)
chk("reuters NOT in crisis",      "reuters" not in crisis)

sec("S8: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agents",                         len(results) == 3)
chk("trust agent",                      "trust"     in rmap)
chk("drift agent",                      "drift"     in rmap)
chk("migration agent",                  "migration" in rmap)
chk("trust high_trust_count=1",         rmap["trust"]["high_trust_count"] == 1)
chk("trust low_or_untrusted=2",         rmap["trust"]["low_or_untrusted_count"] == 2)
chk("trust top_entity=reuters",         rmap["trust"]["top_entity"] == "reuters")
chk("drift collapsed_count=1",          rmap["drift"]["collapsed_count"] == 1)
chk("drift significant_drift_count=2",  rmap["drift"]["significant_drift_count"] == 2)
chk("drift stable_count=2",             rmap["drift"]["stable_count"] == 2)
chk("migration critical_amr=1",         rmap["migration"]["critical_amr_count"] == 1)
chk("migration high_or_crit>=3",        rmap["migration"]["high_or_critical_count"] >= 3)

sec("S9: MTCDS Report")
rep = s.mtcds_report()
chk("report_type=MTCR",           rep["report_type"] == "MTCR")
chk("module=mtcds",               rep["module"] == "mtcds")
chk("entity_count=7",             rep["entity_count"] == 7)
chk("high_trust_count=1",         rep["high_trust_count"] == 1)
chk("low_or_untrusted=2",         rep["low_or_untrusted_count"] == 2)
chk("collapsed_cd=1",             rep["collapsed_cd_count"] == 1)
chk("critical_amr=1",             rep["critical_amr_count"] == 1)
chk("top_by_ts has 3",            len(rep["top_by_ts"]) == 3)
chk("top_by_ts[0]=reuters",       rep["top_by_ts"][0]["entity_id"] == "reuters")

sec("S10: Veritaxis + Accessors")
ve = s.veritaxis_entry()
chk("module_id=mtcds",            ve["module_id"] == "mtcds")
chk("stack_position=15",          ve["stack_position"] == 15)
chk("algorithms=3",               ve["algorithms"] == 3)
chk("output=MTCR",                ve["output"] == "MTCR")
chk("ipmsis in integration",      "ipmsis" in ve["integration"])
chk("cmes in integration",        "cmes"   in ve["integration"])
val = s.validate_all()
chk("val ts high_trust=1",        val["ts"]["high_trust_count"] == 1)
chk("val cd collapsed=1",         val["cd"]["collapsed_count"] == 1)
chk("val amr critical=1",         val["amr"]["critical_count"] == 1)
chk("accessor entity()",          s.entity("reuters").media_type == MediaType.WIRE)

T = PASS + FAIL
print(f"\n{'='*50}\n  MTCDS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
