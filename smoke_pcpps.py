"""smoke_pcpps.py — PCPPS smoke test.

9 pre-event scenarios × 7 registry tables × 6 scoring algorithms × 5 archetypes.
Target: 0 failures.

Run:
  cd "s:\\Stack Template\\module_bench\\thinking_module\\thinking_types"
  C:\\Users\\Jordan\\AppData\\Local\\Programs\\Python\\Python311\\python.exe smoke_pcpps.py
"""
import sys
import traceback

sys.path.insert(0, ".")

# ── Harness ───────────────────────────────────────────────────────────────────

PASS = 0
FAIL = 0


def chk(label: str, condition: bool) -> None:
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  [PASS] {label}")
    else:
        FAIL += 1
        print(f"  [FAIL] {label}")


def section(title: str) -> None:
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


# ── Load module ───────────────────────────────────────────────────────────────

try:
    from layer_2_intelligence.pcpps import PCPPSSystem
    from layer_2_intelligence.pcpps.models import (
        PESSLevel, SCILevel, PPDSLevel, EPFLevel, BFILevel, SSILevel,
        PreEventArchetype, SignalType,
    )
    from layer_2_intelligence.pcpps.agents import AGENTS
    m = PCPPSSystem().load()
    print("[OK] PCPPSSystem loaded and seeded.")
except Exception:
    traceback.print_exc()
    print("[FATAL] Could not import or load PCPPSSystem.")
    raise RuntimeError("Could not import or load PCPPSSystem — cannot run smoke test")

ALL_EVENTS = [
    "pre_napoleonic_wars",
    "pre_911_attacks",
    "pre_franz_ferdinand_assassination",
    "pre_american_revolution",
    "pre_fall_of_constantinople",
    "pre_medici_vatican_banking_era",
    "pre_lincoln_assassination",
    "pre_titanic_1912",
    "pre_jfk_assassination",
]

# ── Section 1: Registry sizes ─────────────────────────────────────────────────

section("1 · Registry sizes (7 tables × 9 events)")

chk("events table has 9 entries",         len(m.registry.events) == 9)
chk("pess_records table has 9 entries",   len(m.registry.pess_records) == 9)
chk("sci_records table has 9 entries",    len(m.registry.sci_records) == 9)
chk("ppds_records table has 9 entries",   len(m.registry.ppds_records) == 9)
chk("epf_records table has 9 entries",    len(m.registry.epf_records) == 9)
chk("bfi_records table has 9 entries",    len(m.registry.bfi_records) == 9)
chk("ssi_records table has 9 entries",    len(m.registry.ssi_records) == 9)

for eid in ALL_EVENTS:
    chk(f"  {eid} in events",       eid in m.registry.events)
    chk(f"  {eid} in pess_records", eid in m.registry.pess_records)
    chk(f"  {eid} in sci_records",  eid in m.registry.sci_records)
    chk(f"  {eid} in ppds_records", eid in m.registry.ppds_records)
    chk(f"  {eid} in epf_records",  eid in m.registry.epf_records)
    chk(f"  {eid} in bfi_records",  eid in m.registry.bfi_records)
    chk(f"  {eid} in ssi_records",  eid in m.registry.ssi_records)

# ── Section 2: Agent swarm ────────────────────────────────────────────────────

section("2 · Agent swarm (6 agents)")

chk("AGENTS dict has 6 entries", len(AGENTS) == 6)
for key in ["signal", "convergence", "positioning", "forecast", "beneficiary_forecast", "stress"]:
    chk(f"  agent '{key}' present", key in AGENTS)
    inst = AGENTS[key]()
    chk(f"  agent '{key}' has describe()", hasattr(inst, "describe"))
    desc = inst.describe()
    chk(f"  agent '{key}' describe() is non-empty str", isinstance(desc, str) and len(desc) > 10)

# ── Section 3: PESS scores ────────────────────────────────────────────────────

section("3 · PESS scores (all 9 → STRONG)")

expected_pess = {
    "pre_napoleonic_wars":               77.0,
    "pre_911_attacks":                   68.67,
    "pre_franz_ferdinand_assassination": 75.33,
    "pre_american_revolution":           77.5,
    "pre_fall_of_constantinople":        72.67,
    "pre_medici_vatican_banking_era":    63.33,
    "pre_lincoln_assassination":         77.0,
    "pre_titanic_1912":                  51.67,
    "pre_jfk_assassination":             73.17,
}

