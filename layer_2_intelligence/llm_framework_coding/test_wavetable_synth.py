"""Test wavetable synthesizer generation."""

import sys
import asyncio
from pathlib import Path

# Add vst_agent to path
sys.path.insert(0, str(Path(__file__).parent / "vst_agent"))

from core.agent import VSTAgent
from rich.console import Console

console = Console()


async def test_wavetable_synth():
    """Test generation of wavetable synthesizer."""
    console.print("\n[bold cyan]Testing Wavetable Synthesizer Generation[/bold cyan]")
    console.print("=" * 60)
    
    # Initialize agent
    agent = VSTAgent()
    await agent.initialize()
    
    # Verify synthesizer knowledge base loaded
    console.print("\n[INFO] Checking synthesizer knowledge base...")
    if agent.synth_kb is None:
        console.print("[ERROR] Synthesizer KB not loaded!", style="red")
        return False
    
    synth_features = agent.synth_kb.get_synth_features("wavetable")
    console.print(f"[OK] Wavetable features: {len(synth_features)} items", style="green")
    
    # Check for wavetable DSP patterns
    from knowledge import dsp_library
    
    console.print("\n[INFO] Checking DSP library...")
    patterns = dsp_library.list_dsp_patterns()
    
    required_patterns = [
        "wavetable_oscillator",
        "modulation_matrix",
        "unison_voices",
        "chorus",
        "phaser",
        "distortion",
        "reverb"
    ]
    
    missing = []
    for pattern in required_patterns:
        if pattern in patterns:
            console.print(f"  ✓ {pattern}", style="green")
        else:
            console.print(f"  ✗ {pattern}", style="red")
            missing.append(pattern)
    
    if missing:
        console.print(f"\n[ERROR] Missing DSP patterns: {missing}", style="red")
        return False
    
    # Test prompt generation
    console.print("\n[INFO] Testing wavetable synth prompt generation...")
    from core.prompt_engine import JUCEPromptEngine
    
    engine = JUCEPromptEngine()
    prompt = engine.generate_wavetable_synth_prompt(
        "WaveShaper",
        num_wavetables=2,
        has_modulation=True
    )
    
    if "wavetable_oscillator" in prompt and "modulation_matrix" in prompt:
        console.print("[OK] Prompt includes required DSP patterns", style="green")
    else:
        console.print("[ERROR] Prompt missing DSP patterns", style="red")
        return False
    
    if "256 frames" in prompt and "2048 samples" in prompt:
        console.print("[OK] Prompt includes wavetable specs", style="green")
    else:
        console.print("[ERROR] Prompt missing wavetable specs", style="red")
        return False
    
    console.print("\n[bold green]✓ All wavetable synth checks passed![/bold green]")
    console.print("[INFO] Skipping full plugin generation (requires API key)")
    
    return True


def test_dsp_patterns():
    """Test individual DSP pattern retrieval."""
    console.print("\n[bold cyan]Testing DSP Pattern Retrieval[/bold cyan]")
    console.print("=" * 60)
    
    from knowledge import dsp_library
    
    # Test wavetable oscillator
    pattern = dsp_library.get_dsp_pattern("wavetable_oscillator")
    if pattern:
        console.print("\n[OK] wavetable_oscillator pattern:", style="green")
        console.print(f"  Description: {pattern['description']}")
        console.print(f"  Parameters: {pattern['parameters']}")
        console.print(f"  Complexity: {pattern['complexity']}")
        console.print(f"  Code length: {len(pattern['code'])} chars")
        
        # Check for key methods
        if "setPosition" in pattern['code'] and "processSample" in pattern['code']:
            console.print("  ✓ Contains required methods", style="green")
        else:
            console.print("  ✗ Missing required methods", style="red")
    else:
        console.print("[ERROR] wavetable_oscillator pattern not found!", style="red")
        return False
    
    # Test modulation matrix
    pattern = dsp_library.get_dsp_pattern("modulation_matrix")
    if pattern:
        console.print("\n[OK] modulation_matrix pattern:", style="green")
        console.print(f"  Description: {pattern['description']}")
        console.print(f"  Code length: {len(pattern['code'])} chars")
        
        if "MAX_SLOTS" in pattern['code'] and "getModulation" in pattern['code']:
            console.print("  ✓ Contains modulation routing", style="green")
        else:
            console.print("  ✗ Missing modulation routing", style="red")
    else:
        console.print("[ERROR] modulation_matrix pattern not found!", style="red")
        return False
    
    # Test unison voices
    pattern = dsp_library.get_dsp_pattern("unison_voices")
    if pattern:
        console.print("\n[OK] unison_voices pattern:", style="green")
        console.print(f"  Description: {pattern['description']}")
        
        if "processStereo" in pattern['code'] and "updateVoiceDetuning" in pattern['code']:
            console.print("  ✓ Contains stereo processing", style="green")
        else:
            console.print("  ✗ Missing stereo processing", style="red")
    else:
        console.print("[ERROR] unison_voices pattern not found!", style="red")
        return False
    
    return True


def main():
    """Run all tests."""
    console.print("\n[bold magenta]Wavetable Synthesizer Test Suite[/bold magenta]")
    console.print("=" * 60)
    
    tests = [
        ("DSP Patterns", test_dsp_patterns),
        ("Wavetable Synth Generation", test_wavetable_synth),
    ]
    
    results = {}
    for name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                results[name] = asyncio.run(test_func())
            else:
                results[name] = test_func()
        except Exception as e:
            console.print(f"\n[red]Test '{name}' raised exception: {e}[/red]")
            import traceback
            traceback.print_exc()
            results[name] = False
    
    # Summary
    console.print("\n[bold cyan]Test Summary[/bold cyan]")
    console.print("=" * 60)
    
    passed = sum(1 for r in results.values() if r)
    total = len(results)
    
    for name, result in results.items():
        status = "[green]PASS[/green]" if result else "[red]FAIL[/red]"
        console.print(f"  {status} {name}")
    
    console.print(f"\n[bold]Results: {passed}/{total} tests passed[/bold]")
    
    if passed == total:
        console.print("[bold green]All tests passed! ✓[/bold green]")
        return 0
    else:
        console.print(f"[bold red]{total - passed} test(s) failed ✗[/bold red]")
        return 1


if __name__ == "__main__":
    sys.exit(main())
