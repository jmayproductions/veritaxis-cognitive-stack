#!/usr/bin/env python
"""smoke_mpcoes.py — MPCOES smoke test.

Run from: s:\Stack Template\module_bench\thinking_module\thinking_types
Command:  python smoke_mpcoes.py
Expected: all assertions pass, exit 0.
"""
import sys
import traceback

sys.path.insert(0, ".")

PASS = 0
FAIL = 0


def chk(label: str, expr: bool) -> None:
    global PASS, FAIL
    if expr:
        print(f"  [PASS] {label}")
        PASS += 1
    else:
        print(f"  [FAIL] {label}")
        FAIL += 1


def header(title: str) -> None:
    print(f"\n── {title} {'─' * max(1, 60 - len(title))}")


# ─────────────────────────────────────────────────────────────────────────────
try:
    from layer_2_intelligence.mpcoes import MPCOESSystem
    from layer_2_intelligence.mpcoes.models import (
        MPSLevel, PCILevel, ICSLevel, NLISLevel, OWDClassification,
        MetaPowerArchetype, ShockStage,
    )
except Exception:
    traceback.print_exc()
    print("[FATAL] Import failure — aborting smoke test")
    raise RuntimeError("Import failure — cannot run smoke test")

m = MPCOESSystem()
m.load()

# ── 1. Registry Sizes ─────────────────────────────────────────────────────────
header("1. Registry Sizes")
reg = m.registry
chk("events == 9",          len(reg.events) == 9)
chk("pci_records == 9",     len(reg.pci_records) == 9)
chk("owd_records == 9",     len(reg.owd_records) == 9)
chk("ics_records == 9",     len(reg.ics_records) == 9)
chk("nlis_records == 9",    len(reg.nlis_records) == 9)
chk("mps_records == 9",     len(reg.mps_records) == 9)
chk("power_shift_records == 9", len(reg.power_shift_records) == 9)

# ── 2. Agent Swarm ────────────────────────────────────────────────────────────
header("2. Agent Swarm")
chk("5 agents present",          len(m.agents) == 5)
for key in ["consolidation", "institution", "narrative_lock", "window", "meta_score"]:
    chk(f"agent '{key}' present",            key in m.agents)
    chk(f"agent '{key}' describe() has key", "agent" in m.agents[key].describe())

# ── 3. MPS — Meta Power Score ─────────────────────────────────────────────────
header("3. MPS — Meta Power Score")
chk("napoleonic MPS > 80",    reg.mps_records["napoleonic_wars"].mps_score > 80)
chk("911 MPS > 80",           reg.mps_records["911_attacks"].mps_score > 80)
chk("franz_ferdinand > 65",   reg.mps_records["franz_ferdinand_assassination"].mps_score > 65)
chk("american_rev > 60",      reg.mps_records["american_revolution"].mps_score > 60)
chk("titanic MPS < 50",       reg.mps_records["titanic_1912"].mps_score < 50)
chk("jfk MPS > 70",           reg.mps_records["jfk_assassination"].mps_score > 70)

chk("napoleonic → SYSTEMIC_TRANSFORM",     reg.mps_records["napoleonic_wars"].mps_level == MPSLevel.SYSTEMIC_TRANSFORM)
chk("911 → SYSTEMIC_TRANSFORM",            reg.mps_records["911_attacks"].mps_level == MPSLevel.SYSTEMIC_TRANSFORM)
chk("franz → STRONG_CONSOLIDATION",        reg.mps_records["franz_ferdinand_assassination"].mps_level == MPSLevel.STRONG_CONSOLIDATION)
chk("american_rev → STRONG_CONSOLIDATION", reg.mps_records["american_revolution"].mps_level == MPSLevel.STRONG_CONSOLIDATION)
chk("titanic → MODERATE_SHIFT",            reg.mps_records["titanic_1912"].mps_level == MPSLevel.MODERATE_SHIFT)
chk("jfk → STRONG_CONSOLIDATION",          reg.mps_records["jfk_assassination"].mps_level == MPSLevel.STRONG_CONSOLIDATION)
chk("medici → STRONG_CONSOLIDATION",       reg.mps_records["medici_vatican_banking_era"].mps_level == MPSLevel.STRONG_CONSOLIDATION)
chk("lincoln → STRONG_CONSOLIDATION",      reg.mps_records["lincoln_assassination"].mps_level == MPSLevel.STRONG_CONSOLIDATION)

