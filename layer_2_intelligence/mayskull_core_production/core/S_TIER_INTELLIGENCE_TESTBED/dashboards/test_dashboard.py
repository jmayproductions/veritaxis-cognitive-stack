# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Test Dashboard
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from ..core.testbed_engine import TestCategory
from ..core.test_context import TestStatus


@dataclass
class TestRunSummary:
    """Summary of a test run."""
    run_id: str
    timestamp: datetime
    total: int
    passed: int
    failed: int
    skipped: int
    duration_seconds: float
    categories: Dict[str, Dict[str, int]] = field(default_factory=dict)


class TestDashboard:
    """
    Dashboard for test execution visualization.
    
    Provides real-time test monitoring, pass rates,
    and failure analysis.
    """
    
    def __init__(self):
        self._runs: List[TestRunSummary] = []
        self._category_stats: Dict[str, Dict[str, int]] = {}
        self._failure_counts: Dict[str, int] = {}  # test_name -> failure count
        self._flaky_tests: Dict[str, int] = {}  # test_name -> flap count
    
    def record_run(
        self,
        run_id: str,
        results: List[Dict[str, Any]],
        duration: float,
    ) -> None:
        """Record a test run."""
        total = len(results)
        passed = sum(1 for r in results if r.get("status") == "passed")
        failed = sum(1 for r in results if r.get("status") == "failed")
        skipped = sum(1 for r in results if r.get("status") == "skipped")
        
        # Category breakdown
        categories: Dict[str, Dict[str, int]] = {}
        for r in results:
            cat = r.get("category", "unknown")
            if cat not in categories:
                categories[cat] = {"total": 0, "passed": 0, "failed": 0}
            categories[cat]["total"] += 1
            if r.get("status") == "passed":
                categories[cat]["passed"] += 1
            elif r.get("status") == "failed":
                categories[cat]["failed"] += 1
        
        summary = TestRunSummary(
            run_id=run_id,
            timestamp=datetime.now(),
            total=total,
            passed=passed,
            failed=failed,
            skipped=skipped,
            duration_seconds=duration,
            categories=categories,
        )
        self._runs.append(summary)
        
        # Update category stats
        for cat, stats in categories.items():
            if cat not in self._category_stats:
                self._category_stats[cat] = {"total": 0, "passed": 0, "failed": 0}
            for key, val in stats.items():
                self._category_stats[cat][key] += val
        
        # Track failures
        for r in results:
            if r.get("status") == "failed":
                name = r.get("name", "unknown")
                self._failure_counts[name] = self._failure_counts.get(name, 0) + 1
        
        # Detect flaky tests
        self._detect_flaky_tests(results)
    
    def _detect_flaky_tests(self, results: List[Dict[str, Any]]) -> None:
        """Detect tests that flip between pass/fail."""
        if len(self._runs) < 2:
            return
        
        # Compare with previous run
        prev_run = self._runs[-2]
        
        for r in results:
            name = r.get("name", "unknown")
            current_status = r.get("status")
            
            # Find in previous run
            prev_status = None
            # This is simplified - real impl would track per-test history
            
            # If we have failure history for this test
            if name in self._failure_counts:
                total_runs = len(self._runs)
                fail_rate = self._failure_counts[name] / total_runs
                
                # Flaky = fails sometimes but not always
                if 0.1 < fail_rate < 0.9:
                    self._flaky_tests[name] = self._flaky_tests.get(name, 0) + 1
    
    def get_latest_run(self) -> Optional[TestRunSummary]:
        """Get the most recent test run."""
        return self._runs[-1] if self._runs else None
    
    def get_pass_rate(self, last_n: Optional[int] = None) -> float:
        """Calculate overall pass rate."""
        runs = self._runs[-last_n:] if last_n else self._runs
        
        if not runs:
            return 0.0
        
        total = sum(r.total for r in runs)
        passed = sum(r.passed for r in runs)
        
        return passed / total if total > 0 else 0.0
    
    def get_category_pass_rates(self) -> Dict[str, float]:
        """Get pass rates by category."""
        rates = {}
        
        for cat, stats in self._category_stats.items():
            if stats["total"] > 0:
                rates[cat] = stats["passed"] / stats["total"]
            else:
                rates[cat] = 0.0
        
        return rates
    
    def get_top_failures(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get tests with most failures."""
        sorted_failures = sorted(
            self._failure_counts.items(),
            key=lambda x: x[1],
            reverse=True,
        )
        
        return [
            {"test": name, "failures": count}
            for name, count in sorted_failures[:limit]
        ]
    
    def get_flaky_tests(self) -> List[Dict[str, Any]]:
        """Get identified flaky tests."""
        return [
            {"test": name, "flap_count": count}
            for name, count in self._flaky_tests.items()
        ]
    
    def get_trend(self, last_n: int = 10) -> Dict[str, Any]:
        """Calculate test health trend."""
        if len(self._runs) < 2:
            return {"trend": "insufficient_data", "change": 0.0}
        
        recent = self._runs[-last_n:]
        
        first_rate = recent[0].passed / recent[0].total if recent[0].total > 0 else 0
        last_rate = recent[-1].passed / recent[-1].total if recent[-1].total > 0 else 0
        change = last_rate - first_rate
        
        if abs(change) < 0.02:
            trend = "stable"
        elif change > 0:
            trend = "improving"
        else:
            trend = "declining"
        
        return {
            "trend": trend,
            "change": change,
            "first_pass_rate": first_rate,
            "last_pass_rate": last_rate,
            "samples": len(recent),
        }
    
    def get_average_duration(self, last_n: Optional[int] = None) -> float:
        """Get average test run duration."""
        runs = self._runs[-last_n:] if last_n else self._runs
        
        if not runs:
            return 0.0
        
        return sum(r.duration_seconds for r in runs) / len(runs)
    
    def render_ascii(self, width: int = 70) -> str:
        """Render ASCII dashboard."""
        lines = []
        lines.append("╔" + "═" * (width - 2) + "╗")
        lines.append("║" + " TEST DASHBOARD ".center(width - 2) + "║")
        lines.append("╠" + "═" * (width - 2) + "╣")
        
        latest = self.get_latest_run()
        
        if latest:
            # Summary
            pass_rate = latest.passed / latest.total if latest.total > 0 else 0
            status_emoji = "✅" if pass_rate >= 0.95 else "⚠️" if pass_rate >= 0.8 else "❌"
            
            line1 = f"  {status_emoji} Latest Run: {latest.run_id}"
            lines.append("║" + line1.ljust(width - 2) + "║")
            
            line2 = f"     Total: {latest.total}  |  ✓ {latest.passed}  |  ✗ {latest.failed}  |  ⊘ {latest.skipped}"
            lines.append("║" + line2.ljust(width - 2) + "║")
            
            line3 = f"     Pass Rate: {pass_rate:.1%}  |  Duration: {latest.duration_seconds:.2f}s"
            lines.append("║" + line3.ljust(width - 2) + "║")
            
            lines.append("╟" + "─" * (width - 2) + "╢")
            
            # Category breakdown
            lines.append("║" + " Categories:".ljust(width - 2) + "║")
            
            for cat, stats in latest.categories.items():
                cat_rate = stats["passed"] / stats["total"] if stats["total"] > 0 else 0
                bar_width = int(cat_rate * 25)
                bar = "█" * bar_width + "░" * (25 - bar_width)
                line = f"  {cat[:15]:<15} [{bar}] {cat_rate:.0%} ({stats['passed']}/{stats['total']})"
                lines.append("║" + line.ljust(width - 2) + "║")
            
            lines.append("╟" + "─" * (width - 2) + "╢")
            
            # Trend
            trend = self.get_trend()
            trend_symbol = {"improving": "📈", "declining": "📉", "stable": "➡️"}
            trend_line = f"  Trend: {trend_symbol.get(trend['trend'], '?')} {trend['trend'].capitalize()} ({trend['change']:+.1%})"
            lines.append("║" + trend_line.ljust(width - 2) + "║")
            
            # Top failures
            top_fails = self.get_top_failures(3)
            if top_fails:
                lines.append("╟" + "─" * (width - 2) + "╢")
                lines.append("║" + " Top Failures:".ljust(width - 2) + "║")
                for fail in top_fails:
                    line = f"  ❌ {fail['test'][:40]} ({fail['failures']} times)"
                    lines.append("║" + line.ljust(width - 2) + "║")
            
            # Flaky tests
            flaky = self.get_flaky_tests()
            if flaky:
                lines.append("╟" + "─" * (width - 2) + "╢")
                lines.append("║" + " Flaky Tests:".ljust(width - 2) + "║")
                for test in flaky[:3]:
                    line = f"  🔄 {test['test'][:45]}"
                    lines.append("║" + line.ljust(width - 2) + "║")
        else:
            lines.append("║" + " No test runs recorded ".center(width - 2) + "║")
        
        lines.append("╚" + "═" * (width - 2) + "╝")
        
        return "\n".join(lines)
    
    def to_dict(self) -> Dict[str, Any]:
        """Export dashboard state to dictionary."""
        latest = self.get_latest_run()
        
        return {
            "latest_run": {
                "id": latest.run_id if latest else None,
                "timestamp": latest.timestamp.isoformat() if latest else None,
                "total": latest.total if latest else 0,
                "passed": latest.passed if latest else 0,
                "failed": latest.failed if latest else 0,
                "skipped": latest.skipped if latest else 0,
            },
            "overall_pass_rate": self.get_pass_rate(),
            "category_rates": self.get_category_pass_rates(),
            "trend": self.get_trend(),
            "top_failures": self.get_top_failures(),
            "flaky_tests": self.get_flaky_tests(),
            "total_runs": len(self._runs),
            "avg_duration": self.get_average_duration(),
        }
