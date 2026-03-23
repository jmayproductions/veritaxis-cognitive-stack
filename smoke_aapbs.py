"""smoke_aapbs.py — AAPBS smoke test"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")
from layer_2_intelligence.aapbs import AAPBSSystem
from layer_2_intelligence.aapbs.models import PlatformType, ABSLevel, RDILevel, PDSLevel

PASS = FAIL = 0
def chk(label, cond):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print(f"  FAIL: {label}")
def sec(t): print(f"\n── {t}")

s = AAPBSSystem.load()
r = s.registry

sec("S1: Registry sizes")
chk("7 platforms",      len(r.platforms)    == 7)
chk("7 abs_records",    len(r.abs_records)  == 7)
chk("7 rdi_records",    len(r.rdi_records)  == 7)
chk("7 pds_records",    len(r.pds_records)  == 7)

sec("S2: Platform records")
chk("twitter_x exists",   "twitter_x"   in r.platforms)
chk("youtube exists",     "youtube"     in r.platforms)
chk("google_news exists", "google_news" in r.platforms)
chk("twitter_x SOCIAL_MEDIA",  r.platforms["twitter_x"].platform_type   == PlatformType.SOCIAL_MEDIA)
chk("youtube VIDEO",            r.platforms["youtube"].platform_type     == PlatformType.VIDEO)
chk("reddit FORUM",             r.platforms["reddit"].platform_type      == PlatformType.FORUM)
chk("google_news NEWS_AGG",     r.platforms["google_news"].platform_type == PlatformType.NEWS_AGG)

sec("S3: ABS — Algorithmic Bias Score")
# tiktok=(88+90+85)/3=87.67 EXTREME; facebook=(80+85+82)/3=82.33 EXTREME; reddit=(40+35+42)/3=39.0 MINOR
chk("tiktok abs=87.67",        abs(r.abs_records["tiktok"].abs_score    - 87.67) < 0.01)
chk("facebook abs=82.33",      abs(r.abs_records["facebook"].abs_score  - 82.33) < 0.01)
chk("reddit abs=39.0",         abs(r.abs_records["reddit"].abs_score    - 39.0)  < 0.01)
chk("google_news abs=57.67",   abs(r.abs_records["google_news"].abs_score - 57.67) < 0.01)
chk("tiktok abs=EXTREME_BIAS", r.abs_records["tiktok"].abs_level    == ABSLevel.EXTREME_BIAS)
chk("facebook abs=EXTREME_BIAS",r.abs_records["facebook"].abs_level == ABSLevel.EXTREME_BIAS)
chk("reddit abs=MINOR_BIAS",   r.abs_records["reddit"].abs_level    == ABSLevel.MINOR_BIAS)
chk("google_news abs=MODERATE_BIAS",r.abs_records["google_news"].abs_level==ABSLevel.MODERATE_BIAS)
chk("twitter_x abs=HIGH_BIAS", r.abs_records["twitter_x"].abs_level == ABSLevel.HIGH_BIAS)
chk("2 EXTREME_BIAS total",    len(s.extreme_bias_platforms()) == 2)

sec("S4: RDI — Reach Distortion Index")
# tiktok=(85+88+82)/3=85.0 SEVERE; reddit=(38+42+35)/3=38.33 LOW
chk("tiktok rdi=85.0",         abs(r.rdi_records["tiktok"].rdi    - 85.0)  < 0.01)
chk("reddit rdi=38.33",        abs(r.rdi_records["reddit"].rdi    - 38.33) < 0.01)
chk("facebook rdi=76.67",      abs(r.rdi_records["facebook"].rdi  - 76.67) < 0.01)
chk("instagram rdi=57.67",     abs(r.rdi_records["instagram"].rdi - 57.67) < 0.01)
chk("tiktok rdi=SEVERE",       r.rdi_records["tiktok"].rdi_level    == RDILevel.SEVERE)
chk("reddit rdi=LOW",          r.rdi_records["reddit"].rdi_level    == RDILevel.LOW)
chk("instagram rdi=MODERATE",  r.rdi_records["instagram"].rdi_level == RDILevel.MODERATE)
chk("facebook rdi=HIGH",       r.rdi_records["facebook"].rdi_level  == RDILevel.HIGH)
chk("1 SEVERE total",          len(s.severe_distortion_platforms()) == 1)
chk("severe=tiktok",           "tiktok" in s.severe_distortion_platforms())

sec("S5: PDS — Platform Dependency Score")
# youtube=(88+90+92)/3=90.0 CRITICAL; twitter_x=(80+85+78)/3=81.0 CRITICAL; facebook=(85+88+80)/3=84.33 CRITICAL
chk("youtube pds=90.0",        abs(r.pds_records["youtube"].pds    - 90.0)  < 0.01)
chk("twitter_x pds=81.0",      abs(r.pds_records["twitter_x"].pds  - 81.0)  < 0.01)
chk("facebook pds=84.33",      abs(r.pds_records["facebook"].pds   - 84.33) < 0.01)
chk("tiktok pds=74.33",        abs(r.pds_records["tiktok"].pds     - 74.33) < 0.01)
chk("reddit pds=41.0",         abs(r.pds_records["reddit"].pds     - 41.0)  < 0.01)
chk("youtube pds=CRITICAL",    r.pds_records["youtube"].pds_level    == PDSLevel.CRITICAL)
chk("twitter_x pds=CRITICAL",  r.pds_records["twitter_x"].pds_level == PDSLevel.CRITICAL)
chk("facebook pds=CRITICAL",   r.pds_records["facebook"].pds_level  == PDSLevel.CRITICAL)
chk("tiktok pds=HIGH",         r.pds_records["tiktok"].pds_level    == PDSLevel.HIGH)
chk("reddit pds=MODERATE",     r.pds_records["reddit"].pds_level    == PDSLevel.MODERATE)
chk("3 CRITICAL total",        len(s.critical_dependency_platforms()) == 3)

sec("S6: Rankings")
rank_abs = s.rank_by_abs()
rank_rdi = s.rank_by_rdi()
rank_pds = s.rank_by_pds()
chk("rank_by_abs returns 7",   len(rank_abs) == 7)
chk("rank_by_rdi returns 7",   len(rank_rdi) == 7)
chk("rank_by_pds returns 7",   len(rank_pds) == 7)
chk("abs rank[0]=tiktok",      rank_abs[0][0] == "tiktok")
chk("abs rank[-1]=reddit",     rank_abs[-1][0] == "reddit")
chk("rdi rank[0]=tiktok",      rank_rdi[0][0] == "tiktok")
chk("pds rank[0]=youtube",     rank_pds[0][0] == "youtube")
chk("abs descending",  all(rank_abs[i][1] >= rank_abs[i+1][1] for i in range(6)))
chk("pds descending",  all(rank_pds[i][1] >= rank_pds[i+1][1] for i in range(6)))

sec("S7: Agent outputs")
results = s.agent_results()
rmap = {res["agent"]: res for res in results}
chk("3 agent results",             len(results) == 3)
chk("amplification agent",         "amplification" in rmap)
chk("distortion agent",            "distortion"    in rmap)
chk("dependency agent",            "dependency"    in rmap)
chk("amplification extreme=2",     rmap["amplification"]["extreme_bias_count"] == 2)
chk("distortion severe=1",         rmap["distortion"]["severe_count"] == 1)
chk("dependency critical=3",       rmap["dependency"]["critical_count"] == 3)
chk("amplification top=tiktok",    rmap["amplification"]["top"] == "tiktok")

sec("S8: AAPBS Report")
rep = s.aapbs_report()
chk("report_type=PABAR",           rep["report_type"] == "PABAR")
chk("module=aapbs",                rep["module"] == "aapbs")
chk("platform_count=7",            rep["platform_count"] == 7)
chk("2 extreme_bias in report",    len(rep["extreme_bias"]) == 2)
chk("1 severe_distortion",         len(rep["severe_distortion"]) == 1)
chk("3 critical_dependency",       len(rep["critical_dependency"]) == 3)
chk("top_by_abs has 3",            len(rep["top_by_abs"]) == 3)
chk("top_by_pds[0]=youtube",       rep["top_by_pds"][0]["platform_id"] == "youtube")

sec("S9: Veritaxis entry")
ve = s.veritaxis_entry()
chk("module_id=aapbs",             ve["module_id"] == "aapbs")
chk("stack_position=9",            ve["stack_position"] == 9)
chk("algorithms=3",                ve["algorithms"] == 3)
chk("agents=3",                    ve["agents"] == 3)
chk("output=PABAR",                ve["output"] == "PABAR")
chk("msis in integration",         "msis"   in ve["integration"])
chk("ipmsis in integration",       "ipmsis" in ve["integration"])

sec("S10: Validate + Accessors")
val = s.validate_all()
chk("abs in validate",             "abs" in val)
chk("rdi in validate",             "rdi" in val)
chk("pds in validate",             "pds" in val)
chk("abs extreme_count=2",         val["abs"]["extreme_count"] == 2)
chk("rdi severe_count=1",          val["rdi"]["severe_count"] == 1)
chk("pds critical_count=3",        val["pds"]["critical_count"] == 3)
chk("accessor platform()",         s.platform("youtube").name == "YouTube")
chk("accessor abs()",              s.abs("tiktok").abs_score > 80)
chk("all abs in [0,100]",          all(0 <= rec.abs_score <= 100 for rec in r.abs_records.values()))
chk("all pds in [0,100]",          all(0 <= rec.pds <= 100 for rec in r.pds_records.values()))

T = PASS + FAIL
print(f"\n{'='*50}\n  AAPBS Smoke Test: {PASS}/{T} PASS | {FAIL} FAIL\n{'='*50}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