# ── 4. Rankings ───────────────────────────────────────────────────────────────
header("4. Rankings")
chk("rank_by_mps()[0] == napoleonic", m.rank_by_mps()[0][0] == "napoleonic_wars")
chk("rank_by_mps()[1] == 911",        m.rank_by_mps()[1][0] == "911_attacks")
chk("titanic is last in MPS",         m.rank_by_mps()[-1][0] == "titanic_1912")
chk("rank_by_pci()[0] == napoleonic", m.rank_by_pci()[0][0] == "napoleonic_wars")
chk("rank_by_ics()[0] == 911",        m.rank_by_ics()[0][0] == "911_attacks")
chk("rank_by_nlis()[0] == 911",       m.rank_by_nlis()[0][0] == "911_attacks")

# ── 5. PCI — Power Consolidation Index ────────────────────────────────────────
header("5. PCI — Power Consolidation Index")
chk("napoleonic PCI > 85",              reg.pci_records["napoleonic_wars"].pci_score > 85)
chk("911 PCI > 80",                     reg.pci_records["911_attacks"].pci_score > 80)
chk("napoleonic PCI → DOMINANT",        reg.pci_records["napoleonic_wars"].pci_level == PCILevel.DOMINANT)
chk("911 PCI → DOMINANT",               reg.pci_records["911_attacks"].pci_level == PCILevel.DOMINANT)
chk("franz_ferdinand PCI → HIGH",       reg.pci_records["franz_ferdinand_assassination"].pci_level == PCILevel.HIGH)
chk("titanic PCI → MODERATE",           reg.pci_records["titanic_1912"].pci_level == PCILevel.MODERATE)
chk("dominant_actors has napoleonic",    "napoleonic_wars" in m.agents["consolidation"].dominant_actors())
chk("dominant_actors has 911",          "911_attacks" in m.agents["consolidation"].dominant_actors())
chk("titanic NOT in dominant_actors",   "titanic_1912" not in m.agents["consolidation"].dominant_actors())

# ── 6. OWD — Opportunity Window Duration ──────────────────────────────────────
header("6. OWD — Opportunity Window Duration")
chk("napoleonic OWD → LONG",     reg.owd_records["napoleonic_wars"].owd_classification == OWDClassification.LONG)
chk("911 OWD → LONG",            reg.owd_records["911_attacks"].owd_classification == OWDClassification.LONG)
chk("titanic OWD → SHORT",       reg.owd_records["titanic_1912"].owd_classification == OWDClassification.SHORT)
chk("titanic owd_weight == 0.50",reg.owd_records["titanic_1912"].owd_weight == 0.50)
chk("napoleonic owd_days > 4000",reg.owd_records["napoleonic_wars"].owd_days > 4000)
chk("lincoln owd_days > 10000",  reg.owd_records["lincoln_assassination"].owd_days > 10000)
chk("titanic owd_weighted == 30",reg.owd_records["titanic_1912"].owd_weighted == 30.0)
chk("long_windows has napoleonic","napoleonic_wars" in m.long_windows())
chk("long_windows has jfk",       "jfk_assassination" in m.long_windows())
chk("titanic NOT in long_windows","titanic_1912" not in m.long_windows())
chk("rank_by_days()[0] has medici or lincoln",
    m.agents["window"].rank_by_days()[0][0] in ("medici_vatican_banking_era", "lincoln_assassination"))

# ── 7. ICS — Institutional Capture Score ──────────────────────────────────────
header("7. ICS — Institutional Capture Score")
chk("911 ICS > 85",              reg.ics_records["911_attacks"].ics_score > 85)
chk("napoleonic ICS > 80",       reg.ics_records["napoleonic_wars"].ics_score > 80)
chk("911 ICS → DOMINANT",        reg.ics_records["911_attacks"].ics_level == ICSLevel.DOMINANT)
chk("napoleonic ICS → DOMINANT", reg.ics_records["napoleonic_wars"].ics_level == ICSLevel.DOMINANT)
chk("titanic ICS → HIGH",        reg.ics_records["titanic_1912"].ics_level == ICSLevel.HIGH)
chk("dominant_captures has 911", "911_attacks" in m.agents["institution"].dominant_captures())
chk("dominant_captures has napoleonic","napoleonic_wars" in m.agents["institution"].dominant_captures())
chk("titanic NOT in dominant_captures",
    "titanic_1912" not in m.agents["institution"].dominant_captures())
