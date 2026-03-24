"""Testing utilities for VST Agent validation."""

import subprocess
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console

console = Console()


class PluginTester:
    """
    Automated testing framework for JUCE plugins.

    Tests:
    - Compilation success
    - Real-time safety violations
    - CPU usage under stress
    - Parameter automation accuracy
    - Host compatibility (if hosts available)
    """

    def __init__(self, project_path: Path) -> None:
        """
        Initialize tester.

        Args:
            project_path: Path to plugin project root
        """
        self.project_path = project_path
        self.build_dir = project_path / "build"

    def run_build_test(self, config: str = "Release") -> bool:
        """
        Test if plugin compiles successfully.

        Args:
            config: Build configuration (Debug or Release)

        Returns:
            True if build succeeds
        """
        console.print("[INFO] Testing build...", style="cyan")

        try:
            # Configure with CMake
            subprocess.run(
                ["cmake", "-B", str(self.build_dir), "-S", str(self.project_path)],
                check=True,
                capture_output=True,
            )

            # Build
            subprocess.run(
                ["cmake", "--build", str(self.build_dir), "--config", config],
                check=True,
                capture_output=True,
            )

            console.print("[OK] Build test passed", style="green")
            return True

        except subprocess.CalledProcessError as e:
            console.print(f"[ERROR] Build failed: {e}", style="red")
            return False

    def run_realtime_safety_test(self) -> Dict[str, List[str]]:
        """
        Test all source files for real-time safety violations.

        Returns:
            Dictionary mapping file paths to violation lists
        """
        from validators import RealtimeSafetyValidator

        console.print("[INFO] Testing real-time safety...", style="cyan")

        results = {}
        source_dir = self.project_path / "Source"

        if not source_dir.exists():
            console.print("[WARN] Source directory not found", style="yellow")
            return results

        validator = RealtimeSafetyValidator()

        for cpp_file in source_dir.glob("*.cpp"):
            with open(cpp_file, "r", encoding="utf-8") as f:
                content = f.read()

            violations = validator.validate_file(str(cpp_file), content)

            if violations:
                results[str(cpp_file)] = [
                    f"Line {v.line_number}: {v.description}" for v in violations
                ]

        if not results:
            console.print("[OK] No real-time violations detected", style="green")
        else:
            console.print(f"[WARN] Found violations in {len(results)} files", style="yellow")

        return results

    def run_stress_test(
        self, sample_rate: int = 48000, buffer_size: int = 64, duration_sec: int = 10
    ) -> Optional[float]:
        """
        Stress test plugin under low-latency conditions.

        Args:
            sample_rate: Sample rate for test
            buffer_size: Buffer size (smaller = more stress)
            duration_sec: Test duration in seconds

        Returns:
            Average CPU usage percentage, or None if test fails
        """
        console.print(
            f"[INFO] Stress test: {sample_rate}Hz, {buffer_size} samples", style="cyan"
        )

        # TODO: Implement actual stress testing
        # Would require:
        # 1. Loading plugin binary
        # 2. Creating test audio engine
        # 3. Processing audio buffers
        # 4. Measuring CPU time
        # 5. Checking for dropouts

        console.print("[WARN] Stress testing not yet implemented", style="yellow")
        return None

    def generate_report(self) -> str:
        """
        Generate comprehensive test report.

        Returns:
            Formatted test report
        """
        lines = [
            "VST Agent Test Report",
            "=" * 60,
            "",
            f"Project: {self.project_path.name}",
            f"Path: {self.project_path}",
            "",
            "Test Results:",
            "",
        ]

        # Run tests
        build_ok = self.run_build_test()
        lines.append(f"  Build: {'PASS' if build_ok else 'FAIL'}")

        safety_results = self.run_realtime_safety_test()
        lines.append(
            f"  Real-time Safety: {'PASS' if not safety_results else 'FAIL (violations found)'}"
        )

        if safety_results:
            lines.append("")
            lines.append("  Violations:")
            for file_path, violations in safety_results.items():
                lines.append(f"    {Path(file_path).name}:")
                for violation in violations:
                    lines.append(f"      - {violation}")

        lines.append("")
        lines.append("=" * 60)

        return "\n".join(lines)
