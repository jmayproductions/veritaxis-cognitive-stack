"""
AgentRunner — Execute any agent spec against a live LLM.

Takes an agent ID, loads the spec from the registry, builds a structured prompt
from the spec body, calls the configured LLM, and returns a typed result.

Usage (Python):
    from agent_runner import AgentRunner

    runner = AgentRunner(provider="claude")          # or "gpt", "ollama"
    result = runner.run("critical_reasoning", {"claims": [{"text": "..."}]})
    print(result.output)
    print(result.confidence)

Usage (CLI):
    py -3.11 agent_runner.py --agent critical_reasoning --input "Evaluate: X causes Y" --provider claude
    py -3.11 agent_runner.py --agent capability_router --input "I need to analyze geopolitical risk" --provider ollama
    py -3.11 agent_runner.py --agent critical_reasoning --input "..." --tier fast --dry-run
"""

from __future__ import annotations

import json
import os
import sys
import time
import argparse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

# ── Path setup ──────────────────────────────────────────────────────────────
_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

from layer_3_agents.registry import AgentRegistry, AgentSpec


# ── Result type ─────────────────────────────────────────────────────────────

@dataclass
class RunResult:
    agent_id: str
    agent_name: str
    provider: str
    model: str
    tier: str
    input_summary: str
    output: str
    confidence: Optional[float] = None     # parsed from output if present
    duration_ms: float = 0.0
    tokens_used: int = 0
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.error is None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "agent_name": self.agent_name,
            "provider": self.provider,
            "model": self.model,
            "tier": self.tier,
            "output": self.output,
            "confidence": self.confidence,
            "duration_ms": round(self.duration_ms, 1),
            "tokens_used": self.tokens_used,
            "error": self.error,
        }


# ── Model routing ────────────────────────────────────────────────────────────

# Inline model table — mirrors model_routing.yaml without requiring yaml dep.
# Keys: tier → provider → {model, max_tokens, temperature}
_MODEL_TABLE: Dict[str, Dict[str, Dict[str, Any]]] = {
    "lightweight": {
        "claude":  {"model": "claude-haiku-4-5-20251001", "max_tokens": 200,  "temperature": 0.2},
        "gpt":     {"model": "gpt-4o-mini",               "max_tokens": 200,  "temperature": 0.2},
        "ollama":  {"model": "tinyllama:1b",               "max_tokens": 200,  "temperature": 0.2},
    },
    "fast": {
        "claude":  {"model": "claude-haiku-4-5-20251001",     "max_tokens": 500,  "temperature": 0.3},
        "gpt":     {"model": "gpt-4o-mini",               "max_tokens": 500,  "temperature": 0.3},
        "ollama":  {"model": "qwen2.5:7b",                "max_tokens": 500,  "temperature": 0.3},
    },
    "standard": {
        "claude":  {"model": "claude-sonnet-4-6",         "max_tokens": 2048, "temperature": 0.5},
        "gpt":     {"model": "gpt-4o",                    "max_tokens": 2048, "temperature": 0.5},
        "ollama":  {"model": "qwen2.5:14b",               "max_tokens": 2048, "temperature": 0.5},
    },
    "premium": {
        "claude":  {"model": "claude-opus-4-6",           "max_tokens": 4096, "temperature": 0.7},
        "gpt":     {"model": "gpt-4-turbo",               "max_tokens": 4096, "temperature": 0.7},
        "ollama":  {"model": "mistral-large:123b",        "max_tokens": 4096, "temperature": 0.7},
    },
    "reasoning": {
        "claude":  {"model": "claude-opus-4-6",           "max_tokens": 4096, "temperature": 0.7},
        "gpt":     {"model": "gpt-4-turbo",               "max_tokens": 4096, "temperature": 0.7},
        "ollama":  {"model": "mistral-large:123b",        "max_tokens": 4096, "temperature": 0.7},
    },
}

_DEFAULT_TIER = "standard"
_VALID_PROVIDERS = {"claude", "gpt", "ollama"}


