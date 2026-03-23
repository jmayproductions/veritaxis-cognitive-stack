"""
GWSG Nations Integration Smoke Test
=====================================

Validates the nation_adapter bridge: Veritaxis nations → GWSG NodeProfile

Tests:
    N01-N05: Adapter imports & nation count
    N06-N10: Individual nation loading (major powers)
    N11-N15: NodeProfile field validation
    N16-N20: Edge generation
    N21-N25: Standard world build
    N26-N30: End-to-end simulation with real nation data

Run: python smoke_nations.py
"""

import sys

sys.path.insert(0, r"S:\Stack Template\module_bench\thinking_module\thinking_types")

PASS = 0
FAIL = 0

def check(label: str, cond: bool, detail: str = "") -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  PASS  {label}")
    else:
        FAIL += 1
        msg = f"  FAIL  {label}"
        if detail:
            msg += f"  →  {detail}"
        print(msg)


def section(title: str) -> None:
    print(f"\n{'─'*60}")
    print(f"  {title}")
    print(f"{'─'*60}")


# ============================================================================
# N01-N05  IMPORTS & REGISTRY
# ============================================================================
section("N01-N05  Imports & registry")

from layer_2_intelligence.gwsg import (
    get_node, get_all_nodes, list_nations, get_standard_world,
    get_standard_world_edges, NodeProfile, EdgeRelationship,
)

check("N01 get_node imported", callable(get_node))
check("N02 get_all_nodes imported", callable(get_all_nodes))
check("N03 list_nations imported", callable(list_nations))
check("N04 get_standard_world imported", callable(get_standard_world))
check("N05 get_standard_world_edges imported", callable(get_standard_world_edges))

# ============================================================================
# N06-N10  NATION LOADING — MAJOR POWERS
# ============================================================================
section("N06-N10  Nation loading — major powers")

usa     = get_node("usa")
china   = get_node("china")
russia  = get_node("russia")
ukraine = get_node("ukraine")
india   = get_node("india")

check("N06 USA loaded", usa is not None)
check("N07 China loaded", china is not None)
check("N08 Russia loaded", russia is not None)
check("N09 Ukraine loaded", ukraine is not None)
check("N10 India loaded", india is not None)

# ============================================================================
# N11-N15  NODPROFILE FIELD VALIDATION
# ============================================================================
section("N11-N15  NodeProfile field validation")

if usa:
    check("N11 USA iso_code == USA", usa.iso_code == "USA", f"got {usa.iso_code}")
    check("N12 USA wcr_score in [0,100]", 0 <= usa.wcr_score <= 100,
          f"got {usa.wcr_score}")
    check("N13 USA nuclear_capable == True", usa.nuclear_capable)
    check("N14 USA ideology_score in [-100,100]",
          -100 <= usa.ideology_score <= 100, f"got {usa.ideology_score}")
    check("N15 USA economic_strength > 90", usa.economic_strength > 90,
          f"got {usa.economic_strength}")
else:
    for n in ["N11","N12","N13","N14","N15"]:
        check(f"{n} (skipped — USA None)", False)

# ============================================================================
# N16-N20  EDGE GENERATION
# ============================================================================
section("N16-N20  Edge generation")

edges = get_standard_world_edges()
check("N16 edges list non-empty", len(edges) >= 20, f"got {len(edges)}")
check("N17 edges are EdgeRelationship", all(isinstance(e, EdgeRelationship) for e in edges))

usa_china_edges = [e for e in edges if
    ("United States" in (e.country_a, e.country_b) and
     "China"         in (e.country_a, e.country_b))]
check("N18 USA-China edge exists", len(usa_china_edges) == 1,
      f"count={len(usa_china_edges)}")

russia_ukraine = [e for e in edges if
    "Russia"  in (e.country_a, e.country_b) and
    "Ukraine" in (e.country_a, e.country_b)]
check("N19 Russia-Ukraine edge tension >= 90",
      russia_ukraine and russia_ukraine[0].tension_score >= 90,
      f"tension={russia_ukraine[0].tension_score if russia_ukraine else 'missing'}")

nuclear_pairs = [e for e in edges if e.has_nuclear_standoff]
check("N20 nuclear standoff edges exist", len(nuclear_pairs) >= 1,
      f"count={len(nuclear_pairs)}")

