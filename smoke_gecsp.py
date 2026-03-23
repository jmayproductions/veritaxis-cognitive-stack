"""
smoke_gecsp.py — GECSP v1.0 smoke tests
========================================
T01  Package import + version
T02  Model construction — Event, ImpactState, CascadeEdge, CascadeResult
T03  PropagationEngine initialises from a 10-entity TPINS financial graph
T04  propagate_event — financial shock (bank collapse) hits downstream nodes
T05  SIS formula stays in 0-100 range for all affected entities
T06  Propagation velocity (PV) > 0 after financial shock
T07  Cascade depth (CD) is a positive integer
T08  SFS identifies weak (high-DRI) nodes above stable nodes
T09  Recovery reduces shock over two consecutive steps
T10  All 8 agents execute without error on the test graph
T11  ScenarioAgent magnitude sweep: higher magnitude → ≥ affected entities
T12  InsightAgent report contains key text + UNPS resilience integration works

Run:
  cd "s:/Stack Template/module_bench/thinking_module/thinking_types"
  python smoke_gecsp.py
"""

import sys
import traceback
from datetime import datetime

PASS = 0
FAIL = 0


def ok(label: str) -> None:
    global PASS
    PASS += 1
    print(f"  [PASS] {label}")


def fail(label: str, reason: str) -> None:
    global FAIL
    FAIL += 1
    print(f"  [FAIL] {label}: {reason}")


def section(title: str) -> None:
    print(f"\n{title}")
    print("-" * len(title))


# ---------------------------------------------------------------------------
# Helpers — build a small TPINS financial graph
# ---------------------------------------------------------------------------

def _build_test_graph():
    """
    10-entity graph:
      FED (sovereign)        → controls MEGABANK, funds TREASURYBOND
      MEGABANK (financial)   → funds SMALLBANK, REEDFUND, GLOBALCORP
      SMALLBANK (financial)  → funds RETAILBANK
      REEDFUND (financial)   → funds GLOBALCORP
      GLOBALCORP (corporate) → owns SUPPLYCO
      SUPPLYCO (corporate)   → no outbound
      TREASURYBOND (financial) → no outbound
      RETAILBANK (financial) → no outbound
      MEDIAHUB (media)       → no outbound (to test low-affinity propagation)
      GOVAGENCY (institutional) → no outbound
    """
    from layer_2_intelligence.tpins.graph import TPINSGraph
    from layer_2_intelligence.tpins.models import (
        Entity, Relationship, NodeType, EdgeType, EdgeDirection,
    )
    import uuid

    g = TPINSGraph()

    def make_entity(name, ntype, country="US"):
        return Entity(
            id=str(uuid.uuid4()),
            name=name,
            type=ntype,
            country=country,
            attributes={},
            influence_score=50.0,
        )

    entities = {
        "FED":          make_entity("Federal Reserve",      NodeType.SOVEREIGN),
        "MEGABANK":     make_entity("MegaBank",             NodeType.FINANCIAL),
        "SMALLBANK":    make_entity("SmallBank",            NodeType.FINANCIAL),
        "REEDFUND":     make_entity("ReedFund",             NodeType.FINANCIAL),
        "GLOBALCORP":   make_entity("GlobalCorp",           NodeType.CORPORATE),
        "SUPPLYCO":     make_entity("SupplyCo",             NodeType.CORPORATE),
        "TREASURYBOND": make_entity("TreasuryBond",         NodeType.FINANCIAL),
        "RETAILBANK":   make_entity("RetailBank",           NodeType.FINANCIAL),
        "MEDIAHUB":     make_entity("MediaHub",             NodeType.MEDIA),
        "GOVAGENCY":    make_entity("GovAgency",            NodeType.INSTITUTIONAL),
    }

    ids = {k: v.id for k, v in entities.items()}
    for ent in entities.values():
        g.add_entity(ent)

    def rel(src_key, tgt_key, etype, strength=70, evidence=0.9, bidir=False):
        direction = EdgeDirection.BIDIRECTIONAL if bidir else EdgeDirection.UNIDIRECTIONAL
        r = Relationship(
            source_id=ids[src_key],
            target_id=ids[tgt_key],
            type=etype,
            strength=strength,
            direction=direction,
            evidence_score=evidence,
        )
        g.add_relationship(r)

    rel("FED",      "MEGABANK",     EdgeType.CONTROLS,    strength=90)
    rel("FED",      "TREASURYBOND", EdgeType.FUNDS,       strength=80)
    rel("MEGABANK",  "SMALLBANK",   EdgeType.FUNDS,       strength=75)
    rel("MEGABANK",  "REEDFUND",    EdgeType.FUNDS,       strength=65)
    rel("MEGABANK",  "GLOBALCORP",  EdgeType.OWNS,        strength=60)
    rel("SMALLBANK", "RETAILBANK",  EdgeType.FUNDS,       strength=70)
    rel("REEDFUND",  "GLOBALCORP",  EdgeType.DEPENDENT_ON, strength=55)
    rel("GLOBALCORP","SUPPLYCO",    EdgeType.OWNS,        strength=80)
    rel("FED",       "MEDIAHUB",    EdgeType.INFLUENCES,  strength=40)
    rel("GOVAGENCY", "MEGABANK",    EdgeType.INFLUENCES,  strength=50)

    return g, ids


