# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Test Runner
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import traceback
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional, Set

from .test_context import BaseTest, TestContext, TestResult, TestStatus
from .test_registry import TestRegistration


@dataclass
class RunConfig:
    """Configuration for test execution."""
    parallel: bool = False
    max_parallel: int = 4
    timeout_seconds: float = 60.0
    fail_fast: bool = False
    retry_failed: bool = False
    max_retries: int = 2
    
    # Filtering
    categories: Optional[Set[str]] = None
    tags: Optional[Set[str]] = None
    exclude_tags: Optional[Set[str]] = None
    
    # Reporting
    verbose: bool = False
    capture_output: bool = True


@dataclass
class RunReport:
    """Report from a test run."""
    run_id: str
    started_at: datetime
    completed_at: Optional[datetime] = None
    
    # Results
    results: List[TestResult] = field(default_factory=list)
    
    # Summary
    total: int = 0
    passed: int = 0
    failed: int = 0
    errors: int = 0
    skipped: int = 0
    
    # Timing
    duration_ms: float = 0.0
    
    # Metadata
    config: Optional[RunConfig] = None
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate."""
        executed = self.total - self.skipped
        if executed == 0:
            return 1.0
        return self.passed / executed
    
    @property
    def all_passed(self) -> bool:
        """Check if all tests passed."""
        return self.failed == 0 and self.errors == 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "run_id": self.run_id,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "total": self.total,
            "passed": self.passed,
            "failed": self.failed,
            "errors": self.errors,
            "skipped": self.skipped,
            "success_rate": self.success_rate,
            "duration_ms": self.duration_ms,
            "results": [r.to_dict() for r in self.results],
        }


class TestRunner:
    """
    Executes intelligence tests.
    
    Supports parallel execution, retries, and comprehensive reporting.
    
    Example:
        runner = TestRunner(core)
        
        report = await runner.run_tests(registrations)
        
        if report.all_passed:
            print("All tests passed!")
    """
    
    def __init__(
        self,
        core: Any,
        config: Optional[RunConfig] = None,
    ):
        """
        Initialize the runner.
        
        Args:
            core: S_TIER_LLM_CORE instance
            config: Run configuration
        """
        self.core = core
        self.config = config or RunConfig()
        
        # Hooks
        self._before_test: List[Callable[[BaseTest], None]] = []
        self._after_test: List[Callable[[BaseTest, TestResult], None]] = []
        self._on_failure: List[Callable[[BaseTest, TestResult], None]] = []
    
    def add_before_hook(self, hook: Callable[[BaseTest], None]) -> None:
        """Add a before-test hook."""
        self._before_test.append(hook)
    
    def add_after_hook(self, hook: Callable[[BaseTest, TestResult], None]) -> None:
        """Add an after-test hook."""
        self._after_test.append(hook)
    
    def add_failure_hook(self, hook: Callable[[BaseTest, TestResult], None]) -> None:
        """Add a failure hook."""
        self._on_failure.append(hook)
    
    async def run_tests(
        self,
        registrations: List[TestRegistration],
        config: Optional[RunConfig] = None,
    ) -> RunReport:
        """
        Run a list of tests.
        
        Args:
            registrations: Tests to run
            config: Optional config override
            
        Returns:
            RunReport with results
        """
        import uuid
        
        cfg = config or self.config
        
        report = RunReport(
            run_id=str(uuid.uuid4())[:8],
            started_at=datetime.utcnow(),
            config=cfg,
        )
        
        # Filter tests
        tests_to_run = self._filter_tests(registrations, cfg)
        report.total = len(tests_to_run)
        
        if cfg.parallel:
            results = await self._run_parallel(tests_to_run, cfg)
        else:
            results = await self._run_sequential(tests_to_run, cfg)
        
        # Collect results
        for result in results:
            report.results.append(result)
            
            if result.status == TestStatus.PASSED:
                report.passed += 1
            elif result.status == TestStatus.FAILED:
                report.failed += 1
            elif result.status == TestStatus.ERROR:
                report.errors += 1
            elif result.status == TestStatus.SKIPPED:
                report.skipped += 1
        
        report.completed_at = datetime.utcnow()
        report.duration_ms = (
            report.completed_at - report.started_at
        ).total_seconds() * 1000
        
        return report
    
    def _filter_tests(
        self,
        registrations: List[TestRegistration],
        config: RunConfig,
    ) -> List[TestRegistration]:
        """Filter tests based on config."""
        result = []
        
        for reg in registrations:
            if not reg.enabled:
                continue
            
            # Filter by category
            if config.categories and reg.category not in config.categories:
                continue
            
            # Filter by tags
            if config.tags and not config.tags.intersection(reg.tags):
                continue
            
            # Exclude tags
            if config.exclude_tags and config.exclude_tags.intersection(reg.tags):
                continue
            
            result.append(reg)
        
        return result
    
    async def _run_sequential(
        self,
        registrations: List[TestRegistration],
        config: RunConfig,
    ) -> List[TestResult]:
        """Run tests sequentially."""
        results = []
        
        for reg in registrations:
            result = await self._run_single_test(reg, config)
            results.append(result)
            
            if config.fail_fast and not result.passed:
                break
        
        return results
    
    async def _run_parallel(
        self,
        registrations: List[TestRegistration],
        config: RunConfig,
    ) -> List[TestResult]:
        """Run tests in parallel."""
        semaphore = asyncio.Semaphore(config.max_parallel)
        
        async def run_with_semaphore(reg: TestRegistration) -> TestResult:
            async with semaphore:
                return await self._run_single_test(reg, config)
        
        tasks = [run_with_semaphore(reg) for reg in registrations]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to error results
        final_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                final_results.append(TestResult(
                    test_name=registrations[i].name,
                    test_category=registrations[i].category,
                    status=TestStatus.ERROR,
                    passed=False,
                    message=str(result),
                    error=result,
                ))
            else:
                final_results.append(result)
        
        return final_results
    
    async def _run_single_test(
        self,
        registration: TestRegistration,
        config: RunConfig,
    ) -> TestResult:
        """Run a single test."""
        test = registration.test_class()
        
        ctx = TestContext(
            core=self.core,
            test_id=f"{registration.category}.{registration.name}",
            timeout_seconds=test.timeout_seconds or config.timeout_seconds,
        )
        
        # Before hooks
        for hook in self._before_test:
            try:
                hook(test)
            except Exception:
                pass
        
        start_time = datetime.utcnow()
        result: Optional[TestResult] = None
        retries = 0
        max_retries = test.retries if test.retries > 0 else (
            config.max_retries if config.retry_failed else 0
        )
        
        while retries <= max_retries:
            try:
                # Setup
                await test.setup(ctx)
                
                # Execute with timeout
                result = await asyncio.wait_for(
                    test.execute(ctx),
                    timeout=ctx.timeout_seconds,
                )
                
                # Teardown
                await test.teardown(ctx)
                
                if result.passed or not config.retry_failed:
                    break
                
                retries += 1
                
            except asyncio.TimeoutError:
                result = TestResult(
                    test_name=test.name,
                    test_category=test.category,
                    status=TestStatus.TIMEOUT,
                    passed=False,
                    message=f"Test timed out after {ctx.timeout_seconds}s",
                )
                break
                
            except Exception as e:
                result = TestResult(
                    test_name=test.name,
                    test_category=test.category,
                    status=TestStatus.ERROR,
                    passed=False,
                    message=str(e),
                    error=e,
                    traceback=traceback.format_exc(),
                )
                
                if retries < max_retries:
                    retries += 1
                else:
                    break
        
        # Set timing
        if result:
            result.duration_ms = (
                datetime.utcnow() - start_time
            ).total_seconds() * 1000
        
        # After hooks
        for hook in self._after_test:
            try:
                hook(test, result)
            except Exception:
                pass
        
        # Failure hooks
        if result and not result.passed:
            for hook in self._on_failure:
                try:
                    hook(test, result)
                except Exception:
                    pass
        
        return result or TestResult(
            test_name=test.name,
            test_category=test.category,
            status=TestStatus.ERROR,
            passed=False,
            message="No result produced",
        )