def resolve_model(tier: str, provider: str) -> Dict[str, Any]:
    """Return {model, max_tokens, temperature} for a tier+provider pair."""
    tier = tier or _DEFAULT_TIER
    if tier not in _MODEL_TABLE:
        tier = _DEFAULT_TIER
    provider_map = _MODEL_TABLE[tier]
    if provider not in provider_map:
        raise ValueError(f"Unknown provider '{provider}'. Choose from: {list(_MODEL_TABLE[tier].keys())}")
    return provider_map[provider]


# ── Prompt builder ───────────────────────────────────────────────────────────

def build_system_prompt(spec: AgentSpec) -> str:
    """
    Construct the system prompt from the agent spec's Markdown body.

    The body contains the agent's role, process, and output format.
    We prepend a lightweight framing header.
    """
    header = (
        f"You are {spec.name}, a specialized AI agent.\n\n"
        f"Capability tags: {', '.join(spec.capability_tags)}\n\n"
        "Follow the process and output format described below exactly.\n"
        "---\n\n"
    )
    return header + spec.body.strip()


def build_user_message(input_data: Any) -> str:
    """Serialize input_data to a user message string."""
    if isinstance(input_data, str):
        return input_data
    if isinstance(input_data, dict):
        return json.dumps(input_data, indent=2)
    return str(input_data)


# ── Provider backends ────────────────────────────────────────────────────────

def _call_claude(system: str, user: str, model_cfg: Dict[str, Any]) -> tuple[str, int]:
    """Call Anthropic Claude API. Returns (response_text, tokens_used)."""
    try:
        import anthropic
    except ImportError:
        raise RuntimeError(
            "anthropic package not installed. Run: pip install anthropic"
        )

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY environment variable not set.")

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model=model_cfg["model"],
        max_tokens=model_cfg["max_tokens"],
        temperature=model_cfg["temperature"],
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    text = response.content[0].text
    tokens = response.usage.input_tokens + response.usage.output_tokens
    return text, tokens


def _call_gpt(system: str, user: str, model_cfg: Dict[str, Any]) -> tuple[str, int]:
    """Call OpenAI API. Returns (response_text, tokens_used)."""
    try:
        import openai
    except ImportError:
        raise RuntimeError(
            "openai package not installed. Run: pip install openai"
        )

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable not set.")

    client = openai.OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model_cfg["model"],
        max_tokens=model_cfg["max_tokens"],
        temperature=model_cfg["temperature"],
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    text = response.choices[0].message.content
    tokens = response.usage.total_tokens
    return text, tokens


