# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Test Scheduler
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional, Set

from .test_registry import TestRegistry
from .test_runner import TestRunner, RunConfig, RunReport


class ScheduleType(Enum):
    """Types of scheduled runs."""
    IMMEDIATE = auto()
    INTERVAL = auto()
    CRON = auto()
    ON_CHANGE = auto()
    ON_DEPLOY = auto()


@dataclass
class ScheduleConfig:
    """Configuration for a scheduled test run."""
    name: str
    schedule_type: ScheduleType = ScheduleType.IMMEDIATE
    
    # Timing
    interval: Optional[timedelta] = None
    cron_expression: Optional[str] = None
    
    # What to run
    categories: Optional[Set[str]] = None
    tags: Optional[Set[str]] = None
    
    # Run config
    run_config: RunConfig = field(default_factory=RunConfig)
    
    # State
    enabled: bool = True
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None


@dataclass
class ScheduledRun:
    """A scheduled test run."""
    schedule_id: str
    config: ScheduleConfig
    scheduled_for: datetime
    report: Optional[RunReport] = None
    status: str = "pending"  # pending, running, completed, failed


class TestScheduler:
    """
    Schedules and manages test runs.
    
    Supports:
    - Immediate runs
    - Interval-based scheduling
    - Cron expressions
    - Change-triggered runs
    - Deployment-triggered runs
    
    Example:
        scheduler = TestScheduler(registry, runner)
        
        # Schedule nightly cognition tests
        scheduler.schedule(ScheduleConfig(
            name="nightly_cognition",
            schedule_type=ScheduleType.INTERVAL,
            interval=timedelta(hours=24),
            categories={"cognition"},
        ))
        
        # Start the scheduler
        await scheduler.start()
    """
    
    def __init__(
        self,
        registry: TestRegistry,
        runner: TestRunner,
    ):
        """
        Initialize the scheduler.
        
        Args:
            registry: Test registry
            runner: Test runner
        """
        self.registry = registry
        self.runner = runner
        
        self._schedules: Dict[str, ScheduleConfig] = {}
        self._history: List[ScheduledRun] = []
        self._running = False
        self._task: Optional[asyncio.Task] = None
        
        # Callbacks
        self._on_complete: List[Callable[[RunReport], None]] = []
        self._on_failure: List[Callable[[RunReport], None]] = []
    
    def schedule(self, config: ScheduleConfig) -> str:
        """
        Add a scheduled run.
        
        Args:
            config: Schedule configuration
            
        Returns:
            Schedule ID
        """
        import uuid
        schedule_id = f"sched-{uuid.uuid4().hex[:8]}"
        
        # Calculate next run time
        if config.schedule_type == ScheduleType.IMMEDIATE:
            config.next_run = datetime.utcnow()
        elif config.schedule_type == ScheduleType.INTERVAL:
            config.next_run = datetime.utcnow() + (config.interval or timedelta(hours=1))
        
        self._schedules[schedule_id] = config
        return schedule_id
    
    def unschedule(self, schedule_id: str) -> bool:
        """Remove a scheduled run."""
        if schedule_id in self._schedules:
            del self._schedules[schedule_id]
            return True
        return False
    
    def add_complete_callback(self, callback: Callable[[RunReport], None]) -> None:
        """Add a completion callback."""
        self._on_complete.append(callback)
    
    def add_failure_callback(self, callback: Callable[[RunReport], None]) -> None:
        """Add a failure callback."""
        self._on_failure.append(callback)
    
    async def run_now(
        self,
        categories: Optional[Set[str]] = None,
        tags: Optional[Set[str]] = None,
        config: Optional[RunConfig] = None,
    ) -> RunReport:
        """
        Run tests immediately.
        
        Args:
            categories: Categories to run
            tags: Tags to filter by
            config: Run configuration
            
        Returns:
            RunReport with results
        """
        cfg = config or RunConfig()
        cfg.categories = categories
        cfg.tags = tags
        
        # Get tests to run
        if categories:
            tests = []
            for cat in categories:
                tests.extend(self.registry.get_by_category(cat))
        elif tags:
            tests = self.registry.get_by_tags(tags)
        else:
            tests = self.registry.get_all()
        
        report = await self.runner.run_tests(tests, cfg)
        
        # Callbacks
        for callback in self._on_complete:
            try:
                callback(report)
            except Exception:
                pass
        
        if not report.all_passed:
            for callback in self._on_failure:
                try:
                    callback(report)
                except Exception:
                    pass
        
        return report
    
    async def start(self) -> None:
        """Start the scheduler loop."""
        if self._running:
            return
        
        self._running = True
        self._task = asyncio.create_task(self._scheduler_loop())
    
    async def stop(self) -> None:
        """Stop the scheduler."""
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
    
    async def _scheduler_loop(self) -> None:
        """Main scheduler loop."""
        while self._running:
            now = datetime.utcnow()
            
            for schedule_id, config in list(self._schedules.items()):
                if not config.enabled:
                    continue
                
                if config.next_run and config.next_run <= now:
                    # Time to run
                    await self._execute_schedule(schedule_id, config)
                    
                    # Update next run
                    config.last_run = now
                    if config.schedule_type == ScheduleType.INTERVAL:
                        config.next_run = now + (config.interval or timedelta(hours=1))
                    elif config.schedule_type == ScheduleType.IMMEDIATE:
                        config.next_run = None  # Only run once
            
            # Sleep before next check
            await asyncio.sleep(1)
    
    async def _execute_schedule(
        self,
        schedule_id: str,
        config: ScheduleConfig,
    ) -> None:
        """Execute a scheduled run."""
        run = ScheduledRun(
            schedule_id=schedule_id,
            config=config,
            scheduled_for=datetime.utcnow(),
            status="running",
        )
        
        self._history.append(run)
        
        try:
            report = await self.run_now(
                categories=config.categories,
                tags=config.tags,
                config=config.run_config,
            )
            
            run.report = report
            run.status = "completed" if report.all_passed else "failed"
            
        except Exception as e:
            run.status = "error"
    
    def trigger_on_change(self, changed_files: List[str]) -> None:
        """
        Trigger change-based schedules.
        
        Args:
            changed_files: List of changed file paths
        """
        for config in self._schedules.values():
            if config.schedule_type == ScheduleType.ON_CHANGE:
                config.next_run = datetime.utcnow()
    
    def trigger_on_deploy(self) -> None:
        """Trigger deployment-based schedules."""
        for config in self._schedules.values():
            if config.schedule_type == ScheduleType.ON_DEPLOY:
                config.next_run = datetime.utcnow()
    
    def get_history(
        self,
        limit: int = 100,
    ) -> List[ScheduledRun]:
        """Get run history."""
        return self._history[-limit:]
    
    def get_schedules(self) -> Dict[str, ScheduleConfig]:
        """Get all schedules."""
        return self._schedules.copy()
