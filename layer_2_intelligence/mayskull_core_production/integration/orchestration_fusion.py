"""
MaySkull Orchestration Fusion v1.0.0

Unified orchestration with pipeline management,
workflow coordination, and execution engine.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Callable, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
import asyncio
from collections import defaultdict
from enum import Enum

from .schemas import (
    FusionState, FusionResult
)


class StepStatus(Enum):
    """Step execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


class PipelineStatus(Enum):
    """Pipeline execution status"""
    DRAFT = "draft"
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class PipelineStep:
    """Step in a pipeline"""
    step_id: UUID
    name: str
    step_type: str
    handler: str  # Handler identifier
    config: Dict[str, Any] = field(default_factory=dict)
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)
    dependencies: List[UUID] = field(default_factory=list)
    retry_config: Dict[str, Any] = field(default_factory=dict)
    timeout_seconds: int = 300
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Pipeline:
    """Orchestration pipeline"""
    pipeline_id: UUID
    name: str
    version: str
    steps: List[PipelineStep] = field(default_factory=list)
    triggers: List[Dict[str, Any]] = field(default_factory=list)
    variables: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class StepExecution:
    """Execution record for a step"""
    execution_id: UUID
    step_id: UUID
    run_id: UUID
    status: StepStatus = StepStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    inputs: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    retries: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineRun:
    """Execution run of a pipeline"""
    run_id: UUID
    pipeline_id: UUID
    status: PipelineStatus = PipelineStatus.PENDING
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    step_executions: Dict[UUID, StepExecution] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    trigger: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class Workflow:
    """High-level workflow composed of pipelines"""
    workflow_id: UUID
    name: str
    version: str
    pipelines: List[UUID] = field(default_factory=list)
    pipeline_order: List[UUID] = field(default_factory=list)
    variables: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class OrchestrationFusionEngine:
    """
    MaySkull Orchestration Fusion Engine
    
    Provides:
    - Unified pipeline management
    - Workflow coordination
    - Execution engine
    - Step handlers
    - Trigger management
    """
    
    def __init__(self):
        self._pipelines: Dict[UUID, Pipeline] = {}
        self._workflows: Dict[UUID, Workflow] = {}
        self._runs: Dict[UUID, PipelineRun] = {}
        
        self._handlers: Dict[str, Callable] = {}
        self._triggers: Dict[str, List[Callable]] = defaultdict(list)
        
        self._pipeline_index: Dict[str, UUID] = {}  # name -> id
        self._lock = threading.RLock()
        self._async_lock = asyncio.Lock()
        
        # Execution queue
        self._execution_queue: List[Tuple[UUID, UUID]] = []  # (run_id, step_id)
    
    # =========================================================================
    # PIPELINE MANAGEMENT
    # =========================================================================
    
    def create_pipeline(
        self,
        name: str,
        version: str = "1.0.0",
        variables: Optional[Dict[str, Any]] = None,
        triggers: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Pipeline:
        """Create a pipeline"""
        with self._lock:
            pipeline = Pipeline(
                pipeline_id=uuid4(),
                name=name,
                version=version,
                variables=variables or {},
                triggers=triggers or [],
                metadata=metadata or {}
            )
            
            self._pipelines[pipeline.pipeline_id] = pipeline
            self._pipeline_index[name] = pipeline.pipeline_id
            
            return pipeline
    
    def get_pipeline(self, pipeline_id: UUID) -> Optional[Pipeline]:
        """Get pipeline by ID"""
        return self._pipelines.get(pipeline_id)
    
    def get_pipeline_by_name(self, name: str) -> Optional[Pipeline]:
        """Get pipeline by name"""
        pipeline_id = self._pipeline_index.get(name)
        if pipeline_id:
            return self._pipelines.get(pipeline_id)
        return None
    
    def list_pipelines(self) -> List[Pipeline]:
        """List all pipelines"""
        return list(self._pipelines.values())
    
    def update_pipeline(
        self,
        pipeline_id: UUID,
        variables: Optional[Dict[str, Any]] = None,
        triggers: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[Pipeline]:
        """Update pipeline"""
        with self._lock:
            pipeline = self._pipelines.get(pipeline_id)
            if not pipeline:
                return None
            
            if variables is not None:
                pipeline.variables.update(variables)
            if triggers is not None:
                pipeline.triggers = triggers
            if metadata is not None:
                pipeline.metadata.update(metadata)
            
            return pipeline
    
    def delete_pipeline(self, pipeline_id: UUID) -> bool:
        """Delete pipeline"""
        with self._lock:
            pipeline = self._pipelines.get(pipeline_id)
            if not pipeline:
                return False
            
            self._pipeline_index.pop(pipeline.name, None)
            del self._pipelines[pipeline_id]
            return True
    
    # =========================================================================
    # STEP MANAGEMENT
    # =========================================================================
    
    def add_step(
        self,
        pipeline_id: UUID,
        name: str,
        step_type: str,
        handler: str,
        config: Optional[Dict[str, Any]] = None,
        inputs: Optional[List[str]] = None,
        outputs: Optional[List[str]] = None,
        dependencies: Optional[List[UUID]] = None,
        timeout_seconds: int = 300,
        retry_config: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[PipelineStep]:
        """Add step to pipeline"""
        with self._lock:
            pipeline = self._pipelines.get(pipeline_id)
            if not pipeline:
                return None
            
            step = PipelineStep(
                step_id=uuid4(),
                name=name,
                step_type=step_type,
                handler=handler,
                config=config or {},
                inputs=inputs or [],
                outputs=outputs or [],
                dependencies=dependencies or [],
                timeout_seconds=timeout_seconds,
                retry_config=retry_config or {},
                metadata=metadata or {}
            )
            
            pipeline.steps.append(step)
            return step
    
    def get_step(self, pipeline_id: UUID, step_id: UUID) -> Optional[PipelineStep]:
        """Get step from pipeline"""
        pipeline = self._pipelines.get(pipeline_id)
        if not pipeline:
            return None
        
        for step in pipeline.steps:
            if step.step_id == step_id:
                return step
        return None
    
    def remove_step(self, pipeline_id: UUID, step_id: UUID) -> bool:
        """Remove step from pipeline"""
        with self._lock:
            pipeline = self._pipelines.get(pipeline_id)
            if not pipeline:
                return False
            
            pipeline.steps = [s for s in pipeline.steps if s.step_id != step_id]
            
            # Remove from dependencies
            for step in pipeline.steps:
                if step_id in step.dependencies:
                    step.dependencies.remove(step_id)
            
            return True
    
    # =========================================================================
    # HANDLERS
    # =========================================================================
    
    def register_handler(
        self,
        handler_id: str,
        handler: Callable[[Dict[str, Any], Dict[str, Any]], Dict[str, Any]]
    ) -> None:
        """Register a step handler"""
        self._handlers[handler_id] = handler
    
    def get_handler(self, handler_id: str) -> Optional[Callable]:
        """Get handler by ID"""
        return self._handlers.get(handler_id)
    
    def list_handlers(self) -> List[str]:
        """List registered handlers"""
        return list(self._handlers.keys())
    
    # =========================================================================
    # EXECUTION
    # =========================================================================
    
    def start_run(
        self,
        pipeline_id: UUID,
        context: Optional[Dict[str, Any]] = None,
        trigger: Optional[Dict[str, Any]] = None
    ) -> Optional[PipelineRun]:
        """Start a pipeline run"""
        with self._lock:
            pipeline = self._pipelines.get(pipeline_id)
            if not pipeline:
                return None
            
            run = PipelineRun(
                run_id=uuid4(),
                pipeline_id=pipeline_id,
                status=PipelineStatus.RUNNING,
                started_at=datetime.utcnow(),
                context=context or {},
                trigger=trigger
            )
            
            # Initialize step executions
            for step in pipeline.steps:
                execution = StepExecution(
                    execution_id=uuid4(),
                    step_id=step.step_id,
                    run_id=run.run_id
                )
                run.step_executions[step.step_id] = execution
            
            self._runs[run.run_id] = run
            
            # Queue initial steps (those with no dependencies)
            for step in pipeline.steps:
                if not step.dependencies:
                    self._execution_queue.append((run.run_id, step.step_id))
            
            return run
    
    def execute_step(
        self,
        run_id: UUID,
        step_id: UUID
    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Execute a single step"""
        run = self._runs.get(run_id)
        if not run or run.status != PipelineStatus.RUNNING:
            return False, None
        
        pipeline = self._pipelines.get(run.pipeline_id)
        if not pipeline:
            return False, None
        
        step = self.get_step(run.pipeline_id, step_id)
        if not step:
            return False, None
        
        execution = run.step_executions.get(step_id)
        if not execution or execution.status != StepStatus.PENDING:
            return False, None
        
        # Check dependencies
        for dep_id in step.dependencies:
            dep_execution = run.step_executions.get(dep_id)
            if not dep_execution or dep_execution.status != StepStatus.COMPLETED:
                return False, None
        
        # Get handler
        handler = self._handlers.get(step.handler)
        if not handler:
            execution.status = StepStatus.FAILED
            execution.error = f"Handler not found: {step.handler}"
            return False, None
        
        # Prepare inputs
        inputs = {}
        for input_name in step.inputs:
            # Check context
            if input_name in run.context:
                inputs[input_name] = run.context[input_name]
            # Check previous outputs
            for prev_execution in run.step_executions.values():
                if input_name in prev_execution.outputs:
                    inputs[input_name] = prev_execution.outputs[input_name]
        
        # Execute
        execution.status = StepStatus.RUNNING
        execution.started_at = datetime.utcnow()
        execution.inputs = inputs
        
        try:
            outputs = handler(inputs, step.config)
            execution.status = StepStatus.COMPLETED
            execution.completed_at = datetime.utcnow()
            execution.outputs = outputs or {}
            
            # Update context with outputs
            for output_name in step.outputs:
                if output_name in execution.outputs:
                    run.context[output_name] = execution.outputs[output_name]
            
            # Queue dependent steps
            self._queue_dependent_steps(run, step_id)
            
            return True, execution.outputs
            
        except Exception as e:
            execution.status = StepStatus.FAILED
            execution.completed_at = datetime.utcnow()
            execution.error = str(e)
            execution.retries += 1
            
            # Check retry
            max_retries = step.retry_config.get("max_retries", 0)
            if execution.retries <= max_retries:
                execution.status = StepStatus.PENDING
                self._execution_queue.append((run_id, step_id))
            else:
                run.status = PipelineStatus.FAILED
                run.error = f"Step {step.name} failed: {str(e)}"
            
            return False, None
    
    async def execute_step_async(
        self,
        run_id: UUID,
        step_id: UUID
    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Async step execution"""
        async with self._async_lock:
            return self.execute_step(run_id, step_id)
    
    def _queue_dependent_steps(self, run: PipelineRun, completed_step_id: UUID) -> None:
        """Queue steps that depend on completed step"""
        pipeline = self._pipelines.get(run.pipeline_id)
        if not pipeline:
            return
        
        for step in pipeline.steps:
            if completed_step_id in step.dependencies:
                # Check if all dependencies are complete
                all_complete = all(
                    run.step_executions.get(dep_id, StepExecution(uuid4(), dep_id, run.run_id)).status == StepStatus.COMPLETED
                    for dep_id in step.dependencies
                )
                
                if all_complete:
                    execution = run.step_executions.get(step.step_id)
                    if execution and execution.status == StepStatus.PENDING:
                        self._execution_queue.append((run.run_id, step.step_id))
    
    def run_pipeline(
        self,
        pipeline_id: UUID,
        context: Optional[Dict[str, Any]] = None
    ) -> Optional[PipelineRun]:
        """Run pipeline to completion"""
        run = self.start_run(pipeline_id, context)
        if not run:
            return None
        
        while self._execution_queue:
            run_id, step_id = self._execution_queue.pop(0)
            if run_id == run.run_id:
                self.execute_step(run_id, step_id)
            else:
                self._execution_queue.append((run_id, step_id))
        
        # Check if all steps completed
        all_completed = all(
            e.status == StepStatus.COMPLETED
            for e in run.step_executions.values()
        )
        
        if all_completed:
            run.status = PipelineStatus.COMPLETED
            run.completed_at = datetime.utcnow()
        
        return run
    
    def pause_run(self, run_id: UUID) -> bool:
        """Pause a running pipeline"""
        with self._lock:
            run = self._runs.get(run_id)
            if not run or run.status != PipelineStatus.RUNNING:
                return False
            
            run.status = PipelineStatus.PAUSED
            return True
    
    def resume_run(self, run_id: UUID) -> bool:
        """Resume a paused pipeline"""
        with self._lock:
            run = self._runs.get(run_id)
            if not run or run.status != PipelineStatus.PAUSED:
                return False
            
            run.status = PipelineStatus.RUNNING
            return True
    
    def cancel_run(self, run_id: UUID) -> bool:
        """Cancel a pipeline run"""
        with self._lock:
            run = self._runs.get(run_id)
            if not run or run.status in [PipelineStatus.COMPLETED, PipelineStatus.CANCELLED]:
                return False
            
            run.status = PipelineStatus.CANCELLED
            run.completed_at = datetime.utcnow()
            
            # Cancel pending steps
            for execution in run.step_executions.values():
                if execution.status == StepStatus.PENDING:
                    execution.status = StepStatus.CANCELLED
            
            return True
    
    def get_run(self, run_id: UUID) -> Optional[PipelineRun]:
        """Get run by ID"""
        return self._runs.get(run_id)
    
    def list_runs(
        self,
        pipeline_id: Optional[UUID] = None,
        status: Optional[PipelineStatus] = None
    ) -> List[PipelineRun]:
        """List runs"""
        runs = list(self._runs.values())
        
        if pipeline_id:
            runs = [r for r in runs if r.pipeline_id == pipeline_id]
        if status:
            runs = [r for r in runs if r.status == status]
        
        return runs
    
    # =========================================================================
    # WORKFLOWS
    # =========================================================================
    
    def create_workflow(
        self,
        name: str,
        version: str = "1.0.0",
        pipelines: Optional[List[UUID]] = None,
        variables: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Workflow:
        """Create a workflow"""
        with self._lock:
            workflow = Workflow(
                workflow_id=uuid4(),
                name=name,
                version=version,
                pipelines=pipelines or [],
                pipeline_order=pipelines or [],
                variables=variables or {},
                metadata=metadata or {}
            )
            
            self._workflows[workflow.workflow_id] = workflow
            return workflow
    
    def get_workflow(self, workflow_id: UUID) -> Optional[Workflow]:
        """Get workflow by ID"""
        return self._workflows.get(workflow_id)
    
    def run_workflow(
        self,
        workflow_id: UUID,
        context: Optional[Dict[str, Any]] = None
    ) -> List[PipelineRun]:
        """Run all pipelines in a workflow"""
        workflow = self._workflows.get(workflow_id)
        if not workflow:
            return []
        
        runs = []
        current_context = {**workflow.variables, **(context or {})}
        
        for pipeline_id in workflow.pipeline_order:
            run = self.run_pipeline(pipeline_id, current_context)
            if run:
                runs.append(run)
                current_context.update(run.context)
                
                if run.status == PipelineStatus.FAILED:
                    break
        
        return runs
    
    # =========================================================================
    # ORCHESTRATION FUSION
    # =========================================================================
    
    def fuse_orchestration(
        self,
        orchestration_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple orchestration systems"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="orchestration",
            state=FusionState.FUSING,
            source_systems=[c.get("system", "unknown") for c in orchestration_configs],
            target_system="mayskull.orchestration"
        )
        
        try:
            with self._lock:
                for config in orchestration_configs:
                    # Import pipelines
                    for pipeline_config in config.get("pipelines", []):
                        pipeline = self.create_pipeline(
                            name=pipeline_config.get("name"),
                            version=pipeline_config.get("version", "1.0.0"),
                            variables=pipeline_config.get("variables", {}),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        
                        # Add steps
                        for step_config in pipeline_config.get("steps", []):
                            self.add_step(
                                pipeline_id=pipeline.pipeline_id,
                                name=step_config.get("name"),
                                step_type=step_config.get("type", "generic"),
                                handler=step_config.get("handler", "default"),
                                config=step_config.get("config", {})
                            )
                            result.nodes_fused += 1
                        
                        result.nodes_fused += 1
                    
                    result.mappings_created += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get orchestration statistics"""
        run_status_counts = defaultdict(int)
        for run in self._runs.values():
            run_status_counts[run.status.value] += 1
        
        return {
            "total_pipelines": len(self._pipelines),
            "total_workflows": len(self._workflows),
            "total_runs": len(self._runs),
            "run_statuses": dict(run_status_counts),
            "registered_handlers": len(self._handlers),
            "queued_steps": len(self._execution_queue)
        }