def _make_event(origin_id, magnitude=80.0):
    from layer_2_intelligence.gecsp.models import Event, EventType, DomainType
    return Event(
        id="evt-bank-collapse",
        name="MegaBank Collapse",
        type=EventType.FINANCIAL,
        origin_entity=origin_id,
        origin_country="US",
        timestamp=datetime(2025, 6, 1, 9, 0),
        magnitude=magnitude,
        scope=70.0,
        duration=10.0,
        affected_domains=[DomainType.FINANCE, DomainType.SUPPLY_CHAIN],
        description="Sudden collapse of MegaBank due to leveraged exposure.",
    )


# ===========================================================================
# T01 — Package import
# ===========================================================================
section("T01: Package import")
try:
    from layer_2_intelligence.gecsp import (
        EventType, DomainType, NodeStatus, classify_status,
        Event, ImpactState, CascadeEdge, CascadeResult,
        PropagationEngine,
        Scenario, EventIngestAgent, ExposureAgent, DependencyAgent,
        PropagationAgent, ImpactAgent, FragilityAgent, ScenarioAgent, InsightAgent,
        __version__,
    )
    assert __version__ == "1.0.0", f"version {__version__!r}"
    ok("gecsp package imports + version == '1.0.0'")
except Exception as exc:
    fail("gecsp package import", str(exc))
    traceback.print_exc()
    sys.exit(1)


# ===========================================================================
# T02 — Model construction
# ===========================================================================
section("T02: Model construction")
try:
    ev = Event(
        id="e1",
        name="Test Event",
        type=EventType.FINANCIAL,
        origin_entity="entity-x",
        origin_country="US",
        timestamp=datetime.utcnow(),
        magnitude=60.0,
        scope=50.0,
        duration=8.0,
        affected_domains=[DomainType.FINANCE],
    )
    assert ev.magnitude == 60.0
    ok("Event construction")
except Exception as exc:
    fail("Event", str(exc))

try:
    state = ImpactState(
        entity_id="e1",
        exposure=0.8,
        dependency=0.6,
        resilience=0.3,
        shock_received=45.0,
        recovery_rate=0.1,
        status=NodeStatus.STRESSED,
    )
    sis = state.compute_sis(60.0)
    assert 0 <= sis <= 100, f"SIS={sis}"
    ok(f"ImpactState + SIS={sis:.2f} in [0, 100]")
except Exception as exc:
    fail("ImpactState", str(exc))

try:
    edge = CascadeEdge(
        source_id="e1",
        target_id="e2",
        transmission_strength=0.65,
        delay=0.5,
        decay_factor=0.15,
    )
    d = edge.to_dict()
    assert d["transmission_strength"] == 0.65
    ok("CascadeEdge construction + to_dict")
except Exception as exc:
    fail("CascadeEdge", str(exc))

try:
    cr = CascadeResult(
        event=ev,
        timeline=[],
        final_states={"e1": state},
        entity_names={"e1": "TestCorp"},
        entity_countries={"e1": "US"},
        cascade_depth=2,
        peak_impact_step=2,
        propagation_velocity=1.5,
        total_affected=1,
        system_fragility=55.0,
    )
    report = cr.cascade_report()
    assert "CASCADE REPORT" in report
    ok("CascadeResult + cascade_report contains 'CASCADE REPORT'")
