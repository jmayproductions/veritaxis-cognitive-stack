"""
Orchestration Interfaces - Protocol Definitions
================================================

Defines protocols (interfaces) for orchestration, pipeline, and workflow systems.

These protocols enable:
- Type-safe contracts for orchestration implementations
- Pipeline and workflow definition and execution
- Multi-step task coordination
- Context propagation and state management

Protocols defined:
1. IOrchestrator - High-level orchestration engine
2. IPipeline - Linear/DAG execution pipelines
3. IWorkflow - Stateful workflow execution

Usage:
    from S_TIER_LLM_CORE.interfaces import IOrchestrator
    
    class MyOrchestrator:
        async def execute(self, task: Task) -> Result:
            # Implementation
            pass
    
    # Type checking ensures protocol compliance
    orchestrator: IOrchestrator = MyOrchestrator()
"""

from typing import Protocol, Dict, List, Any, Optional, AsyncIterable, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


# ═══════════════════════════════════════════════════════════════════════════
# Enums
# ═══════════════════════════════════════════════════════════════════════════

class ExecutionMode(Enum):
    """Pipeline execution mode"""
    SEQUENTIAL = "sequential"  # Execute stages in order
    PARALLEL = "parallel"  # Execute stages in parallel
    CONDITIONAL = "conditional"  # Execute based on conditions
    DAG = "dag"  # Execute based on dependency graph
    STREAMING = "streaming"  # Stream results as they complete


