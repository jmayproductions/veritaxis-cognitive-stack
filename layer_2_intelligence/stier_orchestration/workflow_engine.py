# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Workflow Engine v2.0
# ═══════════════════════════════════════════════════════════════════════════════
# DAG-based workflow orchestration with checkpointing and rollback.
# Consolidates features from llm_logic/agent_orchestration.py
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import asyncio
import time
import uuid
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Callable, ClassVar, Dict, List, Optional, Set, Tuple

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

class StepStatus(Enum):
    """Status of a workflow step."""
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    SKIPPED = auto()
    ROLLED_BACK = auto()


class DecompositionStrategy(Enum):
    """Strategy for task decomposition."""
    SEQUENTIAL = auto()    # Steps run one after another
    PARALLEL = auto()      # Independent steps run in parallel
    HYBRID = auto()        # Mix of sequential and parallel


@dataclass
class WorkflowStep:
    """Represents a single step in a workflow."""
    step_id: str
    name: str
    action: Callable[[Dict[str, Any]], Any]
    depends_on: List[str] = field(default_factory=list)
    config: Dict[str, Any] = field(default_factory=dict)
    status: StepStatus = StepStatus.PENDING
    result: Optional[Any] = None
    error: Optional[Exception] = None
    execution_time: float = 0.0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary."""
        return {
            "step_id": self.step_id,
            "name": self.name,
            "depends_on": self.depends_on,
            "status": self.status.name,
            "result": self.result,
            "error": str(self.error) if self.error else None,
            "execution_time": self.execution_time,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
        }


@dataclass
class WorkflowCheckpoint:
    """Checkpoint for workflow state."""
    checkpoint_id: str
    workflow_id: str
    timestamp: datetime
    state: Dict[str, Any]
    completed_steps: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert checkpoint to dictionary."""
        return {
            "checkpoint_id": self.checkpoint_id,
            "workflow_id": self.workflow_id,
            "timestamp": self.timestamp.isoformat(),
            "state": self.state,
            "completed_steps": self.completed_steps,
        }


