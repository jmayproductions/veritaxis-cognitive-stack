"""
smoke_cmes.py — CMES Concurrent Media Event System smoke test
Target: 0 failures across all 16 sections
"""
import sys
sys.path.insert(0, r"s:\Stack Template\module_bench\thinking_module\thinking_types")

from layer_2_intelligence.cmes import CMESSystem
from layer_2_intelligence.cmes.models import (
    NarrativeRole, ConcurrentArchetype,
    AAILevel, NCSLevel, DPSLevel, ASILevel, NPSLevel, NVGLevel,
)

PASS = 0
FAIL = 0


def chk(label: str, condition: bool) -> None:
    global PASS, FAIL
    if condition:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL: {label}")


def section(title: str) -> None:
    print(f"\n{'─'*60}")
    print(f"  {title}")
    print(f"{'─'*60}")


# ─── Load ─────────────────────────────────────────────────────────────────────
system = CMESSystem.load()
reg    = system.registry

# ── S1: Registry sizes ────────────────────────────────────────────────────────
section("S1: Registry table sizes")
chk("9 narratives",       len(reg.narratives)   == 9)
chk("9 aai_records",      len(reg.aai_records)  == 9)
chk("7 ncs_records",      len(reg.ncs_records)  == 7)
chk("5 dps_records",      len(reg.dps_records)  == 5)
chk("1 asi_record",       len(reg.asi_records)  == 1)
chk("9 nps_records",      len(reg.nps_records)  == 9)
chk("9 nvg_records",      len(reg.nvg_records)  == 9)

# ── S2: Narrative records ─────────────────────────────────────────────────────
section("S2: Narrative records")
chk("jan6 exists",              "jan6_committee_hearings" in reg.narratives)
chk("roe exists",               "roe_v_wade_leak"         in reg.narratives)
chk("fed exists",               "fed_interest_rate_hike"  in reg.narratives)
chk("jan6 role=PRIMARY",        reg.narratives["jan6_committee_hearings"].role == NarrativeRole.PRIMARY)
chk("baby_formula role=SUPPRESSED", reg.narratives["baby_formula_shortage"].role == NarrativeRole.SUPPRESSED)
chk("fed role=SUPPRESSED",      reg.narratives["fed_interest_rate_hike"].role == NarrativeRole.SUPPRESSED)
chk("twitter archetype=DISTRACTION_PAIRING",
    reg.narratives["twitter_elon_acquisition"].archetype == ConcurrentArchetype.DISTRACTION_PAIRING)
chk("fbi archetype=STAGGERED_RELEASE",
    reg.narratives["fbi_mar_a_lago_raid"].archetype == ConcurrentArchetype.STAGGERED_RELEASE)
chk("monkeypox archetype=NARRATIVE_FLOODING",
    reg.narratives["monkeypox_outbreak"].archetype == ConcurrentArchetype.NARRATIVE_FLOODING)
chk("3 PRIMARY narratives",     len(system.narratives_by_role(NarrativeRole.PRIMARY))    == 3)
chk("3 SECONDARY narratives",   len(system.narratives_by_role(NarrativeRole.SECONDARY))  == 3)
chk("3 SUPPRESSED narratives",  len(system.narratives_by_role(NarrativeRole.SUPPRESSED)) == 3)

# ── S3: AAI scores ────────────────────────────────────────────────────────────
section("S3: AAI — Attention Allocation Index")
total_pct = sum(r.aai_pct for r in reg.aai_records.values())
chk("AAI pct sums to ~100%",    abs(total_pct - 100.0) < 0.2)
chk("roe highest AAI raw",      reg.aai_records["roe_v_wade_leak"].aai_pct == max(r.aai_pct for r in reg.aai_records.values()))
chk("fed lowest AAI raw",       reg.aai_records["fed_interest_rate_hike"].aai_pct == min(r.aai_pct for r in reg.aai_records.values()))
# roe aai_pct ≈ 270/1469*100 ≈ 18.4% → MODERATE (16-30)
chk("roe level=MODERATE",
    reg.aai_records["roe_v_wade_leak"].aai_level == AAILevel.MODERATE)
chk("fed level=MINIMAL",        reg.aai_records["fed_interest_rate_hike"].aai_level == AAILevel.MINIMAL)
chk("baby_formula level=LOW",   reg.aai_records["baby_formula_shortage"].aai_level == AAILevel.LOW)
# hunter aai_pct ≈ 60/1469*100 ≈ 4.1% → MINIMAL (0-5)
chk("hunter level=MINIMAL",     reg.aai_records["hunter_biden_laptop_ii"].aai_level == AAILevel.MINIMAL)
chk("aai_pct > 0 for all",      all(r.aai_pct > 0 for r in reg.aai_records.values()))
chk("aai_raw = e+r+c for roe",
    abs(reg.aai_records["roe_v_wade_leak"].aai_raw - (88 + 92 + 90)) < 0.01)

