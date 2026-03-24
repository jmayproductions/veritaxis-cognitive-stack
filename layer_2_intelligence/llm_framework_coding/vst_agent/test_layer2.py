"""Test script for core VST Agent functionality."""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from .core import VSTAgent, VSTAgentConfig
from rich.console import Console

console = Console()


async def test_agent_initialization():
    """Test basic agent initialization."""
    console.print("\n[INFO] Testing agent initialization...", style="bold cyan")

    try:
        config = VSTAgentConfig()
        agent = VSTAgent(config)

        console.print("[OK] Agent created successfully", style="green")
        console.print(f"  - LLM Provider: {config.llm.provider}", style="dim")
        console.print(f"  - Model: {config.llm.model}", style="dim")
        console.print(f"  - Output Dir: {config.output_dir}", style="dim")

        return True

    except Exception as e:
        console.print(f"[ERROR] Agent initialization failed: {e}", style="red")
        return False


async def test_config_serialization():
    """Test configuration save/load."""
    console.print("\n[INFO] Testing config serialization...", style="bold cyan")

    try:
        config = VSTAgentConfig()
        test_path = Path("test_config.yaml")

        # Save
        config.to_yaml(test_path)
        console.print("[OK] Config saved", style="green")

        # Load
        loaded_config = VSTAgentConfig.from_yaml(test_path)
        console.print("[OK] Config loaded", style="green")

        # Verify
        assert loaded_config.llm.provider == config.llm.provider
        assert loaded_config.llm.model == config.llm.model

        # Cleanup
        test_path.unlink()

        console.print("[OK] Config serialization test passed", style="green")
        return True

    except Exception as e:
        console.print(f"[ERROR] Config test failed: {e}", style="red")
        return False


async def main():
    """Run all tests."""
    console.print("=" * 60, style="bold")
    console.print("VST AGENT - LAYER 2 TEST SUITE", style="bold cyan")
    console.print("=" * 60, style="bold")

    results = []

    results.append(await test_agent_initialization())
    results.append(await test_config_serialization())

    console.print("\n" + "=" * 60, style="bold")
    console.print("TEST RESULTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    passed = sum(results)
    total = len(results)

    console.print(f"\nPassed: {passed}/{total}", style="bold green" if passed == total else "bold yellow")

    if passed == total:
        console.print("\n[OK] All tests passed!", style="bold green")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
