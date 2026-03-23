# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Partial Pipeline Survivor
# ═══════════════════════════════════════════════════════════════════════════════
# Allows pipelines to survive partial failures.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, TypeVar

from ...core import BaseModule, Result, Ok, Err, CoreException


T = TypeVar('T')


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class StageStatus(Enum):
    """Status of a pipeline stage."""
    PENDING = auto()
    RUNNING = auto()
    SUCCEEDED = auto()
    FAILED = auto()
    SKIPPED = auto()
    DEGRADED = auto()    # Ran with fallback


class StageImportance(Enum):
    """Importance level of a stage."""
    CRITICAL = auto()    # Pipeline fails if stage fails
    IMPORTANT = auto()   # Try hard, but can continue
    OPTIONAL = auto()    # Nice to have
    DECORATIVE = auto()  # Pure enhancement


@dataclass
class StageConfig:
    """Configuration for a pipeline stage."""
    name: str
    handler: Callable[..., Any]
    importance: StageImportance = StageImportance.IMPORTANT
    fallback: Optional[Callable[..., Any]] = None
    default_value: Any = None
    timeout_seconds: float = 30.0
    retries: int = 1
    dependencies: Set[str] = field(default_factory=set)


@dataclass
class StageResult:
    """Result of a stage execution."""
    name: str
    status: StageStatus
    value: Any = None
    error: Optional[Exception] = None
    duration_ms: float = 0.0
    used_fallback: bool = False
    retry_count: int = 0


@dataclass
class SurvivalResult:
    """Result of pipeline survival execution."""
    success: bool
    final_value: Any = None
    stages: List[StageResult] = field(default_factory=list)
    critical_failures: List[str] = field(default_factory=list)
    degraded_stages: List[str] = field(default_factory=list)
    skipped_stages: List[str] = field(default_factory=list)
    total_duration_ms: float = 0.0


# ═══════════════════════════════════════════════════════════════════════════════
# PARTIAL PIPELINE SURVIVOR
# ═══════════════════════════════════════════════════════════════════════════════