for eid, expected in expected_pess.items():
    rec = m.pess(eid)
    chk(f"  {eid} PESS score == {expected}", round(rec.pess_score, 2) == expected)
    chk(f"  {eid} PESS level == STRONG", rec.pess_level == PESSLevel.STRONG)

# ── Section 4: SCI scores ─────────────────────────────────────────────────────

section("4 · SCI scores")

chk("pre_napoleonic SCI level == PRE_EVENT_ALIGNMENT (only one)",
    m.sci("pre_napoleonic_wars").sci_level == SCILevel.PRE_EVENT_ALIGNMENT)
chk("pre_titanic SCI level == WEAK_CONVERGENCE (only one)",
    m.sci("pre_titanic_1912").sci_level == SCILevel.WEAK_CONVERGENCE)

strong_sci = [eid for eid in ALL_EVENTS
              if m.sci(eid).sci_level == SCILevel.STRONG_CONVERGENCE]
chk("exactly 7 events have SCI STRONG_CONVERGENCE", len(strong_sci) == 7)

expected_sci = {
    "pre_napoleonic_wars":               82.0,
    "pre_911_attacks":                   79.5,
    "pre_franz_ferdinand_assassination": 79.75,
    "pre_american_revolution":           78.0,
    "pre_fall_of_constantinople":        74.25,
    "pre_medici_vatican_banking_era":    67.5,
    "pre_lincoln_assassination":         78.5,
    "pre_titanic_1912":                  48.75,
    "pre_jfk_assassination":             79.0,
}

for eid, expected in expected_sci.items():
    chk(f"  {eid} SCI score == {expected}", m.sci(eid).sci_score == expected)

# ── Section 5: PPDS scores ────────────────────────────────────────────────────

section("5 · PPDS scores (all 9 → HIGH)")

expected_ppds = {
    "pre_napoleonic_wars":               78.0,
    "pre_911_attacks":                   76.25,
    "pre_franz_ferdinand_assassination": 76.25,
    "pre_american_revolution":           75.0,
    "pre_fall_of_constantinople":        74.5,
    "pre_medici_vatican_banking_era":    77.25,
    "pre_lincoln_assassination":         78.75,
    "pre_titanic_1912":                  51.25,
    "pre_jfk_assassination":             76.0,
}

for eid, expected in expected_ppds.items():
    rec = m.ppds(eid)
    chk(f"  {eid} PPDS score == {expected}", rec.ppds_score == expected)
    chk(f"  {eid} PPDS level == HIGH", rec.ppds_level == PPDSLevel.HIGH)

# ── Section 6: EPF scores ─────────────────────────────────────────────────────

section("6 · EPF scores (key predictive output)")

chk("pre_911 EPF level == HIGH (only HIGH)",
    m.epf("pre_911_attacks").epf_level == EPFLevel.HIGH)
chk("pre_titanic EPF level == WATCH (only WATCH)",
    m.epf("pre_titanic_1912").epf_level == EPFLevel.WATCH)

elevated_epf = [eid for eid in ALL_EVENTS
                if m.epf(eid).epf_level == EPFLevel.ELEVATED]
chk("exactly 7 events have EPF ELEVATED", len(elevated_epf) == 7)

expected_epf = {
    "pre_napoleonic_wars":               79.5,
    "pre_911_attacks":                   80.69,
    "pre_franz_ferdinand_assassination": 77.0,
    "pre_american_revolution":           78.25,
    "pre_fall_of_constantinople":        72.69,
    "pre_medici_vatican_banking_era":    69.19,
    "pre_lincoln_assassination":         76.81,
    "pre_titanic_1912":                  49.0,
    "pre_jfk_assassination":             79.25,
}

for eid, expected in expected_epf.items():
    chk(f"  {eid} EPF score == {expected}", m.epf(eid).epf_score == expected)

# ── Section 7: BFI scores ─────────────────────────────────────────────────────

section("7 · BFI scores and predicted entities")

chk("pre_napoleonic BFI level == HIGH (only HIGH)",
    m.bfi("pre_napoleonic_wars").bfi_level == BFILevel.HIGH)

