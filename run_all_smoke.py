"""
run_all_smoke.py — Unified Veritaxis Smoke Test Runner
======================================================

Single entry point for ALL module smoke tests.
Discovers smoke_*.py files, runs each, aggregates results.

Usage:
    python run_all_smoke.py          # Run all, summary table
    python run_all_smoke.py -v       # Verbose (show per-module output)
    python run_all_smoke.py -q       # Quiet (summary only)

Exit code: 0 if all pass, 1 if any fail.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).parent

@dataclass
class ModuleResult:
    name: str
    passed: int = 0
    failed: int = 0
    status: str = "UNKNOWN"
    duration: float = 0.0
    error: str = ""


def discover_smoke_files() -> list[Path]:
    """Find all smoke_*.py files, exclude smoke_test.py (generic)."""
    files = sorted(ROOT.glob("smoke_*.py"))
    return [f for f in files if f.name != "smoke_test.py"]


def parse_pytest_output(output: str) -> tuple[int, int]:
    """Extract passed/failed counts from pytest output."""
    m = re.search(r"(\d+) passed", output)
    passed = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) failed", output)
    failed = int(m.group(1)) if m else 0
    return passed, failed


def parse_custom_output(output: str) -> tuple[int, int]:
    """Extract passed/failed counts from custom smoke test output."""
    # Pattern: "MODULE Smoke Test: N/N PASS | X FAIL"
    m = re.search(r"(\d+)/(\d+)\s*PASS\s*\|\s*(\d+)\s*FAIL", output)
    if m:
        return int(m.group(1)), int(m.group(3))

    # Pattern: "PASS: N  FAIL: M" (BSEWS/DCDS/MPCOES/NGIDS style)
    m = re.search(r"PASS:\s*(\d+)\s+FAIL:\s*(\d+)", output)
    if m:
        return int(m.group(1)), int(m.group(2))

    # Pattern: "PASS: 233/233" (SMCMS style)
    m = re.search(r"PASS:\s*(\d+)/(\d+)", output)
    if m:
        return int(m.group(1)), 0

    # Pattern: "TOTAL: 331" + "ALL PASS" (PCPPS style)
    m_total = re.search(r"TOTAL:\s*(\d+)", output)
    if m_total and "ALL PASS" in output:
        return int(m_total.group(1)), 0

    # Fallback: count PASS/FAIL lines
    pass_count = len(re.findall(r"^(?:PASS:|  \[PASS\])", output, re.MULTILINE))
    fail_count = len(re.findall(r"^(?:FAIL:|  \[FAIL\])", output, re.MULTILINE))
    if pass_count > 0:
        return pass_count, fail_count

    # Last resort: "ALL .* PASSED"
    if re.search(r"ALL\s+\w+\s+SMOKE\s+TESTS?\s+PASSED", output, re.IGNORECASE):
        return -1, 0  # -1 = passed but count unknown

    return 0, 0


def is_pytest_smoke(filepath: Path) -> bool:
    """Check if a smoke file uses pytest (def test_ or class Test pattern)."""
    try:
        content = filepath.read_text(encoding="utf-8", errors="replace")
        return bool(re.search(r"^\s*def test_|^class Test", content, re.MULTILINE))
    except Exception:
        return False


def run_smoke(filepath: Path, verbose: bool = False) -> ModuleResult:
    """Run a single smoke test file, return structured result."""
    name = filepath.stem.replace("smoke_", "").upper()
    result = ModuleResult(name=name)

    start = time.perf_counter()

    try:
        if is_pytest_smoke(filepath):
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", str(filepath), "-q", "--tb=short", "--no-header"],
                capture_output=True, text=True, timeout=60,
                cwd=str(ROOT), env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
            )
            result.duration = time.perf_counter() - start
            output = proc.stdout + proc.stderr
            result.passed, result.failed = parse_pytest_output(output)
        else:
            proc = subprocess.run(
                [sys.executable, "-X", "utf8", str(filepath)],
                capture_output=True, text=True, timeout=60,
                cwd=str(ROOT), env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
            )
            result.duration = time.perf_counter() - start
            output = proc.stdout + proc.stderr
            result.passed, result.failed = parse_custom_output(output)

        if verbose:
            print(output)

        if proc.returncode == 0 and result.failed == 0:
            result.status = "PASS"
        else:
            result.status = "FAIL"
            if proc.returncode != 0 and result.passed == 0:
                result.error = output.strip().split("\n")[-1][:120]

    except subprocess.TimeoutExpired:
        result.duration = time.perf_counter() - start
        result.status = "TIMEOUT"
        result.error = "Exceeded 60s timeout"
    except Exception as exc:
        result.duration = time.perf_counter() - start
        result.status = "ERROR"
        result.error = str(exc)[:120]

    return result


def print_summary(results: list[ModuleResult]) -> None:
    """Print formatted summary table."""
    total_pass = sum(r.passed for r in results if r.passed > 0)
    total_fail = sum(r.failed for r in results)
    total_modules = len(results)
    passing_modules = sum(1 for r in results if r.status == "PASS")
    failing_modules = sum(1 for r in results if r.status != "PASS")
    total_time = sum(r.duration for r in results)

    print()
    print("=" * 72)
    print("  VERITAXIS SMOKE TEST REPORT")
    print("=" * 72)
    print(f"  {'MODULE':<12} {'PASSED':>8} {'FAILED':>8} {'TIME':>8} {'STATUS':>8}")
    print("-" * 72)

    for r in results:
        p_str = str(r.passed) if r.passed >= 0 else "?"
        f_str = str(r.failed)
        t_str = f"{r.duration:.2f}s"
        marker = "PASS" if r.status == "PASS" else f"** {r.status} **"
        print(f"  {r.name:<12} {p_str:>8} {f_str:>8} {t_str:>8} {marker:>8}")
        if r.error:
            print(f"    Error: {r.error}")

    print("-" * 72)
    print(f"  {'TOTAL':<12} {total_pass:>8} {total_fail:>8} {total_time:>7.1f}s")
    print()
    print(f"  Modules: {passing_modules}/{total_modules} passing")
    if failing_modules:
        print(f"  FAILING: {', '.join(r.name for r in results if r.status != 'PASS')}")
    print("=" * 72)


def main() -> int:
    verbose = "-v" in sys.argv
    quiet = "-q" in sys.argv

    smoke_files = discover_smoke_files()
    if not quiet:
        print(f"Discovered {len(smoke_files)} smoke test files.")

    results = []
    for filepath in smoke_files:
        if not quiet:
            print(f"  Running {filepath.name}...", end=" ", flush=True)
        result = run_smoke(filepath, verbose=verbose)
        if not quiet:
            p_str = str(result.passed) if result.passed >= 0 else "?"
            print(f"{result.status} ({p_str} passed, {result.failed} failed, {result.duration:.2f}s)")
        results.append(result)

    print_summary(results)

    all_pass = all(r.status == "PASS" for r in results)
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
