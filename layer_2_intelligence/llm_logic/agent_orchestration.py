"""
Agent Orchestration Module

Provides multi-step agent workflow execution with:
- Task decomposition into steps
- DAG (Directed Acyclic Graph) execution
- Plan-first workflows
- Checkpoint rollback
- Trace logging
- PII detection on agent outputs (INTEGRATED)
- Audit trail for agent decisions (INTEGRATED)

Based on Veritaxis MultiStepAgentFlowEngine system.
"""

from typing import Dict, List, Any, Optional, Callable, Tuple, Set
from collections import deque
import json

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ..base_module import BaseModule
    except ImportError:
        try:
            import sys
            from pathlib import Path
            sys.path.insert(0, str(Path(__file__).parent.parent))
            from base_module import BaseModule
        except ImportError:
            # Fallback with proper __init__
            class BaseModule:
                def __init__(self, name: str, version: str = "1.0.0", category: str = "general"):
                    self.name = name
                    self.version = version
                    self.category = category

try:
    from .pii_detection import PIIDetector, RedactionStrategy
    from .audit_trail import AuditTrail, EventType
except ImportError:
    PIIDetector = None
    RedactionStrategy = None
    AuditTrail = None
    EventType = None


class AgentStep:
    """Represents a single step in an agent workflow."""
    
    def __init__(
        self,
        step_id: str,
        name: str,
        action: Callable,
        depends_on: Optional[List[str]] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        self.step_id = step_id
        self.name = name
        self.action = action
        self.depends_on = depends_on or []
        self.config = config or {}
        self.status = "pending"  # pending, running, completed, failed, skipped
        self.result = None
        self.error = None
        self.execution_time = 0.0
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary representation."""
        return {
            "step_id": self.step_id,
            "name": self.name,
            "depends_on": self.depends_on,
            "status": self.status,
            "result": self.result,
            "error": str(self.error) if self.error else None,
            "execution_time": self.execution_time
        }


class WorkflowCheckpoint:
    """Checkpoint for workflow state."""
    
    def __init__(self, checkpoint_id: str, state: Dict[str, Any]):
        self.checkpoint_id = checkpoint_id
        self.state = state.copy()
        self.timestamp = None
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert checkpoint to dictionary."""
        return {
            "checkpoint_id": self.checkpoint_id,
            "state": self.state,
            "timestamp": self.timestamp
        }


class AgentOrchestrationModule(BaseModule):
    """
    Module for orchestrating multi-step agent workflows.
    
    Supports:
    - Task decomposition into executable steps
    - DAG-based execution with dependency resolution
    - Plan-first workflows with validation
    - Checkpoint/rollback for fault tolerance
    - Execution trace logging
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        config = config or {}
        super().__init__(
            name="AgentOrchestrationModule",
            version=config.get('version', '1.0.0'),
            category="llm_logic"
        )
        self.config = config
        self.workflows: Dict[str, List[AgentStep]] = {}
        self.execution_traces: List[Dict[str, Any]] = []
        self.checkpoints: Dict[str, WorkflowCheckpoint] = {}
        self.description = "Multi-step agent orchestration with DAG execution and checkpointing"
        self.tags = ["agents", "orchestration", "workflow", "dag", "planning"]
        
        # Initialize PII detector and audit trail
        self.pii_detector = PIIDetector() if PIIDetector is not None else None
        self.audit = AuditTrail() if AuditTrail is not None else None
        self.enable_pii_detection = self.config.get("enable_pii_detection", True) and PIIDetector is not None
        self.enable_audit = self.config.get("enable_audit", True) and AuditTrail is not None
        
    def get_output_schema(self) -> Dict[str, Any]:
        """Return the expected output schema for workflow results."""
        return {
            "type": "object",
            "properties": {
                "workflow_id": {"type": "string"},
                "status": {"type": "string"},
                "steps_completed": {"type": "integer"},
                "steps_failed": {"type": "integer"},
                "total_steps": {"type": "integer"},
                "results": {"type": "object"},
                "execution_order": {"type": "array"},
                "checkpoints": {"type": "array"}
            }
        }
        
    def execute(self, task_type: str, **kwargs) -> Dict[str, Any]:
        """
        Execute an orchestration task.
        
        Args:
            task_type: Type of task ('decompose', 'plan', 'execute', 'checkpoint', 'rollback')
            **kwargs: Task-specific parameters
            
        Returns:
            Task results
        """
        if task_type == "decompose":
            return self._decompose_task(**kwargs)
        elif task_type == "plan":
            return self._create_plan(**kwargs)
        elif task_type == "execute":
            return self._execute_workflow(**kwargs)
        elif task_type == "checkpoint":
            return self._create_checkpoint(**kwargs)
        elif task_type == "rollback":
            return self._rollback_to_checkpoint(**kwargs)
        elif task_type == "validate_dag":
            return self._validate_dag(**kwargs)
        else:
            raise ValueError(f"Unknown task_type: {task_type}")
    
    # ========== Task Decomposition ==========
    
    def _decompose_task(
        self,
        task_description: str,
        decomposition_strategy: str = "sequential",
        max_steps: int = 10
    ) -> Dict[str, Any]:
        """
        Decompose a complex task into smaller steps.
        
        Args:
            task_description: Natural language description of the task
            decomposition_strategy: 'sequential', 'parallel', or 'hybrid'
            max_steps: Maximum number of steps to generate
            
        Returns:
            Decomposition results with suggested steps
        """
        # Simulated decomposition (in production, use LLM for this)
        steps = self._generate_steps(task_description, decomposition_strategy, max_steps)
        
        return {
            "task_description": task_description,
            "strategy": decomposition_strategy,
            "suggested_steps": steps,
            "step_count": len(steps),
            "estimated_complexity": self._estimate_complexity(steps)
        }
    
    def _generate_steps(
        self,
        task_description: str,
        strategy: str,
        max_steps: int
    ) -> List[Dict[str, Any]]:
        """
        Generate step suggestions (simulated).
        In production, this would use an LLM to analyze the task.
        """
        # Simple heuristic-based decomposition
        keywords = task_description.lower().split()
        
        steps = []
        
        # Common patterns
        if any(word in keywords for word in ["search", "find", "lookup", "retrieve"]):
            steps.append({
                "step_id": "step_1",
                "name": "Information Retrieval",
                "action_type": "search",
                "depends_on": []
            })
        
        if any(word in keywords for word in ["analyze", "process", "transform"]):
            steps.append({
                "step_id": f"step_{len(steps) + 1}",
                "name": "Data Analysis",
                "action_type": "analyze",
                "depends_on": [steps[-1]["step_id"]] if steps else []
            })
        
        if any(word in keywords for word in ["generate", "create", "write", "compose"]):
            steps.append({
                "step_id": f"step_{len(steps) + 1}",
                "name": "Content Generation",
                "action_type": "generate",
                "depends_on": [steps[-1]["step_id"]] if steps else []
            })
        
        if any(word in keywords for word in ["validate", "verify", "check"]):
            steps.append({
                "step_id": f"step_{len(steps) + 1}",
                "name": "Validation",
                "action_type": "validate",
                "depends_on": [steps[-1]["step_id"]] if steps else []
            })
        
        # Default fallback
        if not steps:
            steps.append({
                "step_id": "step_1",
                "name": "Execute Task",
                "action_type": "execute",
                "depends_on": []
            })
        
        return steps[:max_steps]
    
    def _estimate_complexity(self, steps: List[Dict[str, Any]]) -> str:
        """Estimate workflow complexity based on step count and dependencies."""
        step_count = len(steps)
        
        if step_count <= 2:
            return "low"
        elif step_count <= 5:
            return "medium"
        else:
            return "high"
    
    # ========== Plan-First Workflow ==========
    
    def _create_plan(
        self,
        workflow_id: str,
        steps: List[Dict[str, Any]],
        validate: bool = True
    ) -> Dict[str, Any]:
        """
        Create a workflow plan with validation.
        
        Args:
            workflow_id: Unique identifier for the workflow
            steps: List of step definitions
            validate: Whether to validate the plan before storing
            
        Returns:
            Plan creation results
        """
        # Convert step dicts to AgentStep objects
        agent_steps = []
        for step_def in steps:
            # Create a default action if none provided
            action = step_def.get("action", lambda ctx: {"status": "success"})
            
            agent_step = AgentStep(
                step_id=step_def["step_id"],
                name=step_def["name"],
                action=action,
                depends_on=step_def.get("depends_on", []),
                config=step_def.get("config", {})
            )
            agent_steps.append(agent_step)
        
        # Validate DAG if requested
        validation_results = None
        if validate:
            validation_results = self._validate_dag(
                workflow_id=workflow_id,
                steps=agent_steps
            )
            
            if not validation_results["is_valid"]:
                return {
                    "status": "failed",
                    "workflow_id": workflow_id,
                    "error": "DAG validation failed",
                    "validation_results": validation_results
                }
        
        # Store workflow
        self.workflows[workflow_id] = agent_steps
        
        # Calculate execution order
        execution_order = self._topological_sort(agent_steps)
        
        return {
            "status": "success",
            "workflow_id": workflow_id,
            "step_count": len(agent_steps),
            "execution_order": execution_order,
            "validation_results": validation_results,
            "estimated_duration": len(agent_steps) * 1.0  # Rough estimate
        }
    
    def _validate_dag(
        self,
        workflow_id: str,
        steps: List[AgentStep]
    ) -> Dict[str, Any]:
        """
        Validate that the workflow forms a valid DAG.
        
        Checks:
        - No circular dependencies
        - All dependencies reference valid steps
        - At least one root node (no dependencies)
        """
        step_ids = {step.step_id for step in steps}
        errors = []
        warnings = []
        
        # Check 1: All dependencies reference valid steps
        for step in steps:
            for dep_id in step.depends_on:
                if dep_id not in step_ids:
                    errors.append(f"Step '{step.step_id}' depends on non-existent step '{dep_id}'")
        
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
            "step_count": len(steps)
        }
    
    def _has_cycle(self, steps: List[AgentStep]) -> bool:
        """Detect if the DAG has a cycle using DFS."""
        # Build adjacency list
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
    
    def _find_leaf_nodes(self, steps: List[AgentStep]) -> List[str]:
        """Find leaf nodes (steps that no other step depends on)."""
        step_ids = {step.step_id for step in steps}
        depended_on = set()
        
        for step in steps:
            depended_on.update(step.depends_on)
        
        return list(step_ids - depended_on)
    
    def _topological_sort(self, steps: List[AgentStep]) -> List[str]:
        """
        Perform topological sort to determine execution order.
        Uses Kahn's algorithm.
        """
        # Build adjacency list and in-degree count
        graph = {step.step_id: [] for step in steps}
        in_degree = {step.step_id: 0 for step in steps}
        
        for step in steps:
            for dep_id in step.depends_on:
                graph[dep_id].append(step.step_id)
                in_degree[step.step_id] += 1
        
        # Find all nodes with no incoming edges
        queue = deque([step_id for step_id, degree in in_degree.items() if degree == 0])
        result = []
        
        while queue:
            node = queue.popleft()
            result.append(node)
            
            # Reduce in-degree for neighbors
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return result
    
    # ========== Workflow Execution ==========
    
    def _execute_workflow(
        self,
        workflow_id: str,
        initial_context: Optional[Dict[str, Any]] = None,
        checkpoint_frequency: int = 0,  # 0 = no auto-checkpointing
        continue_on_error: bool = False
    ) -> Dict[str, Any]:
        """
        Execute a workflow using DAG-based execution.
        
        Args:
            workflow_id: ID of the workflow to execute
            initial_context: Initial context/state for the workflow
            checkpoint_frequency: Create checkpoint every N steps (0 = disabled)
            continue_on_error: Whether to continue execution if a step fails
            
        Returns:
            Execution results
        """
        if workflow_id not in self.workflows:
            return {
                "status": "error",
                "error": f"Workflow '{workflow_id}' not found"
            }
        
        steps = self.workflows[workflow_id]
        context = initial_context or {}
        
        # Get execution order
        execution_order = self._topological_sort(steps)
        
        # Build step lookup
        step_map = {step.step_id: step for step in steps}
        
        # Execution state
        completed_steps = []
        failed_steps = []
        skipped_steps = []
        step_results = {}
        
        # Execute steps in order
        for idx, step_id in enumerate(execution_order):
            step = step_map[step_id]
            
            # Check if dependencies completed successfully
            deps_satisfied = all(
                step_map[dep_id].status == "completed"
                for dep_id in step.depends_on
            )
            
            if not deps_satisfied:
                step.status = "skipped"
                skipped_steps.append(step_id)
                continue
            
            # Execute step
            step.status = "running"
            
            # Audit: Log step start
            if self.enable_audit:
                self.audit.log_event(
                    event_type=EventType.LLM_CALL,
                    component="agent_orchestration",
                    details={
                        "workflow_id": workflow_id,
                        "step_id": step_id,
                        "step_name": step.name,
                        "action": "step_start"
                    },
                    user_id=context.get("user_id", "system")
                )
            
            try:
                import time
                start_time = time.time()
                
                # Call the step's action with context
                result = step.action(context)
                
                # PII Detection: Check step result for PII
                pii_found = False
                if self.enable_pii_detection and isinstance(result, str):
                    pii_result = self.pii_detector.detect(result)
                    if pii_result["pii_found"]:
                        pii_found = True
                        # Log PII detection
                        if self.enable_audit:
                            self.audit.log_event(
                                event_type=EventType.PII_DETECTED,
                                component="agent_orchestration",
                                details={
                                    "workflow_id": workflow_id,
                                    "step_id": step_id,
                                    "step_name": step.name,
                                    "pii_types": [m["pii_type"] for m in pii_result["matches"]]
                                },
                                user_id=context.get("user_id", "system")
                            )
                
                step.execution_time = time.time() - start_time
                step.status = "completed"
                step.result = result
                
                # Update context with result
                context[step_id] = result
                step_results[step_id] = result
                
                completed_steps.append(step_id)
                
                # Audit: Log step completion
                if self.enable_audit:
                    self.audit.log_event(
                        event_type=EventType.COMPLETION,
                        component="agent_orchestration",
                        details={
                            "workflow_id": workflow_id,
                            "step_id": step_id,
                            "step_name": step.name,
                            "execution_time": step.execution_time,
                            "pii_found": pii_found
                        },
                        user_id=context.get("user_id", "system")
                    )
                
                # Auto-checkpoint if configured
                if checkpoint_frequency > 0 and (idx + 1) % checkpoint_frequency == 0:
                    checkpoint_id = f"{workflow_id}_auto_{idx + 1}"
                    self._create_checkpoint(
                        workflow_id=workflow_id,
                        checkpoint_id=checkpoint_id,
                        state=context.copy()
                    )
                
            except Exception as e:
                step.status = "failed"
                step.error = e
                failed_steps.append(step_id)
                
                # Audit: Log step failure
                if self.enable_audit:
                    self.audit.log_event(
                        event_type=EventType.ERROR,
                        component="agent_orchestration",
                        details={
                            "workflow_id": workflow_id,
                            "step_id": step_id,
                            "step_name": step.name,
                            "error": str(e)
                        },
                        user_id=context.get("user_id", "system")
                    )
                
                if not continue_on_error:
                    break
        
        # Create execution trace
        trace = {
            "workflow_id": workflow_id,
            "execution_order": execution_order,
            "completed_steps": completed_steps,
            "failed_steps": failed_steps,
            "skipped_steps": skipped_steps,
            "step_details": [step.to_dict() for step in steps],
            "timestamp": self._get_timestamp()
        }
        
        self.execution_traces.append(trace)
        
        # Determine overall status
        if failed_steps and not continue_on_error:
            status = "failed"
        elif failed_steps:
            status = "partial_success"
        else:
            status = "success"
        
        return {
            "status": status,
            "workflow_id": workflow_id,
            "steps_completed": len(completed_steps),
            "steps_failed": len(failed_steps),
            "steps_skipped": len(skipped_steps),
            "total_steps": len(steps),
            "results": step_results,
            "execution_order": execution_order,
            "trace": trace
        }
    
    # ========== Checkpoint Management ==========
    
    def _create_checkpoint(
        self,
        workflow_id: str,
        checkpoint_id: str,
        state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a checkpoint of the current workflow state."""
        checkpoint = WorkflowCheckpoint(checkpoint_id, state)
        checkpoint.timestamp = self._get_timestamp()
        
        self.checkpoints[checkpoint_id] = checkpoint
        
        return {
            "status": "success",
            "checkpoint_id": checkpoint_id,
            "workflow_id": workflow_id,
            "state_size": len(state),
            "timestamp": checkpoint.timestamp
        }
    
    def _rollback_to_checkpoint(
        self,
        workflow_id: str,
        checkpoint_id: str
    ) -> Dict[str, Any]:
        """Rollback workflow to a previous checkpoint."""
        if checkpoint_id not in self.checkpoints:
            return {
                "status": "error",
                "error": f"Checkpoint '{checkpoint_id}' not found"
            }
        
        checkpoint = self.checkpoints[checkpoint_id]
        
        # Reset workflow steps
        if workflow_id in self.workflows:
            for step in self.workflows[workflow_id]:
                step.status = "pending"
                step.result = None
                step.error = None
        
        return {
            "status": "success",
            "checkpoint_id": checkpoint_id,
            "workflow_id": workflow_id,
            "restored_state": checkpoint.state,
            "checkpoint_timestamp": checkpoint.timestamp
        }
    
    # ========== Utility Methods ==========
    
    def get_workflow(self, workflow_id: str) -> Optional[List[AgentStep]]:
        """Get workflow by ID."""
        return self.workflows.get(workflow_id)
    
    def list_workflows(self) -> List[str]:
        """List all workflow IDs."""
        return list(self.workflows.keys())
    
    def get_execution_traces(
        self,
        workflow_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get execution traces, optionally filtered by workflow ID."""
        if workflow_id:
            return [t for t in self.execution_traces if t["workflow_id"] == workflow_id]
        return self.execution_traces
    
    def list_checkpoints(self, workflow_id: Optional[str] = None) -> List[str]:
        """List checkpoint IDs, optionally filtered by workflow ID."""
        if workflow_id:
            return [
                cp_id for cp_id, cp in self.checkpoints.items()
                if cp_id.startswith(workflow_id)
            ]
        return list(self.checkpoints.keys())
    
    def clear_workflow(self, workflow_id: str):
        """Clear a workflow and its associated data."""
        if workflow_id in self.workflows:
            del self.workflows[workflow_id]
        
        # Clear checkpoints
        checkpoint_ids = [cp_id for cp_id in self.checkpoints if cp_id.startswith(workflow_id)]
        for cp_id in checkpoint_ids:
            del self.checkpoints[cp_id]
        
        # Clear traces
        self.execution_traces = [
            t for t in self.execution_traces if t["workflow_id"] != workflow_id
        ]
    
    def _get_timestamp(self) -> str:
        """Get current timestamp (simplified)."""
        import time
        return str(int(time.time()))
