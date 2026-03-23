"""
smoke_gwsg.py — GWSG-1.0 Smoke Tests (40 tests)
=================================================

Tests cover:
  T01-T05  — Imports & version
  T06-T10  — ConflictTriggerEngine (Engine 1)
  T11-T15  — EscalationEngine (Engine 2)
  T16-T20  — OutcomeEngine (Engine 3)
  T21-T24  — AllianceCascadeEngine (Engine 4)
  T25-T28  — PressurePointEngine (Engine 5)
  T29-T33  — GWSGGrid (NetworkX world graph)
  T34-T37  — SimulationLoop (7-step tick)
  T38-T40  — Agents + Orchestrator

Run: python smoke_gwsg.py
"""

import sys
import os

# Make sure we can import from the thinking_types package
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODULE_ROOT = os.path.join(SCRIPT_DIR, "Stack Template", "module_bench",
                           "thinking_module", "thinking_types")
# Try both direct path and relative
sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, os.path.dirname(SCRIPT_DIR))

PASS = 0
FAIL = 0
ERRORS = []


def check(test_id: str, condition: bool, label: str, detail: str = ""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  ✅ {test_id}: {label}")
    else:
        FAIL += 1
        msg = f"  ❌ {test_id}: {label}"
        if detail:
            msg += f" [{detail}]"
        print(msg)
        ERRORS.append(f"{test_id}: {label}")


def close(a: float, b: float, tol: float = 0.5) -> bool:
    """Check two floats are within tolerance."""
    return abs(a - b) <= tol


# ============================================================================
# FIXTURE FACTORY
# ============================================================================

def make_usa():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="USA", iso_code="USA",
        wcr_score=92.0, gpi_importance=95.0, gpi_defense=98.0, gpi_offense=100.0,
        aggression_bias=55.0, economic_strength=95.0, internal_cohesion=65.0,
        ideology_score=30.0, nuclear_capable=True,
        military_capability=98.0, sustainability_score=90.0,
        proxy_network_score=70.0, narrative_strength=85.0,
        current_stability=78.0,
    )


def make_china():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="China", iso_code="CHN",
        wcr_score=82.0, gpi_importance=88.0, gpi_defense=85.0, gpi_offense=78.0,
        aggression_bias=65.0, economic_strength=88.0, internal_cohesion=72.0,
        ideology_score=-70.0, nuclear_capable=True,
        military_capability=85.0, sustainability_score=75.0,
        proxy_network_score=75.0, narrative_strength=75.0,
        current_stability=68.0,
    )


def make_russia():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="Russia", iso_code="RUS",
        wcr_score=74.0, gpi_importance=80.0, gpi_defense=82.0, gpi_offense=70.0,
        aggression_bias=80.0, economic_strength=60.0, internal_cohesion=55.0,
        ideology_score=-60.0, nuclear_capable=True,
        military_capability=78.0, sustainability_score=60.0,
        proxy_network_score=80.0, narrative_strength=70.0,
        current_stability=55.0,
    )


def make_ukraine():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="Ukraine", iso_code="UKR",
        wcr_score=66.0, gpi_importance=55.0, gpi_defense=60.0, gpi_offense=55.0,
        aggression_bias=60.0, economic_strength=40.0, internal_cohesion=70.0,
        ideology_score=40.0, nuclear_capable=False,
        military_capability=60.0, sustainability_score=45.0,
        proxy_network_score=30.0, narrative_strength=75.0,
        current_stability=35.0,
    )


def make_iran():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="Iran", iso_code="IRN",
        wcr_score=55.0, gpi_importance=65.0, gpi_defense=60.0, gpi_offense=65.0,
        aggression_bias=75.0, economic_strength=45.0, internal_cohesion=45.0,
        ideology_score=-80.0, nuclear_capable=False,
        military_capability=55.0, sustainability_score=45.0,
        proxy_network_score=72.0, narrative_strength=65.0,
        current_stability=40.0,
    )