# ── S4: NCS ───────────────────────────────────────────────────────────────────
section("S4: NCS — Narrative Collision Score")
chk("fbi_raid_vs_hunter = DIRECT_COLLISION",
    reg.ncs_records["fbi_raid_vs_hunter"].ncs_level == NCSLevel.DIRECT_COLLISION)
chk("fbi_raid_vs_hunter ncs > 80",
    reg.ncs_records["fbi_raid_vs_hunter"].ncs > 80)
chk("jan6_vs_roe = HIGH_COMPETITION",
    reg.ncs_records["jan6_vs_roe"].ncs_level == NCSLevel.HIGH_COMPETITION)
chk("roe_vs_twitter = HIGH_COMPETITION",
    reg.ncs_records["roe_vs_twitter"].ncs_level == NCSLevel.HIGH_COMPETITION)
chk("jan6_vs_fbi_raid = HIGH_COMPETITION",
    reg.ncs_records["jan6_vs_fbi_raid"].ncs_level == NCSLevel.HIGH_COMPETITION)
chk("exactly 1 DIRECT_COLLISION",
    len(system.direct_collision_pairs()) == 1)
chk("direct collision = fbi_raid_vs_hunter",
    "fbi_raid_vs_hunter" in system.direct_collision_pairs())
chk("ncs = mean of 3 components for jan6_vs_roe",
    abs(reg.ncs_records["jan6_vs_roe"].ncs - (45+88+72)/3) < 0.01)

# ── S5: DPS ───────────────────────────────────────────────────────────────────
section("S5: DPS — Distraction Probability Score")
chk("fbi_raid_distracts_hunter = CRITICAL",
    reg.dps_records["fbi_raid_distracts_hunter"].dps_level == DPSLevel.CRITICAL)
chk("fbi_raid_distracts_hunter dps > 75",
    reg.dps_records["fbi_raid_distracts_hunter"].dps > 75)
chk("twitter_distracts_baby_formula = HIGH",
    reg.dps_records["twitter_distracts_baby_formula"].dps_level == DPSLevel.HIGH)
chk("jan6_distracts_fed_rate = HIGH",
    reg.dps_records["jan6_distracts_fed_rate"].dps_level == DPSLevel.HIGH)
chk("exactly 1 CRITICAL DPS pair",
    len([r for r in reg.dps_records.values() if r.dps_level == DPSLevel.CRITICAL]) == 1)
chk("high_distraction_pairs includes twitter_distracts_baby_formula",
    "twitter_distracts_baby_formula" in system.high_distraction_pairs())
chk("dps formula check for fbi_raid_distracts_hunter",
    abs(reg.dps_records["fbi_raid_distracts_hunter"].dps - (80+85+78+82)/4) < 0.01)

# ── S6: ASI ───────────────────────────────────────────────────────────────────
section("S6: ASI — Agenda Saturation Index")
asi_rec = system.asi("q2_2022_news_cycle")
chk("q2_2022_news_cycle exists",    asi_rec is not None)
chk("ASI = OVERLOADED",             asi_rec.asi_level == ASILevel.OVERLOADED)
chk("ASI = 100 (capped)",           asi_rec.asi == 100.0)
chk("n_narratives = 9",             asi_rec.number_of_active_narratives == 9)
chk("time_window = 5",              asi_rec.time_window == 5.0)
chk("avg_intensity = 62",           asi_rec.average_intensity == 62.0)
chk("raw would exceed 100",         (9 * 62.0 / 5.0) > 100)

# ── S7: NPS ───────────────────────────────────────────────────────────────────
section("S7: NPS — Narrative Priority Score")
chk("roe NPS = CRITICAL",           reg.nps_records["roe_v_wade_leak"].nps_level          == NPSLevel.CRITICAL)
chk("fbi NPS = CRITICAL",           reg.nps_records["fbi_mar_a_lago_raid"].nps_level       == NPSLevel.CRITICAL)
chk("fed NPS = CRITICAL",           reg.nps_records["fed_interest_rate_hike"].nps_level    == NPSLevel.CRITICAL)
chk("twitter NPS = MODERATE",       reg.nps_records["twitter_elon_acquisition"].nps_level  == NPSLevel.MODERATE)
# ukraine=78.75, baby_formula=78.75, fbi=85.25, roe=88.75, fed=88.75 → all CRITICAL (>75)
chk("ukraine NPS = CRITICAL",       reg.nps_records["ukraine_aid_package"].nps_level      == NPSLevel.CRITICAL)
chk("baby_formula NPS = CRITICAL",  reg.nps_records["baby_formula_shortage"].nps_level    == NPSLevel.CRITICAL)
chk("5 CRITICAL NPS narratives",
    len([r for r in reg.nps_records.values() if r.nps_level == NPSLevel.CRITICAL]) == 5)