elevated_bfi = [eid for eid in ALL_EVENTS
                if m.bfi(eid).bfi_level == BFILevel.ELEVATED]
chk("exactly 8 events have BFI ELEVATED", len(elevated_bfi) == 8)

expected_bfi = {
    "pre_napoleonic_wars":               82.15,
    "pre_911_attacks":                   78.06,
    "pre_franz_ferdinand_assassination": 73.81,
    "pre_american_revolution":           70.35,
    "pre_fall_of_constantinople":        75.08,
    "pre_medici_vatican_banking_era":    75.41,
    "pre_lincoln_assassination":         74.04,
    "pre_titanic_1912":                  57.21,
    "pre_jfk_assassination":             71.5,
}

for eid, expected in expected_bfi.items():
    chk(f"  {eid} BFI score == {expected}", m.bfi(eid).bfi_score == expected)

entity_map = {
    "pre_napoleonic_wars":               "rothschild_network",
    "pre_911_attacks":                   "defense_intelligence_sector",
    "pre_franz_ferdinand_assassination": "arms_munitions_consortia",
    "pre_american_revolution":           "franco_american_creditors",
    "pre_fall_of_constantinople":        "venetian_genoese_merchants",
    "pre_medici_vatican_banking_era":    "medici_papal_network",
    "pre_lincoln_assassination":         "national_banking_interests",
    "pre_titanic_1912":                  "lloyds_insurance_syndicate",
    "pre_jfk_assassination":             "national_security_agencies",
}

for eid, entity in entity_map.items():
    chk(f"  {eid} predicted_entity == {entity}",
        m.bfi(eid).predicted_entity == entity)

# ── Section 8: SSI scores ─────────────────────────────────────────────────────

section("8 · SSI scores and stress levels")

chk("pre_franz SSI level == CRITICAL (only CRITICAL)",
    m.ssi("pre_franz_ferdinand_assassination").ssi_level == SSILevel.CRITICAL)
chk("pre_titanic SSI level == MODERATE (only MODERATE)",
    m.ssi("pre_titanic_1912").ssi_level == SSILevel.MODERATE)
chk("pre_lincoln SSI level == ELEVATED (boundary: 80.0)",
    m.ssi("pre_lincoln_assassination").ssi_level == SSILevel.ELEVATED)

elevated_ssi = [eid for eid in ALL_EVENTS
                if m.ssi(eid).ssi_level == SSILevel.ELEVATED]
chk("exactly 7 events have SSI ELEVATED", len(elevated_ssi) == 7)

expected_ssi = {
    "pre_napoleonic_wars":               79.25,
    "pre_911_attacks":                   71.75,
    "pre_franz_ferdinand_assassination": 80.25,
    "pre_american_revolution":           78.75,
    "pre_fall_of_constantinople":        75.0,
    "pre_medici_vatican_banking_era":    62.0,
    "pre_lincoln_assassination":         80.0,
    "pre_titanic_1912":                  50.0,
    "pre_jfk_assassination":             75.75,
}

for eid, expected in expected_ssi.items():
    chk(f"  {eid} SSI score == {expected}", m.ssi(eid).ssi_score == expected)

# ── Section 9: Archetype classification ──────────────────────────────────────

section("9 · Archetype classification (5 archetypes)")

archetype_map = {
    "pre_napoleonic_wars":               PreEventArchetype.QUIET_CAPITAL_SHIFT,
    "pre_911_attacks":                   PreEventArchetype.NARRATIVE_SOFT_LAUNCH,
    "pre_franz_ferdinand_assassination": PreEventArchetype.STRATEGIC_WITHDRAWAL_ENTRY,
    "pre_american_revolution":           PreEventArchetype.POLICY_PREPARATION_PHASE,
    "pre_fall_of_constantinople":        PreEventArchetype.STRATEGIC_WITHDRAWAL_ENTRY,
    "pre_medici_vatican_banking_era":    PreEventArchetype.QUIET_CAPITAL_SHIFT,
    "pre_lincoln_assassination":         PreEventArchetype.POLICY_PREPARATION_PHASE,
    "pre_titanic_1912":                  PreEventArchetype.MARKET_SIGNAL_DIVERGENCE,
    "pre_jfk_assassination":             PreEventArchetype.POLICY_PREPARATION_PHASE,
}