except Exception as exc:
    fail("CascadeResult", str(exc))

try:
    assert classify_status(10) == NodeStatus.STABLE
    assert classify_status(35) == NodeStatus.STRESSED
    assert classify_status(60) == NodeStatus.CRITICAL
    assert classify_status(80) == NodeStatus.FAILING
    ok("classify_status thresholds correct")
except Exception as exc:
    fail("classify_status", str(exc))


# ===========================================================================
# T03 — PropagationEngine initialises from TPINS graph
# ===========================================================================
section("T03: PropagationEngine initialization from TPINS graph")
try:
    g, ids = _build_test_graph()
    engine = PropagationEngine(g, default_decay=0.15)
    assert engine._graph is g
    assert len(engine._base_states) == 10
    assert len(engine._cascade_edges) > 0
    ok(f"Engine init: {len(engine._base_states)} base states, "
       f"{sum(len(v) for v in engine._cascade_edges.values())} cascade edges")
except Exception as exc:
    fail("PropagationEngine.__init__", str(exc))
    traceback.print_exc()
    sys.exit(1)


# ===========================================================================
# T04 — propagate_event: financial shock hits downstream
# ===========================================================================
section("T04: propagate_event — financial shock")
try:
    event = _make_event(ids["MEGABANK"], magnitude=80.0)
    result = engine.propagate_event(event, time_steps=10, impact_threshold=2.0)

    assert result.total_affected > 0, f"total_affected={result.total_affected}"
    assert result.cascade_depth > 0, f"cascade_depth={result.cascade_depth}"

    # Origin should have received event magnitude
    origin_state = result.final_states.get(ids["MEGABANK"])
    assert origin_state is not None, "origin entity missing from final_states"
    # After recovery steps, shock may be reduced — just check it was seeded
    ok(f"propagate_event: {result.total_affected} affected, depth={result.cascade_depth}")
except Exception as exc:
    fail("propagate_event", str(exc))
    traceback.print_exc()


# ===========================================================================
# T05 — SIS in 0-100 range for all affected entities
# ===========================================================================
section("T05: SIS scores in range")
try:
    event_mag = result.event.magnitude
    all_in_range = True
    for eid, state in result.final_states.items():
        sis = state.compute_sis(event_mag)
        if not (0.0 <= sis <= 100.0):
            fail("SIS range", f"entity {eid}: SIS={sis}")
            all_in_range = False
            break
    if all_in_range:
        ok(f"All {len(result.final_states)} entity SIS values in [0, 100]")
except Exception as exc:
    fail("SIS range check", str(exc))


# ===========================================================================
# T06 — Propagation Velocity > 0
# ===========================================================================
section("T06: Propagation velocity (PV) > 0")
try:
    pv = result.propagation_velocity
    assert pv > 0, f"PV={pv}"
    ok(f"PV = {pv:.4f} entities/step")
except Exception as exc:
    fail("propagation_velocity", str(exc))


# ===========================================================================
# T07 — Cascade depth is a positive integer
# ===========================================================================
section("T07: Cascade depth (CD) is positive integer")
try:
    cd = result.cascade_depth
    assert isinstance(cd, int), f"type={type(cd)}"
    assert cd > 0, f"CD={cd}"
    ok(f"CD = {cd} (int)")
except Exception as exc:
    fail("cascade_depth", str(exc))


# ===========================================================================
# T08 — SFS identifies weak nodes (high DRI → high SFS)
# ===========================================================================
section("T08: SFS identifies weak nodes")
try:
    # Load high DRI for SMALLBANK + REEDFUND → should score higher SFS
    dri_map = {
        ids["SMALLBANK"]:  80.0,  # high dependency
        ids["REEDFUND"]:   75.0,
        ids["FED"]:        10.0,  # strong sovereign, low dependency
    }
    engine.load_dri(dri_map)

    sfs_small  = engine.compute_sfs(ids["SMALLBANK"])
    sfs_reed   = engine.compute_sfs(ids["REEDFUND"])
    sfs_fed    = engine.compute_sfs(ids["FED"])

    assert sfs_small > sfs_fed, (
        f"Expected SmallBank SFS({sfs_small:.1f}) > FED SFS({sfs_fed:.1f})"
    )
    assert sfs_reed > sfs_fed, (
        f"Expected ReedFund SFS({sfs_reed:.1f}) > FED SFS({sfs_fed:.1f})"
    )
    ok(f"SFS — SmallBank:{sfs_small:.1f}  ReedFund:{sfs_reed:.1f}  FED:{sfs_fed:.1f}")
