"""Test real-time safety validator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from validators import RealtimeSafetyValidator, ViolationSeverity
from rich.console import Console

console = Console()


# Test code samples
SAFE_CODE = """
void processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    juce::ScopedNoDenormals noDenormals;
    auto totalNumInputChannels = getTotalNumInputChannels();
    
    for (int channel = 0; channel < totalNumInputChannels; ++channel)
    {
        auto* channelData = buffer.getWritePointer(channel);
        
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            // Safe processing using pre-allocated resources
            float input = channelData[sample];
            float output = filter.processSample(input);
            channelData[sample] = output;
        }
    }
}
"""

UNSAFE_CODE_ALLOCATION = """
void processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    // CRITICAL VIOLATION: Heap allocation in audio thread
    auto* tempBuffer = new float[buffer.getNumSamples()];
    
    for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
    {
        tempBuffer[sample] = buffer.getSample(0, sample);
    }
    
    delete[] tempBuffer;
}
"""

UNSAFE_CODE_BLOCKING = """
void processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    // HIGH VIOLATION: Mutex lock in audio thread
    std::lock_guard<std::mutex> lock(parameterMutex);
    
    float gainValue = gainParameter->get();
    
    for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
    {
        auto* data = buffer.getWritePointer(channel);
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            data[sample] *= gainValue;
        }
    }
}
"""

UNSAFE_CODE_IO = """
void processBlock (juce::AudioBuffer<float>& buffer, juce::MidiBuffer& midiMessages)
{
    // HIGH VIOLATION: Console I/O in audio thread
    std::cout << "Processing " << buffer.getNumSamples() << " samples" << std::endl;
    
    for (int channel = 0; channel < buffer.getNumChannels(); ++channel)
    {
        auto* data = buffer.getWritePointer(channel);
        for (int sample = 0; sample < buffer.getNumSamples(); ++sample)
        {
            data[sample] *= 0.5f;
        }
    }
}
"""


def test_safe_code():
    """Test that safe code passes validation."""
    console.print("\n[INFO] Testing safe code...", style="cyan")

    validator = RealtimeSafetyValidator()
    violations = validator.validate_file("safe.cpp", SAFE_CODE)

    if len(violations) == 0:
        console.print("[OK] Safe code: No violations detected", style="green")
        return True
    else:
        console.print(f"[ERROR] Safe code flagged {len(violations)} false positives", style="red")
        for v in violations:
            console.print(f"  Line {v.line_number}: {v.description}", style="yellow")
        return False


def test_allocation_detection():
    """Test detection of heap allocations."""
    console.print("\n[INFO] Testing allocation detection...", style="cyan")

    validator = RealtimeSafetyValidator()
    violations = validator.validate_file("unsafe_alloc.cpp", UNSAFE_CODE_ALLOCATION)

    critical = [v for v in violations if v.severity == ViolationSeverity.CRITICAL]

    if len(critical) >= 2:  # Should detect both 'new' and 'delete'
        console.print(f"[OK] Detected {len(critical)} critical violations", style="green")
        for v in critical:
            console.print(f"  Line {v.line_number}: {v.description}", style="dim")
        return True
    else:
        console.print(f"[ERROR] Failed to detect allocations ({len(critical)} found)", style="red")
        return False


def test_blocking_detection():
    """Test detection of blocking operations."""
    console.print("\n[INFO] Testing blocking operation detection...", style="cyan")

    validator = RealtimeSafetyValidator()
    violations = validator.validate_file("unsafe_block.cpp", UNSAFE_CODE_BLOCKING)

    high = [v for v in violations if v.severity == ViolationSeverity.HIGH]

    if len(high) > 0:
        console.print(f"[OK] Detected {len(high)} blocking violations", style="green")
        for v in high:
            console.print(f"  Line {v.line_number}: {v.description}", style="dim")
        return True
    else:
        console.print("[ERROR] Failed to detect blocking operations", style="red")
        return False


def test_io_detection():
    """Test detection of I/O operations."""
    console.print("\n[INFO] Testing I/O detection...", style="cyan")

    validator = RealtimeSafetyValidator()
    violations = validator.validate_file("unsafe_io.cpp", UNSAFE_CODE_IO)

    high = [v for v in violations if v.severity == ViolationSeverity.HIGH]

    if len(high) > 0:
        console.print(f"[OK] Detected {len(high)} I/O violations", style="green")
        for v in high:
            console.print(f"  Line {v.line_number}: {v.description}", style="dim")
        return True
    else:
        console.print("[ERROR] Failed to detect I/O operations", style="red")
        return False


def test_report_generation():
    """Test report generation."""
    console.print("\n[INFO] Testing report generation...", style="cyan")

    validator = RealtimeSafetyValidator()
    validator.validate_file("test.cpp", UNSAFE_CODE_ALLOCATION)

    report = validator.generate_report()

    if "CRITICAL" in report and "Line" in report:
        console.print("[OK] Report generated successfully", style="green")
        console.print("\nSample Report:", style="dim")
        console.print(report[:300] + "...", style="dim")
        return True
    else:
        console.print("[ERROR] Report generation failed", style="red")
        return False


def main():
    """Run all validator tests."""
    console.print("=" * 60, style="bold")
    console.print("REAL-TIME SAFETY VALIDATOR TESTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    results = []
    results.append(test_safe_code())
    results.append(test_allocation_detection())
    results.append(test_blocking_detection())
    results.append(test_io_detection())
    results.append(test_report_generation())

    console.print("\n" + "=" * 60, style="bold")
    console.print("TEST RESULTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    passed = sum(results)
    total = len(results)

    console.print(f"\nPassed: {passed}/{total}", style="bold green" if passed == total else "bold yellow")

    if passed == total:
        console.print("\n[OK] All validator tests passed!", style="bold green")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    sys.exit(main())
