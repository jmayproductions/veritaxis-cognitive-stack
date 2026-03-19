"""
Smoke test — verifies the stack works on a fresh clone.
No API keys required. No internet required.

Run: py -3.11 smoke_test.py
Exit 0 = all clear. Exit 1 = something is broken.
"""

import sys
import os
from pathlib import Path

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

PASS = []
FAIL = []


def check(name: str, fn):
    try:
        result = fn()
        msg = f"  [OK]  {name}"
        if result:
            msg += f" — {result}"
        print(msg)
        PASS.append(name)
    except Exception as exc:
        print(f"  [FAIL] {name}: {exc}")
        FAIL.append((name, exc))


# ── 1. Core base classes ─────────────────────────────────────────────────────
def test_core_import():
    from core.base import ThinkingModule, ThinkingOutput, BeliefState, Contradiction
    return "ThinkingModule, ThinkingOutput, BeliefState, Contradiction"

# ── 2. Agent registry ────────────────────────────────────────────────────────
def test_registry_loads():
    from layer_3_agents.registry import AgentRegistry
    r = AgentRegistry()
    r.load()
    active = r.list_active()
    return f"{len(active)} agents loaded"

def test_registry_get():
    from layer_3_agents.registry import AgentRegistry
    r = AgentRegistry()
    r.load()
    agent = r.get("critical_reasoning")
    assert agent is not None, "critical_reasoning not found"
    assert agent.id == "critical_reasoning"
    return f"id={agent.id}, caps={agent.capability_tags[:2]}"

def test_registry_route():
    from layer_3_agents.registry import AgentRegistry
    r = AgentRegistry()
    r.load()
    results = r.route(required_caps=["evidence_evaluation"])
    assert len(results) > 0, "No agents routed"
    return f"{len(results)} agents matched 'evidence_evaluation'"

# ── 3. Event bus ─────────────────────────────────────────────────────────────
def test_event_bus():
    from layer_3_agents.event_bus import get_bus, EventTypes, Event
    bus = get_bus()
    received = []
    bus.subscribe(EventTypes.AGENT_INVOKED, lambda e: received.append(e))
    bus.publish(Event(type=EventTypes.AGENT_INVOKED, payload={"agent": "test"}))
    assert len(received) == 1
    return "pub/sub round-trip OK"

# ── 4. Agent runner (dry-run — no API) ───────────────────────────────────────
def test_agent_runner_dry_run():
    from agent_runner import AgentRunner
    runner = AgentRunner(provider="claude")
    result = runner.run("critical_reasoning", "test input", dry_run=True)
    assert result.ok, f"Runner error: {result.error}"
    assert result.agent_id == "critical_reasoning"
    return f"agent={result.agent_name}, model={result.model}"

def test_agent_runner_chain_dry_run():
    from agent_runner import AgentRunner
    runner = AgentRunner(provider="claude")
    results = runner.run_chain(
        ["capability_router", "critical_reasoning"],
        "Analyze the claim: X causes Y",
        dry_run=True,
    )
    assert len(results) == 2
    assert all(r.ok for r in results)
    return f"{len(results)} agents in chain, all OK"

# ── 5. Thinking cards present ────────────────────────────────────────────────
def test_thinking_cards():
    cards_dir = _HERE / "thinking_cards"
    expected = [
        "critical", "bayesian", "adversarial", "systems", "dialectical",
        "lateral", "abductive", "analogical", "recursive", "counterfactual",
        "temporal", "forensic", "ethical",
    ]
    missing = [c for c in expected if not (cards_dir / f"{c}.md").exists()]
    assert not missing, f"Missing cards: {missing}"
    return f"{len(expected)}/12 thinking cards present"

# ── 6. STACK.md and CLAUDE.md present ───────────────────────────────────────
def test_bootstrap_files():
    files = ["STACK.md", "CLAUDE.md", "MODULE_CARD_TEMPLATE.md"]
    missing = [f for f in files if not (_HERE / f).exists()]
    assert not missing, f"Missing: {missing}"
    return "STACK.md, CLAUDE.md, MODULE_CARD_TEMPLATE.md"

# ── 7. Pipeline stages ───────────────────────────────────────────────────────
def test_pipeline_import():
    from pipeline import (
        PipelineContext, RealityAnchorStage, EvidenceStage,
        ReasoningStage, DecisionStage
    )
    ctx = PipelineContext(query="test")
    assert ctx.query == "test"
    return "8-stage pipeline importable"

# ── 8. Model resolution ──────────────────────────────────────────────────────
def test_model_resolution():
    from agent_runner import resolve_model
    cfg = resolve_model("standard", "claude")
    assert "model" in cfg
    assert "max_tokens" in cfg
    cfg2 = resolve_model("fast", "gpt")
    assert cfg2["model"] == "gpt-4o-mini"
    return f"standard/claude={cfg['model']}, fast/gpt={cfg2['model']}"


# ── Runner ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\nVeritaxis Cognitive Stack — Smoke Test")
    print("=" * 50)

    check("Core base classes import",        test_core_import)
    check("AgentRegistry loads",             test_registry_loads)
    check("AgentRegistry.get()",             test_registry_get)
    check("AgentRegistry.route()",           test_registry_route)
    check("EventBus pub/sub",               test_event_bus)
    check("AgentRunner dry-run",             test_agent_runner_dry_run)
    check("AgentRunner chain dry-run",       test_agent_runner_chain_dry_run)
    check("Thinking cards (13)",             test_thinking_cards)
    check("Bootstrap files (STACK.md)",      test_bootstrap_files)
    check("Pipeline import",                 test_pipeline_import)
    check("Model tier resolution",           test_model_resolution)

    print("\n" + "=" * 50)
    print(f"Result: {len(PASS)} passed, {len(FAIL)} failed")

    if FAIL:
        print("\nFailed checks:")
        for name, exc in FAIL:
            print(f"  - {name}: {exc}")
        sys.exit(1)
    else:
        print("All checks passed. Stack is operational.")
        sys.exit(0)