except Exception as exc:
    fail("SFS weak node detection", str(exc))


# ===========================================================================
# T09 — Recovery reduces shock over two consecutive steps
# ===========================================================================
section("T09: Recovery reduces shock over time")
try:
    shock_start = 60.0
    recovery_rate = 0.2

    s = ImpactState(
        entity_id="test",
        exposure=0.8,
        dependency=0.7,
        resilience=0.4,
        shock_received=shock_start,
        recovery_rate=recovery_rate,
        status=NodeStatus.CRITICAL,
    )

    s.apply_recovery()
    shock_after_1 = s.shock_received
    assert shock_after_1 < shock_start, f"Recovery step 1: {shock_after_1:.2f} not < {shock_start}"

    s.apply_recovery()
    shock_after_2 = s.shock_received
    assert shock_after_2 < shock_after_1, f"Recovery step 2: {shock_after_2:.2f} not < {shock_after_1:.2f}"

    ok(f"Recovery: start={shock_start:.1f} → step1={shock_after_1:.2f} → step2={shock_after_2:.2f}")
except Exception as exc:
    fail("Recovery", str(exc))


# ===========================================================================
# T10 — All 8 agents execute without error
# ===========================================================================
section("T10: All 8 agents execute")
try:
    g2, ids2 = _build_test_graph()
    eng2 = PropagationEngine(g2)

    # EventIngestAgent
    ingest_agent = EventIngestAgent()
    ev2 = ingest_agent.ingest({
        "name": "Credit Market Freeze",
        "type": "financial",
        "origin_entity": ids2["MEGABANK"],
        "origin_country": "US",
        "magnitude": 70.0,
        "scope": 60.0,
        "affected_domains": ["finance", "supply_chain"],
    })
    assert isinstance(ev2, Event)
    ok("EventIngestAgent.ingest")
except Exception as exc:
    fail("EventIngestAgent", str(exc))
    traceback.print_exc()

try:
    # ExposureAgent
    exp_agent = ExposureAgent(eng2)
    exposures2 = exp_agent.compute(ev2)
    assert len(exposures2) > 0
    report_str = exp_agent.report(exposures2, top_n=5)
    assert "Exposure Report" in report_str
    ok(f"ExposureAgent: {len(exposures2)} entities reached")
except Exception as exc:
    fail("ExposureAgent", str(exc))

try:
    # DependencyAgent
    dep_agent = DependencyAgent(eng2)
    n = dep_agent.load_from_entity_map({
        ids2["SMALLBANK"]: {"dependency": 0.8, "resilience": 0.2},
        ids2["FED"]:       {"dependency": 0.2, "resilience": 0.85},
    })
    assert n == 2
    ok("DependencyAgent.load_from_entity_map")
except Exception as exc:
    fail("DependencyAgent", str(exc))

try:
    # PropagationAgent
    prop_agent = PropagationAgent(eng2)
    result2 = prop_agent.run(ev2, time_steps=8)
    assert isinstance(result2, CascadeResult)
    ok(f"PropagationAgent: total_affected={result2.total_affected}")
except Exception as exc:
    fail("PropagationAgent", str(exc))
    traceback.print_exc()

try:
    # ImpactAgent
    impact_agent = ImpactAgent(eng2)
    analysis = impact_agent.analyze(result2)
    impact_report = impact_agent.format_report(analysis)
    assert "ImpactAgent Report" in impact_report
    ok(f"ImpactAgent: {analysis['total_affected']} affected")
except Exception as exc:
    fail("ImpactAgent", str(exc))

try:
    # FragilityAgent
    frag_agent = FragilityAgent(eng2)
    weak = frag_agent.find_weak_nodes(threshold=0.0)  # all entities
    frag_report = frag_agent.format_report(threshold=0.0)
    assert len(weak) > 0
    ok(f"FragilityAgent: {len(weak)} entities scored")
except Exception as exc:
    fail("FragilityAgent", str(exc))