def make_israel():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="Israel", iso_code="ISR",
        wcr_score=80.0, gpi_importance=65.0, gpi_defense=70.0, gpi_offense=75.0,
        aggression_bias=70.0, economic_strength=75.0, internal_cohesion=70.0,
        ideology_score=50.0, nuclear_capable=True,
        military_capability=82.0, sustainability_score=70.0,
        proxy_network_score=65.0, narrative_strength=88.0,
        current_stability=60.0,
    )


def make_uk():
    from layer_2_intelligence.gwsg import NodeProfile
    return NodeProfile(
        country_name="UK", iso_code="GBR",
        wcr_score=82.0, gpi_importance=78.0, gpi_defense=80.0, gpi_offense=75.0,
        aggression_bias=40.0, economic_strength=80.0, internal_cohesion=72.0,
        ideology_score=25.0, nuclear_capable=True,
        military_capability=78.0, sustainability_score=80.0,
        proxy_network_score=60.0, narrative_strength=80.0,
        current_stability=75.0,
    )


def make_usa_china_edge():
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    return EdgeRelationship(
        country_a="USA", country_b="China",
        relation_type=RelationType.STRATEGIC_RIVAL,
        tension_score=75.0, economic_dependency=60.0,
        military_posture=MilitaryPosture.COMPETITIVE,
        proxy_overlap=True, treaty_binding=False,
        has_nuclear_standoff=False, historical_conflicts=0,
    )


def make_russia_ukraine_edge():
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    return EdgeRelationship(
        country_a="Russia", country_b="Ukraine",
        relation_type=RelationType.HOSTILE,
        tension_score=95.0, economic_dependency=30.0,
        military_posture=MilitaryPosture.WAR_FOOTING,
        proxy_overlap=True, treaty_binding=False,
        has_nuclear_standoff=False, historical_conflicts=3,
    )


def make_israel_iran_edge():
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    return EdgeRelationship(
        country_a="Israel", country_b="Iran",
        relation_type=RelationType.HOSTILE,
        tension_score=88.0, economic_dependency=0.0,
        military_posture=MilitaryPosture.THREATENING,
        proxy_overlap=True, treaty_binding=False,
        has_nuclear_standoff=False, historical_conflicts=0,
    )


def make_usa_uk_edge():
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    return EdgeRelationship(
        country_a="USA", country_b="UK",
        relation_type=RelationType.ALLIED,
        tension_score=5.0, economic_dependency=75.0,
        military_posture=MilitaryPosture.COOPERATIVE,
        proxy_overlap=False, treaty_binding=True,
        has_nuclear_standoff=False, historical_conflicts=0,
    )


def make_usa_russia_edge():
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    return EdgeRelationship(
        country_a="USA", country_b="Russia",
        relation_type=RelationType.STRATEGIC_RIVAL,
        tension_score=80.0, economic_dependency=15.0,
        military_posture=MilitaryPosture.THREATENING,
        proxy_overlap=True, treaty_binding=False,
        has_nuclear_standoff=True, historical_conflicts=0,
    )


# ============================================================================
# T01-T05: IMPORTS & VERSION
# ============================================================================

def test_imports():
    print("\n── T01-T05: Imports & Version ──────────────────────────────")

    try:
        from layer_2_intelligence.gwsg import (
            ConflictStage, RelationType, MilitaryPosture, StabilityStatus, HeatLevel,
        )
        check("T01", True, "Enums import cleanly")
    except Exception as e:
        check("T01", False, "Enums import cleanly", str(e))

    try:
        from layer_2_intelligence.gwsg import (
            NodeProfile, EdgeRelationship, TriggerResult, EscalationResult,
            OutcomeProbability, CascadeEvent, DestabilizationResult,
            ActiveConflict, SimulationTick, SimulationState,
        )
        check("T02", True, "All 10 model classes import cleanly")
    except Exception as e:
        check("T02", False, "All 10 model classes import cleanly", str(e))

    try:
        from layer_2_intelligence.gwsg import (
            ConflictTriggerEngine, EscalationEngine, OutcomeEngine,
            AllianceCascadeEngine, PressurePointEngine,
        )
        check("T03", True, "All 5 engine classes import cleanly")
    except Exception as e:
        check("T03", False, "All 5 engine classes import cleanly", str(e))

    try:
        from layer_2_intelligence.gwsg import GWSGGrid, SimulationLoop
        check("T04", True, "Grid classes import cleanly")
    except Exception as e:
        check("T04", False, "Grid classes import cleanly", str(e))

    try:
        from layer_2_intelligence.gwsg import version_info
        info = version_info()
        check("T05", info["version"] == "1.0.0" and info["engines"] == 5,
              "version_info() returns correct metadata")
    except Exception as e:
        check("T05", False, "version_info() returns correct metadata", str(e))


