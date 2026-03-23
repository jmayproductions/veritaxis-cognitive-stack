"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: Failure Handling & Rollback System
Handles execution failures with structured diagnostics and clean rollback.

This module handles Phase 5 of orchestration:
- Failure classification
- Root cause analysis
- Rollback to checkpoints
- Remediation suggestions
- Retry logic
"""

from typing import List, Dict, Optional, Tuple
from orchestrator_schemas import (
    ExecutionReport, FailureDiagnostic, FailureType, NodeExecutionResult,
    NodeStatus, DAGNode, ExecutionPlan
)
from dag_executor import ExecutionContext, CheckpointManager
import traceback as tb
import re


# ============================================================================
# FAILURE CLASSIFIER
# ============================================================================

class FailureClassifier:
    """
    Classifies failures into actionable categories.
    
    Categories:
    - PRECONDITION_FAILURE: Input missing, module unavailable
    - EXECUTION_FAILURE: Module crashed, Blender error
    - VALIDATION_FAILURE: Output invalid, constraint violation
    - POLICY_VIOLATION: Budget exceeded, unauthorized operation
    - TIMEOUT: Execution exceeded time limit
    - OUT_OF_MEMORY: Memory exhausted
    """
    
    def classify(
        self,
        node: DAGNode,
        error_message: str,
        stack_trace: Optional[str] = None
    ) -> FailureType:
        """
        Classify failure type from error message.
        
        Args:
            node: Failed DAG node
            error_message: Error message
            stack_trace: Optional stack trace
        
        Returns:
            FailureType enum
        """
        error_lower = error_message.lower()
        
        # Timeout
        if any(keyword in error_lower for keyword in ["timeout", "time out", "exceeded time"]):
            return FailureType.TIMEOUT
        
        # Out of memory
        if any(keyword in error_lower for keyword in ["memory", "oom", "out of memory", "memoryerror"]):
            return FailureType.OUT_OF_MEMORY
        
        # Precondition failure
        if any(keyword in error_lower for keyword in [
            "file not found",
            "module not found",
            "not available",
            "missing input",
            "precondition failed"
        ]):
            return FailureType.PRECONDITION_FAILURE
        
        # Validation failure
        if any(keyword in error_lower for keyword in [
            "validation failed",
            "invalid output",
            "constraint violation",
            "schema mismatch"
        ]):
            return FailureType.VALIDATION_FAILURE
        
        # Policy violation
        if any(keyword in error_lower for keyword in [
            "policy",
            "unauthorized",
            "forbidden",
            "budget exceeded"
        ]):
            return FailureType.POLICY_VIOLATION
        
        # Default: execution failure
        return FailureType.EXECUTION_FAILURE


# ============================================================================
# ROOT CAUSE ANALYZER
# ============================================================================

class RootCauseAnalyzer:
    """
    Analyzes failures to identify root causes.
    
    Provides:
    - Detailed error analysis
    - Context from execution trace
    - Related issues from other nodes
    """
    
    def analyze(
        self,
        failed_node: DAGNode,
        error_message: str,
        execution_trace: List[str],
        plan: ExecutionPlan,
        stack_trace: Optional[str] = None
    ) -> str:
        """
        Analyze root cause of failure.
        
        Returns:
            Detailed root cause description
        """
        analysis = []
        
        # Extract key error info
        analysis.append(f"Node '{failed_node.node_id}' ({failed_node.module_name}) failed")
        analysis.append(f"Error: {error_message}")
        
        # Analyze execution context
        if execution_trace:
            analysis.append(f"Failed after {len(execution_trace)} steps")
            
            # Check if failure was immediate or late
            if len(execution_trace) == 1:
                analysis.append("→ Failure occurred immediately (likely input/precondition issue)")
            else:
                analysis.append(f"→ Previous node was '{execution_trace[-2]}'")
        
        # Analyze inputs
        input_analysis = self._analyze_inputs(failed_node)
        if input_analysis:
            analysis.append(f"Input analysis: {input_analysis}")
        
        # Extract stack trace info
        if stack_trace:
            critical_lines = self._extract_critical_lines(stack_trace)
            if critical_lines:
                analysis.append(f"Critical trace: {critical_lines}")
        
        return " | ".join(analysis)
    
    def _analyze_inputs(self, node: DAGNode) -> str:
        """Analyze node inputs for potential issues"""
        issues = []
        
        for input_name, input_value in node.inputs.items():
            # Check for missing references
            if isinstance(input_value, str) and "${" in input_value:
                issues.append(f"{input_name} references another node's output")
            
            # Check for file paths
            if "path" in input_name or "file" in input_name:
                if not isinstance(input_value, str) or not input_value:
                    issues.append(f"{input_name} may be invalid")
        
        return ", ".join(issues) if issues else ""
    
    def _extract_critical_lines(self, stack_trace: str) -> str:
        """Extract most relevant lines from stack trace"""
        lines = stack_trace.split("\n")
        
        # Look for actual error line
        for line in reversed(lines):
            if "Error:" in line or "Exception:" in line:
                return line.strip()
        
        # Return last non-empty line
        for line in reversed(lines):
            if line.strip():
                return line.strip()
        
        return ""


# ============================================================================
# ROLLBACK MANAGER
# ============================================================================

class RollbackManager:
    """
    Manages rollback to previous checkpoints.
    
    Features:
    - Rollback to specific checkpoint
    - Cleanup partial outputs
    - Restore Blender state
    """
    
    def __init__(self, checkpoint_manager: CheckpointManager):
        self.checkpoint_manager = checkpoint_manager
    
    def rollback(
        self,
        context: ExecutionContext,
        checkpoint_id: str
    ) -> Tuple[bool, str]:
        """
        Rollback to checkpoint.
        
        Args:
            context: Execution context
            checkpoint_id: Checkpoint to restore
        
        Returns:
            (success, message)
        """
        try:
            # Load checkpoint
            context.load_checkpoint(checkpoint_id)
            
            # Clear outputs after this checkpoint
            self._clear_downstream_outputs(context, checkpoint_id)
            
            return True, f"Successfully rolled back to {checkpoint_id}"
        
        except Exception as e:
            return False, f"Rollback failed: {str(e)}"
    
    def _clear_downstream_outputs(
        self,
        context: ExecutionContext,
        checkpoint_id: str
    ):
        """Clear outputs produced after checkpoint"""
        
        # Find checkpoint index in timeline
        checkpoint_index = None
        for i, result in enumerate(context.timeline):
            if result.checkpoint_id == checkpoint_id:
                checkpoint_index = i
                break
        
        if checkpoint_index is None:
            return
        
        # Clear outputs from nodes after checkpoint
        for result in context.timeline[checkpoint_index + 1:]:
            for output_name in result.outputs.keys():
                if output_name in context.asset_registry:
                    del context.asset_registry[output_name]


# ============================================================================
# REMEDIATION SUGGESTER
# ============================================================================

class RemediationSuggester:
    """
    Suggests actionable remediation steps for failures.
    
    Provides:
    - Specific actions to fix issue
    - Alternative approaches
    - Parameter adjustments
    """
    
    def suggest(
        self,
        failure_type: FailureType,
        failed_node: DAGNode,
        error_message: str
    ) -> List[str]:
        """
        Suggest remediation steps.
        
        Returns:
            List of actionable remediation steps
        """
        suggestions = []
        
        if failure_type == FailureType.TIMEOUT:
            suggestions.extend([
                f"Increase timeout for {failed_node.module_name}",
                "Reduce input complexity (lower poly count, smaller textures)",
                f"Optimize {failed_node.module_name} performance",
                "Split work into smaller batches",
            ])
        
        elif failure_type == FailureType.OUT_OF_MEMORY:
            suggestions.extend([
                "Increase memory budget",
                "Reduce poly count or asset size",
                "Enable streaming mode if available",
                "Close other applications to free memory",
                "Use simpler materials or textures",
            ])
        
        elif failure_type == FailureType.PRECONDITION_FAILURE:
            suggestions.extend([
                "Ensure all input files exist",
                f"Verify {failed_node.module_name} is installed and available",
                "Check that required dependencies are met",
                "Validate input file paths",
            ])
        
        elif failure_type == FailureType.VALIDATION_FAILURE:
            suggestions.extend([
                "Check output schema matches expectations",
                "Regenerate asset with stricter validation",
                "Manually inspect and fix asset",
                "Adjust validation constraints",
            ])
        
        elif failure_type == FailureType.POLICY_VIOLATION:
            suggestions.extend([
                "Request policy exception",
                "Reduce scope to fit within policy limits",
                "Use alternative approach that complies with policy",
            ])
        
        elif failure_type == FailureType.EXECUTION_FAILURE:
            suggestions.extend([
                f"Check {failed_node.module_name} logs for detailed error",
                "Validate input data types and values",
                "Ensure module dependencies are installed",
                "Try running module in isolation to reproduce issue",
                "Check Blender version compatibility",
            ])
        
        # Add error-specific suggestions
        error_specific = self._error_specific_suggestions(error_message)
        if error_specific:
            suggestions.extend(error_specific)
        
        return suggestions
    
    def _error_specific_suggestions(self, error_message: str) -> List[str]:
        """Extract suggestions from error message"""
        suggestions = []
        error_lower = error_message.lower()
        
        if "non-manifold" in error_lower:
            suggestions.append("Use mesh repair tools to fix non-manifold geometry")
        
        if "material" in error_lower:
            suggestions.append("Strip materials or use default material")
        
        if "import" in error_lower:
            suggestions.append("Verify file format is supported")
        
        if "permission" in error_lower:
            suggestions.append("Check file permissions")
        
        return suggestions


# ============================================================================
# RETRY MANAGER
# ============================================================================

class RetryManager:
    """
    Manages retry logic for failed nodes.
    
    Features:
    - Exponential backoff
    - Retry with parameter adjustments
    - Maximum retry limits
    """
    
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
    
    def should_retry(
        self,
        node: DAGNode,
        failure_type: FailureType
    ) -> bool:
        """Determine if node should be retried"""
        
        # Don't retry if max retries reached
        if node.retry_count >= node.max_retries:
            return False
        
        # Retry on transient failures
        if failure_type in [FailureType.TIMEOUT, FailureType.OUT_OF_MEMORY]:
            return True
        
        # Don't retry on permanent failures
        if failure_type in [
            FailureType.PRECONDITION_FAILURE,
            FailureType.POLICY_VIOLATION
        ]:
            return False
        
        # Retry execution failures once
        if failure_type == FailureType.EXECUTION_FAILURE:
            return node.retry_count == 0
        
        return False
    
    def adjust_params_for_retry(
        self,
        node: DAGNode,
        failure_type: FailureType
    ) -> Dict[str, any]:
        """Suggest parameter adjustments for retry"""
        adjustments = {}
        
        if failure_type == FailureType.TIMEOUT:
            # Increase timeout by 50%
            node.estimated_runtime_seconds *= 1.5
            adjustments["timeout"] = node.estimated_runtime_seconds
        
        elif failure_type == FailureType.OUT_OF_MEMORY:
            # Reduce complexity if possible
            if "poly_budget" in node.inputs:
                node.inputs["poly_budget"] = int(node.inputs["poly_budget"] * 0.75)
                adjustments["poly_budget"] = node.inputs["poly_budget"]
        
        return adjustments


# ============================================================================
# FAILURE HANDLER (MAIN)
# ============================================================================

class FailureHandler:
    """
    Main failure handling orchestrator.
    
    Coordinates:
    - Failure classification
    - Root cause analysis
    - Rollback execution
    - Remediation suggestions
    - Retry logic
    """
    
    def __init__(self, checkpoint_manager: CheckpointManager):
        self.classifier = FailureClassifier()
        self.analyzer = RootCauseAnalyzer()
        self.rollback_manager = RollbackManager(checkpoint_manager)
        self.suggester = RemediationSuggester()
        self.retry_manager = RetryManager()
    
    def handle_failure(
        self,
        failed_node: DAGNode,
        error_message: str,
        execution_trace: List[str],
        plan: ExecutionPlan,
        context: ExecutionContext,
        stack_trace: Optional[str] = None
    ) -> FailureDiagnostic:
        """
        Handle node failure completely.
        
        Returns:
            FailureDiagnostic with all failure information
        """
        # Classify failure
        failure_type = self.classifier.classify(failed_node, error_message, stack_trace)
        
        # Analyze root cause
        root_cause = self.analyzer.analyze(
            failed_node,
            error_message,
            execution_trace,
            plan,
            stack_trace
        )
        
        # Suggest remediation
        remediation_steps = self.suggester.suggest(
            failure_type,
            failed_node,
            error_message
        )
        
        # Determine if retry is suggested
        retry_suggested = self.retry_manager.should_retry(failed_node, failure_type)
        retry_params = None
        if retry_suggested:
            retry_params = self.retry_manager.adjust_params_for_retry(failed_node, failure_type)
        
        # Attempt rollback
        rollback_checkpoint = self._find_rollback_checkpoint(execution_trace, context)
        rollback_succeeded = False
        
        if rollback_checkpoint:
            rollback_succeeded, _ = self.rollback_manager.rollback(
                context,
                rollback_checkpoint
            )
        
        # Create diagnostic
        diagnostic = FailureDiagnostic(
            execution_id=context.execution_id,
            failure_type=failure_type,
            failed_node_id=failed_node.node_id,
            failed_module=failed_node.module_name,
            root_cause=root_cause,
            error_message=error_message,
            stack_trace=stack_trace,
            execution_trace=execution_trace,
            remediation_steps=remediation_steps,
            retry_suggested=retry_suggested,
            retry_with_different_params=retry_params,
            rollback_checkpoint_id=rollback_checkpoint,
            rollback_succeeded=rollback_succeeded
        )
        
        return diagnostic
    
    def _find_rollback_checkpoint(
        self,
        execution_trace: List[str],
        context: ExecutionContext
    ) -> Optional[str]:
        """Find checkpoint to roll back to (last successful node)"""
        if len(execution_trace) < 2:
            return None
        
        # Get second-to-last node (last successful)
        last_successful_node = execution_trace[-2]
        
        return context.checkpoints.get(last_successful_node)


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_failure_diagnostic(
    failed_node: DAGNode,
    error_message: str,
    execution_context: ExecutionContext
) -> FailureDiagnostic:
    """Quick diagnostic creation"""
    classifier = FailureClassifier()
    failure_type = classifier.classify(failed_node, error_message)
    
    suggester = RemediationSuggester()
    remediation = suggester.suggest(failure_type, failed_node, error_message)
    
    return FailureDiagnostic(
        execution_id=execution_context.execution_id,
        failure_type=failure_type,
        failed_node_id=failed_node.node_id,
        failed_module=failed_node.module_name,
        root_cause=error_message,
        error_message=error_message,
        execution_trace=[],
        remediation_steps=remediation
    )