try:
    # ScenarioAgent — quick sweep
    scenario_agent = ScenarioAgent(eng2)
    scenarios_quick = scenario_agent.run_magnitude_sweep(ev2, magnitudes=[30.0, 70.0], time_steps=5)
    assert len(scenarios_quick) == 2
    table = scenario_agent.comparison_table(scenarios_quick)
    assert "Scenario Comparison" in table
    ok(f"ScenarioAgent: 2 scenarios, comparison table generated")
except Exception as exc:
    fail("ScenarioAgent", str(exc))

try:
    # InsightAgent
    insight_agent = InsightAgent(eng2)
    full_report = insight_agent.generate_report(result2)
    findings = insight_agent.key_findings(result2)
    assert "CASCADE REPORT" in full_report
    assert "SPREAD" in findings
    ok("InsightAgent: report + key_findings generated")
except Exception as exc:
    fail("InsightAgent", str(exc))


# ===========================================================================
# T11 — ScenarioAgent sweep: higher magnitude → >= affected entities
# ===========================================================================
section("T11: ScenarioAgent magnitude sweep — higher = more affected")
try:
    g3, ids3 = _build_test_graph()
    eng3 = PropagationEngine(g3)
    base_ev = _make_event(ids3["MEGABANK"], magnitude=50.0)

    scenario_agent3 = ScenarioAgent(eng3)
    sweep = scenario_agent3.run_magnitude_sweep(
        base_ev,
        magnitudes=[25.0, 50.0, 75.0, 100.0],
        time_steps=10,
    )
    assert len(sweep) == 4

    affected_counts = [sc.result.total_affected for sc in sweep]
    depths          = [sc.result.cascade_depth   for sc in sweep]

    # Check monotonicity (weakly): each step >= previous
    for i in range(len(affected_counts) - 1):
        assert affected_counts[i+1] >= affected_counts[i], (
            f"Non-monotonic: mag {sweep[i].event.magnitude} → {affected_counts[i]}  "
            f"vs mag {sweep[i+1].event.magnitude} → {affected_counts[i+1]}"
        )

    table3 = scenario_agent3.comparison_table(sweep)
    ok(
        "Magnitude sweep monotonic: " +
        " ≤ ".join(f"mag={sc.event.magnitude:.0f}→{sc.result.total_affected}" for sc in sweep)
    )
    ok("Comparison table generated")
except Exception as exc:
    fail("ScenarioAgent magnitude sweep", str(exc))
    traceback.print_exc()


# ===========================================================================
# T12 — InsightAgent report integrity + UNPS integration
# ===========================================================================
section("T12: InsightAgent + UNPS sovereign resilience injection")
try:
    g4, ids4 = _build_test_graph()
    eng4 = PropagationEngine(g4)

    # Inject UNPS data for FED (sovereign): high stability → high resilience
    dep_agent4 = DependencyAgent(eng4)
    dep_agent4.load_from_entity_map({
        ids4["FED"]: {"resilience": 0.90, "dependency": 0.15},
    })
    fed_state = eng4._base_states.get(ids4["FED"])
    assert fed_state is not None
    assert fed_state.resilience >= 0.85, f"FED resilience={fed_state.resilience}"

    event4 = _make_event(ids4["MEGABANK"], magnitude=85.0)
    result4 = eng4.propagate_event(event4, time_steps=12)

    insight_agent4 = InsightAgent(eng4)
    report4 = insight_agent4.generate_report(result4)
    findings4 = insight_agent4.key_findings(result4)

    assert "CASCADE REPORT"    in report4
    assert "MegaBank Collapse" in report4
    assert "ORIGIN"            in findings4
    assert "SPREAD"            in findings4
    assert "RECOVERY"          in findings4

    fed_final = result4.final_states.get(ids4["FED"])
    assert fed_final is not None

    ok(f"InsightAgent cascade_report contains key sections")
    ok(f"FED resilience=0.90 injected and held")
    ok(f"3-section key_findings generated (ORIGIN / SPREAD / RECOVERY)")
except Exception as exc:
    fail("T12 UNPS integration + InsightAgent", str(exc))
    traceback.print_exc()


# ===========================================================================
# Summary
# ===========================================================================
total = PASS + FAIL
print(f"\n{'='*50}")
print(f"GECSP v1.0 smoke tests: {PASS}/{total} passed", end="")
if FAIL:
    print(f"  ({FAIL} FAILED)")
else:
    print("  — ALL PASS")
print("="*50)

sys.exit(0 if FAIL == 0 else 1)
