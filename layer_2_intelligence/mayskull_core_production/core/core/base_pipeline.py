# ═══════════════════════════════════════════════════════════════════════════════
# mayskull.core - Base Pipeline
# ═══════════════════════════════════════════════════════════════════════════════
# Foundation class for execution pipelines. Supports DAG execution, state 
# machines, and reactive streams with full observability.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from abc import abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import (
    Any,
    Callable,
    ClassVar,
    Dict,
    Generic,
    List,
    Optional,
    Set,
    TypeVar,
    Union,
)

from .base_module import BaseModule, ModuleStatus
from .types import Result, Ok, Err, ExecutionContext
from .exceptions import PipelineError, PipelineStageError, ErrorCode

# ═══════════════════════════════════════════════════════════════════════════════
# TYPE DEFINITIONS
# ═══════════════════════════════════════════════════════════════════════════════

T = TypeVar('T')
InputT = TypeVar('InputT')
OutputT = TypeVar('OutputT')


class StageStatus(Enum):
    """Stage execution status."""
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    SKIPPED = auto()
    CANCELLED = auto()


class PipelineType(Enum):
    """Type of pipeline execution."""
    LINEAR = "linear"       # Sequential execution
    DAG = "dag"            # Directed Acyclic Graph
    STATE_MACHINE = "state_machine"  # State-based transitions
    REACTIVE = "reactive"   # Event-driven


@dataclass
class StageResult:
    """Result from a pipeline stage."""
    stage_id: str
    status: StageStatus
    output: Any = None
    error: Optional[str] = None
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    duration_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def success(self) -> bool:
        """Check if stage completed successfully."""
        return self.status == StageStatus.COMPLETED


