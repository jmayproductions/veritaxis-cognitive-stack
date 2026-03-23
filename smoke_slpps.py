"""
smoke_slpps.py -- SLPPS v1.0 smoke tests
==========================================
T01  Package import + version
T02  Model construction (LeverageTarget, LeverageScenario, LeverageResult)
T03  LeverageEngine init from TPINS graph + GECSP PropagationEngine
T04  Candidate selection returns top-N scored targets
T05  LeverageTarget attribute scores are within valid ranges
T06  ScenarioAgent generates correct number of scenarios
T07  LS formula: geometric mean in [0, 100] for all test targets
T08  ES: higher-connectivity origin yields ES >= lower-connectivity origin
T09  CAF >= 0 and normalised to [0, 100] after high-magnitude run
T10  All 7 agents execute without error on the test graph
T11  discover_leverage END-TO-END: returns ranked LeverageResults,
     top result has CLI >= second result
T12  InsightAgent report contains required sections + heatmap_data tiers

Run:
  cd "s:/Stack Template/module_bench/thinking_module/thinking_types"
  python smoke_slpps.py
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
    traceback.print_exc()


def section(title: str) -> None:
    print(f"\n{title}")
    print("-" * len(title))


# ---------------------------------------------------------------------------
# Shared test graph
# ---------------------------------------------------------------------------

def _build_test_graph():
    """
    Same 10-entity financial graph used in GECSP smoke tests:
    FED(sovereign) -> MEGABANK, TREASURYBOND, MEDIAHUB
    MEGABANK -> SMALLBANK, REEDFUND, GLOBALCORP
    SMALLBANK -> RETAILBANK
    REEDFUND -> GLOBALCORP
    GLOBALCORP -> SUPPLYCO
    GOVAGENCY -> MEGABANK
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
        "FED":          make_entity("Federal Reserve",  NodeType.SOVEREIGN),
        "MEGABANK":     make_entity("MegaBank",         NodeType.FINANCIAL),
        "SMALLBANK":    make_entity("SmallBank",        NodeType.FINANCIAL),
        "REEDFUND":     make_entity("ReedFund",         NodeType.FINANCIAL),
        "GLOBALCORP":   make_entity("GlobalCorp",       NodeType.CORPORATE),
        "SUPPLYCO":     make_entity("SupplyCo",         NodeType.CORPORATE),
        "TREASURYBOND": make_entity("TreasuryBond",     NodeType.FINANCIAL),
        "RETAILBANK":   make_entity("RetailBank",       NodeType.FINANCIAL),
        "MEDIAHUB":     make_entity("MediaHub",         NodeType.MEDIA),
        "GOVAGENCY":    make_entity("GovAgency",        NodeType.INSTITUTIONAL),
    }
    ids = {k: v.id for k, v in entities.items()}
    for ent in entities.values():
        g.add_entity(ent)

    def rel(src, tgt, etype, strength=70, evidence=0.9):
        g.add_relationship(Relationship(
            source_id=ids[src],
            target_id=ids[tgt],
            type=etype,
            strength=strength,
            direction=EdgeDirection.UNIDIRECTIONAL,
            evidence_score=evidence,
        ))

    rel("FED",       "MEGABANK",     EdgeType.CONTROLS,     strength=90)
    rel("FED",       "TREASURYBOND", EdgeType.FUNDS,        strength=80)
    rel("FED",       "MEDIAHUB",     EdgeType.INFLUENCES,   strength=40)
    rel("MEGABANK",  "SMALLBANK",    EdgeType.FUNDS,        strength=75)
    rel("MEGABANK",  "REEDFUND",     EdgeType.FUNDS,        strength=65)
    rel("MEGABANK",  "GLOBALCORP",   EdgeType.OWNS,         strength=60)
    rel("SMALLBANK", "RETAILBANK",   EdgeType.FUNDS,        strength=70)
    rel("REEDFUND",  "GLOBALCORP",   EdgeType.DEPENDENT_ON, strength=55)
    rel("GLOBALCORP","SUPPLYCO",     EdgeType.OWNS,         strength=80)
    rel("GOVAGENCY", "MEGABANK",     EdgeType.INFLUENCES,   strength=50)

    return g, ids