# ============================================================================
# N21-N25  STANDARD WORLD BUILD
# ============================================================================
section("N21-N25  Standard world build")

all_nodes = get_all_nodes()
check("N21 all_nodes >= 50 nations", len(all_nodes) >= 50, f"got {len(all_nodes)}")

iso_codes = [n.iso_code for n in all_nodes]
check("N22 no duplicate ISO codes", len(iso_codes) == len(set(iso_codes)),
      f"dupes={len(iso_codes)-len(set(iso_codes))}")

# Regional subset
mideast_keys = ["israel","iran","saudi_arabia","uae","egypt","turkey","iraq","syria"]
nodes_mid, edges_mid = get_standard_world(mideast_keys)
check("N23 mideast subset has correct nations",
      len(nodes_mid) == len(mideast_keys), f"got {len(nodes_mid)}")

check("N24 mideast edges all within subset",
      all(e.country_a in {n.country_name for n in nodes_mid} and
          e.country_b in {n.country_name for n in nodes_mid}
          for e in edges_mid), "edge references outside nation set")

# Full world
nodes_all, edges_all = get_standard_world()
check("N25 full world returns nodes + edges",
      len(nodes_all) >= 50 and len(edges_all) >= 20,
      f"nodes={len(nodes_all)}, edges={len(edges_all)}")

# ============================================================================
# N26-N30  END-TO-END SIMULATION WITH REAL NATIONS
# ============================================================================
section("N26-N30  End-to-end simulation with real nation data")

from layer_2_intelligence.gwsg import quick_simulate

# Build a focused great-power scenario
gp_keys = ["usa","china","russia","ukraine","india","pakistan",
           "israel","iran","north_korea","south_korea","taiwan","japan"]
gp_nodes, gp_edges = get_standard_world(gp_keys)

check("N26 great-power scenario nodes loaded",
      len(gp_nodes) == len(gp_keys), f"got {len(gp_nodes)} nodes for {len(gp_keys)} keys")
check("N27 great-power scenario edges > 5",
      len(gp_edges) > 5, f"got {len(gp_edges)}")

# Run 5 ticks
ticks = quick_simulate(gp_nodes, gp_edges, n_ticks=5)
check("N28 simulation returned 5 ticks", len(ticks) == 5, f"got {len(ticks)}")
check("N29 tick 5 has global_stability field",
      ticks[-1].global_stability is not None,
      f"got {ticks[-1].global_stability}")

last_tick = ticks[-1]
active_conflicts = last_tick.active_conflicts
check("N30 simulation detected active conflicts (Russia-Ukraine etc.)",
      len(active_conflicts) >= 1,
      f"active_conflicts={len(active_conflicts)}")

# ── BONUS: Print simulation summary ───────────────────────────────────────
section("BONUS  Simulation narrative")
print(f"\n  Great-Power Scenario — 5-tick run")
print(f"  Nations: {', '.join(n.country_name for n in gp_nodes)}")
print(f"  Edges:   {len(gp_edges)}")
print(f"\n  Tick 5 summary:")
print(f"    Global stability : {last_tick.global_stability:.1f}")
print(f"    Active conflicts : {len(active_conflicts)}")
for c in active_conflicts[:5]:
    print(f"      {c.country_a} vs {c.country_b}  stage={c.current_stage.value}  "
          f"TS={c.trigger_score:.0f}")

# Conflicts are sorted by conflict stage for display
print(f"\n  High-tension active conflicts:")
for c in sorted(active_conflicts, key=lambda x: x.trigger_score, reverse=True)[:5]:
    print(f"      {c.country_a:20s}  ↔  {c.country_b:20s}  "
          f"stage={c.current_stage.value}  TS={c.trigger_score:.1f}")

# ============================================================================
# FINAL REPORT
# ============================================================================
section("FINAL REPORT")
total = PASS + FAIL
print(f"\n  Passed : {PASS}/{total}")
print(f"  Failed : {FAIL}/{total}")

if FAIL == 0:
    print("\n  ALL NATIONS INTEGRATION TESTS PASSED ✓")
else:
    print(f"\n  {FAIL} TESTS FAILED — review output above")
    sys.exit(1)
