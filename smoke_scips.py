"""
smoke_scips.py — SCIPS smoke test suite
========================================
Run from the thinking_types/ directory with the venv active:

    python smoke_scips.py

All 9 tests must pass with no exceptions for the build to be considered green.
"""

import sys
import traceback
from typing import List, Tuple


# ---------------------------------------------------------------------------
# Test harness
# ---------------------------------------------------------------------------

_results: List[Tuple[str, bool, str]] = []


def test(name: str):
    """Decorator that registers and runs a test, catching all exceptions."""
    def decorator(fn):
        try:
            fn()
            _results.append((name, True, ""))
        except Exception as exc:
            tb = traceback.format_exc()
            _results.append((name, False, f"{exc}\n{tb}"))
        return fn
    return decorator


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

@test("T01 — SCIPS package import")
def t_import():
    from layer_2_intelligence.geo_pol.scips import (
        SCIPSEngine, DynamicIntelligenceObject, DataSignal,
        compute_css, compute_pci, compute_irs, compute_ifs, compute_sis,
        SCIPSLearningLoop, SignalBus, build_default_stack,
    )
    assert SCIPSEngine is not None
    assert DynamicIntelligenceObject is not None


@test("T02 — Layer construction (all 10)")
def t_layers():
    from layer_2_intelligence.geo_pol.scips.layers import (
        OriginLayer, PoliticalLayer, EconomicLayer, IdeologicalLayer,
        MilitaryLayer, MediaLayer, PopulationLayer, ForeignRelationsLayer,
        CurrentStateLayer, TrajectoryLayer, ALL_LAYERS, LAYER_NAMES,
    )
    assert len(ALL_LAYERS) == 10
    assert len(LAYER_NAMES) == 10
    # All default-constructible
    for LayerClass in ALL_LAYERS:
        layer = LayerClass()
        assert layer is not None


@test("T03 — Algorithm functions (all 5)")
def t_algorithms():
    from layer_2_intelligence.geo_pol.scips.layers import (
        PoliticalLayer, EconomicLayer, IdeologicalLayer, MilitaryLayer,
        MediaLayer, PopulationLayer, ForeignRelationsLayer, CurrentStateLayer,
    )
    from layer_2_intelligence.geo_pol.scips.algorithms import (
        compute_css, compute_pci, compute_irs, compute_ifs, compute_sis, compute_all_scores,
    )

    pol  = PoliticalLayer(regime_stability_index=0.7, electoral_integrity=0.6,
                          corruption_perception_index=55, judicial_independence=0.6)
    eco  = EconomicLayer(gdp_usd=21_000_000_000_000, gdp_per_capita=65_000,
                         gdp_growth_rate=2.1, inflation_rate=3.2, gini_coefficient=0.39)
    ideo = IdeologicalLayer(internal_narrative_coherence=0.65, soft_power_score=0.75)
    mil  = MilitaryLayer(nuclear_capability=True, nuclear_warheads=3700,
                         military_budget_usd=800_000_000_000,
                         power_projection_capability=0.95)
    med  = MediaLayer(state_media_control_score=0.1, press_freedom_index=0.75)
    pop  = PopulationLayer(total_population=330_000_000, social_cohesion_score=0.55,
                           protest_propensity=0.3, youth_bulge_ratio=0.18)
    frel = ForeignRelationsLayer(
        alliances=["NATO", "Five Eyes", "AUKUS"],
        un_security_council_permanent=True,
        treaty_obligation_score=0.8,
        diplomatic_reach_score=0.95,
    )
    cs   = CurrentStateLayer()

    css = compute_css(pol, eco, ideo, pop, cs)
    pci = compute_pci(pol, med)
    irs = compute_irs(mil, eco, ideo, frel)
    ifs = compute_ifs(pol, eco, pop, cs)
    sis = compute_sis(eco, mil, frel, ideo)

    for score_name, score_val in [("css", css), ("pci", pci), ("irs", irs), ("ifs", ifs), ("sis", sis)]:
        assert 0.0 <= score_val <= 100.0, f"{score_name} out of range: {score_val}"

    all_scores = compute_all_scores(pol, eco, ideo, mil, med, pop, frel, cs)
    assert set(all_scores.keys()) == {"css", "pci", "irs", "ifs", "sis"}


@test("T04 — DIO construction from registry entity")
def t_dio_construction():
    from layer_2_intelligence.geo_pol.nations_registry import get
    from layer_2_intelligence.geo_pol.scips.dio import DynamicIntelligenceObject

    entity = get("united states")
    assert entity is not None, "'united states' not found in registry"

    dio = DynamicIntelligenceObject.from_entity(entity)
    assert dio.name == entity.name
    assert dio.confidence > 0
    # All 10 layers present
    for layer_name in ("origin", "political", "economic", "ideological", "military",
                        "media", "population", "foreign_relations", "current_state", "trajectory"):
        assert hasattr(dio, layer_name), f"DIO missing layer: {layer_name}"

    # Serialisation
    d = dio.to_dict()
    assert "name" in d
    assert "layers" in d
    assert "scores" in d