chk("nps formula check for twitter",
    abs(reg.nps_records["twitter_elon_acquisition"].nps - (40+30+45+55)/4) < 0.01)
chk("nps formula check for roe",
    abs(reg.nps_records["roe_v_wade_leak"].nps - (92+85+88+90)/4) < 0.01)
chk("roe NPS > twitter NPS",
    reg.nps_records["roe_v_wade_leak"].nps > reg.nps_records["twitter_elon_acquisition"].nps)

# ── S8: NVG ───────────────────────────────────────────────────────────────────
section("S8: NVG — Narrative Visibility Gap")
chk("all 9 NVG positive",           all(r.nvg > 0 for r in reg.nvg_records.values()))
chk("fed highest NVG",
    reg.nvg_records["fed_interest_rate_hike"].nvg == max(r.nvg for r in reg.nvg_records.values()))
chk("fed NVG > 84",                 reg.nvg_records["fed_interest_rate_hike"].nvg > 84)
chk("fed NVG = SEVERELY_UNDEREXPOSED",
    reg.nvg_records["fed_interest_rate_hike"].nvg_level == NVGLevel.SEVERELY_UNDEREXPOSED)
chk("roe NVG = SEVERELY_UNDEREXPOSED",
    reg.nvg_records["roe_v_wade_leak"].nvg_level == NVGLevel.SEVERELY_UNDEREXPOSED)
chk("twitter NVG = UNDEREXPOSED (< 50)",
    reg.nvg_records["twitter_elon_acquisition"].nvg_level == NVGLevel.UNDEREXPOSED)
chk("nvg formula: fed = nps - aai_pct",
    abs(reg.nvg_records["fed_interest_rate_hike"].nvg -
        (reg.nps_records["fed_interest_rate_hike"].nps -
         reg.aai_records["fed_interest_rate_hike"].aai_pct)) < 0.01)
chk("9 underexposed narratives",    len(system.underexposed_narratives()) == 9)
chk("0 overexposed narratives",     len(system.overexposed_narratives()) == 0)

# ── S9: Rankings ─────────────────────────────────────────────────────────────
section("S9: Engine Rankings")
rank_nps = system.rank_by_nps()
rank_nvg = system.rank_by_nvg()
rank_aai = system.rank_by_aai()

chk("rank_by_nps returns 9 entries", len(rank_nps) == 9)
chk("rank_by_nvg returns 9 entries", len(rank_nvg) == 9)
chk("rank_by_aai returns 9 entries", len(rank_aai) == 9)
chk("rank_by_nps[0] is roe or fed (tied at 88.75)",
    rank_nps[0][0] in ("roe_v_wade_leak", "fed_interest_rate_hike"))
chk("rank_by_nvg[0] = fed_interest_rate_hike",
    rank_nvg[0][0] == "fed_interest_rate_hike")
chk("rank_by_aai[0] = roe_v_wade_leak",
    rank_aai[0][0] == "roe_v_wade_leak")
chk("rank_by_nps descending",
    all(rank_nps[i][1] >= rank_nps[i+1][1] for i in range(len(rank_nps)-1)))
chk("rank_by_nvg descending",
    all(rank_nvg[i][1] >= rank_nvg[i+1][1] for i in range(len(rank_nvg)-1)))
chk("rank_by_aai descending",
    all(rank_aai[i][1] >= rank_aai[i+1][1] for i in range(len(rank_aai)-1)))

# ── S10: Classification helpers ───────────────────────────────────────────────
section("S10: Classification helpers (registry)")
suppressed = reg.get_suppressed_narratives()
primary    = reg.get_primary_narratives()
under      = reg.get_underexposed_narratives()
direct_col = reg.get_direct_collisions()
crit_nps   = reg.get_critically_prioritized()
hi_dist    = reg.get_high_distraction_pairs()

