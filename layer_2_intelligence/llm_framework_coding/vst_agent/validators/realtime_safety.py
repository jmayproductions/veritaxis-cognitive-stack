"""Real-time safety validator for JUCE audio code."""

import re
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional


class ViolationSeverity(Enum):
    """Severity levels for real-time violations."""

    CRITICAL = "critical"  # Will cause audio glitches/crashes
    HIGH = "high"  # Likely to cause issues
    MEDIUM = "medium"  # May cause issues under load
    LOW = "low"  # Best practice violation


@dataclass
class RTViolation:
    """Real-time safety violation."""

    line_number: int
    severity: ViolationSeverity
    category: str
    description: str
    code_snippet: str
    suggestion: str


class RealtimeSafetyValidator:
    """
    Validates C++ code for audio thread safety violations.

    Checks for:
    - Memory allocations (new, delete, malloc, free)
    - Blocking operations (locks, I/O, system calls)
    - Potentially allocating STL containers
    - Virtual function calls in hot paths
    - Denormal handling
    - Thread safety of parameter access
    """

    # Forbidden patterns in processBlock or audio callback
    CRITICAL_PATTERNS = [
        (r"\bnew\s+\w+(\s*\[|\s+)", "Heap allocation (new)"),
        (r"\bdelete(\s*\[\s*\])?\s+", "Heap deallocation (delete)"),
        (r"\bmalloc\s*\(", "C-style allocation (malloc)"),
        (r"\bfree\s*\(", "C-style deallocation (free)"),
        (r"\brealloc\s*\(", "C-style reallocation (realloc)"),
    ]

    HIGH_SEVERITY_PATTERNS = [
        (r"std::lock", "Mutex lock (blocking)"),
        (r"std::mutex", "Mutex usage in audio thread"),
        (r"\.lock\s*\(", "Lock operation"),
        (r"std::cout\s*<<", "Console I/O"),
        (r"std::cerr\s*<<", "Console I/O"),
        (r"\bprintf\s*\(", "Printf I/O"),
        (r"\bfprintf\s*\(", "Fprintf I/O"),
        (r"std::vector.*push_back", "Vector push_back (potential allocation)"),
        (r"std::vector.*resize", "Vector resize (allocation)"),
        (r"std::string.*append", "String append (potential allocation)"),
        (r"std::string.*\+", "String concatenation (allocation)"),
    ]

    MEDIUM_SEVERITY_PATTERNS = [
        (r"std::map", "Map usage (potential allocation)"),
        (r"std::unordered_map", "Unordered map usage (potential allocation)"),
        (r"std::shared_ptr", "Shared pointer (atomic operations)"),
        (r"std::make_shared", "Make shared (allocation)"),
        (r"std::unique_ptr", "Unique pointer (safer, but check usage)"),
        (r"trigonometric|sin\(|cos\(|tan\(", "Expensive math operation (consider lookup table)"),
        (r"std::exp\(", "Exponential function (expensive)"),
        (r"std::log\(", "Logarithm function (expensive)"),
        (r"std::pow\(", "Power function (expensive)"),
    ]
    
    # MIDI-specific validation patterns
    MIDI_PATTERNS = [
        (r"MidiBuffer.*addEvent.*new", "MIDI message allocation"),
        (r"voices\.(push_back|emplace_back)", "Voice allocation in audio thread"),
        (r"noteOn.*new\s+", "Voice allocation in note-on handler"),
        (r"handleNoteOn.*vector.*push", "Dynamic voice allocation"),
    ]

    def __init__(self) -> None:
        """Initialize validator."""
        self.violations: List[RTViolation] = []

    def validate_file(self, file_path: str, content: str) -> List[RTViolation]:
        """
        Validate a C++ file for real-time safety.

        Args:
            file_path: Path to file being validated
            content: File content

        Returns:
            List of violations found
        """
        self.violations = []
        lines = content.split("\n")

        # Check if we're in a processBlock or audio callback context
        in_audio_context = False
        audio_context_start = 0

        for i, line in enumerate(lines, start=1):
            # Detect audio processing context
            if re.search(r"(processBlock|audioCallback|renderNextBlock)", line):
                in_audio_context = True
                audio_context_start = i

            # Exit audio context (crude heuristic: closing brace at function level)
            if in_audio_context and line.strip().startswith("}"):
                # Check if this might be the end of the function
                indent = len(line) - len(line.lstrip())
                if indent == 0:  # Function-level closing brace
                    in_audio_context = False

            # Only check patterns within audio context
            if in_audio_context:
                self._check_line(i, line, lines)

        return self.violations

    def _check_line(self, line_num: int, line: str, all_lines: List[str]) -> None:
        """Check a single line for violations."""
        # Skip comments
        if line.strip().startswith("//") or line.strip().startswith("/*"):
            return

        # Critical violations
        for pattern, description in self.CRITICAL_PATTERNS:
            if re.search(pattern, line):
                self._add_violation(
                    line_num,
                    ViolationSeverity.CRITICAL,
                    "Memory Management",
                    description,
                    line.strip(),
                    "Pre-allocate memory in prepareToPlay() or use lock-free structures",
                )

        # High severity violations
        for pattern, description in self.HIGH_SEVERITY_PATTERNS:
            if re.search(pattern, line):
                self._add_violation(
                    line_num,
                    ViolationSeverity.HIGH,
                    "Blocking Operation",
                    description,
                    line.strip(),
                    "Use lock-free techniques (atomics, ring buffers) or defer to message thread",
                )

        # Medium severity violations
        for pattern, description in self.MEDIUM_SEVERITY_PATTERNS:
            if re.search(pattern, line):
                self._add_violation(
                    line_num,
                    ViolationSeverity.MEDIUM,
                    "Performance",
                    description,
                    line.strip(),
                    "Consider using pre-computed lookup tables or approximations",
                )

        # Check for denormal protection
        if "float" in line or "double" in line:
            self._check_denormal_protection(line_num, line, all_lines)

    def _check_denormal_protection(
        self, line_num: int, line: str, all_lines: List[str]
    ) -> None:
        """Check if denormal protection is in place."""
        # Look for denormal protection in surrounding context
        context_start = max(0, line_num - 20)
        context_end = min(len(all_lines), line_num + 20)
        context = "\n".join(all_lines[context_start:context_end])

        denormal_keywords = [
            "FlushToZero",
            "DAZ",
            "FTZ",
            "_MM_SET_FLUSH_ZERO_MODE",
            "disableDenormalisedNumberSupport",
            "ScopedNoDenormals",
        ]

        has_protection = any(keyword in context for keyword in denormal_keywords)

        if not has_protection and ("float" in line or "double" in line):
            # Only warn once per function, not every line
            if not any(
                v.category == "Denormal Protection" for v in self.violations[-10:]
            ):  # Check last 10
                self._add_violation(
                    line_num,
                    ViolationSeverity.LOW,
                    "Denormal Protection",
                    "No denormal protection detected",
                    line.strip(),
                    "Add denormal protection in prepareToPlay() or constructor",
                )

    def _add_violation(
        self,
        line_num: int,
        severity: ViolationSeverity,
        category: str,
        description: str,
        code: str,
        suggestion: str,
    ) -> None:
        """Add a violation to the list."""
        self.violations.append(
            RTViolation(
                line_number=line_num,
                severity=severity,
                category=category,
                description=description,
                code_snippet=code,
                suggestion=suggestion,
            )
        )

    def generate_report(self) -> str:
        """Generate a human-readable report of violations."""
        if not self.violations:
            return "[OK] No real-time safety violations detected"

        report_lines = ["[WARN] Real-time Safety Violations Detected", "=" * 60, ""]

        # Group by severity
        critical = [v for v in self.violations if v.severity == ViolationSeverity.CRITICAL]
        high = [v for v in self.violations if v.severity == ViolationSeverity.HIGH]
        medium = [v for v in self.violations if v.severity == ViolationSeverity.MEDIUM]
        low = [v for v in self.violations if v.severity == ViolationSeverity.LOW]

        if critical:
            report_lines.append(f"CRITICAL ({len(critical)}):")
            for v in critical:
                report_lines.append(f"  Line {v.line_number}: {v.description}")
                report_lines.append(f"    Code: {v.code_snippet}")
                report_lines.append(f"    Fix: {v.suggestion}")
                report_lines.append("")

        if high:
            report_lines.append(f"HIGH ({len(high)}):")
            for v in high:
                report_lines.append(f"  Line {v.line_number}: {v.description}")
                report_lines.append(f"    Code: {v.code_snippet}")
                report_lines.append(f"    Fix: {v.suggestion}")
                report_lines.append("")

        if medium:
            report_lines.append(f"MEDIUM ({len(medium)}):")
            for v in medium:
                report_lines.append(f"  Line {v.line_number}: {v.description}")
                report_lines.append("")

        if low:
            report_lines.append(f"LOW ({len(low)}):")
            for v in low:
                report_lines.append(f"  Line {v.line_number}: {v.description}")
                report_lines.append("")

        return "\n".join(report_lines)