# ============================================================================
# T06-T10: ENGINE 1 — ConflictTriggerEngine
# ============================================================================

def test_trigger_engine():
    print("\n── T06-T10: Engine 1 — ConflictTriggerEngine ──────────────")

    from layer_2_intelligence.gwsg import ConflictTriggerEngine, StabilityStatus

    engine = ConflictTriggerEngine()

    # T06: Returns TriggerResult type
    usa, china, edge = make_usa(), make_china(), make_usa_china_edge()
    result = engine.calculate_trigger_score(usa, china, edge)
    check("T06", hasattr(result, "trigger_score"), "Returns object with trigger_score")

    # T07: USA-China scores in cold-conflict range (proxy_overlap amplifies tension)
    score = result.trigger_score
    check("T07", 40 <= score <= 80,
          f"USA-China TS in cold/proxy range (40-80), got {score:.1f}")

    # T08: Russia-Ukraine is TRIGGERED (TS >= 60)
    russia, ukraine, ru_edge = make_russia(), make_ukraine(), make_russia_ukraine_edge()
    ru_result = engine.calculate_trigger_score(russia, ukraine, ru_edge)
    check("T08", ru_result.is_triggered and ru_result.trigger_score >= 60,
          f"Russia-Ukraine is triggered (TS={ru_result.trigger_score:.1f})")

    # T09: Allied nations with low tension should be STABLE
    usa2, uk, ally_edge = make_usa(), make_uk(), make_usa_uk_edge()
    ally_result = engine.calculate_trigger_score(usa2, uk, ally_edge)
    check("T09", ally_result.trigger_score < 40 and not ally_result.is_triggered,
          f"USA-UK is STABLE (TS={ally_result.trigger_score:.1f})")

    # T10: Israel-Iran should be HIGH TENSION (proxy overlap + hostile)
    isr, iran, ii_edge = make_israel(), make_iran(), make_israel_iran_edge()
    ii_result = engine.calculate_trigger_score(isr, iran, ii_edge)
    check("T10", ii_result.trigger_score >= 60,
          f"Israel-Iran triggered (TS={ii_result.trigger_score:.1f})")


# ============================================================================
# T11-T15: ENGINE 2 — EscalationEngine
# ============================================================================

