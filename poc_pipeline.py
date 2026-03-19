"""
Proof-of-Concept: 3-Agent End-to-End Pipeline

Demonstrates the first real query flowing through three agents:

    [1] capability_router        — selects which agents to invoke
    [2] critical_reasoning       — evaluates evidence quality
    [3] confidence_calibration   — scores and calibrates output confidence

This POC validates:
- AgentRegistry can parse and load agent specs
- ThinkingModule.think() interface works across paradigms
- EventBus carries agent lifecycle events
- Pipeline orchestrator sequences stages correctly

Run:
    py -3.11 poc_pipeline.py
    py -3.11 poc_pipeline.py "Your query here"
"""

from __future__ import annotations

import logging
import os
import sys
import time
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Path setup: add thinking_module's parent to sys.path so that relative imports
# like `from ..core.base import` work when running this file directly.
# When thinking_types is registered as a subpackage of thinking_module,
# the parent package exists and `..core.base` resolves correctly.
# ---------------------------------------------------------------------------
_this_dir = os.path.dirname(os.path.abspath(__file__))          # thinking_types/
_thinking_module_dir = os.path.dirname(_this_dir)               # thinking_module/
_module_bench_dir = os.path.dirname(_thinking_module_dir)       # module_bench/

if _module_bench_dir not in sys.path:
    sys.path.insert(0, _module_bench_dir)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("poc")


# ---------------------------------------------------------------------------
# Step 1: Load AgentRegistry
# ---------------------------------------------------------------------------

from layer_3_agents.registry import AgentRegistry

def load_registry() -> AgentRegistry:
    logger.info("Loading AgentRegistry...")
    registry = AgentRegistry()
    registry.load()
    summary = registry.summary()
    logger.info(
        "Registry loaded: %d agents (%d active) across %d categories",
        summary["total_agents"],
        summary["active_agents"],
        len(summary.get("by_category", {})),
    )
    return registry


# ---------------------------------------------------------------------------
# Step 2: Load thinking modules via the now-working base class
# ---------------------------------------------------------------------------

def load_thinking_modules() -> Dict[str, Any]:
    """
    Import thinking modules. These now work because core/base.py exists.
    Returns a dict of loaded modules for demonstration.
    """
    loaded = {}
    failures = []

    # Critical thinking — primary reasoning paradigm for this POC
    # Import via full package path: thinking_module.thinking_types.layer_0_thinking
    try:
        from thinking_module.thinking_types.layer_0_thinking.advanced_thinking import CriticalThinkingModule
        loaded["critical"] = CriticalThinkingModule()
        logger.info("✓ CriticalThinkingModule loaded")
    except Exception as exc:
        failures.append(f"CriticalThinkingModule: {exc}")

    # Bayesian thinking — for confidence calibration
    try:
        from thinking_module.thinking_types.layer_0_thinking.bayesian_thinking import BayesianThinkingModule
        loaded["bayesian"] = BayesianThinkingModule()
        logger.info("✓ BayesianThinkingModule loaded")
    except Exception as exc:
        failures.append(f"BayesianThinkingModule: {exc}")

    # Systems thinking — for holistic analysis
    try:
        from thinking_module.thinking_types.layer_0_thinking.advanced_thinking import SystemsThinkingModule
        loaded["systems"] = SystemsThinkingModule()
        logger.info("✓ SystemsThinkingModule loaded")
    except Exception as exc:
        failures.append(f"SystemsThinkingModule: {exc}")

    if failures:
        logger.warning("Some modules failed to load:")
        for f in failures:
            logger.warning("  ✗ %s", f)

    return loaded


# ---------------------------------------------------------------------------
# Step 3: Wire the EventBus
# ---------------------------------------------------------------------------

from layer_3_agents.event_bus import EventBus, Event, EventTypes

