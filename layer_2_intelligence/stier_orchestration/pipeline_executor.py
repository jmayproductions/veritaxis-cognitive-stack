# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Pipeline Executor
# ═══════════════════════════════════════════════════════════════════════════════
# Executes multi-stage pipelines with DAG support.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class StageStatus(Enum):
    """Status of a pipeline stage."""
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    SKIPPED = auto()


@dataclass
class StageResult:
    """Result from a stage execution."""
    stage_id: str
    status: StageStatus
    output: Any = None
    error: Optional[str] = None
    duration_ms: float = 0.0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


@dataclass
class PipelineStage:
    """A stage in the pipeline."""
    id: str
    name: str
    handler: Callable[..., Any]
    dependencies: List[str] = field(default_factory=list)
    timeout_seconds: float = 300.0
    retry_count: int = 0
    skip_on_fail: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineConfig:
    """Configuration for pipeline execution."""
    max_parallel: int = 10
    fail_fast: bool = True
    timeout_seconds: float = 3600.0  # 1 hour total


# ═══════════════════════════════════════════════════════════════════════════════
# PIPELINE EXECUTOR
# ═══════════════════════════════════════════════════════════════════════════════

class PipelineExecutor(BaseModule[Dict[str, Any], Dict[str, StageResult]]):
    """
    Executes multi-stage pipelines with DAG support.
    
    Features:
    - Parallel execution of independent stages
    - Dependency resolution
    - Retry and timeout handling
    - Progress tracking
    
    Example:
        executor = PipelineExecutor()
        
        executor.add_stage(PipelineStage(
            id="fetch",
            name="Fetch Data",
            handler=fetch_data,
        ))
        
        executor.add_stage(PipelineStage(
            id="process",
            name="Process Data",
            handler=process_data,
            dependencies=["fetch"],
        ))
        
        async with executor.lifecycle() as e:
            results = await e.run({"input": "data"})
    """
    
    MODULE_NAME: ClassVar[str] = "PipelineExecutor"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"orchestration", "pipeline"}
    
    def __init__(
        self,
        config: Optional[PipelineConfig] = None,
        **kwargs,
    ):
        """Initialize the pipeline executor."""
        super().__init__(**kwargs)
        
        self._config = config or PipelineConfig()
        self._stages: Dict[str, PipelineStage] = {}
        self._results: Dict[str, StageResult] = {}
        self._completed: Set[str] = set()
    
    def add_stage(self, stage: PipelineStage) -> None:
        """Add a stage to the pipeline."""
        self._stages[stage.id] = stage
    
    def add_stages(self, stages: List[PipelineStage]) -> None:
        """Add multiple stages."""
        for stage in stages:
            self.add_stage(stage)
    
    def _validate_dag(self) -> Optional[str]:
        """Validate the pipeline is a valid DAG. Returns error if invalid."""
        # Check all dependencies exist
        for stage in self._stages.values():
            for dep in stage.dependencies:
                if dep not in self._stages:
                    return f"Stage '{stage.id}' depends on unknown stage '{dep}'"
        
        # Check for cycles using DFS
        visited = set()
        rec_stack = set()
        
        def has_cycle(stage_id: str) -> bool:
            visited.add(stage_id)
            rec_stack.add(stage_id)
            
            for dep in self._stages[stage_id].dependencies:
                if dep not in visited:
                    if has_cycle(dep):
                        return True
                elif dep in rec_stack:
                    return True
            
            rec_stack.remove(stage_id)
            return False
        
        for stage_id in self._stages:
            if stage_id not in visited:
                if has_cycle(stage_id):
                    return f"Cycle detected in pipeline"
        
        return None
    
    def _get_ready_stages(self) -> List[str]:
        """Get stages that are ready to run."""
        ready = []
        for stage_id, stage in self._stages.items():
            if stage_id in self._completed:
                continue
            if stage_id in self._results and self._results[stage_id].status == StageStatus.RUNNING:
                continue
            
            # Check dependencies
            deps_met = all(
                dep in self._completed 
                for dep in stage.dependencies
            )
            
            if deps_met:
                ready.append(stage_id)
        
        return ready
    
    async def _run_stage(
        self,
        stage: PipelineStage,
        inputs: Dict[str, Any],
    ) -> StageResult:
        """Run a single stage."""
        started_at = datetime.utcnow()
        
        # Get outputs from dependencies
        dep_outputs = {
            dep: self._results[dep].output
            for dep in stage.dependencies
            if dep in self._results and self._results[dep].status == StageStatus.COMPLETED
        }
        
        # Merge with inputs
        stage_input = {**inputs, "dependencies": dep_outputs}
        
        attempts = 0
        last_error = None
        
        while attempts <= stage.retry_count:
            try:
                # Run with timeout
                if asyncio.iscoroutinefunction(stage.handler):
                    output = await asyncio.wait_for(
                        stage.handler(stage_input),
                        timeout=stage.timeout_seconds,
                    )
                else:
                    output = await asyncio.wait_for(
                        asyncio.get_event_loop().run_in_executor(
                            None, stage.handler, stage_input
                        ),
                        timeout=stage.timeout_seconds,
                    )
                
                completed_at = datetime.utcnow()
                return StageResult(
                    stage_id=stage.id,
                    status=StageStatus.COMPLETED,
                    output=output,
                    duration_ms=(completed_at - started_at).total_seconds() * 1000,
                    started_at=started_at,
                    completed_at=completed_at,
                )
                
            except asyncio.TimeoutError:
                last_error = f"Stage timed out after {stage.timeout_seconds}s"
            except Exception as e:
                last_error = str(e)
            
            attempts += 1
        
        completed_at = datetime.utcnow()
        return StageResult(
            stage_id=stage.id,
            status=StageStatus.FAILED,
            error=last_error,
            duration_ms=(completed_at - started_at).total_seconds() * 1000,
            started_at=started_at,
            completed_at=completed_at,
        )
    
    async def run(
        self,
        inputs: Optional[Dict[str, Any]] = None,
    ) -> Result[Dict[str, StageResult], Exception]:
        """
        Run the pipeline.
        
        Args:
            inputs: Initial inputs to the pipeline
            
        Returns:
            Result containing stage results or error
        """
        inputs = inputs or {}
        self._results.clear()
        self._completed.clear()
        
        # Validate
        validation_error = self._validate_dag()
        if validation_error:
            return Err(CoreException(validation_error))
        
        if not self._stages:
            return Ok({})
        
        try:
            while len(self._completed) < len(self._stages):
                ready = self._get_ready_stages()
                
                if not ready:
                    # Check for failures blocking progress
                    failed_stages = [
                        sid for sid, result in self._results.items()
                        if result.status == StageStatus.FAILED
                    ]
                    if failed_stages and self._config.fail_fast:
                        return Err(CoreException(
                            f"Pipeline failed at stages: {failed_stages}"
                        ))
                    break
                
                # Run ready stages in parallel
                tasks = []
                for stage_id in ready[:self._config.max_parallel]:
                    stage = self._stages[stage_id]
                    self._results[stage_id] = StageResult(
                        stage_id=stage_id,
                        status=StageStatus.RUNNING,
                        started_at=datetime.utcnow(),
                    )
                    tasks.append(self._run_stage(stage, inputs))
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for result in results:
                    if isinstance(result, Exception):
                        # Should not happen as we catch in _run_stage
                        continue
                    
                    self._results[result.stage_id] = result
                    
                    if result.status == StageStatus.COMPLETED:
                        self._completed.add(result.stage_id)
                    elif result.status == StageStatus.FAILED:
                        stage = self._stages[result.stage_id]
                        if stage.skip_on_fail:
                            self._completed.add(result.stage_id)
                        elif self._config.fail_fast:
                            return Err(CoreException(
                                f"Stage '{result.stage_id}' failed: {result.error}"
                            ))
            
            return Ok(self._results)
            
        except Exception as e:
            return Err(CoreException(f"Pipeline execution failed: {e}", cause=e))
    
    async def _execute(
        self,
        input: Dict[str, Any],
        context: ExecutionContext,
    ) -> Result[Dict[str, StageResult], Exception]:
        """Execute via BaseModule interface."""
        return await self.run(input)