def _call_ollama(system: str, user: str, model_cfg: Dict[str, Any],
                 base_url: str = "http://localhost:11434") -> tuple[str, int]:
    """Call local Ollama instance. Returns (response_text, tokens_used)."""
    try:
        import requests
    except ImportError:
        raise RuntimeError(
            "requests package not installed. Run: pip install requests"
        )

    payload = {
        "model": model_cfg["model"],
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "options": {
            "temperature": model_cfg["temperature"],
            "num_predict": model_cfg["max_tokens"],
        },
        "stream": False,
    }

    resp = requests.post(f"{base_url}/api/chat", json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    text = data["message"]["content"]
    tokens = data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
    return text, tokens


# ── Confidence parser ────────────────────────────────────────────────────────

def _parse_confidence(text: str) -> Optional[float]:
    """
    Attempt to extract a confidence percentage from LLM output.
    Looks for patterns like 'confidence: 72%', 'Confidence: 0.72', etc.
    Returns float 0-1 or None if not found.
    """
    import re
    # Match "confidence: 72%" or "confidence: 0.72" or "Confidence: HIGH (80%)"
    patterns = [
        r'confidence[:\s]+(\d+\.?\d*)\s*%',
        r'confidence[:\s]+(0\.\d+)',
        r'(\d+)\s*%\s*confidence',
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            val = float(match.group(1))
            if val > 1.0:
                val = val / 100.0
            return round(min(max(val, 0.0), 1.0), 3)
    return None


# ── Main runner ──────────────────────────────────────────────────────────────

class AgentRunner:
    """
    Execute agent specs against live LLMs.

    Args:
        provider: "claude" | "gpt" | "ollama"
        tier_override: Override the agent spec's model tier (optional)
        ollama_url: Ollama base URL (default: http://localhost:11434)
        registry_path: Path to layer_3_agents/ dir (default: auto-detected)
    """

    def __init__(
        self,
        provider: str = "claude",
        tier_override: Optional[str] = None,
        ollama_url: str = "http://localhost:11434",
        registry_path: Optional[Path] = None,
    ):
        if provider not in _VALID_PROVIDERS:
            raise ValueError(f"provider must be one of {_VALID_PROVIDERS}")
        self.provider = provider
        self.tier_override = tier_override
        self.ollama_url = ollama_url

        self._registry = AgentRegistry(
            agents_dir=registry_path or (_HERE / "layer_3_agents")
        )
        self._registry.load()

    def _get_tier(self, spec: AgentSpec) -> str:
        if self.tier_override:
            return self.tier_override
        # Read from spec frontmatter model field
        model_field = spec.raw_meta.get("model", None)
        if model_field and model_field in _MODEL_TABLE:
            return model_field
        return _DEFAULT_TIER

    def run(
        self,
        agent_id: str,
        input_data: Any,
        dry_run: bool = False,
    ) -> RunResult:
        """
        Run a single agent against the LLM.

        Args:
            agent_id: Agent ID as in registry (e.g. "critical_reasoning")
            input_data: str, dict, or any JSON-serializable value
            dry_run: If True, build and print the prompt but do not call the LLM

        Returns:
            RunResult with output, confidence, timing, token count
        """
        spec = self._registry.get(agent_id)
        if spec is None:
            return RunResult(
                agent_id=agent_id,
                agent_name=agent_id,
                provider=self.provider,
                model="",
                tier="",
                input_summary="",
                output="",
                error=f"Agent '{agent_id}' not found in registry. "
                      f"Run registry.list_active() to see available agents.",
            )

        tier = self._get_tier(spec)
        model_cfg = resolve_model(tier, self.provider)
        system_prompt = build_system_prompt(spec)
        user_message = build_user_message(input_data)
        input_summary = user_message[:120] + "..." if len(user_message) > 120 else user_message

        if dry_run:
            print("=" * 60)
            print(f"DRY RUN: {spec.name} ({agent_id})")
            print(f"Provider: {self.provider} | Tier: {tier} | Model: {model_cfg['model']}")
            print("-" * 60)
            print("SYSTEM PROMPT (first 500 chars):")
            print(system_prompt[:500])
            print("...")
            print("-" * 60)
            print("USER MESSAGE:")
            print(user_message[:300])
            print("=" * 60)
            return RunResult(
                agent_id=agent_id,
                agent_name=spec.name,
                provider=self.provider,
                model=model_cfg["model"],
                tier=tier,
                input_summary=input_summary,
                output="[dry-run — no LLM call made]",
                metadata={"dry_run": True},
            )

        t0 = time.time()
        try:
            if self.provider == "claude":
                output, tokens = _call_claude(system_prompt, user_message, model_cfg)
            elif self.provider == "gpt":
                output, tokens = _call_gpt(system_prompt, user_message, model_cfg)
            elif self.provider == "ollama":
                output, tokens = _call_ollama(system_prompt, user_message, model_cfg, self.ollama_url)
            else:
                raise ValueError(f"Unknown provider: {self.provider}")

        except Exception as exc:
            return RunResult(
                agent_id=agent_id,
                agent_name=spec.name,
                provider=self.provider,
                model=model_cfg["model"],
                tier=tier,
                input_summary=input_summary,
                output="",
                duration_ms=(time.time() - t0) * 1000,
                error=str(exc),
            )

        duration_ms = (time.time() - t0) * 1000
        confidence = _parse_confidence(output)

        return RunResult(
            agent_id=agent_id,
            agent_name=spec.name,
            provider=self.provider,
            model=model_cfg["model"],
            tier=tier,
            input_summary=input_summary,
            output=output,
            confidence=confidence,
            duration_ms=duration_ms,
            tokens_used=tokens,
            metadata={"capability_tags": spec.capability_tags},
        )

    def run_chain(
        self,
        agent_ids: List[str],
        initial_input: Any,
        pass_output_as_input: bool = True,
        dry_run: bool = False,
    ) -> List[RunResult]:
        """
        Run a sequence of agents, optionally chaining output → input.

        Args:
            agent_ids: Ordered list of agent IDs to run
            initial_input: First agent's input
            pass_output_as_input: If True, each agent's output becomes the next agent's input
            dry_run: Skip LLM calls

        Returns:
            List of RunResult, one per agent
        """
        results = []
        current_input = initial_input

        for agent_id in agent_ids:
            result = self.run(agent_id, current_input, dry_run=dry_run)
            results.append(result)

            if not result.ok:
                print(f"[chain] ERROR at {agent_id}: {result.error}")
                break

            if pass_output_as_input and result.output:
                current_input = result.output

        return results


# ── CLI ──────────────────────────────────────────────────────────────────────

def _cli():
    parser = argparse.ArgumentParser(
        description="Run a Veritaxis agent against a live LLM.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  py -3.11 agent_runner.py --agent critical_reasoning --input "Is X true?" --provider claude
  py -3.11 agent_runner.py --agent capability_router --input "Analyze geopolitical risk" --provider gpt
  py -3.11 agent_runner.py --agent critical_reasoning --input "test" --dry-run
  py -3.11 agent_runner.py --list
  py -3.11 agent_runner.py --chain capability_router,critical_reasoning --input "..." --provider ollama
        """,
    )
    parser.add_argument("--agent", "-a", help="Agent ID to run")
    parser.add_argument("--chain", help="Comma-separated list of agent IDs to run in sequence")
    parser.add_argument("--input", "-i", help="Input text or JSON string")
    parser.add_argument("--input-file", help="Path to JSON file to use as input")
    parser.add_argument("--provider", "-p", default="claude",
                        choices=["claude", "gpt", "ollama"],
                        help="LLM provider (default: claude)")
    parser.add_argument("--tier", "-t",
                        choices=list(_MODEL_TABLE.keys()),
                        help="Override model tier (default: from agent spec or 'standard')")
    parser.add_argument("--ollama-url", default="http://localhost:11434",
                        help="Ollama base URL (default: http://localhost:11434)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print prompt without calling the LLM")
    parser.add_argument("--json", action="store_true",
                        help="Output result as JSON")
    parser.add_argument("--list", action="store_true",
                        help="List all available agent IDs and exit")

    args = parser.parse_args()

    runner = AgentRunner(
        provider=args.provider,
        tier_override=args.tier,
        ollama_url=args.ollama_url,
    )

    if args.list:
        agents = runner._registry.list_active()
        print(f"\n{len(agents)} active agents:\n")
        for a in sorted(agents, key=lambda x: (x.category, x.id)):
            print(f"  {a.id:<40} [{a.category}] — {', '.join(a.capability_tags[:2])}")
        return

    # Build input
    if args.input_file:
        with open(args.input_file) as f:
            input_data = json.load(f)
    elif args.input:
        try:
            input_data = json.loads(args.input)
        except json.JSONDecodeError:
            input_data = args.input
    else:
        print("Error: --input or --input-file required (or --list to see agents)")
        parser.print_help()
        sys.exit(1)

    # Run
    if args.chain:
        agent_ids = [a.strip() for a in args.chain.split(",")]
        results = runner.run_chain(agent_ids, input_data, dry_run=args.dry_run)
        for result in results:
            _print_result(result, as_json=args.json)
    elif args.agent:
        result = runner.run(args.agent, input_data, dry_run=args.dry_run)
        _print_result(result, as_json=args.json)
    else:
        print("Error: --agent or --chain required")
        parser.print_help()
        sys.exit(1)


def _print_result(result: RunResult, as_json: bool = False) -> None:
    if as_json:
        print(json.dumps(result.to_dict(), indent=2))
        return

    status = "OK" if result.ok else "ERROR"
    print("\n" + "=" * 60)
    print(f"Agent:    {result.agent_name} ({result.agent_id})")
    print(f"Status:   {status}")
    print(f"Provider: {result.provider} / {result.model} [{result.tier}]")
    print(f"Timing:   {result.duration_ms:.0f}ms | Tokens: {result.tokens_used}")
    if result.confidence is not None:
        print(f"Confidence: {result.confidence:.1%}")
    print("-" * 60)
    if result.error:
        print(f"ERROR: {result.error}")
    else:
        print(result.output)
    print("=" * 60 + "\n")


if __name__ == "__main__":
    _cli()