chk("franz ICS > 70",            reg.ics_records["franz_ferdinand_assassination"].ics_score > 70)

# ── 8. NLIS — Narrative Lock-In Score ─────────────────────────────────────────
header("8. NLIS — Narrative Lock-In Score")
chk("911 NLIS > 85",                reg.nlis_records["911_attacks"].nlis_score > 85)
chk("911 NLIS → PERMANENT",         reg.nlis_records["911_attacks"].nlis_level == NLISLevel.PERMANENT)
chk("napoleonic NLIS → ENTRENCHED", reg.nlis_records["napoleonic_wars"].nlis_level == NLISLevel.ENTRENCHED)
chk("titanic NLIS → EMBEDDED",      reg.nlis_records["titanic_1912"].nlis_level == NLISLevel.EMBEDDED)
chk("jfk NLIS → ENTRENCHED",        reg.nlis_records["jfk_assassination"].nlis_level == NLISLevel.ENTRENCHED)
chk("permanent_narratives has 911", "911_attacks" in m.permanent_narratives())
chk("napoleon NOT permanent",       "napoleonic_wars" not in m.permanent_narratives())
chk("titanic NOT permanent",        "titanic_1912" not in m.permanent_narratives())

# ── 9. Archetype Classification ────────────────────────────────────────────────
header("9. Archetype Classification")
chk("napoleonic → FINANCIALIZATION_EXPANSION",
    m.archetype("napoleonic_wars") == MetaPowerArchetype.FINANCIALIZATION_EXPANSION)
chk("american_rev → FINANCIALIZATION_EXPANSION",
    m.archetype("american_revolution") == MetaPowerArchetype.FINANCIALIZATION_EXPANSION)
chk("medici → FINANCIALIZATION_EXPANSION",
    m.archetype("medici_vatican_banking_era") == MetaPowerArchetype.FINANCIALIZATION_EXPANSION)
chk("911 → SECURITY_STATE_EXPANSION",
    m.archetype("911_attacks") == MetaPowerArchetype.SECURITY_STATE_EXPANSION)
chk("jfk → SECURITY_STATE_EXPANSION",
    m.archetype("jfk_assassination") == MetaPowerArchetype.SECURITY_STATE_EXPANSION)
chk("franz_ferdinand → SECURITY_STATE_EXPANSION",
    m.archetype("franz_ferdinand_assassination") == MetaPowerArchetype.SECURITY_STATE_EXPANSION)
chk("fall_of_constantinople → CORPORATE_CONSOLIDATION_WAVE",
    m.archetype("fall_of_constantinople") == MetaPowerArchetype.CORPORATE_CONSOLIDATION_WAVE)
chk("lincoln → REGULATORY_CAPTURE_LOOP",
    m.archetype("lincoln_assassination") == MetaPowerArchetype.REGULATORY_CAPTURE_LOOP)
chk("titanic → REGULATORY_CAPTURE_LOOP",
    m.archetype("titanic_1912") == MetaPowerArchetype.REGULATORY_CAPTURE_LOOP)

# archetype groups
groups = m.group_by_archetype()
chk("FINANCIALIZATION_EXPANSION has 3 events",
    len(groups[MetaPowerArchetype.FINANCIALIZATION_EXPANSION]) == 3)
chk("SECURITY_STATE_EXPANSION has 3 events",
    len(groups[MetaPowerArchetype.SECURITY_STATE_EXPANSION]) == 3)
chk("CORPORATE_CONSOLIDATION_WAVE has constantinople",
    "fall_of_constantinople" in groups[MetaPowerArchetype.CORPORATE_CONSOLIDATION_WAVE])
chk("REGULATORY_CAPTURE_LOOP has lincoln and titanic",
    "lincoln_assassination" in groups[MetaPowerArchetype.REGULATORY_CAPTURE_LOOP] and
    "titanic_1912" in groups[MetaPowerArchetype.REGULATORY_CAPTURE_LOOP])