chk("3 suppressed narratives",  len(suppressed) == 3)
chk("3 primary narratives",     len(primary)    == 3)
chk("9 underexposed",           len(under)      == 9)
chk("1 direct collision",       len(direct_col) == 1)
chk("5 critically prioritized", len(crit_nps)   == 5)
# dps > 50 includes all 5 pairs (CRITICAL > 75 also qualifies)
chk("5 high distraction pairs", len(hi_dist)    == 5)
chk("signal_burial archetype count",
    len(system.narratives_by_archetype(ConcurrentArchetype.SIGNAL_BURIAL)) == 3)
chk("dominant_narrative_overload count",
    len(system.narratives_by_archetype(ConcurrentArchetype.DOMINANT_NARRATIVE_OVERLOAD)) == 2)

# ── S11: Agent outputs ────────────────────────────────────────────────────────
section("S11: Agent outputs (6 agents)")
results = system.agent_results()
keys = {r["agent"] for r in results}
chk("6 agent results",              len(results) == 6)
chk("attention agent present",      "attention"  in keys)
chk("collision agent present",      "collision"  in keys)
chk("distraction agent present",    "distraction" in keys)
chk("saturation agent present",     "saturation" in keys)
chk("priority agent present",       "priority"   in keys)
chk("gap agent present",            "gap"        in keys)

res_map = {r["agent"]: r for r in results}

# attention
attn = res_map["attention"]
chk("attention: normalised=True",           attn["normalised"] is True)
chk("attention: record_count=9",            attn["record_count"] == 9)
chk("attention: total_pct ≈ 100",           abs(attn["total_pct"] - 100.0) < 0.2)

# collision
coll = res_map["collision"]
chk("collision: 1 direct collision",        coll["direct_collision_count"] == 1)
chk("collision: direct = fbi_raid_vs_hunter",
    coll["direct_collision_pairs"][0]["pair_id"] == "fbi_raid_vs_hunter")

# distraction
dist = res_map["distraction"]
chk("distraction: 1 critical pair",         dist["critical_pair_count"] == 1)
chk("distraction: critical = fbi_raid_distracts_hunter",
    dist["critical_pairs"][0]["pair_id"] == "fbi_raid_distracts_hunter")

# saturation
sat = res_map["saturation"]
chk("saturation: 1 overloaded window",      sat["overloaded_count"] == 1)
chk("saturation: window q2_2022 present",   "q2_2022_news_cycle" in sat["windows"])

# priority
pri = res_map["priority"]
chk("priority: 5 critical narratives",      pri["critical_count"] == 5)
chk("priority: rank[0] is roe or fed",
    pri["ranked"][0]["narrative_id"] in ("roe_v_wade_leak", "fed_interest_rate_hike"))

# gap
gap = res_map["gap"]
chk("gap: 9 underexposed",                  gap["underexposed_count"] == 9)
chk("gap: 0 overexposed",                   gap["overexposed_count"] == 0)
chk("gap: rank[0] = fed_interest_rate_hike",
    gap["ranked"][0]["narrative_id"] == "fed_interest_rate_hike")

# ── S12: CNIR report ─────────────────────────────────────────────────────────
section("S12: CNIR — Concurrent Narrative Intelligence Report")
cnir = system.cnir()
chk("report_type = CNIR",               cnir["report_type"] == "CNIR")
chk("module = cmes",                    cnir["module"] == "cmes")
chk("narrative_count = 9",             cnir["narrative_count"] == 9)
chk("collision_alerts has 1 item",     len(cnir["collision_alerts"]) == 1)
chk("collision_alerts = fbi_raid_vs_hunter",
    "fbi_raid_vs_hunter" in cnir["collision_alerts"])
chk("distraction_pairs count >= 4",     len(cnir["distraction_pairs"]) >= 4)
chk("asi level = Overloaded",           cnir["agenda_saturation"]["level"] == "Overloaded")
chk("asi = 100",                        cnir["agenda_saturation"]["asi"] == 100.0)
chk("underexposed_count = 9",           cnir["underexposed_count"] == 9)
chk("overexposed_count = 0",            cnir["overexposed_count"] == 0)
chk("suppressed_narratives count = 3",  len(cnir["suppressed_narratives"]) == 3)
chk("attention_battlefield has top_by_nps",  "top_by_nps" in cnir["attention_battlefield"])
chk("attention_battlefield has top_by_nvg",  "top_by_nvg" in cnir["attention_battlefield"])
chk("attention_battlefield has top_by_aai",  "top_by_aai" in cnir["attention_battlefield"])
chk("top_by_nps[0] is roe or fed",
    cnir["attention_battlefield"]["top_by_nps"][0]["narrative_id"]
    in ("roe_v_wade_leak", "fed_interest_rate_hike"))