for eid, expected_arch in archetype_map.items():
    chk(f"  {eid} archetype == {expected_arch.value}",
        m.archetype(eid) == expected_arch)

groups = m.group_by_archetype()

chk("QUIET_CAPITAL_SHIFT has 2 events",
    len(groups[PreEventArchetype.QUIET_CAPITAL_SHIFT]) == 2)
chk("  napoleonic in QUIET_CAPITAL_SHIFT",
    "pre_napoleonic_wars" in groups[PreEventArchetype.QUIET_CAPITAL_SHIFT])
chk("  medici in QUIET_CAPITAL_SHIFT",
    "pre_medici_vatican_banking_era" in groups[PreEventArchetype.QUIET_CAPITAL_SHIFT])

chk("NARRATIVE_SOFT_LAUNCH has 1 event",
    len(groups[PreEventArchetype.NARRATIVE_SOFT_LAUNCH]) == 1)
chk("  911 in NARRATIVE_SOFT_LAUNCH",
    "pre_911_attacks" in groups[PreEventArchetype.NARRATIVE_SOFT_LAUNCH])

chk("STRATEGIC_WITHDRAWAL_ENTRY has 2 events",
    len(groups[PreEventArchetype.STRATEGIC_WITHDRAWAL_ENTRY]) == 2)
chk("  franz in STRATEGIC_WITHDRAWAL_ENTRY",
    "pre_franz_ferdinand_assassination" in groups[PreEventArchetype.STRATEGIC_WITHDRAWAL_ENTRY])
chk("  constantinople in STRATEGIC_WITHDRAWAL_ENTRY",
    "pre_fall_of_constantinople" in groups[PreEventArchetype.STRATEGIC_WITHDRAWAL_ENTRY])

chk("POLICY_PREPARATION_PHASE has 3 events",
    len(groups[PreEventArchetype.POLICY_PREPARATION_PHASE]) == 3)
chk("  american_rev in POLICY_PREPARATION_PHASE",
    "pre_american_revolution" in groups[PreEventArchetype.POLICY_PREPARATION_PHASE])
chk("  lincoln in POLICY_PREPARATION_PHASE",
    "pre_lincoln_assassination" in groups[PreEventArchetype.POLICY_PREPARATION_PHASE])
chk("  jfk in POLICY_PREPARATION_PHASE",
    "pre_jfk_assassination" in groups[PreEventArchetype.POLICY_PREPARATION_PHASE])

chk("MARKET_SIGNAL_DIVERGENCE has 1 event",
    len(groups[PreEventArchetype.MARKET_SIGNAL_DIVERGENCE]) == 1)
chk("  titanic in MARKET_SIGNAL_DIVERGENCE",
    "pre_titanic_1912" in groups[PreEventArchetype.MARKET_SIGNAL_DIVERGENCE])

# ── Section 10: Classification helpers ───────────────────────────────────────

section("10 · Classification helpers")

hp = m.high_probability_events()
chk("high_probability_events() returns a list", isinstance(hp, list))
chk("high_probability_events() has 1 event", len(hp) == 1)
chk("pre_911 in high_probability_events", "pre_911_attacks" in hp)

pea = m.pre_event_alignment_events()
chk("pre_event_alignment_events() has 1 event", len(pea) == 1)
chk("pre_napoleonic in pre_event_alignment_events", "pre_napoleonic_wars" in pea)

cse = m.critical_stress_events()
chk("critical_stress_events() has 1 event", len(cse) == 1)
chk("pre_franz in critical_stress_events", "pre_franz_ferdinand_assassination" in cse)

# ── Section 11: Rankings ──────────────────────────────────────────────────────

section("11 · Rankings")

epf_rank = m.rank_by_epf()
chk("rank_by_epf() returns 9 items",          len(epf_rank) == 9)
chk("rank_by_epf()[0] == pre_911_attacks",    epf_rank[0] == "pre_911_attacks")
chk("rank_by_epf()[1] == pre_napoleonic_wars", epf_rank[1] == "pre_napoleonic_wars")
chk("rank_by_epf()[-1] == pre_titanic_1912",  epf_rank[-1] == "pre_titanic_1912")

sci_rank = m.rank_by_sci()
chk("rank_by_sci()[0] == pre_napoleonic_wars", sci_rank[0] == "pre_napoleonic_wars")
chk("rank_by_sci()[-1] == pre_titanic_1912",  sci_rank[-1] == "pre_titanic_1912")