def wire_event_bus() -> EventBus:
    """Create and wire an EventBus with logging subscribers."""
    bus = EventBus()

    @bus.on(EventTypes.AGENT_INVOKED, subscriber_id="poc_logger")
    def on_agent_invoked(event: Event) -> None:
        agent_id = event.payload.get("agent_id", "?")
        logger.info("  → Agent invoked: %s", agent_id)

    @bus.on(EventTypes.AGENT_COMPLETE, subscriber_id="poc_logger")
    def on_agent_complete(event: Event) -> None:
        agent_id = event.payload.get("agent_id", "?")
        confidence = event.payload.get("confidence", "?")
        logger.info("  ← Agent complete: %s  (confidence=%.2f)", agent_id, confidence if isinstance(confidence, float) else 0)

    @bus.on(EventTypes.REASONING_COMPLETE, subscriber_id="poc_logger")
    def on_reasoning(event: Event) -> None:
        insights = event.payload.get("insights", [])
        logger.info("  ✓ Reasoning complete: %d insights", len(insights))

    @bus.on(EventTypes.PIPELINE_COMPLETE, subscriber_id="poc_logger")
    def on_pipeline_complete(event: Event) -> None:
        logger.info("  ✓ Pipeline complete (session=%s)", event.payload.get("session_id", "?")[:8])

    return bus


# ---------------------------------------------------------------------------
# Step 4: Implement the 3 agent functions
# ---------------------------------------------------------------------------

def agent_capability_router(
    query: str,
    registry: AgentRegistry,
    bus: EventBus,
) -> List[str]:
    """
    Agent 1: capability_router

    Given a query, use the registry to identify which agents should handle it.
    Returns a list of selected agent IDs.
    """
    bus.emit(EventTypes.AGENT_INVOKED, payload={"agent_id": "capability_router"}, source="poc")

    # Determine required capabilities from query keywords
    query_lower = query.lower()
    required_caps: List[str] = []
    optional_caps: List[str] = []

    # Simple keyword → capability mapping
    cap_keywords = {
        "critical_reasoning":     ["analyze", "evaluate", "assess", "critique", "verify"],
        "evidence_evaluation":    ["evidence", "proof", "source", "fact", "claim"],
        "systems_thinking":       ["system", "holistic", "interconnect", "network", "impact"],
        "probabilistic_reasoning": ["probability", "likely", "risk", "uncertain", "chance"],
        "geopolitical_analysis":  ["geopolit", "country", "nation", "region", "conflict"],
        "bias_detection":         ["bias", "cognitive", "assumption", "belief"],
        "bayesian_reasoning":     ["bayesian", "prior", "posterior", "update"],
    }

    for cap, keywords in cap_keywords.items():
        if any(kw in query_lower for kw in keywords):
            required_caps.append(cap)

    if not required_caps:
        required_caps = ["critical_reasoning"]  # default fallback

    # Route via registry
    matches = registry.route(
        required_caps=required_caps,
        optional_caps=optional_caps,
        top_k=3,
    )

    selected = [agent.id for agent, score in matches]
    if not selected:
        selected = ["critical_reasoning"]  # guaranteed fallback

    bus.emit(
        EventTypes.AGENT_COMPLETE,
        payload={
            "agent_id": "capability_router",
            "confidence": 0.85,
            "selected_agents": selected,
            "required_caps": required_caps,
        },
        source="poc",
    )

    logger.info("capability_router selected: %s", selected)
    return selected