# ── 10. Power Shift Records ────────────────────────────────────────────────────
header("10. Power Shift Records")
chk("napoleonic entity == rothschild_network",
    reg.power_shift_records["napoleonic_wars"].entity_id == "rothschild_network")
chk("911 entity == security_industrial_complex",
    reg.power_shift_records["911_attacks"].entity_id == "security_industrial_complex")
chk("jfk entity == national_security_apparatus",
    reg.power_shift_records["jfk_assassination"].entity_id == "national_security_apparatus")
chk("911 power shift has ≥ 4 corroboration sources",
    len(reg.power_shift_records["911_attacks"].corroboration_sources) >= 4)
chk("medici power shift has ≥ 3 sources",
    len(reg.power_shift_records["medici_vatican_banking_era"].corroboration_sources) >= 3)
chk("all power_shift audit_passed",
    all(r.audit_passed for r in reg.power_shift_records.values()))
chk("napoleonic stage == NORMALIZATION",
    reg.power_shift_records["napoleonic_wars"].stage_reached == ShockStage.NORMALIZATION)
chk("titanic stage == POLICY_REGULATORY_LOCK",
    reg.power_shift_records["titanic_1912"].stage_reached == ShockStage.POLICY_REGULATORY_LOCK)
chk("lincoln archetype == REGULATORY_CAPTURE_LOOP",
    reg.power_shift_records["lincoln_assassination"].archetype == MetaPowerArchetype.REGULATORY_CAPTURE_LOOP)
chk("napoleonic archetype == FINANCIALIZATION_EXPANSION",
    reg.power_shift_records["napoleonic_wars"].archetype == MetaPowerArchetype.FINANCIALIZATION_EXPANSION)

# ── 11. Systemic/Strong Classification Helpers ────────────────────────────────
header("11. Systemic/Strong Classification Helpers")
st = m.systemic_transforms()
sc = m.strong_consolidations()
chk("systemic_transforms has napoleonic",     "napoleonic_wars" in st)
chk("systemic_transforms has 911",            "911_attacks" in st)
chk("systemic_transforms count == 2",         len(st) == 2)
chk("strong_consolidations has franz",        "franz_ferdinand_assassination" in sc)
chk("strong_consolidations has american_rev", "american_revolution" in sc)
chk("strong_consolidations has medici",       "medici_vatican_banking_era" in sc)
chk("strong_consolidations has lincoln",      "lincoln_assassination" in sc)
chk("strong_consolidations has jfk",          "jfk_assassination" in sc)
chk("strong_consolidations count == 6",       len(sc) == 6)
chk("titanic NOT in systemic_transforms",     "titanic_1912" not in st)
chk("titanic NOT in strong_consolidations",   "titanic_1912" not in sc)
chk("registry.get_systemic_events has napoleonic",
    "napoleonic_wars" in reg.get_systemic_events())
chk("registry.get_strong_events has jfk",
    "jfk_assassination" in reg.get_strong_events())

# ── 12. Power Shift Timeline Engine ───────────────────────────────────────────
header("12. Power Shift Timeline Engine")
tl_911 = m.power_shift_timeline("911_attacks")
chk("timeline has shock_year",           "shock_year" in tl_911)
chk("timeline has analysis_year",        "analysis_year" in tl_911)
chk("timeline has duration_years",       "duration_years" in tl_911)
chk("timeline 911 shock == 2001",        tl_911["shock_year"] == 2001)
chk("timeline 911 analysis == 2010",     tl_911["analysis_year"] == 2010)
chk("timeline 911 duration == 9",        tl_911["duration_years"] == 9)
chk("timeline 911 entity present",       "entity" in tl_911)
chk("timeline 911 archetype present",    "archetype" in tl_911)
chk("timeline 911 mps_level present",    "mps_level" in tl_911)
chk("timeline 911 power_flow present",   "power_flow" in tl_911)
chk("timeline 911 consolidation_note",   len(tl_911["consolidation_note"]) > 10)

tl_nap = m.power_shift_timeline("napoleonic_wars")
chk("napoleonic duration 35 years",      tl_nap["duration_years"] == 35)
chk("napoleonic entity is Rothschild",  "Rothschild" in tl_nap["entity"])