bfi_rank = m.rank_by_bfi()
chk("rank_by_bfi()[0] == pre_napoleonic_wars", bfi_rank[0] == "pre_napoleonic_wars")
chk("rank_by_bfi()[-1] == pre_titanic_1912",  bfi_rank[-1] == "pre_titanic_1912")

ssi_rank = m.rank_by_ssi()
chk("rank_by_ssi()[0] == pre_franz_ferdinand_assassination",
    ssi_rank[0] == "pre_franz_ferdinand_assassination")
chk("rank_by_ssi()[-1] == pre_titanic_1912", ssi_rank[-1] == "pre_titanic_1912")

# Verify descending order for EPF
epf_scores = [m.epf(eid).raw_epf for eid in epf_rank]
chk("rank_by_epf() is descending", epf_scores == sorted(epf_scores, reverse=True))

ssi_scores = [m.ssi(eid).raw_ssi for eid in ssi_rank]
chk("rank_by_ssi() is descending", ssi_scores == sorted(ssi_scores, reverse=True))

# ── Section 12: Scenario engine ───────────────────────────────────────────────

section("12 · Scenario engine")

sc_napo = m.scenario("pre_napoleonic_wars")
chk("napoleonic scenario is a dict", isinstance(sc_napo, dict))
chk("scenario has 'event_id' key",         "event_id" in sc_napo)
chk("scenario has 'observation_window'",   "observation_window" in sc_napo)
chk("scenario has 'observation_start_year'", "observation_start_year" in sc_napo)
chk("scenario has 'observation_end_year'", "observation_end_year" in sc_napo)
chk("scenario has 'duration_years'",       "duration_years" in sc_napo)
chk("scenario has 'archetype'",            "archetype" in sc_napo)
chk("scenario has 'predicted_entity'",     "predicted_entity" in sc_napo)
chk("scenario has 'epf_score'",            "epf_score" in sc_napo)
chk("scenario has 'bfi_score'",            "bfi_score" in sc_napo)
chk("napoleonic obs start == 1800",        sc_napo["observation_start_year"] == 1800)
chk("napoleonic obs end   == 1815",        sc_napo["observation_end_year"] == 1815)
chk("napoleonic duration  == 15",          sc_napo["duration_years"] == 15)
chk("napoleonic archetype == Quiet Capital Shift",
    sc_napo["archetype"] == "Quiet Capital Shift")

sc_911 = m.scenario("pre_911_attacks")
chk("911 obs start == 1998",  sc_911["observation_start_year"] == 1998)
chk("911 obs end   == 2001",  sc_911["observation_end_year"] == 2001)
chk("911 duration  == 3",     sc_911["duration_years"] == 3)
chk("911 archetype == Narrative Soft Launch",
    sc_911["archetype"] == "Narrative Soft Launch")

sc_titanic = m.scenario("pre_titanic_1912")
chk("titanic duration == 7",  sc_titanic["duration_years"] == 7)
chk("titanic archetype == Market Signal Divergence",
    sc_titanic["archetype"] == "Market Signal Divergence")

sc_medici = m.scenario("pre_medici_vatican_banking_era")
chk("medici duration == 20",  sc_medici["duration_years"] == 20)

all_sc = m.all_scenarios()
chk("all_scenarios() returns list of 9", isinstance(all_sc, list) and len(all_sc) == 9)

# ── Section 13: ForecastAgent deep checks ────────────────────────────────────

section("13 · ForecastAgent deep checks")

from layer_2_intelligence.pcpps.agents import ForecastAgent
fa = ForecastAgent()
hp_events = fa.high_probability_events(m.registry)
chk("ForecastAgent.high_probability_events has 1", len(hp_events) == 1)
chk("  pre_911 is the HIGH probability event", "pre_911_attacks" in hp_events)

watch_events = fa.watch_events(m.registry)
chk("ForecastAgent.watch_events has 1", len(watch_events) == 1)
chk("  pre_titanic is WATCH", "pre_titanic_1912" in watch_events)