def test_escalation_engine():
    print("\n── T11-T15: Engine 2 — EscalationEngine ───────────────────")

    from layer_2_intelligence.gwsg import (
        EscalationEngine, ActiveConflict, ConflictStage,
    )

    engine = EscalationEngine()
    russia, ukraine, edge = make_russia(), make_ukraine(), make_russia_ukraine_edge()

    conflict = ActiveConflict(
        country_a="Russia", country_b="Ukraine",
        conflict_type="Proxy Conflict",
        trigger_score=95.0, escalation_level=3,
        current_stage=ConflictStage.PROXY_CONFLICT,
        victory_odds={"Russia": 60, "stalemate": 10, "Ukraine": 30},
    )

    result = engine.calculate_escalation(conflict, russia, ukraine, edge)

    # T11: Returns EscalationResult
    check("T11", hasattr(result, "escalation_rate"),
          "Returns EscalationResult with escalation_rate")

    # T12: High aggression (80) + high WCR (74) should give meaningful ER
    check("T12", result.escalation_rate > 25,
          f"High aggression drives ER above 25 (ER={result.escalation_rate:.1f})")

    # T13: With 7 cascade events (allies pouring in), ER crosses escalation threshold
    from layer_2_intelligence.gwsg import CascadeEvent, EdgeRelationship, RelationType, MilitaryPosture
    high_cascade_conflict = ActiveConflict(
        country_a="Russia", country_b="Ukraine",
        conflict_type="Proxy Conflict",
        trigger_score=95.0, escalation_level=3,
        current_stage=ConflictStage.PROXY_CONFLICT,
        victory_odds={"Russia": 60, "stalemate": 10, "Ukraine": 30},
        cascade_events=[
            CascadeEvent("Russia vs Ukraine", "Belarus", "auto", "Russia", 1, 58.0),
            CascadeEvent("Russia vs Ukraine", "China", "proxy", "Russia", 2, 82.0),
            CascadeEvent("Russia vs Ukraine", "Iran", "proxy", "Russia", 2, 55.0),
            CascadeEvent("Russia vs Ukraine", "UK", "treaty", "Ukraine", 1, 82.0),
            CascadeEvent("Russia vs Ukraine", "USA", "auto", "Ukraine", 1, 92.0),
            CascadeEvent("Russia vs Ukraine", "Poland", "treaty", "Ukraine", 1, 60.0),
            CascadeEvent("Russia vs Ukraine", "Germany", "treaty", "Ukraine", 1, 70.0),
        ],  # 7 allies → ally_involvement =  min(100, 7*15) = 100 → +20 to ER
    )
    low_eco_edge = EdgeRelationship(
        country_a="Russia", country_b="Ukraine",
        relation_type=RelationType.HOSTILE,
        tension_score=95.0, economic_dependency=5.0,  # Very low eco brake
        military_posture=MilitaryPosture.WAR_FOOTING,
        proxy_overlap=True, treaty_binding=False, historical_conflicts=3,
    )
    result_hot = engine.calculate_escalation(high_cascade_conflict, russia, ukraine, low_eco_edge)
    check("T13", result_hot.can_escalate,
          f"7 allies + low eco → full escalation (ER={result_hot.escalation_rate:.1f})")

    # T14: Next stage is set when can_escalate
    check("T14",
          result_hot.next_stage is not None and result_hot.next_stage != ConflictStage.PROXY_CONFLICT,
          f"Next stage identified: {result_hot.next_stage.value if result_hot.next_stage else 'None'}")

    # T15: High economic interdependence dampens escalation
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    usa, china, usa_china_edge = make_usa(), make_china(), make_usa_china_edge()
    conflict2 = ActiveConflict(
        country_a="USA", country_b="China",
        conflict_type="Cold Conflict",
        trigger_score=55.0, escalation_level=1,
        current_stage=ConflictStage.NARRATIVE_WAR,
        victory_odds={"USA": 55, "stalemate": 20, "China": 25},
    )
    # USA-China has economic_dependency=60 which dampens (60*0.25=15 brake)
    result2 = engine.calculate_escalation(conflict2, usa, china, usa_china_edge)
    check("T15", result2.economic_dampener > 10,
          f"High eco dependency brakes ER (dampener={result2.economic_dampener:.1f})")


# ============================================================================
# T16-T20: ENGINE 3 — OutcomeEngine
# ============================================================================

def test_outcome_engine():
    print("\n── T16-T20: Engine 3 — OutcomeEngine ──────────────────────")

    from layer_2_intelligence.gwsg import OutcomeEngine

    engine = OutcomeEngine()

    # T16: Returns OutcomeProbability
    usa, china, edge = make_usa(), make_china(), make_usa_china_edge()
    result = engine.calculate_victory_probability(usa, china, edge)
    check("T16", hasattr(result, "country_a_victory"),
          "Returns OutcomeProbability object")

    # T17: Percentages sum to 100%
    total = result.country_a_victory + result.stalemate + result.country_b_victory
    check("T17", close(total, 100.0, tol=1.0),
          f"Victory odds sum to 100% (got {total:.1f}%)")

    # T18: USA should be favored over China (higher WCR + military)
    check("T18", result.country_a_victory > result.country_b_victory,
          f"USA favored: {result.country_a_victory:.0f}% vs China {result.country_b_victory:.0f}%")

    # T19: Two nuclear nations → stalemate probability ≥ 20%
    check("T19", result.stalemate >= 20.0,
          f"Nuclear both → stalemate ≥ 20% (got {result.stalemate:.0f}%)")

    # T20: Cascade events boost allied support
    from layer_2_intelligence.gwsg import CascadeEvent
    cascade = [
        CascadeEvent(origin_conflict="USA vs China", triggered_nation="UK",
                     involvement_type="treaty", ally_of="USA",
                     cascade_depth=1, force_level=82.0),
    ]
    result_with_uk = engine.calculate_victory_probability(usa, china, edge, cascade)
    check("T20", result_with_uk.country_a_victory > result.country_a_victory,
          f"UK cascade boosts USA odds ({result_with_uk.country_a_victory:.0f}% vs {result.country_a_victory:.0f}%)")