@dataclass
class WorkflowResult:
    """Result of a workflow execution."""
    workflow_id: str
    status: str
    steps_completed: int
    steps_failed: int
    total_steps: int
    results: Dict[str, Any]
    execution_order: List[str]
    checkpoints: List[str]
    total_time: float
    errors: List[Dict[str, Any]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "workflow_id": self.workflow_id,
            "status": self.status,
            "steps_completed": self.steps_completed,
            "steps_failed": self.steps_failed,
            "total_steps": self.total_steps,
            "results": self.results,
            "execution_order": self.execution_order,
            "checkpoints": self.checkpoints,
            "total_time": self.total_time,
            "errors": self.errors,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# WORKFLOW ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class WorkflowEngine(BaseModule[Dict[str, Any], WorkflowResult]):
    """
    DAG-based workflow orchestration engine.
    
    Features:
    - Task decomposition into steps
    - DAG (Directed Acyclic Graph) execution
    - Dependency resolution
    - Checkpoint/rollback support
    - Execution tracing
    - Parallel execution of independent steps
    
    Example:
        engine = WorkflowEngine()
        
        # Define steps
        step1 = WorkflowStep(
            step_id="fetch_data",
            name="Fetch Data",
            action=lambda ctx: {"data": "..."}
        )
        
        step2 = WorkflowStep(
            step_id="process_data",
            name="Process Data",
            action=lambda ctx: {"processed": ctx["fetch_data"]["data"]},
            depends_on=["fetch_data"]
        )
        
        # Create workflow
        workflow_id = engine.create_workflow(
            "my_workflow",
            [step1, step2]
        )
        
        # Execute
        async with engine.lifecycle() as e:
            result = await e.execute_workflow(workflow_id)
    """
    
    MODULE_NAME: ClassVar[str] = "WorkflowEngine"
    MODULE_VERSION: ClassVar[str] = "2.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {
        "orchestration",
        "workflow",
        "dag",
        "checkpointing"
    }
    
    def __init__(self, **kwargs):
        """Initialize the workflow engine."""
        super().__init__(**kwargs)
        
        self._workflows: Dict[str, List[WorkflowStep]] = {}
        self._checkpoints: Dict[str, WorkflowCheckpoint] = {}
        self._execution_traces: List[Dict[str, Any]] = []
    
    # ═══════════════════════════════════════════════════════════════════════════
    # WORKFLOW MANAGEMENT
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_workflow(
        self,
        workflow_id: str,
        steps: List[WorkflowStep],
        validate: bool = True,
    ) -> Result[str, Exception]:
        """
        Create a new workflow.
        
        Args:
            workflow_id: Unique identifier for the workflow
            steps: List of workflow steps
            validate: Whether to validate the DAG
            
        Returns:
            Result containing the workflow ID or error
        """
        try:
            if validate:
                validation = self._validate_dag(steps)
                if not validation["is_valid"]:
                    return Err(
                        CoreException(
                            f"Invalid workflow DAG: {validation['errors']}"
                        )
                    )
            
            self._workflows[workflow_id] = steps
            return Ok(workflow_id)
            
        except Exception as e:
            return Err(e)
    
    def _validate_dag(self, steps: List[WorkflowStep]) -> Dict[str, Any]:
        """
        Validate that the workflow forms a valid DAG.
        
        Checks:
        - No circular dependencies
        - All dependencies reference valid steps
        - At least one root node exists
        """
        step_ids = {step.step_id for step in steps}
        errors = []
        warnings = []
        
        # Check 1: All dependencies reference valid steps
        for step in steps:
            for dep_id in step.depends_on:
                if dep_id not in step_ids:
                    errors.append(
                        f"Step '{step.step_id}' depends on non-existent "
                        f"step '{dep_id}'"
                    )
        
        # Check 2: Detect circular dependencies
        if self._has_cycle(steps):
            errors.append("Circular dependency detected in workflow")
        
        # Check 3: At least one root node
        root_nodes = [step for step in steps if not step.depends_on]
        if not root_nodes:
            warnings.append("No root nodes found - all steps have dependencies")
        
        # Check 4: At least one leaf node
        leaf_nodes = self._find_leaf_nodes(steps)
        if not leaf_nodes:
            warnings.append("No leaf nodes found - unusual workflow structure")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "root_nodes": [step.step_id for step in root_nodes],
            "leaf_nodes": leaf_nodes,
            "step_count": len(steps),
        }
    
    def _has_cycle(self, steps: List[WorkflowStep]) -> bool:
        """Detect if the DAG has a cycle using DFS."""
        graph = {step.step_id: step.depends_on for step in steps}
        
        visited = set()
        rec_stack = set()
        
        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            
            for neighbor in graph.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    return True
            
            rec_stack.remove(node)
            return False
        
        for step_id in graph:
            if step_id not in visited:
                if dfs(step_id):
                    return True
        
        return False
    
    def _find_leaf_nodes(self, steps: List[WorkflowStep]) -> List[str]:
        """Find leaf nodes (steps that no other step depends on)."""
        step_ids = {step.step_id for step in steps}
        depended_on = set()
        
        for step in steps:
            depended_on.update(step.depends_on)
        
        return list(step_ids - depended_on)
    
    def _topological_sort(self, steps: List[WorkflowStep]) -> List[str]:
        """
        Perform topological sort to determine execution order.
        
        Uses Kahn's algorithm.
        """
        # Build adjacency list and in-degree map
        graph: Dict[str, List[str]] = {step.step_id: [] for step in steps}
        in_degree: Dict[str, int] = {step.step_id: 0 for step in steps}
        
        for step in steps:
            for dep_id in step.depends_on:
                graph[dep_id].append(step.step_id)
                in_degree[step.step_id] += 1
        
        # Find all nodes with no incoming edges
        queue = deque([step_id for step_id, degree in in_degree.items() if degree == 0])
        sorted_order = []
        
        while queue:
            node = queue.popleft()
            sorted_order.append(node)
            
            # Reduce in-degree for neighbors
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return sorted_order
    
    # ═══════════════════════════════════════════════════════════════════════════
    # WORKFLOW EXECUTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def execute_workflow(
        self,
        workflow_id: str,
        context: Optional[Dict[str, Any]] = None,
        enable_parallel: bool = True,
    ) -> Result[WorkflowResult, Exception]:
        """
        Execute a workflow.
        
        Args:
            workflow_id: ID of the workflow to execute
            context: Initial context for the workflow
            enable_parallel: Whether to run independent steps in parallel
            
        Returns:
            Result containing WorkflowResult or error
        """
        try:
            if workflow_id not in self._workflows:
                return Err(CoreException(f"Workflow '{workflow_id}' not found"))
            
            steps = self._workflows[workflow_id]
            execution_context = context or {}
            start_time = time.time()
            
            # Get execution order
            execution_order = self._topological_sort(steps)
            
            # Create step lookup
            step_map = {step.step_id: step for step in steps}
            
            # Execute steps
            results = {}
            errors = []
            
            if enable_parallel:
                results, errors = await self._execute_parallel(
                    step_map,
                    execution_order,
                    execution_context
                )
            else:
                results, errors = await self._execute_sequential(
                    step_map,
                    execution_order,
                    execution_context
                )
            
            # Collect statistics
            completed = sum(
                1 for step in steps if step.status == StepStatus.COMPLETED
            )
            failed = sum(
                1 for step in steps if step.status == StepStatus.FAILED
            )
            
            total_time = time.time() - start_time
            
            workflow_result = WorkflowResult(
                workflow_id=workflow_id,
                status="completed" if failed == 0 else "failed",
                steps_completed=completed,
                steps_failed=failed,
                total_steps=len(steps),
                results=results,
                execution_order=execution_order,
                checkpoints=list(self._get_workflow_checkpoints(workflow_id)),
                total_time=total_time,
                errors=errors,
            )
            
            # Add to trace
            self._execution_traces.append({
                "workflow_id": workflow_id,
                "timestamp": datetime.utcnow().isoformat(),
                "result": workflow_result.to_dict(),
            })
            
            return Ok(workflow_result)
            
        except Exception as e:
            return Err(e)
    
    async def _execute_sequential(
        self,
        step_map: Dict[str, WorkflowStep],
        execution_order: List[str],
        context: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Execute steps sequentially."""
        results = {}
        errors = []
        
        for step_id in execution_order:
            step = step_map[step_id]
            
            # Check dependencies
            if not self._dependencies_met(step, step_map):
                step.status = StepStatus.SKIPPED
                continue
            
            # Execute step
            step.status = StepStatus.RUNNING
            step.start_time = datetime.utcnow()
            
            try:
                start = time.time()
                
                # Build context for this step
                step_context = {
                    **context,
                    "results": results,
                }
                
                # Execute action
                result = step.action(step_context)
                
                # Handle async actions
                if asyncio.iscoroutine(result):
                    result = await result
                
                step.execution_time = time.time() - start
                step.result = result
                step.status = StepStatus.COMPLETED
                step.end_time = datetime.utcnow()
                
                results[step_id] = result
                
            except Exception as e:
                step.execution_time = time.time() - start
                step.error = e
                step.status = StepStatus.FAILED
                step.end_time = datetime.utcnow()
                
                errors.append({
                    "step_id": step_id,
                    "error": str(e),
                    "timestamp": datetime.utcnow().isoformat(),
                })
        
        return results, errors
    
    async def _execute_parallel(
        self,
        step_map: Dict[str, WorkflowStep],
        execution_order: List[str],
        context: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Execute independent steps in parallel."""
        results = {}
        errors = []
        executed = set()
        
        while len(executed) < len(execution_order):
            # Find steps ready to execute
            ready_steps = []
            for step_id in execution_order:
                if step_id in executed:
                    continue
                
                step = step_map[step_id]
                
                # Check if all dependencies are executed
                if all(dep_id in executed for dep_id in step.depends_on):
                    ready_steps.append(step)
            
            if not ready_steps:
                break  # No more steps can execute
            
            # Execute ready steps in parallel
            tasks = []
            for step in ready_steps:
                tasks.append(self._execute_step(step, context, results))
            
            step_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            for step, result in zip(ready_steps, step_results):
                executed.add(step.step_id)
                
                if isinstance(result, Exception):
                    step.status = StepStatus.FAILED
                    step.error = result
                    errors.append({
                        "step_id": step.step_id,
                        "error": str(result),
                        "timestamp": datetime.utcnow().isoformat(),
                    })
                else:
                    results[step.step_id] = result
        
        return results, errors
    
    async def _execute_step(
        self,
        step: WorkflowStep,
        context: Dict[str, Any],
        results: Dict[str, Any],
    ) -> Any:
        """Execute a single step."""
        step.status = StepStatus.RUNNING
        step.start_time = datetime.utcnow()
        start = time.time()
        
        try:
            step_context = {
                **context,
                "results": results,
            }
            
            result = step.action(step_context)
            
            if asyncio.iscoroutine(result):
                result = await result
            
            step.execution_time = time.time() - start
            step.result = result
            step.status = StepStatus.COMPLETED
            step.end_time = datetime.utcnow()
            
            return result
            
        except Exception as e:
            step.execution_time = time.time() - start
            step.error = e
            step.status = StepStatus.FAILED
            step.end_time = datetime.utcnow()
            raise
    
    def _dependencies_met(
        self,
        step: WorkflowStep,
        step_map: Dict[str, WorkflowStep],
    ) -> bool:
        """Check if all dependencies for a step are met."""
        for dep_id in step.depends_on:
            dep_step = step_map.get(dep_id)
            if not dep_step or dep_step.status != StepStatus.COMPLETED:
                return False
        return True
    
    # ═══════════════════════════════════════════════════════════════════════════
    # CHECKPOINTING & ROLLBACK
    # ═══════════════════════════════════════════════════════════════════════════
    
    def create_checkpoint(
        self,
        workflow_id: str,
        state: Optional[Dict[str, Any]] = None,
    ) -> Result[str, Exception]:
        """
        Create a checkpoint for a workflow.
        
        Args:
            workflow_id: ID of the workflow
            state: Current state to save
            
        Returns:
            Result containing checkpoint ID or error
        """
        try:
            if workflow_id not in self._workflows:
                return Err(CoreException(f"Workflow '{workflow_id}' not found"))
            
            steps = self._workflows[workflow_id]
            completed_steps = [
                step.step_id for step in steps
                if step.status == StepStatus.COMPLETED
            ]
            
            checkpoint_id = f"{workflow_id}_checkpoint_{len(self._checkpoints)}"
            
            checkpoint = WorkflowCheckpoint(
                checkpoint_id=checkpoint_id,
                workflow_id=workflow_id,
                timestamp=datetime.utcnow(),
                state=state or {},
                completed_steps=completed_steps,
            )
            
            self._checkpoints[checkpoint_id] = checkpoint
            
            return Ok(checkpoint_id)
            
        except Exception as e:
            return Err(e)
    
    def rollback_to_checkpoint(
        self,
        checkpoint_id: str,
    ) -> Result[None, Exception]:
        """
        Rollback a workflow to a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to rollback to
            
        Returns:
            Result indicating success or error
        """
        try:
            if checkpoint_id not in self._checkpoints:
                return Err(CoreException(f"Checkpoint '{checkpoint_id}' not found"))
            
            checkpoint = self._checkpoints[checkpoint_id]
            workflow_id = checkpoint.workflow_id
            
            if workflow_id not in self._workflows:
                return Err(CoreException(f"Workflow '{workflow_id}' not found"))
            
            steps = self._workflows[workflow_id]
            completed_steps_set = set(checkpoint.completed_steps)
            
            # Reset steps after checkpoint
            for step in steps:
                if step.step_id not in completed_steps_set:
                    step.status = StepStatus.PENDING
                    step.result = None
                    step.error = None
                    step.execution_time = 0.0
            
            return Ok(None)
            
        except Exception as e:
            return Err(e)
    
    def _get_workflow_checkpoints(self, workflow_id: str) -> List[str]:
        """Get all checkpoint IDs for a workflow."""
        return [
            cp_id for cp_id, cp in self._checkpoints.items()
            if cp.workflow_id == workflow_id
        ]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # TASK DECOMPOSITION
    # ═══════════════════════════════════════════════════════════════════════════
    
    def decompose_task(
        self,
        task_description: str,
        strategy: DecompositionStrategy = DecompositionStrategy.SEQUENTIAL,
        max_steps: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Decompose a task into steps (placeholder for LLM-based decomposition).
        
        Args:
            task_description: Natural language description of the task
            strategy: Decomposition strategy
            max_steps: Maximum number of steps
            
        Returns:
            List of step definitions
        """
        # This is a simplified heuristic-based decomposition
        # In production, use an LLM for intelligent decomposition
        
        keywords = task_description.lower().split()
        steps = []
        
        # Pattern matching for common task types
        patterns = [
            (["search", "find", "lookup", "retrieve"], "Information Retrieval", "search"),
            (["analyze", "process", "transform"], "Data Analysis", "analyze"),
            (["generate", "create", "write", "compose"], "Content Generation", "generate"),
            (["validate", "verify", "check"], "Validation", "validate"),
        ]
        
        for pattern_words, step_name, action_type in patterns:
            if any(word in keywords for word in pattern_words):
                steps.append({
                    "step_id": f"step_{len(steps) + 1}",
                    "name": step_name,
                    "action_type": action_type,
                    "depends_on": [steps[-1]["step_id"]] if steps and strategy == DecompositionStrategy.SEQUENTIAL else [],
                })
        
        # Default fallback
        if not steps:
            steps.append({
                "step_id": "step_1",
                "name": "Execute Task",
                "action_type": "execute",
                "depends_on": [],
            })
        
        return steps[:max_steps]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # BASE MODULE INTERFACE
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def _execute(
        self,
        input: Dict[str, Any],
        context: ExecutionContext,
    ) -> Result[WorkflowResult, Exception]:
        """Execute via BaseModule interface."""
        workflow_id = input.get("workflow_id")
        
        if not workflow_id:
            return Err(CoreException("Missing 'workflow_id' in input"))
        
        return await self.execute_workflow(
            workflow_id=workflow_id,
            context=input.get("context", {}),
            enable_parallel=input.get("enable_parallel", True),
        )