def agent_critical_reasoning(
    query: str,
    evidence: List[Dict[str, Any]],
    thinking_module: Optional[Any],
    bus: EventBus,
) -> Dict[str, Any]:
    """
    Agent 2: critical_reasoning

    Apply evidence-based skeptical reasoning to the query.
    Uses CriticalThinkingModule if available; falls back to heuristic analysis.
    """
    bus.emit(EventTypes.AGENT_INVOKED, payload={"agent_id": "critical_reasoning"}, source="poc")
    bus.emit(EventTypes.REASONING_START, payload={"paradigm": "critical"}, source="poc")

    output: Dict[str, Any] = {}

    if thinking_module is not None:
        try:
            # Use the unified .think() interface (now available via core/base.py)
            result = thinking_module.think(
                input_data={
                    "claims": [{"claim": query, "evidence": [e.get("text", "") for e in evidence], "source": "user"}]
                },
                context={"mode": "critical"},
            )
            output = {
                "insights": result.insights,
                "belief_updates": result.belief_updates,
                "contradictions": [c.to_dict() for c in result.contradictions],
                "confidence": sum(result.belief_updates.values()) / max(len(result.belief_updates), 1),
                "processing_time_ms": result.processing_time * 1000,
                "paradigm": "critical_thinking",
            }
        except Exception as exc:
            logger.warning("CriticalThinkingModule.think() failed, using fallback: %s", exc)
            output = _critical_reasoning_fallback(query, evidence)
    else:
        output = _critical_reasoning_fallback(query, evidence)

    bus.emit(EventTypes.REASONING_COMPLETE, payload={"insights": output.get("insights", [])}, source="poc")
    bus.emit(
        EventTypes.AGENT_COMPLETE,
        payload={"agent_id": "critical_reasoning", "confidence": output.get("confidence", 0.5)},
        source="poc",
    )

    return output