from layer_2_intelligence.pcpps.agents import BeneficiaryForecastAgent
ba = BeneficiaryForecastAgent()
high_bfi = ba.high_bfi_events(m.registry)
chk("BeneficiaryForecastAgent.high_bfi_events has 1", len(high_bfi) == 1)
chk("  pre_napoleonic is HIGH BFI", "pre_napoleonic_wars" in high_bfi)

entities = ba.predicted_entities(m.registry)
chk("predicted_entities() has 9 entries", len(entities) == 9)
chk("rothschild_network mapped to napoleonic",
    entities.get("pre_napoleonic_wars") == "rothschild_network")

from layer_2_intelligence.pcpps.agents import StressAgent
sa = StressAgent()
crit_stress = sa.critical_stress_events(m.registry)
chk("StressAgent.critical_stress_events has 1", len(crit_stress) == 1)
chk("  pre_franz is CRITICAL stress", "pre_franz_ferdinand_assassination" in crit_stress)

mod_below = sa.moderate_or_below(m.registry)
chk("StressAgent.moderate_or_below has 1 (titanic)", len(mod_below) == 1)
chk("  pre_titanic is that event", "pre_titanic_1912" in mod_below)

# ── Section 14: FSIE report ───────────────────────────────────────────────────

section("14 · FSIE report")

fsie = m.fsie()
chk("fsie() returns a dict",               isinstance(fsie, dict))
chk("fsie 'module' == 'PCPPS v1.0'",      fsie.get("module") == "PCPPS v1.0")
chk("fsie 'module_id' == 'pcpps'",        fsie.get("module_id") == "pcpps")
chk("fsie 'version' == '1.0'",            fsie.get("version") == "1.0")
chk("fsie stack_position is 'Forward Layer / Pre-Event'",
    fsie.get("stack_position") == "Forward Layer / Pre-Event")
chk("fsie full_stack has 6 entries",      len(fsie.get("full_stack", [])) == 6)
chk("fsie events_analyzed == 9",          fsie.get("events_analyzed") == 9)
chk("fsie has 'high_probability_events'", "high_probability_events" in fsie)
chk("fsie has 'critical_stress_events'",  "critical_stress_events" in fsie)
chk("fsie has 'archetype_distribution'",  "archetype_distribution" in fsie)
chk("fsie has 'algorithms' list",         isinstance(fsie.get("algorithms"), list))
chk("fsie algorithms has 6 entries",      len(fsie.get("algorithms", [])) == 6)
chk("fsie has 'governance' list",         isinstance(fsie.get("governance"), list))
chk("fsie has 'agents' dict",             isinstance(fsie.get("agents"), dict))
chk("fsie agents has 6 entries",          len(fsie.get("agents", {})) == 6)

# Stack mentions all 6 modules
stack_str = " ".join(fsie["full_stack"])
for mod in ["PCPPS", "BSEWS", "NGIDS", "MSIS", "DCDS", "MPCOES"]:
    chk(f"  full_stack mentions {mod}", mod in stack_str)

# ── Section 15: Veritaxis registry entry ──────────────────────────────────────

section("15 · Veritaxis registry entry")

ve = m.veritaxis_entry()
chk("veritaxis_entry() is a dict",            isinstance(ve, dict))
chk("module_id == 'pcpps'",                   ve.get("module_id") == "pcpps")
chk("stack_position == 0",                    ve.get("stack_position") == 0)
chk("layer == 'layer_2_intelligence'",        ve.get("layer") == "layer_2_intelligence")
chk("status == 'production'",                 ve.get("status") == "production")
chk("events_covered == 9",                    ve.get("events_covered") == 9)
chk("agents list has 6 entries",              len(ve.get("agents", [])) == 6)
chk("algorithms list has 6 entries",          len(ve.get("algorithms", [])) == 6)
chk("archetypes list has 5 entries",          len(ve.get("archetypes", [])) == 5)
chk("output_format == 'FSIE'",               ve.get("output_format") == "FSIE")

integration_targets = ve.get("integration_targets", [])
for target in ["dcds", "bsews", "msis", "ngids", "mpss", "mpcoes"]:
    chk(f"  integration_targets includes {target}", target in integration_targets)

# ── Section 16: Boundary edge cases ──────────────────────────────────────────

section("16 · Boundary edge cases")