class ExecutionStatus(Enum):
    """Execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class WorkflowState(Enum):
    """Workflow lifecycle state"""
    CREATED = "created"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    COMPLETED = "completed"
    FAILED = "failed"
    ABORTED = "aborted"


class RetryStrategy(Enum):
    """Retry behavior on failure"""
    NONE = "none"  # Don't retry
    FIXED = "fixed"  # Fixed interval retry
    EXPONENTIAL = "exponential"  # Exponential backoff
    LINEAR = "linear"  # Linear backoff


# ═══════════════════════════════════════════════════════════════════════════
# Data Structures
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class Task:
    """A unit of work to be executed"""
    task_id: str
    name: str
    inputs: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    priority: int = 0  # Higher = more important
    timeout_seconds: Optional[float] = None
    retry_strategy: RetryStrategy = RetryStrategy.NONE
    max_retries: int = 0
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class TaskResult:
    """Result of task execution"""
    task_id: str
    status: ExecutionStatus
    output: Any
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    retry_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    completed_at: datetime = field(default_factory=datetime.now)


@dataclass
class Stage:
    """A stage in a pipeline"""
    stage_id: str
    name: str
    handler: str  # Handler/function name
    inputs: List[str] = field(default_factory=list)  # Input keys from context
    outputs: List[str] = field(default_factory=list)  # Output keys to context
    dependencies: List[str] = field(default_factory=list)  # Depends on stage_ids
    condition: Optional[str] = None  # Conditional execution expression
    timeout_seconds: float = 30.0
    retry_strategy: RetryStrategy = RetryStrategy.NONE
    max_retries: int = 0
    parallel: bool = False  # Can execute in parallel with siblings


@dataclass
class PipelineDefinition:
    """Definition of an execution pipeline"""
    pipeline_id: str
    name: str
    description: str
    stages: List[Stage]
    execution_mode: ExecutionMode = ExecutionMode.SEQUENTIAL
    timeout_seconds: float = 300.0
    retry_strategy: RetryStrategy = RetryStrategy.NONE
    max_retries: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    version: str = "1.0.0"


@dataclass
class PipelineContext:
    """Execution context for a pipeline"""
    pipeline_id: str
    execution_id: str
    data: Dict[str, Any] = field(default_factory=dict)  # Shared data
    stage_results: Dict[str, TaskResult] = field(default_factory=dict)
    current_stage: Optional[str] = None
    started_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineResult:
    """Result of pipeline execution"""
    pipeline_id: str
    execution_id: str
    status: ExecutionStatus
    output: Any
    stage_results: Dict[str, TaskResult]
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    completed_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowDefinition:
    """Definition of a stateful workflow"""
    workflow_id: str
    name: str
    description: str
    states: List[str]  # Valid workflow states
    initial_state: str
    final_states: List[str]  # Terminal states
    transitions: Dict[str, List[str]]  # state -> [allowed_next_states]
    handlers: Dict[str, str]  # state -> handler_name
    timeout_seconds: float = 3600.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    version: str = "1.0.0"


@dataclass
class WorkflowInstance:
    """Running instance of a workflow"""
    workflow_id: str
    instance_id: str
    current_state: str
    state_history: List[str] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkflowResult:
    """Result of workflow execution"""
    workflow_id: str
    instance_id: str
    final_state: str
    output: Any
    state_history: List[str]
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    completed_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OrchestrationMetrics:
    """Metrics for orchestration"""
    total_tasks: int = 0
    successful_tasks: int = 0
    failed_tasks: int = 0
    total_execution_time_ms: float = 0.0
    average_execution_time_ms: float = 0.0
    active_pipelines: int = 0
    active_workflows: int = 0
    last_execution: Optional[datetime] = None


# ═══════════════════════════════════════════════════════════════════════════
# Protocols
# ═══════════════════════════════════════════════════════════════════════════

class IOrchestrator(Protocol):
    """
    Protocol for high-level orchestration engines.
    
    Manages task execution, resource allocation, and coordination
    across multiple pipelines and workflows. Provides scheduling,
    monitoring, and failure recovery.
    
    Example:
        orchestrator = MyOrchestrator()
        
        task = Task(
            task_id="task_1",
            name="Process data",
            inputs={"data": [1, 2, 3]}
        )
        
        result = await orchestrator.execute(task)
    """
    
    async def execute(
        self,
        task: Task,
        context: Optional[Dict[str, Any]] = None,
    ) -> TaskResult:
        """
        Execute a single task.
        
        Args:
            task: Task to execute
            context: Execution context
        
        Returns:
            TaskResult with execution outcome
        """
        ...
    
    async def execute_batch(
        self,
        tasks: List[Task],
        parallel: bool = False,
        max_concurrency: int = 10,
    ) -> List[TaskResult]:
        """
        Execute multiple tasks.
        
        Args:
            tasks: List of tasks to execute
            parallel: Execute in parallel if True
            max_concurrency: Maximum parallel executions
        
        Returns:
            List of TaskResults in same order as tasks
        """
        ...
    
    async def schedule_task(
        self,
        task: Task,
        delay_seconds: float = 0.0,
    ) -> str:
        """
        Schedule a task for future execution.
        
        Args:
            task: Task to schedule
            delay_seconds: Delay before execution
        
        Returns:
            Execution ID for tracking
        """
        ...
    
    def cancel_task(
        self,
        execution_id: str,
    ) -> bool:
        """
        Cancel a scheduled or running task.
        
        Args:
            execution_id: ID of execution to cancel
        
        Returns:
            True if task was cancelled
        """
        ...
    
    def get_task_status(
        self,
        execution_id: str,
    ) -> Optional[ExecutionStatus]:
        """
        Get status of a task execution.
        
        Args:
            execution_id: Execution ID
        
        Returns:
            ExecutionStatus if found, None otherwise
        """
        ...
    
    def get_metrics(self) -> OrchestrationMetrics:
        """
        Get orchestration metrics.
        
        Returns:
            OrchestrationMetrics with current statistics
        """
        ...


class IPipeline(Protocol):
    """
    Protocol for pipeline execution engines.
    
    Executes multi-stage pipelines with dependency management,
    context propagation, and failure handling. Supports sequential,
    parallel, conditional, and DAG execution modes.
    
    Example:
        pipeline = MyPipeline(definition)
        
        result = await pipeline.execute({
            "input": "data"
        })
        
        # Stream results
        async for stage_result in pipeline.stream({"input": "data"}):
            print(f"Stage {stage_result.task_id} complete")
    """
    
    def get_definition(self) -> PipelineDefinition:
        """
        Get the pipeline definition.
        
        Returns:
            PipelineDefinition
        """
        ...
    
    async def execute(
        self,
        inputs: Dict[str, Any],
        context: Optional[PipelineContext] = None,
    ) -> PipelineResult:
        """
        Execute the pipeline.
        
        Args:
            inputs: Initial inputs for pipeline
            context: Execution context (optional)
        
        Returns:
            PipelineResult with final output and stage results
        """
        ...
    
    async def stream(
        self,
        inputs: Dict[str, Any],
    ) -> AsyncIterable[TaskResult]:
        """
        Execute pipeline and stream stage results.
        
        Args:
            inputs: Initial inputs for pipeline
        
        Yields:
            TaskResult for each completed stage
        """
        ...
    
    def validate(self) -> bool:
        """
        Validate pipeline definition.
        
        Checks for:
        - Circular dependencies
        - Missing handlers
        - Invalid stage references
        
        Returns:
            True if pipeline is valid
        
        Raises:
            ValueError: Pipeline validation failed
        """
        ...
    
    def get_stage_order(self) -> List[str]:
        """
        Get execution order of stages.
        
        For DAG pipelines, returns topologically sorted order.
        For sequential pipelines, returns definition order.
        
        Returns:
            List of stage IDs in execution order
        """
        ...
    
    async def execute_stage(
        self,
        stage_id: str,
        context: PipelineContext,
    ) -> TaskResult:
        """
        Execute a single stage.
        
        Args:
            stage_id: ID of stage to execute
            context: Pipeline context
        
        Returns:
            TaskResult for the stage
        """
        ...
    
    def pause(
        self,
        execution_id: str,
    ) -> bool:
        """
        Pause pipeline execution.
        
        Args:
            execution_id: Execution ID to pause
        
        Returns:
            True if paused successfully
        """
        ...
    
    def resume(
        self,
        execution_id: str,
    ) -> bool:
        """
        Resume paused pipeline execution.
        
        Args:
            execution_id: Execution ID to resume
        
        Returns:
            True if resumed successfully
        """
        ...


class IWorkflow(Protocol):
    """
    Protocol for stateful workflow engines.
    
    Manages workflow instances with state transitions, state persistence,
    and event-driven execution. Supports long-running workflows with
    checkpoints and recovery.
    
    Example:
        workflow = MyWorkflow(definition)
        
        # Start workflow
        instance = await workflow.start({"user_id": "123"})
        
        # Transition to next state
        result = await workflow.transition(
            instance.instance_id,
            "processing"
        )
        
        # Get workflow state
        current_state = workflow.get_state(instance.instance_id)
    """
    
    def get_definition(self) -> WorkflowDefinition:
        """
        Get the workflow definition.
        
        Returns:
            WorkflowDefinition
        """
        ...
    
    async def start(
        self,
        inputs: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> WorkflowInstance:
        """
        Start a new workflow instance.
        
        Args:
            inputs: Initial inputs for workflow
            metadata: Optional metadata
        
        Returns:
            WorkflowInstance in initial state
        """
        ...
    
    async def transition(
        self,
        instance_id: str,
        to_state: str,
        inputs: Optional[Dict[str, Any]] = None,
    ) -> WorkflowInstance:
        """
        Transition workflow to a new state.
        
        Args:
            instance_id: Workflow instance ID
            to_state: Target state
            inputs: Optional inputs for state handler
        
        Returns:
            Updated WorkflowInstance
        
        Raises:
            ValueError: Invalid state transition
        """
        ...
    
    def get_state(
        self,
        instance_id: str,
    ) -> Optional[WorkflowInstance]:
        """
        Get current workflow state.
        
        Args:
            instance_id: Workflow instance ID
        
        Returns:
            WorkflowInstance if found, None otherwise
        """
        ...
    
    def get_allowed_transitions(
        self,
        instance_id: str,
    ) -> List[str]:
        """
        Get allowed state transitions.
        
        Args:
            instance_id: Workflow instance ID
        
        Returns:
            List of allowed next states
        """
        ...
    
    async def abort(
        self,
        instance_id: str,
        reason: str = "User requested",
    ) -> WorkflowResult:
        """
        Abort workflow execution.
        
        Args:
            instance_id: Workflow instance ID
            reason: Reason for abortion
        
        Returns:
            WorkflowResult with final state
        """
        ...
    
    def validate_definition(self) -> bool:
        """
        Validate workflow definition.
        
        Checks for:
        - Valid state graph
        - Reachable final states
        - Missing handlers
        
        Returns:
            True if workflow is valid
        
        Raises:
            ValueError: Workflow validation failed
        """
        ...
    
    async def checkpoint(
        self,
        instance_id: str,
    ) -> bool:
        """
        Create checkpoint of workflow state.
        
        Args:
            instance_id: Workflow instance ID
        
        Returns:
            True if checkpoint created
        """
        ...
    
    async def restore(
        self,
        instance_id: str,
        checkpoint_id: Optional[str] = None,
    ) -> WorkflowInstance:
        """
        Restore workflow from checkpoint.
        
        Args:
            instance_id: Workflow instance ID
            checkpoint_id: Checkpoint to restore (latest if None)
        
        Returns:
            Restored WorkflowInstance
        """
        ...