all_tl = m.all_timelines()
chk("all_timelines returns 9 entries",   len(all_tl) == 9)

# ── 13. MetaScoreAgent deep checks ────────────────────────────────────────────
header("13. MetaScoreAgent deep checks")
meta = m.agents["meta_score"]
r_911 = meta.get_report("911_attacks")
chk("MPSReport has 4 component scores",      len(r_911.component_scores) == 4)
chk("MPSReport has pci component",           "pci" in r_911.component_scores)
chk("MPSReport systemic_transform == True",  r_911.systemic_transform)
chk("MPSReport interpretation non-empty",    len(r_911.interpretation) > 10)
chk("MPSReport power_flow contains 'Dominance' for systemic",
    "Dominance" in r_911.power_flow or "Permanent" in r_911.power_flow)

r_titanic = meta.get_report("titanic_1912")
chk("titanic systemic_transform == False",        not r_titanic.systemic_transform)
chk("titanic mps_level == MODERATE_SHIFT",        r_titanic.mps_level == MPSLevel.MODERATE_SHIFT)
chk("titanic power_flow for MODERATE present",    "Partial" in r_titanic.power_flow)

chk("meta systemic_transforms has napoleonic",    "napoleonic_wars" in meta.systemic_transforms())
chk("meta strong_consolidations has lincoln",     "lincoln_assassination" in meta.strong_consolidations())

# ── 14. TSIR — Total System Intelligence Report ───────────────────────────────
header("14. TSIR — Total System Intelligence Report")
tsir = m.tsir()
chk("tsir has 'module' key",                "module" in tsir)
chk("tsir module == MPCOES v1.0",           tsir["module"] == "MPCOES v1.0")
chk("tsir stack_layer == 6/6",              tsir["stack_layer"].startswith("6/6"))
chk("tsir full_stack 6 entries",            len(tsir["full_stack"]) == 6)
chk("tsir has systemic_transforms",         "systemic_transforms" in tsir)
chk("tsir systemic has napoleonic",         "napoleonic_wars" in tsir["systemic_transforms"])
chk("tsir archetype_distribution non-empty","archetype_distribution" in tsir and len(tsir["archetype_distribution"]) > 0)
chk("tsir governance has probabilistic_only",
    "probabilistic_only" in tsir["governance"])
chk("tsir timelines == 9",                  len(tsir["timelines"]) == 9)
chk("tsir events_analyzed == 9",            tsir["events_analyzed"] == 9)
chk("tsir top_mps is napoleonic",           tsir["top_mps"]["event_id"] == "napoleonic_wars")

# ── 15. Veritaxis Registry Entry ──────────────────────────────────────────────
header("15. Veritaxis Registry Entry")
ve = m.veritaxis_entry()
chk("module_id == 'mpcoes'",          ve["module_id"] == "mpcoes")
chk("5 agents in entry",               len(ve["agents"]) == 5)
chk("'dcds' in integration_targets",  "dcds" in ve["integration_targets"])
chk("'bsews' in integration_targets", "bsews" in ve["integration_targets"])
chk("'msis' in integration_targets",  "msis" in ve["integration_targets"])
chk("'ngids' in integration_targets", "ngids" in ve["integration_targets"])
chk("'mpss' in integration_targets",  "mpss" in ve["integration_targets"])
chk("status == 'production'",         ve["status"] == "production")
chk("stack_position == 6",            ve["stack_position"] == 6)
chk("7 algorithms listed",            len(ve["algorithms"]) == 7)
chk("6 archetypes listed",            len(ve["archetypes"]) == 6)
chk("4 mps_levels listed",            len(ve["mps_levels"]) == 4)
chk("tsir_output == True",            ve["tsir_output"] is True)
chk("governance has 4 entries",       len(ve["governance"]) == 4)
chk("probabilistic_only in governance","probabilistic_only" in ve["governance"])

# ── Summary ───────────────────────────────────────────────────────────────────
print()
print("=" * 60)
print(f"  MPCOES Smoke Test — PASS: {PASS}  FAIL: {FAIL}")
print("=" * 60)


def test_no_failures():
    assert FAIL == 0, f"{FAIL} smoke check(s) failed"