@dataclass
class PipelineStage(Generic[InputT, OutputT]):
    """Definition of a pipeline stage."""
    stage_id: str
    name: str
    handler: Callable[[InputT, ExecutionContext], Any]
    dependencies: List[str] = field(default_factory=list)
    timeout_seconds: float = 60.0
    retries: int = 0
    retry_delay_ms: float = 100.0
    condition: Optional[Callable[[Dict[str, StageResult]], bool]] = None
    on_error: str = "fail"  # fail, skip, fallback
    fallback: Optional[Callable[[InputT, ExecutionContext], Any]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineState:
    """Complete state of a pipeline execution."""
    pipeline_id: str
    status: StageStatus
    stages: Dict[str, StageResult] = field(default_factory=dict)
    current_stage: Optional[str] = None
    input_data: Any = None
    output_data: Any = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    
    @property
    def duration_ms(self) -> float:
        """Calculate total pipeline duration."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds() * 1000
        return 0.0
    
    @property
    def completed_stages(self) -> int:
        """Count completed stages."""
        return sum(1 for r in self.stages.values() if r.status == StageStatus.COMPLETED)


@dataclass
class PipelineConfig:
    """Configuration for a pipeline."""
    name: str = "Pipeline"
    pipeline_type: PipelineType = PipelineType.LINEAR
    max_parallel: int = 10
    timeout_seconds: float = 300.0
    fail_fast: bool = True
    checkpoint_enabled: bool = False
    checkpoint_path: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════════════════
# BASE PIPELINE IMPLEMENTATION
# ═══════════════════════════════════════════════════════════════════════════════

class BasePipeline(BaseModule[InputT, OutputT], Generic[InputT, OutputT]):
    """
    Foundation base class for all mayskull.core pipelines.
    
    Provides:
    - Stage definition and registration
    - Multiple execution models (linear, DAG, state machine)
    - Dependency resolution
    - Retry and fallback handling
    - Checkpointing
    - Full observability
    
    Example:
        class MyPipeline(BasePipeline[str, str]):
            async def _on_initialize(self):
                self.add_stage(PipelineStage(
                    stage_id="validate",
                    name="Validate Input",
                    handler=self._validate,
                ))
                self.add_stage(PipelineStage(
                    stage_id="process",
                    name="Process",
                    handler=self._process,
                    dependencies=["validate"],
                ))
    """
    
    MODULE_NAME: ClassVar[str] = "BasePipeline"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"pipeline", "orchestration"}
    
    def __init__(
        self,
        pipeline_config: Optional[PipelineConfig] = None,
        **kwargs,
    ):
        """
        Initialize the pipeline.
        
        Args:
            pipeline_config: Pipeline configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._pipeline_config = pipeline_config or PipelineConfig()
        self._stages: Dict[str, PipelineStage] = {}
        self._stage_order: List[str] = []
        self._state: Optional[PipelineState] = None
        
        # Execution hooks
        self._pre_stage_hooks: List[Callable[[str, Any], None]] = []
        self._post_stage_hooks: List[Callable[[str, StageResult], None]] = []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PROPERTIES
    # ═══════════════════════════════════════════════════════════════════════════
    
    @property
    def pipeline_config(self) -> PipelineConfig:
        """Get the pipeline configuration."""
        return self._pipeline_config
    
    @property
    def state(self) -> Optional[PipelineState]:
        """Get the current pipeline state."""
        return self._state
    
    @property
    def stages(self) -> List[str]:
        """Get the list of stage IDs in execution order."""
        return self._stage_order.copy()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STAGE MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_stage(self, stage: PipelineStage) -> None:
        """
        Add a stage to the pipeline.
        
        Args:
            stage: The stage to add
        """
        if stage.stage_id in self._stages:
            raise PipelineError(f"Stage '{stage.stage_id}' already exists")
        
        # Validate dependencies exist
        for dep in stage.dependencies:
            if dep not in self._stages:
                raise PipelineError(f"Dependency '{dep}' not found for stage '{stage.stage_id}'")
        
        self._stages[stage.stage_id] = stage
        self._recalculate_order()
        self._logger.debug(f"Added stage: {stage.stage_id}")
    
    def remove_stage(self, stage_id: str) -> bool:
        """
        Remove a stage from the pipeline.
        
        Args:
            stage_id: The stage ID to remove
            
        Returns:
            True if the stage was removed
        """
        if stage_id not in self._stages:
            return False
        
        # Check if other stages depend on this one
        for other_stage in self._stages.values():
            if stage_id in other_stage.dependencies:
                raise PipelineError(
                    f"Cannot remove stage '{stage_id}': "
                    f"stage '{other_stage.stage_id}' depends on it"
                )
        
        del self._stages[stage_id]
        self._recalculate_order()
        return True
    
    def _recalculate_order(self) -> None:
        """Recalculate stage execution order using topological sort."""
        if self._pipeline_config.pipeline_type == PipelineType.LINEAR:
            # Linear order based on addition sequence
            self._stage_order = list(self._stages.keys())
            return
        
        # Topological sort for DAG
        visited: Set[str] = set()
        order: List[str] = []
        
        def visit(stage_id: str) -> None:
            if stage_id in visited:
                return
            visited.add(stage_id)
            
            stage = self._stages.get(stage_id)
            if stage:
                for dep in stage.dependencies:
                    visit(dep)
                order.append(stage_id)
        
        for stage_id in self._stages:
            visit(stage_id)
        
        self._stage_order = order
    
    # ═══════════════════════════════════════════════════════════════════════════
    # MAIN EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: InputT,
        context: ExecutionContext,
    ) -> Result[OutputT, Exception]:
        """
        Execute the pipeline with the given input.
        
        Args:
            input: The pipeline input
            context: Execution context
            
        Returns:
            Result containing the pipeline output or an error
        """
        # Initialize pipeline state
        self._state = PipelineState(
            pipeline_id=str(uuid.uuid4()),
            status=StageStatus.RUNNING,
            input_data=input,
            started_at=datetime.utcnow(),
        )
        
        await self._emit_event("pipeline_started", {"stage_count": len(self._stages)})
        
        try:
            # Execute based on pipeline type
            if self._pipeline_config.pipeline_type == PipelineType.LINEAR:
                result = await self._execute_linear(input, context)
            elif self._pipeline_config.pipeline_type == PipelineType.DAG:
                result = await self._execute_dag(input, context)
            elif self._pipeline_config.pipeline_type == PipelineType.STATE_MACHINE:
                result = await self._execute_state_machine(input, context)
            else:
                result = await self._execute_linear(input, context)
            
            self._state.status = StageStatus.COMPLETED
            self._state.output_data = result
            self._state.completed_at = datetime.utcnow()
            
            await self._emit_event("pipeline_completed", {
                "duration_ms": self._state.duration_ms,
                "completed_stages": self._state.completed_stages,
            })
            
            return Ok(result)
            
        except Exception as e:
            self._state.status = StageStatus.FAILED
            self._state.error = str(e)
            self._state.completed_at = datetime.utcnow()
            
            await self._emit_event("pipeline_failed", {"error": str(e)})
            
            return Err(PipelineError(f"Pipeline execution failed: {e}", cause=e))
    
    async def _execute_linear(
        self,
        input: InputT,
        context: ExecutionContext,
    ) -> OutputT:
        """Execute stages linearly."""
        current_data = input
        
        for stage_id in self._stage_order:
            stage = self._stages[stage_id]
            self._state.current_stage = stage_id
            
            # Check condition
            if stage.condition and not stage.condition(self._state.stages):
                self._state.stages[stage_id] = StageResult(
                    stage_id=stage_id,
                    status=StageStatus.SKIPPED,
                )
                continue
            
            # Execute stage
            result = await self._execute_stage(stage, current_data, context)
            
            if not result.success:
                if self._pipeline_config.fail_fast:
                    raise PipelineStageError(
                        f"Stage '{stage_id}' failed: {result.error}",
                        stage_id=stage_id,
                    )
            else:
                current_data = result.output
        
        return current_data
    
    async def _execute_dag(
        self,
        input: InputT,
        context: ExecutionContext,
    ) -> OutputT:
        """Execute stages as a DAG with parallelism."""
        # Track completed stages
        completed: Dict[str, StageResult] = {}
        stage_outputs: Dict[str, Any] = {"__input__": input}
        
        # Get stages that can run (all dependencies satisfied)
        def get_runnable() -> List[str]:
            runnable = []
            for stage_id, stage in self._stages.items():
                if stage_id in completed:
                    continue
                if all(dep in completed for dep in stage.dependencies):
                    runnable.append(stage_id)
            return runnable
        
        while len(completed) < len(self._stages):
            runnable = get_runnable()
            
            if not runnable:
                # Deadlock or all done
                break
            
            # Execute runnable stages in parallel (up to max_parallel)
            batch = runnable[:self._pipeline_config.max_parallel]
            
            async def run_stage(stage_id: str) -> tuple[str, StageResult]:
                stage = self._stages[stage_id]
                # Gather inputs from dependencies
                if stage.dependencies:
                    stage_input = {dep: stage_outputs.get(dep) for dep in stage.dependencies}
                else:
                    stage_input = input
                
                result = await self._execute_stage(stage, stage_input, context)
                return stage_id, result
            
            results = await asyncio.gather(
                *(run_stage(sid) for sid in batch),
                return_exceptions=True,
            )
            
            for item in results:
                if isinstance(item, Exception):
                    if self._pipeline_config.fail_fast:
                        raise item
                    continue
                    
                stage_id, result = item
                completed[stage_id] = result
                if result.success:
                    stage_outputs[stage_id] = result.output
        
        # Return the output of the last stage
        if self._stage_order:
            last_stage = self._stage_order[-1]
            return stage_outputs.get(last_stage)
        return input
    
    async def _execute_state_machine(
        self,
        input: InputT,
        context: ExecutionContext,
    ) -> OutputT:
        """Execute as a state machine with transitions."""
        # State machine execution defers to subclass implementation
        return await self._run_state_machine(input, context)
    
    async def _execute_stage(
        self,
        stage: PipelineStage,
        input: Any,
        context: ExecutionContext,
    ) -> StageResult:
        """Execute a single stage with retries and fallback."""
        result = StageResult(
            stage_id=stage.stage_id,
            status=StageStatus.RUNNING,
            start_time=datetime.utcnow(),
        )
        
        # Pre-stage hooks
        for hook in self._pre_stage_hooks:
            hook(stage.stage_id, input)
        
        await self._emit_event("stage_started", {"stage_id": stage.stage_id})
        
        last_error: Optional[Exception] = None
        
        for attempt in range(stage.retries + 1):
            try:
                # Execute with timeout
                async with asyncio.timeout(stage.timeout_seconds):
                    output = stage.handler(input, context)
                    if asyncio.iscoroutine(output):
                        output = await output
                
                result.status = StageStatus.COMPLETED
                result.output = output
                break
                
            except asyncio.TimeoutError:
                last_error = asyncio.TimeoutError(f"Stage '{stage.stage_id}' timed out")
                
            except Exception as e:
                last_error = e
            
            # Retry delay
            if attempt < stage.retries:
                await asyncio.sleep(stage.retry_delay_ms / 1000)
        
        if result.status != StageStatus.COMPLETED:
            result.status = StageStatus.FAILED
            result.error = str(last_error)
            
            # Try fallback
            if stage.on_error == "fallback" and stage.fallback:
                try:
                    output = stage.fallback(input, context)
                    if asyncio.iscoroutine(output):
                        output = await output
                    result.status = StageStatus.COMPLETED
                    result.output = output
                    result.metadata["used_fallback"] = True
                except Exception as e:
                    result.error = f"Fallback also failed: {e}"
            elif stage.on_error == "skip":
                result.status = StageStatus.SKIPPED
        
        result.end_time = datetime.utcnow()
        result.duration_ms = (result.end_time - result.start_time).total_seconds() * 1000
        
        # Store result
        self._state.stages[stage.stage_id] = result
        
        # Post-stage hooks
        for hook in self._post_stage_hooks:
            hook(stage.stage_id, result)
        
        await self._emit_event("stage_completed", {
            "stage_id": stage.stage_id,
            "status": result.status.name,
            "duration_ms": result.duration_ms,
        })
        
        return result
    
    # ═══════════════════════════════════════════════════════════════════════════
    # HOOKS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def add_pre_stage_hook(self, hook: Callable[[str, Any], None]) -> None:
        """Add a hook that runs before each stage."""
        self._pre_stage_hooks.append(hook)
    
    def add_post_stage_hook(self, hook: Callable[[str, StageResult], None]) -> None:
        """Add a hook that runs after each stage."""
        self._post_stage_hooks.append(hook)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # ABSTRACT/OPTIONAL METHODS
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _run_state_machine(
        self,
        input: InputT,
        context: ExecutionContext,
    ) -> OutputT:
        """
        Run state machine execution.
        
        Override this for state machine pipelines.
        
        Args:
            input: The pipeline input
            context: Execution context
            
        Returns:
            The final output
        """
        # Default to linear execution
        return await self._execute_linear(input, context)