class PartialPipelineSurvivor(BaseModule):
    """
    Executes pipelines with partial failure tolerance.
    
    Provides:
    - Stage importance levels
    - Automatic fallbacks
    - Dependency management
    - Graceful degradation
    
    Example:
        survivor = PartialPipelineSurvivor()
        
        survivor.add_stage(StageConfig(
            name="retrieve",
            handler=retrieve_docs,
            importance=StageImportance.IMPORTANT,
            fallback=lambda: [],
        ))
        
        survivor.add_stage(StageConfig(
            name="generate",
            handler=generate_response,
            importance=StageImportance.CRITICAL,
        ))
        
        result = await survivor.execute(query="Hello")
    """
    
    MODULE_NAME: ClassVar[str] = "PartialPipelineSurvivor"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"pipeline_survival", "fault_tolerance"}
    
    def __init__(
        self,
        stop_on_critical: bool = True,
        collect_all_results: bool = True,
        **kwargs,
    ):
        """
        Initialize pipeline survivor.
        
        Args:
            stop_on_critical: Stop pipeline if critical stage fails
            collect_all_results: Collect all stage results
            **kwargs: BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._stop_on_critical = stop_on_critical
        self._collect_all_results = collect_all_results
        self._stages: Dict[str, StageConfig] = {}
        self._stage_order: List[str] = []
    
    def add_stage(self, config: StageConfig) -> None:
        """
        Add a stage to the pipeline.
        
        Args:
            config: Stage configuration
        """
        self._stages[config.name] = config
        if config.name not in self._stage_order:
            self._stage_order.append(config.name)
    
    def remove_stage(self, name: str) -> bool:
        """Remove a stage."""
        if name in self._stages:
            del self._stages[name]
            self._stage_order.remove(name)
            return True
        return False
    
    def _topological_sort(self) -> List[str]:
        """Sort stages by dependencies."""
        # Build dependency graph
        in_degree = {name: 0 for name in self._stages}
        
        for name, config in self._stages.items():
            in_degree[name] = len(config.dependencies)
        
        # Find stages with no dependencies
        queue = [name for name, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            name = queue.pop(0)
            result.append(name)
            
            # Reduce in-degree for dependents
            for other_name, other_config in self._stages.items():
                if name in other_config.dependencies:
                    in_degree[other_name] -= 1
                    if in_degree[other_name] == 0:
                        queue.append(other_name)
        
        # If not all stages are in result, there's a cycle
        if len(result) != len(self._stages):
            # Fall back to original order
            return self._stage_order
        
        return result
    
    async def execute(
        self,
        initial_value: Any = None,
        **kwargs,
    ) -> SurvivalResult:
        """
        Execute the pipeline with survival semantics.
        
        Args:
            initial_value: Initial value passed to first stage
            **kwargs: Keyword arguments passed to all stages
            
        Returns:
            SurvivalResult with outcomes
        """
        start_time = datetime.utcnow()
        
        sorted_stages = self._topological_sort()
        stage_results: List[StageResult] = []
        stage_values: Dict[str, Any] = {}
        
        current_value = initial_value
        critical_failures: List[str] = []
        degraded_stages: List[str] = []
        skipped_stages: List[str] = []
        
        for stage_name in sorted_stages:
            config = self._stages[stage_name]
            
            # Check dependencies
            deps_met = True
            for dep in config.dependencies:
                if dep in critical_failures or dep in skipped_stages:
                    deps_met = False
                    break
            
            if not deps_met:
                skipped_stages.append(stage_name)
                stage_results.append(StageResult(
                    name=stage_name,
                    status=StageStatus.SKIPPED,
                ))
                continue
            
            # Execute stage
            result = await self._execute_stage(
                config,
                current_value,
                stage_values,
                **kwargs,
            )
            
            stage_results.append(result)
            
            if result.status == StageStatus.SUCCEEDED:
                current_value = result.value
                stage_values[stage_name] = result.value
                
            elif result.status == StageStatus.DEGRADED:
                current_value = result.value
                stage_values[stage_name] = result.value
                degraded_stages.append(stage_name)
                
            elif result.status == StageStatus.FAILED:
                if config.importance == StageImportance.CRITICAL:
                    critical_failures.append(stage_name)
                    
                    if self._stop_on_critical:
                        break
                else:
                    # Non-critical failure - use default
                    current_value = config.default_value
                    stage_values[stage_name] = config.default_value
        
        total_duration = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return SurvivalResult(
            success=len(critical_failures) == 0,
            final_value=current_value,
            stages=stage_results,
            critical_failures=critical_failures,
            degraded_stages=degraded_stages,
            skipped_stages=skipped_stages,
            total_duration_ms=total_duration,
        )
    
    async def _execute_stage(
        self,
        config: StageConfig,
        input_value: Any,
        stage_values: Dict[str, Any],
        **kwargs,
    ) -> StageResult:
        """Execute a single stage."""
        import asyncio
        
        stage_start = datetime.utcnow()
        retry_count = 0
        last_error: Optional[Exception] = None
        
        for attempt in range(config.retries):
            retry_count = attempt
            
            try:
                result = await asyncio.wait_for(
                    self._run_handler(config.handler, input_value, stage_values, **kwargs),
                    timeout=config.timeout_seconds,
                )
                
                duration = (datetime.utcnow() - stage_start).total_seconds() * 1000
                
                return StageResult(
                    name=config.name,
                    status=StageStatus.SUCCEEDED,
                    value=result,
                    duration_ms=duration,
                    retry_count=retry_count,
                )
                
            except asyncio.TimeoutError:
                last_error = TimeoutError(f"Stage {config.name} timed out")
                
            except Exception as e:
                last_error = e
        
        # All retries failed - try fallback
        if config.fallback:
            try:
                result = await asyncio.wait_for(
                    self._run_handler(config.fallback, input_value, stage_values, **kwargs),
                    timeout=config.timeout_seconds,
                )
                
                duration = (datetime.utcnow() - stage_start).total_seconds() * 1000
                
                return StageResult(
                    name=config.name,
                    status=StageStatus.DEGRADED,
                    value=result,
                    duration_ms=duration,
                    used_fallback=True,
                    retry_count=retry_count,
                )
                
            except Exception as e:
                last_error = e
        
        # Complete failure
        duration = (datetime.utcnow() - stage_start).total_seconds() * 1000
        
        return StageResult(
            name=config.name,
            status=StageStatus.FAILED,
            error=last_error,
            duration_ms=duration,
            retry_count=retry_count,
        )
    
    async def _run_handler(
        self,
        handler: Callable[..., Any],
        input_value: Any,
        stage_values: Dict[str, Any],
        **kwargs,
    ) -> Any:
        """Run a handler function."""
        # Try different signatures
        try:
            result = handler(input_value, **kwargs)
        except TypeError:
            try:
                result = handler(input_value, stage_values, **kwargs)
            except TypeError:
                result = handler(**kwargs)
        
        if hasattr(result, '__await__'):
            result = await result
        
        return result
    
    def get_stage_graph(self) -> Dict[str, List[str]]:
        """Get the dependency graph of stages."""
        graph = {}
        for name, config in self._stages.items():
            graph[name] = list(config.dependencies)
        return graph
