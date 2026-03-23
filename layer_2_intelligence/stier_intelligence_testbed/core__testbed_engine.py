# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Main Testbed Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional, Set, Type

from .test_context import BaseTest, TestContext, TestResult
from .test_registry import TestRegistry
from .test_runner import TestRunner, RunConfig, RunReport
from .test_scheduler import TestScheduler, ScheduleConfig
from .test_orchestrator import TestOrchestrator, OrchestrationReport


class TestCategory(Enum):
    """Standard test categories."""
    COGNITION = "cognition"
    REASONING = "reasoning"
    AGENTS = "agents"
    MEMORY = "memory"
    TOOLS = "tools"
    RAG = "rag"
    PIPELINE = "pipeline"
    SAFETY = "safety"
    TRUST = "trust"


@dataclass
class TestbedConfig:
    """Configuration for the intelligence testbed."""
    # Execution
    default_timeout: float = 60.0
    parallel_execution: bool = True
    max_parallel: int = 8
    
    # Reporting
    save_reports: bool = True
    report_dir: str = "reports"
    
    # Trust
    compute_trust_scores: bool = True
    trust_threshold: float = 0.8


class IntelligenceTestbed:
    """
    Main entry point for intelligence testing.
    
    Provides:
    - Test registration and discovery
    - Scheduled and on-demand execution
    - Orchestration across categories
    - Trust scoring integration
    - Comprehensive reporting
    
    Example:
        # Initialize with core framework
        testbed = IntelligenceTestbed(core)
        
        # Register tests
        @testbed.register("cognition", tags={"reasoning"})
        class LogicTest(BaseTest):
            async def execute(self, ctx):
                result = ctx.run_prompt("If A implies B...")
                return self._pass() if "valid" in result else self._fail()
        
        # Run all tests
        report = await testbed.run_all()
        
        # Get trust score
        trust = testbed.get_trust_score()
    """
    
    def __init__(
        self,
        core: Any,
        config: Optional[TestbedConfig] = None,
    ):
        """
        Initialize the intelligence testbed.
        
        Args:
            core: S_TIER_LLM_CORE instance
            config: Testbed configuration
        """
        self.core = core
        self.config = config or TestbedConfig()
        
        # Core components
        self.registry = TestRegistry()
        self.runner = TestRunner(
            core,
            RunConfig(
                parallel=self.config.parallel_execution,
                max_parallel=self.config.max_parallel,
            ),
        )
        self.scheduler = TestScheduler(self.registry, self.runner)
        self.orchestrator = TestOrchestrator(self.registry, self.runner)
        
        # Results tracking
        self._run_history: List[RunReport] = []
        self._orchestration_history: List[OrchestrationReport] = []
        
        # Trust scorer (initialized lazily)
        self._trust_scorer: Optional[Any] = None
    
    def register(
        self,
        category: str,
        name: Optional[str] = None,
        tags: Optional[Set[str]] = None,
        **kwargs,
    ) -> Callable[[Type[BaseTest]], Type[BaseTest]]:
        """
        Decorator to register a test.
        
        Args:
            category: Test category
            name: Optional test name
            tags: Optional tags
            **kwargs: Additional registration options
            
        Returns:
            Decorator function
        """
        return self.registry.register(
            category=category,
            name=name,
            tags=tags,
            **kwargs,
        )
    
    def register_test(
        self,
        test_class: Type[BaseTest],
        category: str,
        **kwargs,
    ) -> None:
        """Register a test class directly."""
        self.registry.register_test(test_class, category, **kwargs)
    
    async def run_all(
        self,
        config: Optional[RunConfig] = None,
    ) -> OrchestrationReport:
        """
        Run all registered tests.
        
        Args:
            config: Run configuration
            
        Returns:
            OrchestrationReport with results
        """
        report = await self.orchestrator.run_all(config)
        self._orchestration_history.append(report)
        return report
    
    async def run_category(
        self,
        category: str,
        config: Optional[RunConfig] = None,
    ) -> RunReport:
        """
        Run tests in a specific category.
        
        Args:
            category: Category to run
            config: Run configuration
            
        Returns:
            RunReport with results
        """
        tests = self.registry.get_by_category(category)
        report = await self.runner.run_tests(tests, config)
        self._run_history.append(report)
        return report
    
    async def run_by_tags(
        self,
        tags: Set[str],
        match_all: bool = False,
        config: Optional[RunConfig] = None,
    ) -> RunReport:
        """
        Run tests matching tags.
        
        Args:
            tags: Tags to match
            match_all: Require all tags
            config: Run configuration
            
        Returns:
            RunReport with results
        """
        tests = self.registry.get_by_tags(tags, match_all=match_all)
        report = await self.runner.run_tests(tests, config)
        self._run_history.append(report)
        return report
    
    async def run_single(
        self,
        category: str,
        name: str,
    ) -> Optional[TestResult]:
        """
        Run a single test.
        
        Args:
            category: Test category
            name: Test name
            
        Returns:
            TestResult or None
        """
        reg = self.registry.get(category, name)
        if not reg:
            return None
        
        report = await self.runner.run_tests([reg])
        return report.results[0] if report.results else None
    
    def schedule(self, config: ScheduleConfig) -> str:
        """Schedule a test run."""
        return self.scheduler.schedule(config)
    
    def add_category_dependency(self, category: str, depends_on: str) -> None:
        """Add a category dependency."""
        self.orchestrator.add_dependency(category, depends_on)
    
    def get_trust_score(self) -> float:
        """
        Get the current trust score.
        
        Based on recent test results.
        """
        if not self._orchestration_history:
            return 1.0
        
        latest = self._orchestration_history[-1]
        return latest.success_rate
    
    def get_category_health(self) -> Dict[str, float]:
        """Get health score per category."""
        if not self._orchestration_history:
            return {}
        
        latest = self._orchestration_history[-1]
        return {
            cat: report.success_rate
            for cat, report in latest.categories.items()
        }
    
    def get_summary(self) -> Dict[str, Any]:
        """Get testbed summary."""
        return {
            "registered_tests": self.registry.count(),
            "categories": self.registry.get_categories(),
            "run_count": len(self._run_history),
            "orchestration_count": len(self._orchestration_history),
            "trust_score": self.get_trust_score(),
            "category_health": self.get_category_health(),
        }
    
    async def start_scheduler(self) -> None:
        """Start the test scheduler."""
        await self.scheduler.start()
    
    async def stop_scheduler(self) -> None:
        """Stop the test scheduler."""
        await self.scheduler.stop()
    
    def export_results(self, format: str = "json") -> str:
        """
        Export test results.
        
        Args:
            format: Output format (json, yaml, html)
            
        Returns:
            Formatted results string
        """
        import json
        
        data = {
            "summary": self.get_summary(),
            "runs": [r.to_dict() for r in self._run_history],
            "orchestrations": [
                {
                    "run_id": o.run_id,
                    "success_rate": o.success_rate,
                    "total_tests": o.total_tests,
                    "categories": {
                        cat: {
                            "total": r.total,
                            "passed": r.passed,
                            "success_rate": r.success_rate,
                        }
                        for cat, r in o.categories.items()
                    },
                }
                for o in self._orchestration_history
            ],
        }
        
        if format == "json":
            return json.dumps(data, indent=2, default=str)
        
        return str(data)
