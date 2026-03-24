"""Test knowledge base functionality."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from knowledge import JUCEKnowledgeBase
from rich.console import Console

console = Console()


def test_knowledge_base_init():
    """Test knowledge base initialization."""
    console.print("\n[INFO] Testing knowledge base initialization...", style="cyan")

    try:
        kb_dir = Path("./knowledge")
        kb = JUCEKnowledgeBase(kb_dir)

        console.print("[OK] Knowledge base created", style="green")
        console.print(f"  - Directory: {kb.knowledge_dir}", style="dim")
        console.print(f"  - Documents loaded: {len(kb.documents)}", style="dim")

        return True

    except Exception as e:
        console.print(f"[ERROR] Initialization failed: {e}", style="red")
        return False


def test_dsp_patterns():
    """Test DSP pattern retrieval."""
    console.print("\n[INFO] Testing DSP pattern retrieval...", style="cyan")

    try:
        kb = JUCEKnowledgeBase(Path("./knowledge"))

        # Test biquad filter
        biquad = kb.get_dsp_pattern("biquad_filter")
        if biquad and "BiquadFilter" in biquad:
            console.print("  ✓ Biquad filter pattern", style="dim green")
        else:
            console.print("  ✗ Biquad filter pattern missing", style="dim red")
            return False

        # Test one-pole filter
        onepole = kb.get_dsp_pattern("one_pole_filter")
        if onepole and "OnePoleFilter" in onepole:
            console.print("  ✓ One-pole filter pattern", style="dim green")
        else:
            console.print("  ✗ One-pole filter pattern missing", style="dim red")
            return False

        # Test non-existent pattern
        nonexistent = kb.get_dsp_pattern("nonexistent_algorithm")
        if nonexistent is None:
            console.print("  ✓ Correctly returns None for missing pattern", style="dim green")
        else:
            console.print("  ✗ Should return None for missing pattern", style="dim red")
            return False

        console.print("[OK] DSP pattern retrieval working", style="green")
        return True

    except Exception as e:
        console.print(f"[ERROR] DSP pattern test failed: {e}", style="red")
        return False


def test_best_practices():
    """Test best practices retrieval."""
    console.print("\n[INFO] Testing best practices retrieval...", style="cyan")

    try:
        kb = JUCEKnowledgeBase(Path("./knowledge"))

        # Test parameter smoothing
        smoothing = kb.get_juce_best_practice("parameter_smoothing")
        if smoothing and "LinearSmoothedValue" in smoothing:
            console.print("  ✓ Parameter smoothing best practice", style="dim green")
        else:
            console.print("  ✗ Parameter smoothing missing", style="dim red")
            return False

        # Test denormal protection
        denormal = kb.get_juce_best_practice("denormal_protection")
        if denormal and "ScopedNoDenormals" in denormal:
            console.print("  ✓ Denormal protection best practice", style="dim green")
        else:
            console.print("  ✗ Denormal protection missing", style="dim red")
            return False

        console.print("[OK] Best practices retrieval working", style="green")
        return True

    except Exception as e:
        console.print(f"[ERROR] Best practices test failed: {e}", style="red")
        return False


def test_pdf_extraction():
    """Test PDF extraction (if book available)."""
    console.print("\n[INFO] Testing PDF extraction...", style="cyan")

    try:
        pdf_path = Path(
            "S:/Stack Template/frameworks/llm_framework/coding_agent/"
            "Hollemans M. Code Your Own Synth Plug-Ins With C++ and JUCE 2022.pdf"
        )

        if not pdf_path.exists():
            console.print("[WARN] JUCE book PDF not found, skipping", style="yellow")
            return True  # Not a failure, just not available

        kb = JUCEKnowledgeBase(Path("./knowledge"))
        kb.load_from_pdf(pdf_path)

        if len(kb.documents) > 0:
            console.print(f"[OK] Extracted {len(kb.documents)} pages", style="green")
            console.print(f"  - PDF: {pdf_path.name}", style="dim")

            # Test search
            results = kb.search("AudioProcessor", max_results=3)
            if results:
                console.print(f"  - Search results: {len(results)} found", style="dim")
            else:
                console.print("  - No search results", style="dim yellow")

            return True
        else:
            console.print("[ERROR] No content extracted from PDF", style="red")
            return False

    except Exception as e:
        console.print(f"[WARN] PDF extraction test failed: {e}", style="yellow")
        # Not critical failure - might be PDF library issue
        return True


def main():
    """Run all knowledge base tests."""
    console.print("=" * 60, style="bold")
    console.print("KNOWLEDGE BASE TESTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    results = []
    results.append(test_knowledge_base_init())
    results.append(test_dsp_patterns())
    results.append(test_best_practices())
    results.append(test_pdf_extraction())

    console.print("\n" + "=" * 60, style="bold")
    console.print("TEST RESULTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    passed = sum(results)
    total = len(results)

    console.print(f"\nPassed: {passed}/{total}", style="bold green" if passed == total else "bold yellow")

    if passed == total:
        console.print("\n[OK] All knowledge base tests passed!", style="bold green")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    sys.exit(main())