def _critical_reasoning_fallback(query: str, evidence: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Heuristic fallback when CriticalThinkingModule is not available."""
    insights = []
    query_words = set(query.lower().split())

    # Identify claims that need evidence
    hedging_words = {"possibly", "maybe", "might", "could", "perhaps", "allegedly"}
    if hedging_words & query_words:
        insights.append("Query contains hedging language — confidence should be moderate")

    # Check for speculative framing
    speculative_words = {"assume", "suppose", "if", "hypothetically", "imagine"}
    if speculative_words & query_words:
        insights.append("Query is speculative — conclusions should be held tentatively")

    if evidence:
        insights.append(f"Analysis grounded in {len(evidence)} evidence item(s)")
    else:
        insights.append("No external evidence provided — reasoning from prior knowledge only")
        insights.append("Confidence capped at 0.6 in absence of verifiable evidence")

    return {
        "insights": insights,
        "belief_updates": {query[:50]: 0.55},
        "contradictions": [],
        "confidence": 0.55 if not evidence else 0.70,
        "paradigm": "critical_heuristic",
    }


def agent_confidence_calibration(
    reasoning_output: Dict[str, Any],
    bus: EventBus,
) -> Dict[str, Any]:
    """
    Agent 3: confidence_calibration

    Score and calibrate the reasoning output's confidence.
    Applies calibration rules from ARCHITECTURE_REFINEMENTS.md Gap #6.
    """
    bus.emit(EventTypes.AGENT_INVOKED, payload={"agent_id": "confidence_calibration"}, source="poc")

    raw_confidence = reasoning_output.get("confidence", 0.5)
    insights = reasoning_output.get("insights", [])
    contradictions = reasoning_output.get("contradictions", [])

    # Calibration adjustments
    calibrated = raw_confidence

    # Penalty: contradictions reduce confidence
    if contradictions:
        penalty = min(0.1 * len(contradictions), 0.30)
        calibrated -= penalty
        insights.append(f"Confidence penalized by {penalty:.2f} due to {len(contradictions)} contradictions")

    # Penalty: few insights suggest shallow reasoning
    if len(insights) < 2:
        calibrated -= 0.05
        insights.append("Low insight count — reasoning depth may be insufficient")

    # Bonus: rich evidence base
    evidence_note = next((i for i in insights if "evidence item" in i), None)
    if evidence_note:
        calibrated = min(calibrated + 0.05, 1.0)

    # Clamp to [0.1, 0.95] — never certain, never hopeless
    calibrated = max(0.10, min(calibrated, 0.95))

    # Confidence band
    if calibrated >= 0.85:
        band = "HIGH"
    elif calibrated >= 0.65:
        band = "MODERATE"
    elif calibrated >= 0.45:
        band = "LOW"
    else:
        band = "VERY LOW"

    calibrated_output = {
        **reasoning_output,
        "raw_confidence": raw_confidence,
        "calibrated_confidence": round(calibrated, 3),
        "confidence_band": band,
        "calibration_notes": [
            f"Raw confidence: {raw_confidence:.3f}",
            f"Calibrated confidence: {calibrated:.3f}",
            f"Band: {band}",
        ],
        "insights": insights,
    }

    bus.emit(
        EventTypes.CONFIDENCE_CALIBRATED,
        payload={
            "raw": raw_confidence,
            "calibrated": calibrated,
            "band": band,
        },
        source="poc",
    )
    bus.emit(
        EventTypes.AGENT_COMPLETE,
        payload={"agent_id": "confidence_calibration", "confidence": calibrated},
        source="poc",
    )

    return calibrated_output


# ---------------------------------------------------------------------------
# Main POC runner
# ---------------------------------------------------------------------------

def run_poc(query: str) -> None:
    """
    Execute the 3-agent proof-of-concept pipeline.
    """
    print("\n" + "=" * 70)
    print("VERITAXIS 3-AGENT PROOF-OF-CONCEPT PIPELINE")
    print("=" * 70)
    print(f"Query: {query}\n")

    start = time.perf_counter()

    # 1. Load components
    registry = load_registry()
    thinking_modules = load_thinking_modules()
    bus = wire_event_bus()

    print()

    # 2. Stage 1: capability_router
    print("[STAGE 1] capability_router")
    selected_agents = agent_capability_router(query, registry, bus)
    print(f"  Selected: {selected_agents}")
    print()

    # 3. Stage 2: critical_reasoning
    print("[STAGE 2] critical_reasoning")
    reasoning_result = agent_critical_reasoning(
        query=query,
        evidence=[],  # No RAG in this POC — extend via EvidenceStage
        thinking_module=thinking_modules.get("critical"),
        bus=bus,
    )
    print(f"  Confidence: {reasoning_result.get('confidence', '?'):.2f}")
    print(f"  Paradigm:   {reasoning_result.get('paradigm', '?')}")
    print(f"  Insights:   {len(reasoning_result.get('insights', []))}")
    print()

    # 4. Stage 3: confidence_calibration
    print("[STAGE 3] confidence_calibration")
    final = agent_confidence_calibration(reasoning_result, bus)
    print(f"  Raw confidence:       {final['raw_confidence']:.3f}")
    print(f"  Calibrated confidence: {final['calibrated_confidence']:.3f}")
    print(f"  Band: {final['confidence_band']}")
    print()

    elapsed_ms = (time.perf_counter() - start) * 1000

    # 5. Print final output
    print("=" * 70)
    print("FINAL OUTPUT")
    print("=" * 70)
    print(f"Query:      {query}")
    print(f"Confidence: {final['calibrated_confidence']:.3f} ({final['confidence_band']})")
    print(f"Duration:   {elapsed_ms:.1f}ms")
    print()
    print("Insights:")
    for insight in final.get("insights", []):
        print(f"  • {insight}")
    print()
    print("Calibration notes:")
    for note in final.get("calibration_notes", []):
        print(f"  {note}")
    print()

    # 6. Show EventBus stats
    stats = bus.stats()
    print(f"EventBus stats: {stats['total_published']} events published, {stats['handler_errors']} errors")

    # 7. Show registry stats
    reg_summary = registry.summary()
    print(f"Registry: {reg_summary['total_agents']} agents loaded, "
          f"{reg_summary['agents_with_broken_deps']} with broken deps")


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else (
        "Analyze the evidence for and against renewable energy adoption "
        "replacing fossil fuels by 2050, considering economic and political factors."
    )
    run_poc(query)