def _build_engine(g):
    from layer_2_intelligence.gecsp.engine import PropagationEngine
    from layer_2_intelligence.slpps.engine import LeverageEngine
    prop = PropagationEngine(g)
    return LeverageEngine(g, prop), prop


# ===========================================================================
# T01 -- Package import
# ===========================================================================
section("T01: Package import")
try:
    from layer_2_intelligence.slpps import (
        PerturbationType,
        LeverageTarget, LeverageScenario, LeverageResult,
        LeverageEngine,
        CandidateAgent, ScenarioAgent, SimulationAgent,
        ImpactAgent, ScoringAgent, RankingAgent, InsightAgent,
        __version__,
    )
    assert __version__ == "1.0.0"
    ok("slpps package imports + version == '1.0.0'")
except Exception:
    fail("slpps import", "import failed")
    sys.exit(1)


# ===========================================================================
# T02 -- Model construction
# ===========================================================================
section("T02: Model construction")

try:
    t = LeverageTarget(
        id="ent-x",
        type="node",
        domain="financial",
        centrality=70.0,
        dependency_load=55.0,
        fragility=45.0,
        cross_domain_reach=40.0,
    )
    d = t.to_dict()
    assert d["centrality"] == 70.0
    ok("LeverageTarget construction + to_dict")
except Exception:
    fail("LeverageTarget", "")

try:
    sc = LeverageScenario(
        scenario_id="sc-1",
        target_id="ent-x",
        perturbation_type=PerturbationType.PRICE_SHOCK.value,
        magnitude=60.0,
        duration=8.0,
    )
    assert sc.magnitude == 60.0
    d = sc.to_dict()
    assert d["perturbation_type"] == "price_shock"
    ok("LeverageScenario construction + to_dict")
except Exception:
    fail("LeverageScenario", "")

try:
    lr = LeverageResult(
        target_id="ent-x",
        target_name="TestCorp",
        domain="financial",
        leverage_score=42.0,
        efficiency_score=38.0,
        cascade_amplification=55.0,
        cross_domain_influence=30.0,
        leverage_stability=65.0,
        composite_leverage_index=46.0,
        affected_entities=5,
        affected_countries=1,
        confidence=0.9,
        scenarios_run=6,
    )
    assert "CLI:" in lr.summary() and "TestCorp" in lr.summary()
    ok("LeverageResult construction + summary")
except Exception:
    fail("LeverageResult", "")

try:
    assert PerturbationType.PRICE_SHOCK.value     == "price_shock"
    assert PerturbationType.NARRATIVE_SHIFT.value == "narrative_shift"
    assert PerturbationType.POLICY_CHANGE.value   == "policy_change"
    ok("PerturbationType enum values correct")
except Exception:
    fail("PerturbationType", "")


# ===========================================================================
# T03 -- LeverageEngine init
# ===========================================================================
section("T03: LeverageEngine init")
try:
    g, ids = _build_test_graph()
    engine, prop = _build_engine(g)
    assert engine._graph is g
    assert engine._prop  is prop
    ok("LeverageEngine constructed with graph + PropagationEngine")
except Exception:
    fail("LeverageEngine.__init__", "")
    sys.exit(1)


# ===========================================================================
# T04 -- Candidate selection
# ===========================================================================
section("T04: Candidate selection")
try:
    candidates = engine.select_candidates(top_n=5)
    assert len(candidates) == 5, f"Expected 5, got {len(candidates)}"
    assert all(isinstance(c, LeverageTarget) for c in candidates)
    ok(f"select_candidates(5): returned {len(candidates)} LeverageTargets")
except Exception:
    fail("select_candidates", "")

