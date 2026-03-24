# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Test Orchestrator
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Set

from .test_context import TestResult, TestStatus
from .test_registry import TestRegistry, TestRegistration
from .test_runner import TestRunner, RunConfig, RunReport


@dataclass
class OrchestratorConfig:
    """Configuration for test orchestration."""
    # Execution
    parallel_categories: bool = True
    fail_category_on_first_failure: bool = False
    
    # Dependencies
    respect_dependencies: bool = True
    skip_on_dependency_failure: bool = True
    
    # Reporting
    aggregate_results: bool = True
    generate_summary: bool = True
    
    # Hooks
    notify_on_completion: bool = True


@dataclass
class CategoryReport:
    """Report for a single category."""
    category: str
    results: List[TestResult] = field(default_factory=list)
    
    total: int = 0
    passed: int = 0
    failed: int = 0
    
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    @property
    def success_rate(self) -> float:
        if self.total == 0:
            return 1.0
        return self.passed / self.total


@dataclass
class OrchestrationReport:
    """Report from orchestrated test run."""
    run_id: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    
    # Category reports
    categories: Dict[str, CategoryReport] = field(default_factory=dict)
    
    # Aggregate
    total_tests: int = 0
    total_passed: int = 0
    total_failed: int = 0
    
    # Execution order
    execution_order: List[str] = field(default_factory=list)
    skipped_categories: List[str] = field(default_factory=list)
    
    @property
    def success_rate(self) -> float:
        if self.total_tests == 0:
            return 1.0
        return self.total_passed / self.total_tests
    
    @property
    def all_passed(self) -> bool:
        return self.total_failed == 0


