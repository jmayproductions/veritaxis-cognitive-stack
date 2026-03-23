"""
Workflow Orchestration Module
Coordinates multi-step workflows and task dependencies
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}

logger = logging.getLogger(__name__)


class WorkflowStatus(Enum):
    """Workflow execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskStatus(Enum):
    """Individual task status"""
    WAITING = "waiting"
    READY = "ready"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class DependencyType(Enum):
    """Types of task dependencies"""
    REQUIRES = "requires"
    BLOCKS = "blocks"
    ENABLES = "enables"
    OPTIONAL = "optional"
    PARALLEL = "parallel"


class ExecutionMode(Enum):
    """Workflow execution modes"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    HYBRID = "hybrid"
    CONDITIONAL = "conditional"
    EVENT_DRIVEN = "event_driven"


class PriorityLevel(Enum):
    """Task priority levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    BACKGROUND = "background"


class WorkflowOrchestrationModule(BaseModule):
    """Workflow Orchestration Module for LLM Logic"""
    
    def __init__(self):
        super().__init__()
        self.module_name = "workflow_orchestration"
        logger.info("WorkflowOrchestrationModule initialized")


@dataclass
class WorkflowTask:
    """Individual task in workflow"""
    task_id: str
    name: str
    status: TaskStatus
    priority: PriorityLevel
    dependencies: List[str]  # task_ids
    estimated_duration: int  # seconds
    metadata: Dict[str, Any]
    

@dataclass
class WorkflowDefinition:
    """Definition of a workflow"""
    workflow_id: str
    name: str
    description: str
    tasks: List[str]  # task_ids
    execution_mode: ExecutionMode
    max_concurrent: int
    timeout: int  # seconds
    

@dataclass
class WorkflowExecution:
    """Execution state of a workflow"""
    execution_id: str
    workflow_id: str
    status: WorkflowStatus
    tasks_completed: int
    tasks_total: int
    progress: float  # 0.0 to 1.0
    started_at: str
    completed_at: Optional[str]