try:
    # FED and MEGABANK should dominate (most outbound reach)
    top_names = [
        g._entities[c.id].name for c in candidates
    ]
    assert "Federal Reserve" in top_names or "MegaBank" in top_names, (
        f"Expected high-connectivity node in top-5; got {top_names}"
    )
    ok(f"Top-5 candidates include expected high-reach nodes: {top_names}")
except Exception:
    fail("candidate ranking sanity", "")


# ===========================================================================
# T05 -- Attribute score ranges
# ===========================================================================
section("T05: Attribute scores in valid ranges")
try:
    all_targets = engine.select_candidates(top_n=10)
    for t in all_targets:
        assert 0 <= t.centrality         <= 100, f"centrality {t.centrality}"
        assert 0 <= t.dependency_load    <= 100, f"dep_load {t.dependency_load}"
        assert 0 <= t.fragility          <= 100, f"fragility {t.fragility}"
        assert 0 <= t.cross_domain_reach <= 100, f"cdr {t.cross_domain_reach}"
    ok(f"All 4 attributes in [0, 100] for each of {len(all_targets)} targets")
except Exception:
    fail("attribute ranges", "")


# ===========================================================================
# T06 -- ScenarioAgent generates correct count
# ===========================================================================
section("T06: ScenarioAgent generates expected scenario count")
try:
    sc_agent   = ScenarioAgent()
    target_ex  = all_targets[0]
    ptypes     = ["price_shock", "policy_change"]
    magnitudes = [30.0, 60.0, 90.0]
    scenarios  = sc_agent.generate(target_ex, ptypes, magnitudes, duration=8.0)
    expected   = len(ptypes) * len(magnitudes)
    assert len(scenarios) == expected, f"Expected {expected}, got {len(scenarios)}"
    assert all(s.target_id == target_ex.id for s in scenarios)
    ok(f"ScenarioAgent: {len(scenarios)} scenarios ({len(ptypes)} types × {len(magnitudes)} magnitudes)")
except Exception:
    fail("ScenarioAgent.generate", "")


# ===========================================================================
# T07 -- LS formula in 0-100
# ===========================================================================
section("T07: LS formula in [0, 100] for all candidates")
try:
    ls_values = [engine.compute_ls(t) for t in all_targets]
    for i, ls in enumerate(ls_values):
        assert 0.0 <= ls <= 100.0, f"target {i}: LS={ls}"
    ok(f"All {len(ls_values)} LS values in [0, 100]; range=[{min(ls_values):.2f}, {max(ls_values):.2f}]")
except Exception:
    fail("compute_ls range", "")


# ===========================================================================
# T08 -- ES: high-connectivity origin yields >= low-connectivity
# ===========================================================================
section("T08: ES reflects connectivity (high-reach origin scores >= low-reach)")
try:
    # FED has the most outbound cascade edges; MEDIAHUB has zero
    fed_target   = engine.build_leverage_target(ids["FED"])
    media_target = engine.build_leverage_target(ids["MEDIAHUB"])

    # Run a sample set of outcomes for each
    def quick_outcomes(entity_id, magnitudes=(50.0,)):
        from layer_2_intelligence.slpps.models import LeverageScenario
        from layer_2_intelligence.gecsp.models import Event, EventType
        outs = []
        for mag in magnitudes:
            sc = LeverageScenario(
                scenario_id=f"test_{entity_id[:8]}_{int(mag)}",
                target_id=entity_id,
                perturbation_type="price_shock",
                magnitude=mag,
                duration=8.0,
            )
            result = engine.run_simulation(sc)
            outs.append(engine.evaluate_outcome(result, sc))
        return outs

    fed_outcomes   = quick_outcomes(ids["FED"],      [50.0, 80.0])
    media_outcomes = quick_outcomes(ids["MEDIAHUB"], [50.0, 80.0])

    es_fed   = engine.compute_es(fed_outcomes)
    es_media = engine.compute_es(media_outcomes)

    assert es_fed >= es_media, (
        f"Expected FED ES({es_fed:.2f}) >= MediaHub ES({es_media:.2f})"
    )
    ok(f"ES: FED={es_fed:.2f} >= MediaHub={es_media:.2f} (matches connectivity delta)")