# pre_lincolnSSI = 80.0 exactly → ELEVATED (not CRITICAL: ≤ 80)
chk("pre_lincoln SSI 80.0 → ELEVATED (boundary ≤ 80)",
    m.ssi("pre_lincoln_assassination").ssi_level == SSILevel.ELEVATED)
chk("pre_lincoln SSI score == 80.0",
    m.ssi("pre_lincoln_assassination").ssi_score == 80.0)

# pre_titanic SSI = 50.0 exactly → MODERATE (≤ 50)
chk("pre_titanic SSI 50.0 → MODERATE (boundary ≤ 50)",
    m.ssi("pre_titanic_1912").ssi_level == SSILevel.MODERATE)

# pre_titanic PPDS = 51.25 → HIGH (> 50)
chk("pre_titanic PPDS 51.25 → HIGH (just inside HIGH band)",
    m.ppds("pre_titanic_1912").ppds_level == PPDSLevel.HIGH)

# pre_napoleonic SCI = 82.0 → PRE_EVENT_ALIGNMENT (> 80)
chk("pre_napoleonic SCI 82.0 → PRE_EVENT_ALIGNMENT (above 80)",
    m.sci("pre_napoleonic_wars").sci_level == SCILevel.PRE_EVENT_ALIGNMENT)

# pre_911 EPF = 80.69 → HIGH (> 80)
chk("pre_911 EPF 80.69 → HIGH (> 80)", m.epf("pre_911_attacks").epf_level == EPFLevel.HIGH)

# pre_titanic EPF = 49.0 → WATCH (≤ 50)
chk("pre_titanic EPF 49.0 → WATCH (≤ 50)", m.epf("pre_titanic_1912").epf_level == EPFLevel.WATCH)

# pre_napoleonic BFI = 82.15 → HIGH (> 80)
chk("pre_napoleonic BFI 82.15 → HIGH (> 80)", m.bfi("pre_napoleonic_wars").bfi_level == BFILevel.HIGH)

# pre_franz SSI = 80.25 → CRITICAL (> 80)
chk("pre_franz SSI 80.25 → CRITICAL (> 80)",
    m.ssi("pre_franz_ferdinand_assassination").ssi_level == SSILevel.CRITICAL)

# ── Section 17: Source events and observation years ───────────────────────────

section("17 · Source events and observation years")

obs_years = {
    "pre_napoleonic_wars":               (1800, 1815),
    "pre_911_attacks":                   (1998, 2001),
    "pre_franz_ferdinand_assassination": (1910, 1914),
    "pre_american_revolution":           (1770, 1783),
    "pre_fall_of_constantinople":        (1440, 1453),
    "pre_medici_vatican_banking_era":    (1430, 1450),
    "pre_lincoln_assassination":         (1861, 1865),
    "pre_titanic_1912":                  (1905, 1912),
    "pre_jfk_assassination":             (1960, 1963),
}

for eid, (start, end) in obs_years.items():
    evt = m.registry.events[eid]
    chk(f"  {eid} start == {start}", evt.observation_start_year == start)
    chk(f"  {eid} end   == {end}",   evt.observation_end_year == end)

# source events link back to DCDS/MPCOES
source_map = {
    "pre_napoleonic_wars":               "napoleonic_wars",
    "pre_911_attacks":                   "911_attacks",
    "pre_franz_ferdinand_assassination": "franz_ferdinand_assassination",
    "pre_american_revolution":           "american_revolution",
    "pre_fall_of_constantinople":        "fall_of_constantinople",
    "pre_medici_vatican_banking_era":    "medici_vatican_banking_era",
    "pre_lincoln_assassination":         "lincoln_assassination",
    "pre_titanic_1912":                  "titanic_1912",
    "pre_jfk_assassination":             "jfk_assassination",
}

for eid, src in source_map.items():
    chk(f"  {eid} source_event == {src}",
        m.registry.events[eid].source_event_id == src)

# ── Final summary ─────────────────────────────────────────────────────────────

print(f"\n{'='*60}")
print(f"  PCPPS SMOKE TEST COMPLETE")
print(f"{'='*60}")
print(f"  PASS : {PASS}")
print(f"  FAIL : {FAIL}")
print(f"  TOTAL: {PASS + FAIL}")
print(f"  {'ALL PASS ✓' if FAIL == 0 else f'FAILURES: {FAIL}'}")
print(f"{'='*60}\n")


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