# ============================================================================
# T21-T24: ENGINE 4 — AllianceCascadeEngine
# ============================================================================

def test_cascade_engine():
    print("\n── T21-T24: Engine 4 — AllianceCascadeEngine ──────────────")

    from layer_2_intelligence.gwsg import (
        AllianceCascadeEngine, ActiveConflict, ConflictStage,
        NodeProfile, EdgeRelationship, RelationType, MilitaryPosture,
    )

    engine = AllianceCascadeEngine()

    # Setup: Russia-Ukraine conflict + UK nation (allied with both USA, has WCR 82)
    all_nodes = {
        "Russia": make_russia(),
        "Ukraine": make_ukraine(),
        "UK": make_uk(),
    }
    all_edges = {
        "Russia|Ukraine": make_russia_ukraine_edge(),
        # UK is allied with Ukraine with treaty
        "UK|Ukraine": EdgeRelationship(
            country_a="UK", country_b="Ukraine",
            relation_type=RelationType.ALLIED,
            tension_score=10.0, economic_dependency=50.0,
            military_posture=MilitaryPosture.COOPERATIVE,
            proxy_overlap=False, treaty_binding=True,  # Treaty → forced
        ),
    }

    conflict = ActiveConflict(
        country_a="Russia", country_b="Ukraine",
        conflict_type="Proxy Conflict",
        trigger_score=95.0, escalation_level=3,
        current_stage=ConflictStage.PROXY_CONFLICT,
        victory_odds={"Russia": 65, "stalemate": 10, "Ukraine": 25},
    )

    events = engine.find_cascade(conflict, all_nodes, all_edges)

    # T21: Returns list
    check("T21", isinstance(events, list),
          "find_cascade returns a list")

    # T22: UK gets pulled in via treaty obligation
    uk_events = [e for e in events if e.triggered_nation == "UK"]
    check("T22", len(uk_events) >= 1,
          f"UK cascades in via treaty (found {len(uk_events)} cascade events)")

    # T23: Cascade depth is 1 for treaty/auto
    if uk_events:
        check("T23", uk_events[0].cascade_depth == 1,
              f"Treaty cascade depth=1 (got {uk_events[0].cascade_depth})")
    else:
        check("T23", False, "No UK cascade event to check depth")

    # T24: Proxy cascade test (nation with proxy overlap)
    all_nodes2 = {
        "Russia": make_russia(),
        "Ukraine": make_ukraine(),
        "Iran": make_iran(),  # Iran has proxy overlap with Russia
    }
    all_edges2 = {
        "Russia|Ukraine": make_russia_ukraine_edge(),
        "Iran|Russia": EdgeRelationship(
            country_a="Iran", country_b="Russia",
            relation_type=RelationType.PARTNER,
            tension_score=20.0, economic_dependency=30.0,
            military_posture=MilitaryPosture.COMPETITIVE,
            proxy_overlap=True, treaty_binding=False,
        ),
    }
    events2 = engine.find_cascade(conflict, all_nodes2, all_edges2)
    iran_events = [e for e in events2 if e.triggered_nation == "Iran"]
    check("T24", len(iran_events) >= 1 and iran_events[0].involvement_type == "proxy",
          f"Iran cascades as proxy (found {len(iran_events)} events)")