except Exception:
    fail("ES connectivity comparison", "")


# ===========================================================================
# T09 -- CAF in [0, 100]
# ===========================================================================
section("T09: CAF in [0, 100]")
try:
    # Use MEGABANK + high magnitude
    from layer_2_intelligence.slpps.models import LeverageScenario as LS2
    mega_outs = []
    for mag in [60.0, 90.0]:
        sc = LS2(
            scenario_id=f"caf_test_{int(mag)}",
            target_id=ids["MEGABANK"],
            perturbation_type="price_shock",
            magnitude=mag,
            duration=8.0,
        )
        result = engine.run_simulation(sc)
        mega_outs.append(engine.evaluate_outcome(result, sc))

    caf = engine.compute_caf(mega_outs)
    assert 0.0 <= caf <= 100.0, f"CAF={caf}"
    ok(f"CAF = {caf:.2f} in [0, 100] for MEGABANK shocks {[o['magnitude'] for o in mega_outs]}")
except Exception:
    fail("compute_caf range", "")


# ===========================================================================
# T10 -- All 7 agents execute
# ===========================================================================
section("T10: All 7 agents execute without error")

g2, ids2 = _build_test_graph()
engine2, prop2 = _build_engine(g2)

try:
    cand_agent = CandidateAgent(engine2)
    candidates2 = cand_agent.select(top_n=4)
    report_str  = cand_agent.report(candidates2)
    assert len(candidates2) == 4
    assert "leverage targets" in report_str
    ok(f"CandidateAgent: {len(candidates2)} candidates selected")
except Exception:
    fail("CandidateAgent", "")

try:
    sc_agent2   = ScenarioAgent()
    scenarios2  = sc_agent2.generate_batch(
        candidates2,
        perturbation_types=["price_shock"],
        magnitudes=[40.0, 70.0],
        duration=6.0,
    )
    expected2 = len(candidates2) * 1 * 2
    assert len(scenarios2) == expected2, f"Expected {expected2}, got {len(scenarios2)}"
    ok(f"ScenarioAgent: {len(scenarios2)} scenarios for 4 targets (1 type × 2 mags)")
except Exception:
    fail("ScenarioAgent (batch)", "")

try:
    sim_agent  = SimulationAgent(engine2)
    sim_results = sim_agent.run_all(scenarios2, time_steps=6)
    assert len(sim_results) > 0
    ok(f"SimulationAgent: {len(sim_results)}/{len(scenarios2)} simulations ran")
except Exception:
    fail("SimulationAgent", "")

try:
    impact_agent = ImpactAgent(engine2)
    outcomes2    = impact_agent.evaluate_all(scenarios2, sim_results)
    assert len(outcomes2) > 0
    breakdown = impact_agent.domain_breakdown(outcomes2)
    ok(f"ImpactAgent: {len(outcomes2)} outcomes, domains hit: {list(breakdown.keys())}")
except Exception:
    fail("ImpactAgent", "")

try:
    # Group outcomes by target for ScoringAgent.score_batch
    from collections import defaultdict
    obs_by_target = defaultdict(list)
    for o in outcomes2:
        # find target via scenario_id prefix
        for sc2 in scenarios2:
            if sc2.scenario_id == o["scenario_id"]:
                obs_by_target[sc2.target_id].append(o)
                break

    score_agent = ScoringAgent(engine2)
    results2    = score_agent.score_batch(
        candidates2, dict(obs_by_target), total_per_target=2
    )
    assert len(results2) == len(candidates2)
    assert all(isinstance(r, LeverageResult) for r in results2)
    ok(f"ScoringAgent: {len(results2)} LeverageResults produced")
except Exception:
    fail("ScoringAgent", "")