class TestOrchestrator:
    """
    Orchestrates complex test runs across categories.
    
    Provides:
    - Category-level organization
    - Dependency management between categories
    - Parallel category execution
    - Aggregate reporting
    
    Example:
        orchestrator = TestOrchestrator(registry, runner)
        
        # Define category dependencies
        orchestrator.add_dependency("agents", "cognition")
        orchestrator.add_dependency("rag", "memory")
        
        # Run all tests with orchestration
        report = await orchestrator.run_all()
    """
    
    def __init__(
        self,
        registry: TestRegistry,
        runner: TestRunner,
        config: Optional[OrchestratorConfig] = None,
    ):
        """
        Initialize the orchestrator.
        
        Args:
            registry: Test registry
            runner: Test runner
            config: Orchestration configuration
        """
        self.registry = registry
        self.runner = runner
        self.config = config or OrchestratorConfig()
        
        # Category dependencies (category -> depends on)
        self._dependencies: Dict[str, Set[str]] = {}
        
        # Hooks
        self._on_category_start: List[Callable[[str], None]] = []
        self._on_category_complete: List[Callable[[str, CategoryReport], None]] = []
    
    def add_dependency(self, category: str, depends_on: str) -> None:
        """
        Add a category dependency.
        
        Args:
            category: Category that depends on another
            depends_on: Category that must pass first
        """
        if category not in self._dependencies:
            self._dependencies[category] = set()
        self._dependencies[category].add(depends_on)
    
    def remove_dependency(self, category: str, depends_on: str) -> bool:
        """Remove a dependency."""
        if category in self._dependencies:
            self._dependencies[category].discard(depends_on)
            return True
        return False
    
    def add_category_start_hook(self, hook: Callable[[str], None]) -> None:
        """Add a category start hook."""
        self._on_category_start.append(hook)
    
    def add_category_complete_hook(
        self,
        hook: Callable[[str, CategoryReport], None],
    ) -> None:
        """Add a category complete hook."""
        self._on_category_complete.append(hook)
    
    def _get_execution_order(self, categories: List[str]) -> List[str]:
        """
        Get execution order respecting dependencies.
        
        Uses topological sort.
        """
        if not self.config.respect_dependencies:
            return categories
        
        # Build in-degree map
        in_degree = {cat: 0 for cat in categories}
        
        for cat in categories:
            deps = self._dependencies.get(cat, set())
            for dep in deps:
                if dep in categories:
                    in_degree[cat] += 1
        
        # Kahn's algorithm
        queue = [cat for cat, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            cat = queue.pop(0)
            result.append(cat)
            
            # Reduce in-degree of dependents
            for other_cat in categories:
                if cat in self._dependencies.get(other_cat, set()):
                    in_degree[other_cat] -= 1
                    if in_degree[other_cat] == 0:
                        queue.append(other_cat)
        
        # If not all categories processed, there's a cycle
        if len(result) != len(categories):
            # Return original order as fallback
            return categories
        
        return result
    
    async def run_all(
        self,
        config: Optional[RunConfig] = None,
    ) -> OrchestrationReport:
        """
        Run all tests with orchestration.
        
        Args:
            config: Run configuration
            
        Returns:
            OrchestrationReport with results
        """
        import uuid
        
        categories = self.registry.get_categories()
        return await self.run_categories(categories, config)
    
    async def run_categories(
        self,
        categories: List[str],
        config: Optional[RunConfig] = None,
    ) -> OrchestrationReport:
        """
        Run specific categories with orchestration.
        
        Args:
            categories: Categories to run
            config: Run configuration
            
        Returns:
            OrchestrationReport with results
        """
        import uuid
        
        run_config = config or RunConfig()
        
        report = OrchestrationReport(
            run_id=str(uuid.uuid4())[:8],
            started_at=datetime.utcnow(),
        )
        
        # Get execution order
        execution_order = self._get_execution_order(categories)
        report.execution_order = execution_order
        
        failed_categories: Set[str] = set()
        
        for category in execution_order:
            # Check dependencies
            if self.config.skip_on_dependency_failure:
                deps = self._dependencies.get(category, set())
                if deps.intersection(failed_categories):
                    report.skipped_categories.append(category)
                    continue
            
            # Run category
            cat_report = await self._run_category(category, run_config)
            report.categories[category] = cat_report
            
            # Update aggregates
            report.total_tests += cat_report.total
            report.total_passed += cat_report.passed
            report.total_failed += cat_report.failed
            
            if cat_report.failed > 0:
                failed_categories.add(category)
        
        report.completed_at = datetime.utcnow()
        return report
    
    async def _run_category(
        self,
        category: str,
        config: RunConfig,
    ) -> CategoryReport:
        """Run a single category."""
        # Category start hooks
        for hook in self._on_category_start:
            try:
                hook(category)
            except Exception:
                pass
        
        cat_report = CategoryReport(
            category=category,
            started_at=datetime.utcnow(),
        )
        
        # Get tests for category
        tests = self.registry.get_by_category(category)
        cat_report.total = len(tests)
        
        # Run tests
        run_report = await self.runner.run_tests(tests, config)
        
        # Collect results
        cat_report.results = run_report.results
        cat_report.passed = run_report.passed
        cat_report.failed = run_report.failed
        cat_report.completed_at = datetime.utcnow()
        
        # Category complete hooks
        for hook in self._on_category_complete:
            try:
                hook(category, cat_report)
            except Exception:
                pass
        
        return cat_report
    
    async def run_dependency_chain(
        self,
        target_category: str,
        config: Optional[RunConfig] = None,
    ) -> OrchestrationReport:
        """
        Run a category and all its dependencies.
        
        Args:
            target_category: Category to run
            config: Run configuration
            
        Returns:
            OrchestrationReport with results
        """
        # Collect all dependencies recursively
        to_run = set()
        queue = [target_category]
        
        while queue:
            cat = queue.pop(0)
            if cat in to_run:
                continue
            to_run.add(cat)
            
            deps = self._dependencies.get(cat, set())
            queue.extend(deps)
        
        return await self.run_categories(list(to_run), config)
    
    def get_dependency_graph(self) -> Dict[str, List[str]]:
        """Get the dependency graph."""
        return {cat: list(deps) for cat, deps in self._dependencies.items()}