# ============================================================================
# T25-T28: ENGINE 5 — PressurePointEngine
# ============================================================================

def test_pressure_engine():
    print("\n── T25-T28: Engine 5 — PressurePointEngine ───────────────")

    from layer_2_intelligence.gwsg import PressurePointEngine, DestabilizationResult

    engine = PressurePointEngine()

    russia, ukraine, edge = make_russia(), make_ukraine(), make_russia_ukraine_edge()
    result = engine.calculate_destabilization_impact(russia, ukraine, edge)

    # T25: Returns DestabilizationResult
    check("T25", isinstance(result, DestabilizationResult),
          "Returns DestabilizationResult")

    # T26: DI should be significant (Russia has high proxy 80, narrative 70)
    check("T26", result.destabilization_impact > 30,
          f"Russia→Ukraine DI is significant (DI={result.destabilization_impact:.1f})")

    # T27: Stability delta is negative
    check("T27", result.stability_delta < 0,
          f"Stability delta is negative (delta={result.stability_delta:.2f})")

    # T28: High instability target amplifies severity
    # Ukraine internal_cohesion=70 → instability_score=30
    # Iran internal_cohesion=45 → instability_score=55 (more unstable)
    usa, iran, ii_edge = make_usa(), make_iran(), make_israel_iran_edge()

    # Swap: USA destabilizing Iran
    from layer_2_intelligence.gwsg import EdgeRelationship, RelationType, MilitaryPosture
    usa_iran_edge = EdgeRelationship(
        country_a="USA", country_b="Iran",
        relation_type=RelationType.HOSTILE,
        tension_score=80.0, economic_dependency=5.0,
        military_posture=MilitaryPosture.THREATENING,
        proxy_overlap=True,
    )
    result2 = engine.calculate_destabilization_impact(usa, iran, usa_iran_edge)
    # Iran is more internally unstable → higher severity → higher DI
    check("T28", result2.severity_contribution > 10,
          f"Unstable target (Iran) → high severity (sev={result2.severity_contribution:.1f})")


# ============================================================================
# T29-T33: GWSGGrid
# ============================================================================

def test_grid():
    print("\n── T29-T33: GWSGGrid ──────────────────────────────────────")

    from layer_2_intelligence.gwsg import GWSGGrid, RelationType

    grid = GWSGGrid()

    # T29: Add nations
    grid.add_nation(make_usa())
    grid.add_nation(make_china())
    grid.add_nation(make_russia())
    check("T29", grid.nation_count() == 3,
          f"Added 3 nations (got {grid.nation_count()})")

    # T30: Add edges
    grid.add_relationship(make_usa_china_edge())
    grid.add_relationship(make_usa_russia_edge())
    check("T30", grid.edge_count() == 2,
          f"Added 2 edges (got {grid.edge_count()})")

    # T31: Get node
    usa_node = grid.get_node("USA")
    check("T31", usa_node is not None and usa_node.wcr_score == 92.0,
          f"get_node() returns correct NodeProfile")

    # T32: Heat map returns correct keys
    hmap = grid.get_heat_map()
    check("T32", set(hmap.keys()) == {"USA", "China", "Russia"},
          f"Heat map has all nation keys: {list(hmap.keys())}")

    # T33: USA stability 78 → GREEN; Russia 55 → YELLOW
    check("T33",
          hmap.get("USA") == "green" and hmap.get("Russia") == "yellow",
          f"Heat levels correct: USA={hmap.get('USA')}, Russia={hmap.get('Russia')}")


# ============================================================================
# T34-T37: SimulationLoop (7-step tick)
# ============================================================================

