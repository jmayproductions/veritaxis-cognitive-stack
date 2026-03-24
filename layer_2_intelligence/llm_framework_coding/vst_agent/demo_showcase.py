"""VST Agent Demo - Complete Generation Showcase."""

import asyncio
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


async def demo_simple_gain():
    """Demo 1: Simple gain plugin (trivial)."""
    from .core import VSTAgent

    console.print(Panel.fit(
        "[bold cyan]DEMO 1: Simple Gain Plugin[/bold cyan]\n"
        "Testing basic generation pipeline",
        border_style="cyan"
    ))

    agent = VSTAgent()
    await agent.initialize()

    project = await agent.generate_plugin(
        description="A simple gain control plugin",
        plugin_name="SimpleGain",
        plugin_type="effect"
    )

    console.print(f"\n✓ Generated: {project}", style="green")
    await agent.close()


async def demo_stereo_delay():
    """Demo 2: Stereo delay (moderate complexity)."""
    from core import VSTAgent

    console.print(Panel.fit(
        "[bold cyan]DEMO 2: Stereo Delay Plugin[/bold cyan]\n"
        "Testing DSP library integration",
        border_style="cyan"
    ))

    agent = VSTAgent()
    await agent.initialize()

    project = await agent.generate_plugin(
        description="Stereo delay with feedback, cross-feedback, and mix control",
        plugin_name="StereoDelay",
        plugin_type="effect"
    )

    console.print(f"\n✓ Generated: {project}", style="green")

    # Check DSP files
    dsp_files = list((project / "Source").glob("DSP_*.h"))
    console.print(f"✓ DSP implementations: {len(dsp_files)}", style="green")
    for dsp_file in dsp_files:
        console.print(f"  • {dsp_file.name}", style="dim green")

    await agent.close()


async def demo_compressor():
    """Demo 3: Compressor (advanced)."""
    from core import VSTAgent

    console.print(Panel.fit(
        "[bold cyan]DEMO 3: Dynamic Compressor[/bold cyan]\n"
        "Testing advanced DSP patterns",
        border_style="cyan"
    ))

    agent = VSTAgent()
    await agent.initialize()

    project = await agent.generate_plugin(
        description="Professional compressor with threshold, ratio, attack, release, and makeup gain",
        plugin_name="ProCompressor",
        plugin_type="effect"
    )

    console.print(f"\n✓ Generated: {project}", style="green")
    await agent.close()


async def demo_dsp_library():
    """Demo 4: Show DSP library contents."""
    from knowledge import dsp_library

    console.print(Panel.fit(
        "[bold cyan]DSP Pattern Library[/bold cyan]\n"
        "Available algorithms for instant use",
        border_style="cyan"
    ))

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Algorithm", style="cyan", width=20)
    table.add_column("Complexity", style="yellow", width=12)
    table.add_column("Description", style="green")

    patterns = dsp_library.list_dsp_patterns()
    for name in patterns:
        pattern = dsp_library.get_dsp_pattern(name)
        table.add_row(
            name,
            pattern["complexity"],
            pattern["description"][:60] + "..."
        )

    console.print(table)


async def demo_validation():
    """Demo 5: Real-time safety validation."""
    from validators import RealtimeSafetyValidator

    console.print(Panel.fit(
        "[bold cyan]Real-Time Safety Validation[/bold cyan]\n"
        "Detecting common audio thread violations",
        border_style="cyan"
    ))

    validator = RealtimeSafetyValidator()

    # Test safe code
    safe_code = """
    void processBlock(AudioBuffer<float>& buffer) {
        ScopedNoDenormals noDenormals;
        for (int i = 0; i < buffer.getNumSamples(); ++i) {
            float sample = buffer.getSample(0, i);
            buffer.setSample(0, i, sample * gain.getNextValue());
        }
    }
    """

    violations = validator.validate_file("test.cpp", safe_code)
    console.print(f"Safe code violations: {len(violations)}", style="green")

    # Test unsafe code
    unsafe_code = """
    void processBlock(AudioBuffer<float>& buffer) {
        float* temp = new float[1024];  // VIOLATION: heap allocation
        std::cout << "Processing..." << std::endl;  // VIOLATION: I/O
        mutex.lock();  // VIOLATION: blocking
        delete[] temp;  // VIOLATION: heap deallocation
    }
    """

    violations = validator.validate_file("test.cpp", unsafe_code)

    table = Table(show_header=True, header_style="bold red")
    table.add_column("Severity", style="red", width=10)
    table.add_column("Type", style="yellow", width=20)
    table.add_column("Location", style="cyan", width=15)

    for v in violations[:5]:  # Show first 5
        table.add_row(
            v.severity.value.upper(),
            v.category,
            f"Line {v.line_number}"
        )

    console.print(table)
    console.print(f"\nTotal violations detected: {len(violations)}", style="red")


async def demo_prompt_engine():
    """Demo 6: Show prompt generation."""
    from core import JUCEPromptEngine

    console.print(Panel.fit(
        "[bold cyan]Prompt Engineering System[/bold cyan]\n"
        "Specialized prompts for JUCE code generation",
        border_style="cyan"
    ))

    engine = JUCEPromptEngine()

    prompts = [
        ("Spec Extraction", engine.generate_spec_extraction_prompt("stereo delay")),
        ("DSP Generation", engine.generate_dsp_prompt("Test", "Delay", "stereo_delay", "Effects")),
        ("Parameter Layout", engine.generate_parameter_layout_prompt("Test", [])),
        ("ProcessBlock", engine.generate_processblock_prompt("Test", "effect", [], [])),
    ]

    table = Table(show_header=True, header_style="bold green")
    table.add_column("Prompt Type", style="cyan", width=20)
    table.add_column("Size", style="yellow", width=10)
    table.add_column("Preview", style="dim")

    for name, prompt in prompts:
        preview = prompt[:80].replace("\n", " ")
        table.add_row(name, f"{len(prompt)} chars", preview + "...")

    console.print(table)


async def main():
    """Run all demos."""
    console.print("\n" + "=" * 70, style="bold")
    console.print(" " * 15 + "VST AGENT GENERATION SHOWCASE", style="bold cyan")
    console.print("=" * 70 + "\n", style="bold")

    try:
        await demo_dsp_library()
        console.print("\n")

        await demo_prompt_engine()
        console.print("\n")

        await demo_validation()
        console.print("\n")

        await demo_simple_gain()
        console.print("\n")

        await demo_stereo_delay()
        console.print("\n")

        await demo_compressor()
        console.print("\n")

        console.print("=" * 70, style="bold")
        console.print("     ✓ ALL DEMOS COMPLETE", style="bold green")
        console.print("=" * 70 + "\n", style="bold")

        console.print("[INFO] Generated plugins are ready to build:", style="cyan")
        console.print("  1. Set JUCE_DIR in CMakeLists.txt", style="dim")
        console.print("  2. mkdir build && cd build", style="dim")
        console.print("  3. cmake ..", style="dim")
        console.print("  4. cmake --build .", style="dim")

    except Exception as e:
        console.print(f"\n[ERROR] Demo failed: {e}", style="red")
        import traceback
        console.print(traceback.format_exc(), style="dim red")


if __name__ == "__main__":
    asyncio.run(main())