try:
    rank_agent = RankingAgent()
    ranked2    = rank_agent.rank(results2, top_n=4)
    table      = rank_agent.comparison_table(ranked2)
    assert len(ranked2) <= 4
    assert "SLPPS Leverage Ranking" in table
    ok(f"RankingAgent: ranked {len(ranked2)} results, table generated")
except Exception:
    fail("RankingAgent", "")

try:
    insight_agent = InsightAgent(engine2)
    report2       = insight_agent.generate_report(ranked2, top_n=4)
    insights2     = insight_agent.key_insights(ranked2)
    heatmap       = insight_agent.heatmap_data(ranked2)
    assert "STRATEGIC LEVERAGE" in report2
    assert "TOP LEVERAGE NODES" in report2
    assert len(insights2) >= 3
    assert all("tier" in h for h in heatmap)
    ok(f"InsightAgent: report generated, {len(insights2)} insights, {len(heatmap)}-node heatmap")
except Exception:
    fail("InsightAgent", "")


# ===========================================================================
# T11 -- discover_leverage end-to-end
# ===========================================================================
section("T11: discover_leverage end-to-end")
try:
    g3, ids3 = _build_test_graph()
    engine3, _ = _build_engine(g3)

    ranked_results = engine3.discover_leverage(
        top_candidates=6,
        perturbation_types=["price_shock"],
        magnitudes=[40.0, 75.0],
        time_steps=6,
    )

    assert len(ranked_results) > 0, "discover_leverage returned empty list"
    assert all(isinstance(r, LeverageResult) for r in ranked_results)

    # CLI must be monotonically non-increasing (sorted descending)
    for i in range(len(ranked_results) - 1):
        a = ranked_results[i].composite_leverage_index
        b = ranked_results[i + 1].composite_leverage_index
        assert a >= b, (
            f"Rank {i+1} CLI={a:.2f} < Rank {i+2} CLI={b:.2f} — sort broken"
        )

    best = ranked_results[0]
    ok(f"discover_leverage: {len(ranked_results)} results, top={best.target_name} CLI={best.composite_leverage_index:.2f}")
    ok("CLI ranking is monotonically non-increasing")
except Exception:
    fail("discover_leverage", "")


# ===========================================================================
# T12 -- InsightAgent report integrity + heatmap tiers
# ===========================================================================
section("T12: InsightAgent full report + heatmap tier coverage")
try:
    g4, ids4 = _build_test_graph()
    engine4, _ = _build_engine(g4)
    results4 = engine4.discover_leverage(
        top_candidates=8,
        perturbation_types=["price_shock", "policy_change"],
        magnitudes=[30.0, 65.0, 90.0],
        time_steps=8,
    )

    insight4 = InsightAgent(engine4)
    report4  = insight4.generate_report(results4, top_n=6)

    required_sections = [
        "SLPPS v1.0",
        "TOP LEVERAGE NODES",
        "DOMAIN LEVERAGE PROFILE",
        "SYSTEM INSIGHTS",
    ]
    for section_text in required_sections:
        assert section_text in report4, f"Missing section: {section_text!r}"

    hm = insight4.heatmap_data(results4)
    tiers = {h["tier"] for h in hm}
    assert len(tiers) >= 1, "Heatmap has no tier assignments"

    ok(f"Report contains all {len(required_sections)} required sections")
    ok(f"Heatmap: {len(hm)} nodes, tiers present: {sorted(tiers)}")

    key_ins = insight4.key_insights(results4)
    assert len(key_ins) >= 3, f"Only {len(key_ins)} insights"
    ok(f"{len(key_ins)} key insights generated")
except Exception:
    fail("T12 full report + heatmap", "")


# ===========================================================================
# Summary
# ===========================================================================
total = PASS + FAIL
print(f"\n{'='*52}")
print(f"SLPPS v1.0 smoke tests: {PASS}/{total} passed", end="")
if FAIL:
    print(f"  ({FAIL} FAILED)")
else:
    print("  -- ALL PASS")
print("=" * 52)

sys.exit(0 if FAIL == 0 else 1)
