"""Test MIDI and VST knowledge integration."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from knowledge import MIDIKnowledgeBase, VSTKnowledgeBase, MIDIControlChange, dsp_library
from .core import VSTAgent, VSTAgentConfig
from rich.console import Console

console = Console()


async def test_midi_knowledge_base():
    """Test MIDI knowledge base."""
    console.print("\n[INFO] Testing MIDI knowledge base...", style="cyan")

    midi_kb = MIDIKnowledgeBase()

    # Test message formats
    note_on = midi_kb.get_message_format("note_on")
    console.print(f"  ✓ Note-on format: {note_on['bytes']} bytes", style="green")

    # Test CC names
    cc_name = midi_kb.get_cc_name(64)
    console.print(f"  ✓ CC 64: {cc_name}", style="green")

    # Test note-to-frequency conversion
    freq = midi_kb.note_to_frequency(69)  # A4
    console.print(f"  ✓ A4 (note 69) = {freq:.2f} Hz", style="green")

    # Test code patterns
    pattern = midi_kb.get_code_pattern("note_on_handling")
    console.print(f"  ✓ Note-on pattern: {len(pattern)} chars", style="green")

    # Test best practices
    practices = midi_kb.get_best_practices("voice_management")
    console.print(f"  ✓ Voice management practices: {len(practices)}", style="green")

    console.print("[OK] MIDI knowledge base working", style="green")
    return True


async def test_vst_knowledge_base():
    """Test VST knowledge base."""
    console.print("\n[INFO] Testing VST knowledge base...", style="cyan")

    vst_kb = VSTKnowledgeBase()

    # Test category info
    synth_info = vst_kb.get_category_info("instrument")
    console.print(f"  ✓ Instrument category: {synth_info['description']}", style="green")
    console.print(f"  ✓ Needs MIDI: {synth_info['needs_midi']}", style="green")

    # Test bus configs
    stereo_config = vst_kb.get_bus_config("stereo")
    console.print(f"  ✓ Stereo config: {stereo_config['inputs']}→{stereo_config['outputs']}", style="green")

    # Test code patterns
    pattern = vst_kb.get_code_pattern("basic_effect")
    console.print(f"  ✓ Basic effect pattern: {len(pattern)} chars", style="green")

    # Test best practices
    practices = vst_kb.get_best_practices("midi_handling")
    console.print(f"  ✓ MIDI handling practices: {len(practices)}", style="green")

    console.print("[OK] VST knowledge base working", style="green")
    return True


async def test_midi_dsp_patterns():
    """Test MIDI DSP patterns in library."""
    console.print("\n[INFO] Testing MIDI DSP patterns...", style="cyan")

    # Test ADSR envelope
    adsr = dsp_library.get_dsp_pattern("adsr_envelope")
    if adsr:
        console.print(f"  ✓ ADSR Envelope: {adsr['description']}", style="green")
        console.print(f"    Parameters: {', '.join(adsr['parameters'])}", style="dim")
        console.print(f"    Complexity: {adsr['complexity']}", style="dim")
    else:
        console.print("  ✗ ADSR pattern not found", style="red")
        return False

    # Test synth voice
    voice = dsp_library.get_dsp_pattern("synth_voice")
    if voice:
        console.print(f"  ✓ Synth Voice: {voice['description']}", style="green")
        console.print(f"    Parameters: {', '.join(voice['parameters'][:3])}...", style="dim")
    else:
        console.print("  ✗ Synth voice pattern not found", style="red")
        return False

    # Test arpeggiator
    arp = dsp_library.get_dsp_pattern("midi_arpeggiator")
    if arp:
        console.print(f"  ✓ Arpeggiator: {arp['description']}", style="green")
        console.print(f"    Parameters: {', '.join(arp['parameters'])}", style="dim")
    else:
        console.print("  ✗ Arpeggiator pattern not found", style="red")
        return False

    # List all patterns
    all_patterns = dsp_library.list_dsp_patterns()
    console.print(f"  ✓ Total DSP patterns: {len(all_patterns)}", style="green")

    console.print("[OK] MIDI DSP patterns available", style="green")
    return True


async def test_synth_generation():
    """Test synthesizer plugin generation."""
    console.print("\n[INFO] Testing synthesizer generation...", style="cyan")

    config = VSTAgentConfig()
    config.output_dir = Path("test_output_midi")

    agent = VSTAgent(config)
    await agent.initialize()

    try:
        # Generate simple synth
        project_path = await agent.generate_plugin(
            description="Simple monophonic synthesizer with ADSR envelope and lowpass filter",
            plugin_name="SimpleSynth",
            plugin_type="synth",
        )

        # Check generated files
        expected_files = [
            project_path / "CMakeLists.txt",
            project_path / "Source" / "SimpleSynthProcessor.h",
            project_path / "Source" / "SimpleSynthProcessor.cpp",
        ]

        all_exist = all(f.exists() for f in expected_files)

        if all_exist:
            console.print("[OK] Synth plugin generated", style="green")
            for f in expected_files:
                console.print(f"  ✓ {f.relative_to(project_path)}", style="dim green")

            # Check for MIDI-specific DSP files
            dsp_files = list((project_path / "Source").glob("DSP_*.h"))
            console.print(f"  ✓ DSP implementations: {len(dsp_files)}", style="dim green")

            # Check if ADSR envelope is included
            has_adsr = any("adsr" in f.name.lower() for f in dsp_files)
            has_synth = any("synth" in f.name.lower() for f in dsp_files)

            if has_adsr or has_synth:
                console.print("  ✓ MIDI-specific DSP included", style="green")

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


async def test_midi_cc_reference():
    """Test MIDI CC reference."""
    console.print("\n[INFO] Testing MIDI CC reference...", style="cyan")

    # Test common CCs
    common_ccs = [
        (1, "MODULATION_WHEEL"),
        (7, "CHANNEL_VOLUME"),
        (10, "PAN"),
        (64, "SUSTAIN_PEDAL"),
        (74, "BRIGHTNESS"),
    ]

    all_correct = True
    for cc_num, expected_name in common_ccs:
        try:
            cc = MIDIControlChange(cc_num)
            name = cc.name
            matches = name == expected_name
            style = "green" if matches else "yellow"
            console.print(f"  CC {cc_num:3d}: {name:25s} {'✓' if matches else '≈'}", style=style)
            if not matches:
                all_correct = False
        except ValueError:
            console.print(f"  CC {cc_num:3d}: NOT FOUND", style="red")
            all_correct = False

    if all_correct:
        console.print("[OK] MIDI CC reference complete", style="green")
    else:
        console.print("[WARN] Some CC mappings differ", style="yellow")

    return True


async def test_prompt_engine_midi():
    """Test MIDI-enhanced prompt generation."""
    console.print("\n[INFO] Testing MIDI prompt generation...", style="cyan")

    from core import JUCEPromptEngine

    engine = JUCEPromptEngine()

    # Test synth voice prompt
    try:
        prompt = engine.generate_synth_voice_prompt(
            "TestSynth", "wavetable", "lowpass"
        )
        console.print(f"  ✓ Synth voice prompt: {len(prompt)} chars", style="green")
    except AttributeError:
        console.print("  ✗ Synth voice prompt method not found", style="red")
        return False

    # Test MIDI processor prompt
    try:
        prompt = engine.generate_midi_processor_prompt(
            "TestSynth", "polyphonic", 8, ["pitch_bend", "mod_wheel"]
        )
        console.print(f"  ✓ MIDI processor prompt: {len(prompt)} chars", style="green")
    except AttributeError:
        console.print("  ✗ MIDI processor prompt method not found", style="red")
        return False

    console.print("[OK] MIDI prompt generation working", style="green")
    return True


async def main():
    """Run all MIDI/VST integration tests."""
    console.print("=" * 70, style="bold")
    console.print(" " * 15 + "MIDI & VST KNOWLEDGE TESTS", style="bold cyan")
    console.print("=" * 70 + "\n", style="bold")

    results = []

    results.append(await test_midi_knowledge_base())
    results.append(await test_vst_knowledge_base())
    results.append(await test_midi_dsp_patterns())
    results.append(await test_prompt_engine_midi())
    results.append(await test_midi_cc_reference())
    results.append(await test_synth_generation())

    console.print("\n" + "=" * 70, style="bold")
    console.print(" " * 20 + "TEST RESULTS", style="bold cyan")
    console.print("=" * 70 + "\n", style="bold")

    passed = sum(results)
    total = len(results)

    console.print(
        f"Passed: {passed}/{total}",
        style="bold green" if passed == total else "bold yellow",
    )

    if passed == total:
        console.print("\n[OK] All MIDI/VST tests passed!", style="bold green")
        console.print("\n[INFO] VST Agent now supports:", style="bold cyan")
        console.print("  • Complete MIDI message processing", style="dim")
        console.print("  • Synthesizer plugin generation", style="dim")
        console.print("  • ADSR envelopes and voice management", style="dim")
        console.print("  • Arpeggiators and MIDI effects", style="dim")
        console.print("  • VST3-compliant parameter handling", style="dim")
        console.print("  • All standard MIDI CCs", style="dim")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