@test("T05 — DIO score recomputation")
def t_dio_scores():
    from layer_2_intelligence.geo_pol.nations_registry import get
    from layer_2_intelligence.geo_pol.scips.dio import DynamicIntelligenceObject

    entity = get("china") or get("united states")
    dio    = DynamicIntelligenceObject.from_entity(entity)
    scores = dio.recompute_scores()

    assert hasattr(scores, "css")
    assert hasattr(scores, "pci")
    assert hasattr(scores, "irs")
    assert hasattr(scores, "ifs")
    assert hasattr(scores, "sis")
    assert 0 <= scores.composite <= 100

    # apply_update and snapshot
    dio.apply_update({"political.regime_stability_index": 0.3, "current_state.coup_risk_12m": 0.4})
    assert dio.update_count == 1
    assert len(dio.history) >= 1
    snap = dio.history[0]
    assert snap.layer_hash != ""


@test("T06 — 11-agent stack build and run")
def t_agents():
    from layer_2_intelligence.geo_pol.nations_registry import get
    from layer_2_intelligence.geo_pol.scips.dio import DynamicIntelligenceObject
    from layer_2_intelligence.geo_pol.scips.agents import build_default_stack, SCIPSAgent, AgentResult

    stack = build_default_stack()
    assert len(stack) == 11

    entity = get("russia") or get("united_states")
    dio    = DynamicIntelligenceObject.from_entity(entity)

    for agent in stack:
        assert isinstance(agent, SCIPSAgent)
        result = agent.run(dio)
        assert isinstance(result, AgentResult)
        assert isinstance(result.success, bool)
        assert 0.0 <= result.confidence <= 1.0


@test("T07 — Learning loop (single cycle)")
def t_learning_loop():
    from layer_2_intelligence.geo_pol.nations_registry import get
    from layer_2_intelligence.geo_pol.scips.dio import DynamicIntelligenceObject
    from layer_2_intelligence.geo_pol.scips.learning_loop import (
        SCIPSLearningLoop, DataSignal, DIOUpdate, SignalBus,
    )

    entity = get("iran") or get("united states")
    dio    = DynamicIntelligenceObject.from_entity(entity)
    loop   = SCIPSLearningLoop()

    signals = [
        DataSignal(
            source="acled", country=entity.name.lower(),
            signal_type="political_event",
            payload={"political.regime_stability_index": 0.4,
                     "current_state.coup_risk_12m": 0.25},
            confidence=0.75,
        ),
        DataSignal(
            source="imf", country=entity.name.lower(),
            signal_type="economic_indicator",
            payload={"economic.gdp_growth_rate": -2.1,
                     "economic.inflation_rate": 45.0},
            confidence=0.9,
        ),
    ]

    update = loop.run_cycle(dio, signals)

    assert isinstance(update, DIOUpdate)
    assert update.signals_ingested >= 1
    assert update.mrss is not None

    # SignalBus test
    bus = SignalBus()
    bus.publish_batch(signals)
    assert bus.queue_depth == 2
    drained = bus.drain(entity.name.lower())
    assert bus.queue_depth == 0
    assert len(drained) == 2


@test("T08 — SCIPSEngine full build")
def t_engine_build():
    from layer_2_intelligence.geo_pol.scips.engine import SCIPSEngine

    engine = SCIPSEngine(enable_gls_baseline=True)
    dio    = engine.build_dio("united states")

    assert dio is not None
    assert dio.scores.css > 0 or dio.scores.pci > 0  # at least one score populated
    assert engine.get_dio("united states") is dio     # cached

    summary = dio.summary()
    assert "SCIPS DIO" in summary
    assert "CSS" in summary

    print(f"\n{summary}\n")


@test("T09 — SCIPSEngine comparison report")
def t_engine_comparison():
    from layer_2_intelligence.geo_pol.scips.engine import SCIPSEngine, ComparisonReport

    engine  = SCIPSEngine(enable_gls_baseline=True)
    nations = ["united states", "china", "russia"]

    report = engine.compare_nations(nations)
    assert isinstance(report, ComparisonReport)
    assert len(report.nations) == 3
    assert set(report.scores.keys()) == set(nations)

    # All scores in range
    for n, s in report.scores.items():
        for metric, val in s.items():
            if isinstance(val, float):
                assert 0.0 <= val <= 100.0, f"{n}.{metric} = {val} out of range"

    print(f"\n{report}\n")


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def main() -> int:
    print("=" * 60)
    print("  SCIPS Smoke Test Suite")
    print("=" * 60)

    passed = sum(1 for _, ok, _ in _results if ok)
    failed = sum(1 for _, ok, _ in _results if not ok)

    for name, ok, err in _results:
        status = "PASS" if ok else "FAIL"
        print(f"  [{status}] {name}")
        if not ok:
            for line in err.strip().splitlines():
                print(f"         {line}")

    print("=" * 60)
    print(f"  Results: {passed} passed, {failed} failed out of {len(_results)} tests")
    print("=" * 60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