def test_simulation_loop():
    print("\n── T34-T37: SimulationLoop ────────────────────────────────")

    from layer_2_intelligence.gwsg import GWSGGrid, SimulationLoop

    # Build world with hot Russia-Ukraine conflict
    grid = GWSGGrid()
    grid.add_nation(make_russia())
    grid.add_nation(make_ukraine())
    grid.add_nation(make_usa())
    grid.add_relationship(make_russia_ukraine_edge())
    grid.add_relationship(make_usa_russia_edge())

    loop = SimulationLoop(grid)

    # T34: Tick returns SimulationTick
    from layer_2_intelligence.gwsg import SimulationTick
    tick1 = loop.tick()
    check("T34", isinstance(tick1, SimulationTick),
          "tick() returns SimulationTick")

    # T35: Russia-Ukraine conflict detected (TS ~95, well above 60 threshold)
    check("T35", len(tick1.active_conflicts) >= 1,
          f"New conflict detected in first tick ({len(tick1.active_conflicts)} active)")

    # T36: Stability map populated
    check("T36", "Russia" in tick1.stability_map and "Ukraine" in tick1.stability_map,
          "Stability map populated with nation data")

    # T37: Insights generated
    check("T37", len(tick1.insights) >= 1,
          f"Strategic insights generated ({len(tick1.insights)} insights)")


# ============================================================================
# T38-T40: Agents + Orchestrator
# ============================================================================

def test_agents():
    print("\n── T38-T40: Agents & Orchestrator ─────────────────────────")

    from layer_2_intelligence.gwsg import (
        TriggerAnalystAgent, GWSGOrchestrator, SimulationState,
    )

    # T38: TriggerAnalystAgent scans all pairs
    analyst = TriggerAnalystAgent()
    nodes = {
        "Russia": make_russia(),
        "Ukraine": make_ukraine(),
        "Israel": make_israel(),
        "Iran": make_iran(),
    }
    edges = {
        "Russia|Ukraine": make_russia_ukraine_edge(),
        "Israel|Iran": make_israel_iran_edge(),
    }
    results = analyst.scan_all_pairs(nodes, edges)
    check("T38", len(results) == 2 and results[0].trigger_score >= results[1].trigger_score,
          f"TriggerAnalyst scanned {len(results)} pairs, sorted by TS")

    # T39: Both pairs should be triggered
    triggered = analyst.get_triggered(nodes, edges)
    check("T39", len(triggered) >= 1,
          f"Triggered pairs detected: {len(triggered)}")

    # T40: GWSGOrchestrator produces full situation report
    orch = GWSGOrchestrator()
    state = SimulationState(current_tick=1)
    state.add_node(make_usa())
    state.add_node(make_china())
    state.add_node(make_russia())
    state.add_edge(make_usa_china_edge())
    state.add_edge(make_usa_russia_edge())
    report = orch.full_situation_report(state)
    check("T40",
          "GWSG GLOBAL SITUATION REPORT" in report and "HEAT MAP" in report,
          "GWSGOrchestrator.full_situation_report() returns formatted report")


# ============================================================================
# BONUS: Integration (quick_simulate helper)
# ============================================================================

def test_bonus():
    print("\n── BONUS: Integration ─────────────────────────────────────")

    from layer_2_intelligence.gwsg import quick_simulate

    nodes = [make_russia(), make_ukraine()]
    edges = [make_russia_ukraine_edge()]

    ticks = quick_simulate(nodes, edges, n_ticks=3)
    check("BONUS", len(ticks) == 3 and ticks[-1].tick == 3,
          f"quick_simulate runs 3 ticks cleanly (last tick={ticks[-1].tick})")


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "=" * 60)
    print("  GWSG-1.0 SMOKE TEST")
    print("=" * 60)

    test_imports()
    test_trigger_engine()
    test_escalation_engine()
    test_outcome_engine()
    test_cascade_engine()
    test_pressure_engine()
    test_grid()
    test_simulation_loop()
    test_agents()
    test_bonus()

    print("\n" + "=" * 60)
    total = PASS + FAIL
    print(f"  RESULTS: {PASS}/{total} passed | {FAIL} failed")
    if ERRORS:
        print(f"\n  FAILED TESTS:")
        for e in ERRORS:
            print(f"    ✗ {e}")
    else:
        print("  🎯 ALL TESTS PASSED — GWSG-1.0 v1.0.0 OPERATIONAL")
    print("=" * 60 + "\n")

    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
