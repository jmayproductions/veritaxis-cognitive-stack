"""
Veritaxis MCP Server — Claude Code native integration.

Exposes the cognitive stack as callable tools within Claude Code.
Once registered, Claude can invoke these tools directly in any project.

Setup (add to Claude Code settings):
    {
      "mcpServers": {
        "veritaxis": {
          "command": "py",
          "args": ["-3.11", "/path/to/thinking_types/mcp_server.py"],
          "env": {
            "ANTHROPIC_API_KEY": "sk-ant-...",
            "VERITAXIS_DEFAULT_PROVIDER": "claude"
          }
        }
      }
    }

Available tools:
    veritaxis_run_agent         Run any of the 164 agent specs
    veritaxis_route_query       Get routing recommendations for a query
    veritaxis_list_agents       List/filter available agents
    veritaxis_thinking_card     Retrieve a thinking mode card
    veritaxis_apply_thinking    Apply a thinking mode to content via LLM
    veritaxis_run_chain         Run a sequence of agents
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Optional

# ── Path setup ───────────────────────────────────────────────────────────────
_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

# ── MCP import ───────────────────────────────────────────────────────────────
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print(
        "ERROR: mcp package not installed.\n"
        "Run: pip install mcp\n"
        "Or:  pip install veritaxis[mcp]",
        file=sys.stderr,
    )
    sys.exit(1)

# ── Stack imports ─────────────────────────────────────────────────────────────
from agent_runner import AgentRunner, resolve_model, _MODEL_TABLE
from layer_3_agents.registry import AgentRegistry

# ── Config from environment ──────────────────────────────────────────────────
_DEFAULT_PROVIDER = os.environ.get("VERITAXIS_DEFAULT_PROVIDER", "claude")
_DEFAULT_TIER = os.environ.get("VERITAXIS_DEFAULT_TIER", "standard")
_OLLAMA_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

# Lazy-loaded singletons
_registry: Optional[AgentRegistry] = None
_runners: dict[str, AgentRunner] = {}


def _get_registry() -> AgentRegistry:
    global _registry
    if _registry is None:
        _registry = AgentRegistry()
        _registry.load()
    return _registry


def _get_runner(provider: str) -> AgentRunner:
    if provider not in _runners:
        _runners[provider] = AgentRunner(
            provider=provider,
            ollama_url=_OLLAMA_URL,
        )
    return _runners[provider]


# ── MCP Server ───────────────────────────────────────────────────────────────
mcp = FastMCP(
    name="veritaxis",
    instructions=(
        "Veritaxis Cognitive Stack — 164 agent specs, 32 thinking paradigms. "
        "Use veritaxis_route_query to get agent recommendations, then "
        "veritaxis_run_agent or veritaxis_run_chain to execute them. "
        "Use veritaxis_thinking_card to load a thinking mode behavioral spec."
    ),
)


@mcp.tool()
def veritaxis_run_agent(
    agent_id: str,
    input_data: str,
    provider: str = _DEFAULT_PROVIDER,
    tier: Optional[str] = None,
    dry_run: bool = False,
) -> dict:
    """
    Run a single Veritaxis agent against a live LLM.

    Args:
        agent_id:   Agent ID from the registry (e.g. "critical_reasoning",
                    "capability_router", "confidence_calibration").
                    Use veritaxis_list_agents to discover valid IDs.
        input_data: Input text or JSON string to pass to the agent.
        provider:   LLM provider — "claude" | "gpt" | "ollama".
                    Defaults to VERITAXIS_DEFAULT_PROVIDER env var.
        tier:       Model tier — "lightweight" | "fast" | "standard" | "premium" | "reasoning".
                    If omitted, uses the tier defined in the agent spec (usually "standard").
        dry_run:    If True, returns the prompt that would be sent without calling the LLM.
                    Useful for inspecting agent behavior before spending tokens.

    Returns:
        Dict with: agent_id, agent_name, output, confidence, model, tier,
                   duration_ms, tokens_used, error (if any).
    """
    runner = _get_runner(provider)
    if tier:
        runner.tier_override = tier
    result = runner.run(agent_id, input_data, dry_run=dry_run)
    return result.to_dict()


@mcp.tool()
def veritaxis_run_chain(
    agent_ids: str,
    input_data: str,
    provider: str = _DEFAULT_PROVIDER,
    tier: Optional[str] = None,
    dry_run: bool = False,
) -> list:
    """
    Run a sequence of agents, chaining output → input between each step.

    Args:
        agent_ids:  Comma-separated list of agent IDs in execution order.
                    Example: "capability_router,critical_reasoning,confidence_calibration"
        input_data: Input to the first agent. Each subsequent agent receives
                    the previous agent's output as its input.
        provider:   LLM provider — "claude" | "gpt" | "ollama".
        tier:       Model tier override (applied to all agents in chain).
        dry_run:    If True, builds prompts without calling the LLM.

    Returns:
        List of result dicts, one per agent in the chain.
    """
    ids = [a.strip() for a in agent_ids.split(",") if a.strip()]
    runner = _get_runner(provider)
    if tier:
        runner.tier_override = tier
    results = runner.run_chain(ids, input_data, dry_run=dry_run)
    return [r.to_dict() for r in results]


@mcp.tool()
def veritaxis_route_query(
    query: str,
    required_capabilities: str = "",
    domain: str = "",
) -> dict:
    """
    Get routing recommendations — which agents to use for a given query.

    Analyzes the query and returns a ranked list of agents with their
    capability scores and suggested execution order.

    Args:
        query:                 The user's query or task description.
        required_capabilities: Comma-separated capability tags that must match
                               (e.g. "evidence_evaluation,fallacy_detection").
        domain:                Domain filter (e.g. "analysis", "decision", "geopolitics").

    Returns:
        Dict with: recommended_agents (ranked list), suggested_chain,
                   thinking_modes (which STACK.md modes apply), routing_rationale.
    """
    registry = _get_registry()

    required_caps = [c.strip() for c in required_capabilities.split(",") if c.strip()]
    optional_caps: list[str] = []

    # Keyword-based routing heuristic
    q_lower = query.lower()
    if any(w in q_lower for w in ["claim", "evidence", "true", "fact", "verify"]):
        optional_caps.extend(["evidence_evaluation", "critical_reasoning"])
    if any(w in q_lower for w in ["why", "cause", "because", "explain"]):
        optional_caps.extend(["abductive_reasoning", "causal_reasoning"])
    if any(w in q_lower for w in ["strategy", "plan", "decision", "choose"]):
        optional_caps.extend(["decision_theory", "systems_analysis"])
    if any(w in q_lower for w in ["geopolit", "country", "nation", "conflict", "war"]):
        optional_caps.extend(["geopolitical_analysis"])
    if any(w in q_lower for w in ["psychology", "behavior", "bias", "cognitive"]):
        optional_caps.extend(["cognitive_bias_detection"])
    if any(w in q_lower for w in ["probability", "likely", "chance", "uncertain"]):
        optional_caps.extend(["bayesian_reasoning", "confidence_calibration"])

    matches = registry.route(
        required_caps=required_caps,
        optional_caps=optional_caps,
        domain=domain or None,
    )

    agents_list = [
        {
            "rank": i + 1,
            "id": a.id,
            "name": a.name,
            "category": a.category,
            "capabilities": a.capability_tags[:4],
        }
        for i, a in enumerate(matches[:8])
    ]

    # Suggest a sensible default chain
    suggested_chain = []
    if any(a["id"] == "capability_router" for a in agents_list):
        suggested_chain.append("capability_router")
    if any(a["category"] == "analysis" for a in agents_list):
        analysis_agent = next(a["id"] for a in agents_list if a["category"] == "analysis")
        suggested_chain.append(analysis_agent)
    if any(a["id"] == "confidence_calibration" for a in agents_list):
        suggested_chain.append("confidence_calibration")
    if not suggested_chain and agents_list:
        suggested_chain = [agents_list[0]["id"]]

    # Suggest thinking modes
    thinking_modes = []
    if any(w in q_lower for w in ["claim", "evidence", "fact"]):
        thinking_modes.append("critical + bayesian")
    if any(w in q_lower for w in ["strategy", "system", "complex"]):
        thinking_modes.append("systems + temporal")
    if any(w in q_lower for w in ["decide", "choice", "option"]):
        thinking_modes.append("dialectical + adversarial")
    if not thinking_modes:
        thinking_modes.append("critical + bayesian + systems (default)")

    return {
        "query_summary": query[:100],
        "recommended_agents": agents_list,
        "suggested_chain": ",".join(suggested_chain),
        "thinking_modes": thinking_modes,
        "routing_rationale": (
            f"Matched {len(matches)} agents. "
            f"Required caps: {required_caps or 'none'}. "
            f"Optional caps derived from query: {optional_caps[:4]}."
        ),
    }


@mcp.tool()
def veritaxis_list_agents(
    category: str = "",
    capability: str = "",
    limit: int = 20,
) -> list:
    """
    List available agents, optionally filtered by category or capability.

    Args:
        category:   Filter by agent category (e.g. "analysis", "decision",
                    "memory", "reasoning", "security", "orchestration").
                    Leave empty to list all categories.
        capability: Filter by capability tag substring
                    (e.g. "evidence", "bayesian", "forensic").
        limit:      Maximum number of agents to return (default 20, max 164).

    Returns:
        List of agent dicts with id, name, category, capabilities.
    """
    registry = _get_registry()
    agents = registry.list_active()

    if category:
        agents = [a for a in agents if a.category.lower() == category.lower()]
    if capability:
        agents = [
            a for a in agents
            if any(capability.lower() in cap.lower() for cap in a.capability_tags)
        ]

    agents = agents[:limit]

    return [
        {
            "id": a.id,
            "name": a.name,
            "category": a.category,
            "capabilities": a.capability_tags[:4],
            "status": a.status,
        }
        for a in sorted(agents, key=lambda x: (x.category, x.id))
    ]


@mcp.tool()
def veritaxis_thinking_card(mode: str) -> dict:
    """
    Retrieve the full content of a thinking mode card.

    Loads the behavioral specification for a thinking mode, which can be
    included in context to activate that mode's reasoning behavior.

    Args:
        mode: Thinking mode name. One of:
              critical, bayesian, adversarial, systems, dialectical,
              lateral, abductive, analogical, recursive, counterfactual,
              temporal, forensic, ethical

    Returns:
        Dict with: mode, content (full markdown), activate_when, hard_limits.
    """
    cards_dir = _HERE / "thinking_cards"
    card_path = cards_dir / f"{mode.lower()}.md"

    if not card_path.exists():
        available = [p.stem for p in cards_dir.glob("*.md")]
        return {
            "error": f"Thinking mode '{mode}' not found.",
            "available_modes": sorted(available),
        }

    content = card_path.read_text(encoding="utf-8")

    # Extract "Activate When" section
    activate_when = ""
    hard_limits = ""
    lines = content.split("\n")
    in_activate = False
    in_limits = False
    activate_lines = []
    limit_lines = []

    for line in lines:
        if line.strip() == "## Activate When":
            in_activate = True
            in_limits = False
            continue
        if line.strip() == "## Hard Limits":
            in_limits = True
            in_activate = False
            continue
        if line.startswith("## ") and in_activate:
            in_activate = False
        if line.startswith("## ") and in_limits:
            in_limits = False

        if in_activate:
            activate_lines.append(line)
        if in_limits:
            limit_lines.append(line)

    activate_when = "\n".join(activate_lines).strip()
    hard_limits = "\n".join(limit_lines).strip()

    return {
        "mode": mode,
        "content": content,
        "activate_when": activate_when,
        "hard_limits": hard_limits,
        "card_path": str(card_path),
    }


@mcp.tool()
def veritaxis_apply_thinking(
    mode: str,
    content: str,
    provider: str = _DEFAULT_PROVIDER,
    tier: str = "standard",
) -> dict:
    """
    Apply a thinking mode to content by invoking the matching reasoning agent.

    Looks up the agent that corresponds to the requested thinking mode and
    runs it against the provided content. This is the bridge between the
    MD-native thinking cards and live LLM execution.

    Args:
        mode:     Thinking mode to apply. Maps to a reasoning agent:
                  "critical" → critical_reasoning
                  "bayesian" → bayesian_reasoning
                  "adversarial" → adversarial_reasoning
                  "abductive" → abductive_reasoning
                  "dialectical" → dialectical_reasoning
                  "analogical" → analogical_reasoning
                  "counterfactual" → counterfactual_reasoning
                  "forensic" → forensic_reasoning
                  "systems" → systems_analysis (fallback: critical_reasoning)
        content:  The text, claim, or question to apply the thinking mode to.
        provider: LLM provider — "claude" | "gpt" | "ollama".
        tier:     Model tier for this call.

    Returns:
        Dict with: mode, agent_used, output, confidence, model, duration_ms.
    """
    # Mode → agent ID mapping
    MODE_TO_AGENT = {
        "critical":       "critical_reasoning",
        "bayesian":       "bayesian_reasoning",
        "adversarial":    "adversarial_reasoning",
        "abductive":      "abductive_reasoning",
        "dialectical":    "dialectical_reasoning",
        "analogical":     "analogical_reasoning",
        "counterfactual": "counterfactual_reasoning",
        "forensic":       "forensic_reasoning",
        "temporal":       "temporal_reasoning",
        "ethical":        "ethical_reasoning",
        "lateral":        "lateral_thinking",
        "recursive":      "recursive_reasoning",
        "systems":        "systems_analysis",
    }

    agent_id = MODE_TO_AGENT.get(mode.lower())
    if not agent_id:
        return {
            "error": f"Unknown thinking mode '{mode}'.",
            "available_modes": sorted(MODE_TO_AGENT.keys()),
        }

    registry = _get_registry()
    # Fall back to critical_reasoning if the exact agent isn't in registry
    if not registry.get(agent_id):
        fallback = "critical_reasoning"
        agent_id = fallback

    runner = _get_runner(provider)
    runner.tier_override = tier
    result = runner.run(agent_id, content)

    return {
        "mode": mode,
        "agent_used": agent_id,
        **result.to_dict(),
    }


@mcp.tool()
def veritaxis_stack_status() -> dict:
    """
    Return a summary of the loaded cognitive stack.

    Useful for verifying the MCP server is connected and functional.
    Returns agent counts, thinking card inventory, and configuration.

    Returns:
        Dict with: agent_count, agent_categories, thinking_cards,
                   default_provider, default_tier, stack_version.
    """
    registry = _get_registry()
    agents = registry.list_active()

    # Count by category
    categories: dict[str, int] = {}
    for a in agents:
        categories[a.category] = categories.get(a.category, 0) + 1

    # List thinking cards
    cards_dir = _HERE / "thinking_cards"
    thinking_cards = sorted(p.stem for p in cards_dir.glob("*.md"))

    return {
        "stack_version": "2.0.0",
        "agent_count": len(agents),
        "agent_categories": dict(sorted(categories.items(), key=lambda x: -x[1])),
        "thinking_cards": thinking_cards,
        "thinking_card_count": len(thinking_cards),
        "default_provider": _DEFAULT_PROVIDER,
        "default_tier": _DEFAULT_TIER,
        "available_tiers": list(_MODEL_TABLE.keys()),
        "status": "operational",
    }


# ── Entry point ──────────────────────────────────────────────────────────────

def main():
    mcp.run()


if __name__ == "__main__":
    main()
