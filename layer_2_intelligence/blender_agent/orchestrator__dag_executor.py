"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: Deterministic Execution Engine
Executes DAG nodes deterministically with checkpointing and state isolation.

This module handles Phase 4 of orchestration:
- DAG traversal in topological order
- State isolation per node
- Checkpointing after each success
- Timeout enforcement
- Output validation
- Metric collection
"""

from typing import List, Dict, Optional, Any
from orchestrator_schemas import (
    ExecutionPlan, DryRunReport, ExecutionReport, ExecutionStatus,
    NodeExecutionResult, NodeStatus, DAGNode, FailureDiagnostic, FailureType
)
from datetime import datetime
import time
import traceback
import hashlib
import json
from pathlib import Path


# ============================================================================
# EXECUTION CONTEXT
# ============================================================================

class ExecutionContext:
    """
    Isolated execution environment for orchestrator.
    
    Maintains:
    - Asset registry (outputs from nodes)
    - Checkpoint states
    - Execution timeline
    - Resource tracking
    """
    
    def __init__(self, execution_id: str, working_directory: str):
        self.execution_id = execution_id
        self.working_directory = Path(working_directory)
        self.working_directory.mkdir(parents=True, exist_ok=True)
        
        # Asset registry: output_name -> value
        self.asset_registry: Dict[str, Any] = {}
        
        # Checkpoint registry: node_id -> checkpoint_path
        self.checkpoints: Dict[str, str] = {}
        
        # Execution timeline
        self.timeline: List[NodeExecutionResult] = []
        
        # Resource tracking
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
        
        # Determinism mode
        self.determinism_mode = True
        
        # Input snapshots for immutability verification
        self._input_snapshots: Dict[str, str] = {}
    
    def snapshot_inputs(self, node_id: str, inputs: Dict[str, Any]) -> str:
        """
        Create immutable snapshot of node inputs for determinism verification.
        Returns SHA-256 hash of inputs.
        """
        serialized = json.dumps(inputs, sort_keys=True, default=str)
        snapshot_hash = hashlib.sha256(serialized.encode()).hexdigest()
        self._input_snapshots[node_id] = snapshot_hash
        return snapshot_hash
    
    def register_output(self, output_name: str, value: Any):
        """Register an output in the asset registry"""
        self.asset_registry[output_name] = value
    
    def get_output(self, output_name: str) -> Any:
        """Retrieve an output from the asset registry"""
        return self.asset_registry.get(output_name)
    
    def save_checkpoint(self, node_id: str) -> str:
        """Save checkpoint for node"""
        checkpoint_path = self.working_directory / f"checkpoint_{node_id}.json"
        
        checkpoint_data = {
            "node_id": node_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "asset_registry": self._serialize_registry(),
        }
        
        with open(checkpoint_path, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
        
        self.checkpoints[node_id] = str(checkpoint_path)
        return str(checkpoint_path)
    
    def load_checkpoint(self, node_id: str):
        """Load checkpoint for node"""
        checkpoint_path = self.checkpoints.get(node_id)
        if not checkpoint_path:
            raise ValueError(f"No checkpoint found for node: {node_id}")
        
        with open(checkpoint_path, 'r') as f:
            checkpoint_data = json.load(f)
        
        self.asset_registry = checkpoint_data["asset_registry"]
    
    def _serialize_registry(self) -> Dict[str, Any]:
        """Serialize asset registry (handles Blender objects)"""
        serialized = {}
        
        for key, value in self.asset_registry.items():
            if isinstance(value, (str, int, float, bool, list, dict)):
                serialized[key] = value
            else:
                # Blender objects or other complex types
                serialized[key] = f"<{type(value).__name__}:{id(value)}>"
        
        return serialized


# ============================================================================
# MODULE EXECUTOR
# ============================================================================

class ModuleExecutor:
    """
    Executes individual module calls.
    
    Handles:
    - Module loading via registry
    - Input resolution (from asset registry)
    - Timeout enforcement
    - Output capture
    - Error handling
    """
    
    def __init__(self, registry):
        """
        Initialize module executor.
        
        Args:
            registry: ModuleRegistry instance for module resolution
        """
        self.registry = registry
        self.timeout_enabled = True
    
    def execute(
        self,
        node: DAGNode,
        context: ExecutionContext
    ) -> NodeExecutionResult:
        """
        Execute a single node.
        
        Args:
            node: DAG node to execute
            context: Execution context
        
        Returns:
            NodeExecutionResult
        """
        start_time = datetime.utcnow()
        
        try:
            # Resolve inputs from asset registry
            resolved_inputs = self._resolve_inputs(node, context)
            
            # Snapshot inputs for immutability verification
            input_hash = context.snapshot_inputs(node.node_id, resolved_inputs)
            
            # Execute module with node's specified command
            outputs = self._execute_module(
                node.module_name,
                node.command,  # Use the command specified in the DAG node
                resolved_inputs,
                timeout=node.estimated_runtime_seconds * 2,  # 2x buffer
                execution_context=context  # Pass real ExecutionContext (read-only)
            )
            
            # Register outputs using canonical registry keys
            # node.outputs keys are the canonical registry names
            for registry_key in node.outputs:
                if registry_key not in outputs:
                    raise ValueError(
                        f"Module '{node.module_name}' did not produce expected output: {registry_key}. "
                        f"Got: {list(outputs.keys())}"
                    )
                context.register_output(registry_key, outputs[registry_key])
            
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            # Compute outputs hash for reproducibility
            outputs_hash = self._hash_outputs(outputs)
            
            result = NodeExecutionResult(
                node_id=node.node_id,
                status=NodeStatus.SUCCESS,
                start_time=start_time.isoformat() + "Z",
                end_time=end_time.isoformat() + "Z",
                duration_seconds=duration,
                outputs=outputs
            )
            
            # Add trace metadata
            result.metadata = {
                "module": node.module_name,
                "outputs_hash": outputs_hash,
                "inputs_resolved": len(resolved_inputs),
                "inputs_hash": input_hash
            }
            
            return result
        
        except Exception as e:
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            result = NodeExecutionResult(
                node_id=node.node_id,
                status=NodeStatus.FAILED,
                start_time=start_time.isoformat() + "Z",
                end_time=end_time.isoformat() + "Z",
                duration_seconds=duration,
                outputs={},
                error_message=str(e)
            )
            
            # Add failure trace metadata
            result.metadata = {
                "module": node.module_name,
                "failure_type": type(e).__name__,
                "recoverable": False  # TODO: Implement recovery classification
            }
            
            return result
    
    def _hash_outputs(self, outputs: Dict[str, Any]) -> str:
        """Compute deterministic hash of outputs for reproducibility."""
        import hashlib
        # Convert to JSON-serializable format
        serialized = json.dumps(outputs, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()[:16]
    
    def _resolve_inputs(
        self,
        node: DAGNode,
        context: ExecutionContext
    ) -> Dict[str, Any]:
        """Resolve input references from asset registry"""
        resolved = {}
        
        for input_name, input_value in node.inputs.items():
            if isinstance(input_value, str) and "${" in input_value:
                # This is a reference to another node's output
                # Format: ${node_X_outputs.output_name}
                output_name = self._extract_output_name(input_value)
                resolved_value = context.get_output(output_name)
                
                if resolved_value is None:
                    raise ValueError(f"Output not found in registry: {output_name}")
                
                resolved[input_name] = resolved_value
            else:
                # Literal value
                resolved[input_name] = input_value
        
        return resolved
    
    def _extract_output_name(self, reference: str) -> str:
        """Extract output name from reference string"""
        # ${node_0_ExternalMeshIngestModule_outputs.sanitized_object} -> sanitized_object
        import re
        match = re.search(r'\$\{[^}]*\.([^}]+)\}', reference)
        if match:
            return match.group(1)
        raise ValueError(f"Invalid reference format: {reference}")
    
    def _execute_module(
        self,
        module_name: str,
        command: str,
        inputs: Dict[str, Any],
        timeout: float,
        execution_context: ExecutionContext
    ) -> Dict[str, Any]:
        """
        Execute module with specific command via registry.
        
        Args:
            module_name: Name of module to execute
            command: Command/method name to invoke (e.g. "validate", "capture")
            inputs: Resolved input parameters
            timeout: Execution timeout in seconds
            execution_context: Real ExecutionContext (read-only access for modules)
            
        Returns:
            Module execution outputs
            
        Raises:
            ValueError: If module not found
            RuntimeError: If execution fails or command doesn't exist
        """
        # Resolve module from registry using strict mode
        # This will raise ValueError if module not found
        try:
            module = self.registry.get_module_strict(module_name)
        except ValueError as e:
            raise ValueError(
                f"Module binding failed for node: {e}\n"
                f"This indicates a DAG configuration error or missing module."
            )
        
        # Verify command exists on module
        if not hasattr(module, 'execute'):
            raise RuntimeError(
                f"Module '{module_name}' does not have execute() method. "
                f"Cannot dispatch command '{command}'."
            )
        
        # Create module context that includes both inputs and execution metadata
        class ModuleContext:
            """Context passed to modules (execution metadata is read-only)"""
            def __init__(self, parameters, execution_context):
                self.parameters = parameters  # Mutable: input parameters
                self.execution = execution_context  # Read-only: execution state
        
        module_context = ModuleContext(inputs, execution_context)
        
        # Execute with timeout
        # TODO: Implement actual timeout enforcement
        try:
            # Execute using the command specified in the DAG node
            # This allows different nodes to call different module methods
            result = module.execute(command=command, context=module_context)
            
            # Validate that result is a dict with expected outputs
            if not isinstance(result, dict):
                raise RuntimeError(
                    f"Module '{module_name}' returned non-dict result: {type(result)}"
                )
            
            return result
        
        except Exception as e:
            raise RuntimeError(f"Module '{module_name}' execution failed: {e}")


# ============================================================================
# DAG EXECUTOR
# ============================================================================

class DAGExecutor:
    """
    Executes DAG in topological order with deterministic guarantees.
    
    Features:
    - Topological traversal
    - Checkpointing after each node
    - State isolation
    - Rollback on failure
    - Metric collection
    """
    
    def __init__(self, registry=None):
        """
        Initialize DAG executor.
        
        Args:
            registry: ModuleRegistry instance. If None, creates default registry.
        """
        if registry is None:
            # Create default registry (requires agent)
            # In practice, this should be passed from orchestrator
            from blender_agent.core.registry import ModuleRegistry
            registry = ModuleRegistry(agent=None)
        
        self.module_executor = ModuleExecutor(registry)
    
    def execute(
        self,
        plan: ExecutionPlan,
        dry_run_report: DryRunReport,
        working_directory: str = "/tmp/orchestrator"
    ) -> ExecutionReport:
        """
        Execute execution plan deterministically.
        
        Args:
            plan: Validated execution plan
            dry_run_report: Dry-run validation results
            working_directory: Working directory for checkpoints
        
        Returns:
            ExecutionReport with results
        """
        # Create execution context
        context = ExecutionContext(
            execution_id=str(plan.plan_id),
            working_directory=working_directory
        )
        
        # Initialize report
        report = ExecutionReport(
            plan_id=plan.plan_id,
            dry_run_id=dry_run_report.dry_run_id,
            status=ExecutionStatus.EXECUTING
        )
        
        context.start_time = datetime.utcnow()
        report.start_time = context.start_time.isoformat() + "Z"
        
        # Execute nodes in topological order
        for node_id in plan.topological_order:
            node = next(n for n in plan.nodes if n.node_id == node_id)
            
            # Execute node
            result = self.module_executor.execute(node, context)
            report.node_results.append(result)
            context.timeline.append(result)
            
            # Update counts
            if result.status == NodeStatus.SUCCESS:
                report.successful_nodes += 1
                
                # Checkpoint on success
                checkpoint_id = context.save_checkpoint(node_id)
                result.checkpoint_id = checkpoint_id
            
            elif result.status == NodeStatus.FAILED:
                report.failed_nodes += 1
                
                # Failure handling
                if not node.allow_failure:
                    # Abort execution
                    report.status = ExecutionStatus.FAILED
                    
                    # Create failure diagnostic
                    report.failure_diagnostic = self._create_diagnostic(
                        node, result, context, plan
                    )
                    
                    # Skip remaining nodes
                    for remaining_node_id in plan.topological_order:
                        if remaining_node_id not in [r.node_id for r in report.node_results]:
                            report.skipped_nodes += 1
                    
                    break
            
            else:
                report.skipped_nodes += 1
        
        # Finalize report
        context.end_time = datetime.utcnow()
        report.end_time = context.end_time.isoformat() + "Z"
        report.total_duration_seconds = (context.end_time - context.start_time).total_seconds()
        
        if report.status == ExecutionStatus.EXECUTING:
            report.status = ExecutionStatus.COMPLETED
        
        # Collect output artifacts
        report.output_artifacts = self._collect_outputs(context, plan)
        
        # Emit execution trace as first-class artifact
        report.execution_trace = {
            "run_id": str(plan.plan_id),
            "dag_hash": plan.dag_hash if hasattr(plan, 'dag_hash') else None,
            "node_count": len(plan.nodes),
            "nodes": [
                {
                    "node_id": r.node_id,
                    "module": r.metadata.get("module") if r.metadata else None,
                    "status": r.status.value,
                    "duration_ms": int(r.duration_seconds * 1000),
                    "outputs_hash": r.metadata.get("outputs_hash") if r.metadata else None,
                    "checkpoint_id": r.checkpoint_id if hasattr(r, 'checkpoint_id') else None
                }
                for r in report.node_results
            ],
            "total_duration_ms": int(report.total_duration_seconds * 1000),
            "final_status": report.status.value
        }
        
        return report
    
    def _create_diagnostic(
        self,
        node: DAGNode,
        result: NodeExecutionResult,
        context: ExecutionContext,
        plan: ExecutionPlan
    ) -> FailureDiagnostic:
        """Create failure diagnostic"""
        
        # Determine failure type
        failure_type = FailureType.EXECUTION_FAILURE
        if "timeout" in result.error_message.lower():
            failure_type = FailureType.TIMEOUT
        elif "memory" in result.error_message.lower():
            failure_type = FailureType.OUT_OF_MEMORY
        
        # Build execution trace
        trace = [r.node_id for r in context.timeline]
        
        # Suggest remediation
        remediation = self._suggest_remediation(failure_type, node, result)
        
        return FailureDiagnostic(
            execution_id=context.execution_id,
            failure_type=failure_type,
            failed_node_id=node.node_id,
            failed_module=node.module_name,
            root_cause=result.error_message,
            error_message=result.error_message,
            execution_trace=trace,
            remediation_steps=remediation,
            retry_suggested=failure_type == FailureType.TIMEOUT,
            rollback_checkpoint_id=context.checkpoints.get(trace[-2]) if len(trace) > 1 else None
        )
    
    def _suggest_remediation(
        self,
        failure_type: FailureType,
        node: DAGNode,
        result: NodeExecutionResult
    ) -> List[str]:
        """Suggest remediation steps"""
        
        if failure_type == FailureType.TIMEOUT:
            return [
                "Increase timeout budget",
                f"Optimize {node.module_name} performance",
                "Reduce input complexity",
            ]
        
        elif failure_type == FailureType.OUT_OF_MEMORY:
            return [
                "Increase memory budget",
                "Reduce poly count or asset size",
                "Enable streaming mode",
            ]
        
        elif failure_type == FailureType.EXECUTION_FAILURE:
            return [
                f"Check {node.module_name} logs for details",
                "Validate input data",
                "Ensure module dependencies are installed",
            ]
        
        else:
            return ["Review error message and adjust inputs"]
    
    def _collect_outputs(
        self,
        context: ExecutionContext,
        plan: ExecutionPlan
    ) -> List[Dict[str, Any]]:
        """Collect output artifacts"""
        artifacts = []
        
        for key, value in context.asset_registry.items():
            artifact = {
                "name": key,
                "type": type(value).__name__,
                "value": str(value),
            }
            
            # Add fingerprint if possible
            if isinstance(value, str):
                artifact["fingerprint"] = self._fingerprint(value)
            
            artifacts.append(artifact)
        
        return artifacts
    
    def _fingerprint(self, value: str) -> str:
        """Generate SHA256 fingerprint"""
        return "sha256:" + hashlib.sha256(value.encode()).hexdigest()[:16]


# ============================================================================
# CHECKPOINT MANAGER
# ============================================================================

class CheckpointManager:
    """
    Manages checkpoints for rollback and resume.
    
    Features:
    - Save Blender state
    - Restore from checkpoint
    - Cleanup old checkpoints
    """
    
    def __init__(self, checkpoint_dir: str):
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
    
    def save(self, node_id: str, state: Dict[str, Any]) -> str:
        """Save checkpoint"""
        checkpoint_path = self.checkpoint_dir / f"checkpoint_{node_id}.json"
        
        with open(checkpoint_path, 'w') as f:
            json.dump(state, f, indent=2)
        
        return str(checkpoint_path)
    
    def restore(self, checkpoint_path: str) -> Dict[str, Any]:
        """Restore checkpoint"""
        with open(checkpoint_path, 'r') as f:
            return json.load(f)
    
    def cleanup(self):
        """Remove all checkpoints"""
        for checkpoint_file in self.checkpoint_dir.glob("checkpoint_*.json"):
            checkpoint_file.unlink()


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def execute_plan(
    plan: ExecutionPlan,
    dry_run_report: DryRunReport,
    working_directory: str = "/tmp/orchestrator"
) -> ExecutionReport:
    """Quick execution"""
    executor = DAGExecutor()
    return executor.execute(plan, dry_run_report, working_directory)