# ── S13: Veritaxis entry ──────────────────────────────────────────────────────
section("S13: Veritaxis module entry")
ve = system.veritaxis_entry()
chk("module_id = cmes",         ve["module_id"] == "cmes")
chk("layer = layer_2_intelligence", ve["layer"] == "layer_2_intelligence")
chk("stack_position = 7",      ve["stack_position"] == 7)
chk("algorithms = 6",          ve["algorithms"] == 6)
chk("agents = 6",              ve["agents"] == 6)
chk("archetypes = 6",          ve["archetypes"] == 6)
chk("output = CNIR",           ve["output"] == "CNIR")
chk("narrative_roles = 4",     ve["narrative_roles"] == 4)
chk("6 integration targets",   len(ve["integration"]) == 6)
chk("ipmsis in integration",   "ipmsis" in ve["integration"])
chk("dcds in integration",     "dcds"   in ve["integration"])

# ── S14: Validate engine ──────────────────────────────────────────────────────
section("S14: Validate engine (all 6 modules)")
val = system.validate_all()
chk("aai module in validate",       "aai" in val)
chk("ncs module in validate",       "ncs" in val)
chk("dps module in validate",       "dps" in val)
chk("asi module in validate",       "asi" in val)
chk("nps module in validate",       "nps" in val)
chk("nvg module in validate",       "nvg" in val)
chk("aai normalised = True",        val["aai"]["normalised"] is True)
chk("ncs direct_collision_count=1", val["ncs"]["direct_collision_count"] == 1)
chk("dps critical_count=1",         val["dps"]["critical_count"] == 1)
chk("nps critical_count=5",         val["nps"]["critical_count"] == 5)
chk("nvg underexposed_count=9",     val["nvg"]["underexposed_count"] == 9)

# ── S15: Boundary / formula checks ────────────────────────────────────────────
section("S15: Boundary and formula checks")
# NVG bounds
nvg_scores = [r.nvg for r in reg.nvg_records.values()]
chk("all NVG in range (-100, +100)",    all(-100 <= v <= 100 for v in nvg_scores))
chk("NCS scores in [0, 100]",
    all(0 <= r.ncs <= 100 for r in reg.ncs_records.values()))
chk("DPS scores in [0, 100]",
    all(0 <= r.dps <= 100 for r in reg.dps_records.values()))
chk("NPS scores in [0, 100]",
    all(0 <= r.nps <= 100 for r in reg.nps_records.values()))
chk("AAI pct in [0, 100] each",
    all(0 <= r.aai_pct <= 100 for r in reg.aai_records.values()))
chk("ASI capped at 100",                reg.asi_records["q2_2022_news_cycle"].asi <= 100.0)

# formula spot checks
roe_ptr = reg.nps_records["roe_v_wade_leak"]
chk("roe NPS formula: (92+85+88+90)/4 = 88.75",
    abs(roe_ptr.nps - 88.75) < 0.01)
fed_nvg = reg.nvg_records["fed_interest_rate_hike"]
chk("fed NVG formula: nps(88.75) - aai_pct(4.0) ≈ 84.75",
    abs(fed_nvg.nvg - (reg.nps_records["fed_interest_rate_hike"].nps -
                        reg.aai_records["fed_interest_rate_hike"].aai_pct)) < 0.01)

# NCS band boundary: fbi_raid_vs_hunter > 80
chk("fbi_raid_vs_hunter NCS in DIRECT_COLLISION band (>80)",
    reg.ncs_records["fbi_raid_vs_hunter"].ncs > 80)

# ── S16: Accessor methods ─────────────────────────────────────────────────────
section("S16: System accessor methods")
chk("system.narrative() returns NarrativeRecord",
    system.narrative("roe_v_wade_leak").name == "Roe v. Wade Draft Leak")
chk("system.aai() returns AAIRecord",
    system.aai("roe_v_wade_leak").aai_pct > 0)
chk("system.ncs() returns NCSRecord",
    system.ncs("fbi_raid_vs_hunter").ncs > 80)
chk("system.dps() returns DPSRecord",
    system.dps("fbi_raid_distracts_hunter").dps > 75)
chk("system.asi() returns ASIRecord",
    system.asi("q2_2022_news_cycle").asi == 100.0)
chk("system.nps() returns NPSRecord",
    system.nps("fed_interest_rate_hike").nps > 80)
chk("system.nvg() returns NVGRecord",
    system.nvg("fed_interest_rate_hike").nvg > 80)

# ─── Final Results ────────────────────────────────────────────────────────────
TOTAL = PASS + FAIL
print(f"\n{'='*60}")
print(f"  CMES Smoke Test: {PASS}/{TOTAL} PASS | {FAIL} FAIL")
print(f"{'='*60}")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