class WorkflowOrchestrationModule(BaseModule):
    """
    Workflow Orchestration Module
    
    Coordinates multi-step workflows with task dependencies,
    parallel execution, and progress tracking.
    """
    
    def __init__(self):
        super().__init__(
            name="workflow_orchestration",
            version="1.0.0"
        )
        
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Orchestrate workflow execution
        
        Args:
            input_data: Dictionary containing:
                - workflow_definition: Workflow structure
                - tasks: Task definitions
                - execution_config: Execution configuration
                
        Returns:
            Dictionary with workflow execution results
        """
        try:
            workflow_data = input_data.get("workflow_definition", {})
            tasks_data = input_data.get("tasks", {})
            execution_config = input_data.get("execution_config", {})
            
            # Build workflow and tasks
            tasks = self._build_tasks(tasks_data)
            workflow = self._build_workflow(workflow_data, tasks)
            
            # Validate dependencies
            validation = self._validate_dependencies(tasks, workflow)
            
            # Plan execution order
            execution_plan = self._plan_execution(tasks, workflow)
            
            # Simulate workflow execution
            execution = self._execute_workflow(workflow, tasks, execution_plan, execution_config)
            
            # Generate workflow metrics
            metrics = self._generate_metrics(workflow, tasks, execution)
            
            return self.format_output({
                "workflow_id": workflow.workflow_id,
                "execution_id": execution.execution_id,
                "status": execution.status.value,
                "task_count": len(tasks),
                "workflow": {
                    "workflow_id": workflow.workflow_id,
                    "name": workflow.name,
                    "execution_mode": workflow.execution_mode.value,
                    "task_count": len(workflow.tasks),
                    "max_concurrent": workflow.max_concurrent,
                    "timeout": workflow.timeout
                },
                "tasks": [
                    {
                        "task_id": task.task_id,
                        "name": task.name,
                        "status": task.status.value,
                        "priority": task.priority.value,
                        "dependency_count": len(task.dependencies),
                        "estimated_duration": task.estimated_duration
                    }
                    for task in tasks
                ],
                "execution": {
                    "execution_id": execution.execution_id,
                    "status": execution.status.value,
                    "tasks_completed": execution.tasks_completed,
                    "tasks_total": execution.tasks_total,
                    "progress": execution.progress,
                    "started_at": execution.started_at,
                    "completed_at": execution.completed_at
                },
                "execution_plan": execution_plan,
                "validation": validation,
                "metrics": metrics
            })
            
        except Exception as e:
            logger.error(f"Workflow orchestration failed: {str(e)}")
            return self.format_output(
                {"error": str(e)},
                status="error"
            )
    
    def _build_tasks(
        self,
        tasks_data: Dict[str, Any]
    ) -> List[WorkflowTask]:
        """Build workflow tasks"""
        tasks = []
        
        for task_data in tasks_data.get("tasks", []):
            task = WorkflowTask(
                task_id=task_data.get("task_id", f"task_{len(tasks) + 1}"),
                name=task_data.get("name", "Untitled Task"),
                status=TaskStatus[task_data.get("status", "WAITING").upper()],
                priority=PriorityLevel[task_data.get("priority", "MEDIUM").upper()],
                dependencies=task_data.get("dependencies", []),
                estimated_duration=task_data.get("estimated_duration", 60),
                metadata=task_data.get("metadata", {})
            )
            tasks.append(task)
        
        return tasks
    
    def _build_workflow(
        self,
        workflow_data: Dict[str, Any],
        tasks: List[WorkflowTask]
    ) -> WorkflowDefinition:
        """Build workflow definition"""
        workflow = WorkflowDefinition(
            workflow_id=workflow_data.get("workflow_id", "wf_default"),
            name=workflow_data.get("name", "Default Workflow"),
            description=workflow_data.get("description", ""),
            tasks=[task.task_id for task in tasks],
            execution_mode=ExecutionMode[workflow_data.get("execution_mode", "SEQUENTIAL").upper()],
            max_concurrent=workflow_data.get("max_concurrent", 5),
            timeout=workflow_data.get("timeout", 3600)
        )
        
        return workflow
    
    def _validate_dependencies(
        self,
        tasks: List[WorkflowTask],
        workflow: WorkflowDefinition
    ) -> Dict[str, Any]:
        """Validate task dependencies"""
        task_ids = {task.task_id for task in tasks}
        issues = []
        
        for task in tasks:
            # Check if dependencies exist
            for dep_id in task.dependencies:
                if dep_id not in task_ids:
                    issues.append(f"Task {task.task_id} depends on non-existent task {dep_id}")
        
        # Check for circular dependencies (simplified)
        has_circular = self._detect_circular_dependencies(tasks)
        if has_circular:
            issues.append("Circular dependencies detected")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "task_count": len(tasks),
            "dependency_count": sum(len(task.dependencies) for task in tasks)
        }
    
    def _detect_circular_dependencies(
        self,
        tasks: List[WorkflowTask]
    ) -> bool:
        """Detect circular dependencies (simplified check)"""
        # Simple heuristic: if any task depends on more than half the tasks, likely circular
        for task in tasks:
            if len(task.dependencies) > len(tasks) / 2:
                return True
        return False
    
    def _plan_execution(
        self,
        tasks: List[WorkflowTask],
        workflow: WorkflowDefinition
    ) -> Dict[str, Any]:
        """Plan task execution order"""
        # Build dependency graph
        task_dict = {task.task_id: task for task in tasks}
        
        # Determine execution stages
        stages = []
        remaining = set(task.task_id for task in tasks)
        
        while remaining:
            # Find tasks with no unmet dependencies
            ready = []
            for task_id in remaining:
                task = task_dict[task_id]
                deps_met = all(
                    dep not in remaining or dep in [t for stage in stages for t in stage]
                    for dep in task.dependencies
                )
                if deps_met:
                    ready.append(task_id)
            
            if not ready:
                # Deadlock - break it
                ready = [list(remaining)[0]]
            
            stages.append(ready)
            remaining -= set(ready)
        
        return {
            "stage_count": len(stages),
            "stages": [
                {
                    "stage_number": idx + 1,
                    "task_ids": stage,
                    "task_count": len(stage)
                }
                for idx, stage in enumerate(stages)
            ],
            "estimated_duration": sum(
                task_dict[task_id].estimated_duration
                for stage in stages
                for task_id in stage
            ),
            "parallelizable": workflow.execution_mode in [ExecutionMode.PARALLEL, ExecutionMode.HYBRID]
        }
    
    def _execute_workflow(
        self,
        workflow: WorkflowDefinition,
        tasks: List[WorkflowTask],
        execution_plan: Dict[str, Any],
        config: Dict[str, Any]
    ) -> WorkflowExecution:
        """Simulate workflow execution"""
        # Simulate execution (production would actually execute tasks)
        tasks_completed = len(tasks)  # All tasks complete in simulation
        tasks_total = len(tasks)
        progress = 1.0
        
        execution = WorkflowExecution(
            execution_id=f"exec_{workflow.workflow_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            workflow_id=workflow.workflow_id,
            status=WorkflowStatus.COMPLETED,
            tasks_completed=tasks_completed,
            tasks_total=tasks_total,
            progress=progress,
            started_at=datetime.now().isoformat(),
            completed_at=datetime.now().isoformat()
        )
        
        return execution
    
    def _generate_metrics(
        self,
        workflow: WorkflowDefinition,
        tasks: List[WorkflowTask],
        execution: WorkflowExecution
    ) -> Dict[str, Any]:
        """Generate workflow execution metrics"""
        return {
            "workflow_id": workflow.workflow_id,
            "execution_id": execution.execution_id,
            "total_tasks": len(tasks),
            "completed_tasks": execution.tasks_completed,
            "success_rate": execution.tasks_completed / execution.tasks_total if execution.tasks_total > 0 else 0,
            "execution_mode": workflow.execution_mode.value,
            "priority_distribution": {
                priority.value: sum(1 for task in tasks if task.priority == priority)
                for priority in PriorityLevel
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return the schema for module output"""
        return {
            "workflow_id": "str",
            "execution_id": "str",
            "status": "str",
            "task_count": "int",
            "workflow": "object",
            "tasks": "list",
            "execution": "object",
            "execution_plan": "object",
            "validation": "object",
            "metrics": "object"
        }
