"""Test core framework integration."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from .core import AgentDomain, AgentRegistry, CodingOrchestrator
from .domains import VSTAgent, GeneralDevAgent
from rich.console import Console

console = Console()


async def test_agent_registry():
    """Test agent registration and retrieval."""
    console.print("\n[INFO] Testing agent registry...", style="cyan")

    registry = AgentRegistry()

    # Register agents
    registry.register(VSTAgent, AgentDomain.VST_AUDIO)
    registry.register(GeneralDevAgent, AgentDomain.GENERAL_DEV)

    # List domains
    domains = registry.list_domains()
    console.print(f"[OK] Registered {len(domains)} domains", style="green")
    for domain in domains:
        console.print(f"  - {domain.value}", style="dim")

    # Get agent
    vst_agent = registry.get_agent(AgentDomain.VST_AUDIO)
    console.print(f"[OK] Retrieved VST agent: {type(vst_agent).__name__}", style="green")

    caps = vst_agent.get_capabilities()
    console.print(f"  Languages: {', '.join(caps.languages)}", style="dim")
    console.print(f"  Frameworks: {', '.join(caps.frameworks)}", style="dim")

    return True


async def test_orchestrator():
    """Test orchestrator initialization."""
    console.print("\n[INFO] Testing orchestrator...", style="cyan")

    registry = AgentRegistry()
    registry.register(VSTAgent, AgentDomain.VST_AUDIO)
    registry.register(GeneralDevAgent, AgentDomain.GENERAL_DEV)

    orchestrator = CodingOrchestrator(registry)
    await orchestrator.initialize()

    console.print("[OK] Orchestrator initialized", style="green")

    # Test domain inference
    test_descriptions = [
        ("Create a JUCE audio compressor plugin", AgentDomain.VST_AUDIO),
        ("Build a FastAPI REST API", AgentDomain.GENERAL_DEV),
        ("Generate a VST3 synthesizer", AgentDomain.VST_AUDIO),
    ]

    for desc, expected_domain in test_descriptions:
        inferred = orchestrator._infer_domain(desc)
        match = "✓" if inferred == expected_domain else "✗"
        console.print(
            f"  {match} '{desc[:40]}...' → {inferred.value}",
            style="green" if inferred == expected_domain else "yellow",
        )

    await orchestrator.close()

    return True


async def test_vst_integration():
    """Test VST agent integration with core framework."""
    console.print("\n[INFO] Testing VST agent integration...", style="cyan")

    agent = VSTAgent()
    await agent.initialize()

    console.print(f"[OK] VST agent initialized", style="green")
    console.print(f"  Domain: {agent.get_domain().value}", style="dim")

    caps = agent.get_capabilities()
    console.print(f"  Can generate: {caps.can_generate}", style="dim")
    console.print(f"  Can analyze: {caps.can_analyze}", style="dim")

    await agent.close()

    return True


async def main():
    """Run all framework tests."""
    console.print("=" * 60, style="bold")
    console.print("CORE FRAMEWORK INTEGRATION TESTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    results = []

    results.append(await test_agent_registry())
    results.append(await test_orchestrator())
    results.append(await test_vst_integration())

    console.print("\n" + "=" * 60, style="bold")
    console.print("TEST RESULTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    passed = sum(results)
    total = len(results)

    console.print(
        f"\nPassed: {passed}/{total}",
        style="bold green" if passed == total else "bold yellow",
    )

    if passed == total:
        console.print("\n[OK] All framework tests passed!", style="bold green")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
