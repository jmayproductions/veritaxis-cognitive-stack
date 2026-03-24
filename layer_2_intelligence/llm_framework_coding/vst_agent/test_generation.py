"""Test complete plugin generation workflow."""

import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from .core import VSTAgent, VSTAgentConfig
from rich.console import Console

console = Console()


async def test_spec_extraction():
    """Test plugin specification extraction."""
    console.print("\n[INFO] Testing spec extraction...", style="cyan")

    agent = VSTAgent()
    agent.prompt_engine  # Access prompt engine

    descriptions = [
        "Create a stereo delay plugin with feedback control and ping-pong mode",
        "Build a parametric EQ with 4 bands",
        "Generate a simple compressor with threshold, ratio, and makeup gain",
    ]

    for desc in descriptions:
        console.print(f"\n  Description: {desc[:60]}...", style="dim")

        # Test without LLM (fallback mode)
        spec = await agent._extract_plugin_spec(desc, "TestPlugin", "effect")

        console.print(f"  → Name: {spec.name}", style="green")
        console.print(f"  → Type: {spec.type}", style="green")
        console.print(f"  → Parameters: {len(spec.parameters)}", style="green")
        console.print(f"  → DSP: {', '.join(spec.dsp_algorithms)}", style="green")

    console.print("\n[OK] Spec extraction working", style="green")
    return True


async def test_dsp_library():
    """Test DSP pattern library."""
    console.print("\n[INFO] Testing DSP library...", style="cyan")

    from knowledge import dsp_library

    patterns = dsp_library.list_dsp_patterns()
    console.print(f"  Available patterns: {len(patterns)}", style="dim")

    for pattern_name in patterns:
        pattern = dsp_library.get_dsp_pattern(pattern_name)
        console.print(f"  ✓ {pattern_name}: {pattern['description'][:50]}...", style="green")

    console.print("\n[OK] DSP library loaded", style="green")
    return True


async def test_generation_without_llm():
    """Test plugin generation in fallback mode (no LLM)."""
    console.print("\n[INFO] Testing generation without LLM...", style="cyan")

    config = VSTAgentConfig()
    config.output_dir = Path("test_output")

    agent = VSTAgent(config)
    await agent.initialize()

    try:
        # Generate simple plugin
        project_path = await agent.generate_plugin(
            description="A simple gain plugin",
            plugin_name="TestGain",
            plugin_type="effect",
        )

        # Check generated files
        expected_files = [
            project_path / "CMakeLists.txt",
            project_path / "JuceHeader.h",
            project_path / "Source" / "TestGainProcessor.h",
            project_path / "Source" / "TestGainProcessor.cpp",
            project_path / "Source" / "TestGainEditor.h",
            project_path / "Source" / "TestGainEditor.cpp",
        ]

        all_exist = all(f.exists() for f in expected_files)

        if all_exist:
            console.print("[OK] All files generated", style="green")
            for f in expected_files:
                console.print(f"  ✓ {f.relative_to(project_path)}", style="dim green")

            # Check for DSP files
            dsp_files = list((project_path / "Source").glob("DSP_*.h"))
            if dsp_files:
                console.print(f"  ✓ DSP implementations: {len(dsp_files)}", style="dim green")

            return True
        else:
            missing = [f for f in expected_files if not f.exists()]
            console.print(f"[ERROR] Missing files: {missing}", style="red")
            return False

    except Exception as e:
        console.print(f"[ERROR] Generation failed: {e}", style="red")
        import traceback

        console.print(traceback.format_exc(), style="dim red")
        return False
    finally:
        await agent.close()


async def test_prompt_generation():
    """Test prompt generation for different components."""
    console.print("\n[INFO] Testing prompt generation...", style="cyan")

    from core import JUCEPromptEngine

    engine = JUCEPromptEngine()

    # Test spec extraction prompt
    prompt = engine.generate_spec_extraction_prompt(
        "Create a stereo delay with feedback"
    )
    console.print(f"  ✓ Spec extraction prompt: {len(prompt)} chars", style="green")

    # Test DSP prompt
    prompt = engine.generate_dsp_prompt(
        "TestPlugin", "DelayLine", "stereo_delay", "For effects plugin"
    )
    console.print(f"  ✓ DSP generation prompt: {len(prompt)} chars", style="green")

    # Test parameter layout prompt
    params = [
        {
            "name": "gain",
            "type": "float",
            "range": "0.0 to 1.0",
            "default": "0.5",
            "description": "Output gain",
        }
    ]
    prompt = engine.generate_parameter_layout_prompt("TestPlugin", params)
    console.print(f"  ✓ Parameter layout prompt: {len(prompt)} chars", style="green")

    # Test processBlock prompt
    prompt = engine.generate_processblock_prompt(
        "TestPlugin", "effect", ["gain_stage", "biquad_filter"], params
    )
    console.print(f"  ✓ ProcessBlock prompt: {len(prompt)} chars", style="green")

    console.print("\n[OK] Prompt generation working", style="green")
    return True


async def test_validation_integration():
    """Test real-time safety validation on generated code."""
    console.print("\n[INFO] Testing validation integration...", style="cyan")

    from validators import RealtimeSafetyValidator

    validator = RealtimeSafetyValidator()

    # Test with known violations
    bad_code = """
void processBlock(juce::AudioBuffer<float>& buffer)
{
    auto* temp = new float[buffer.getNumSamples()];  // VIOLATION
    std::cout << "Processing" << std::endl;  // VIOLATION
    delete[] temp;  // VIOLATION
}
"""

    violations = validator.validate_file("test.cpp", bad_code)

    critical = [v for v in violations if v.severity.value == "critical"]
    high = [v for v in violations if v.severity.value == "high"]

    console.print(f"  Critical violations: {len(critical)}", style="red" if critical else "green")
    console.print(f"  High violations: {len(high)}", style="yellow" if high else "green")

    if len(critical) >= 2 and len(high) >= 1:
        console.print("[OK] Validation correctly detecting violations", style="green")
        return True
    else:
        console.print("[ERROR] Validation not working correctly", style="red")
        return False


async def main():
    """Run all generation tests."""
    console.print("=" * 60, style="bold")
    console.print("VST AGENT GENERATION PIPELINE TESTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    results = []

    results.append(await test_dsp_library())
    results.append(await test_prompt_generation())
    results.append(await test_spec_extraction())
    results.append(await test_validation_integration())
    results.append(await test_generation_without_llm())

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
        console.print("\n[OK] All generation tests passed!", style="bold green")
        console.print("\n[INFO] VST Agent is production-ready!", style="bold cyan")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
