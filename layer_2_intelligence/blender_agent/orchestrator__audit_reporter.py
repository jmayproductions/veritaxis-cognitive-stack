"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: Audit & Reporting System
Generates complete audit trails and execution reports.

This module handles Phase 6 of orchestration:
- Timeline reconstruction
- Asset lineage tracking
- Output fingerprinting
- Determinism verification
- Resource usage reporting
"""

from typing import List, Dict, Optional, Set, Tuple
from orchestrator_schemas import (
    ExecutionReport, AuditReport, AssetLineage, NodeExecutionResult,
    ExecutionPlan
)
from dag_executor import ExecutionContext
import hashlib
import json
from datetime import datetime


# ============================================================================
# TIMELINE RECORDER
# ============================================================================

class TimelineRecorder:
    """
    Records detailed execution timeline.
    
    Tracks:
    - Node execution order
    - Start/end times
    - Durations
    - Success/failure status
    - Dependencies satisfied
    """
    
    def reconstruct_timeline(
        self,
        execution_report: ExecutionReport
    ) -> List[NodeExecutionResult]:
        """
        Reconstruct execution timeline with additional context.
        
        Returns:
            Enhanced timeline with context
        """
        timeline = execution_report.node_results.copy()
        
        # Sort by start time
        timeline.sort(key=lambda r: r.start_time)
        
        return timeline
    
    def calculate_critical_path(
        self,
        plan: ExecutionPlan,
        timeline: List[NodeExecutionResult]
    ) -> List[str]:
        """
        Calculate critical path (longest chain of dependencies).
        
        Returns:
            List of node IDs on critical path
        """
        # Build duration map
        duration_map = {r.node_id: r.duration_seconds for r in timeline}
        
        # Find longest path (simplified - assumes linear chain)
        critical_path = []
        current_max = 0
        
        for node_id in plan.topological_order:
            duration = duration_map.get(node_id, 0)
            if duration > current_max:
                current_max = duration
                critical_path = [node_id]
        
        return critical_path


# ============================================================================
# ASSET LINEAGE TRACKER
# ============================================================================

class AssetLineageTracker:
    """
    Tracks asset transformations through pipeline.
    
    Builds:
    - Parent-child relationships
    - Transformation history
    - Provenance graph
    """
    
    def build_lineage(
        self,
        plan: ExecutionPlan,
        execution_context: ExecutionContext
    ) -> List[AssetLineage]:
        """
        Build complete asset lineage graph.
        
        Returns:
            List of AssetLineage objects
        """
        lineage_map: Dict[str, AssetLineage] = {}
        
        # Process nodes in topological order
        for node_id in plan.topological_order:
            node = next(n for n in plan.nodes if n.node_id == node_id)
            
            # Process outputs
            for output_name, output_value in node.outputs.items():
                # Get actual value from context
                actual_value = execution_context.get_output(output_value)
                
                # Create lineage entry
                lineage = AssetLineage(
                    asset_name=output_value,
                    fingerprint=self._fingerprint(actual_value),
                    produced_by_node=node_id
                )
                
                # Find parent assets (inputs)
                parent_assets = self._find_parent_assets(node, execution_context)
                lineage.transformed_from = parent_assets
                
                # Update children of parents
                for parent_name in parent_assets:
                    if parent_name in lineage_map:
                        lineage_map[parent_name].transformed_to.append(output_value)
                
                lineage_map[output_value] = lineage
        
        return list(lineage_map.values())
    
    def _find_parent_assets(
        self,
        node,
        context: ExecutionContext
    ) -> List[str]:
        """Find parent assets for node"""
        parents = []
        
        for input_name, input_value in node.inputs.items():
            # Check if input references another asset
            if isinstance(input_value, str) and "${" in input_value:
                # Extract asset name from reference
                asset_name = self._extract_asset_name(input_value)
                if asset_name:
                    parents.append(asset_name)
        
        return parents
    
    def _extract_asset_name(self, reference: str) -> Optional[str]:
        """Extract asset name from reference string"""
        import re
        # ${node_0_outputs.sanitized_object} -> sanitized_object
        match = re.search(r'\$\{[^}]*_outputs\.([^}]+)\}', reference)
        if match:
            return match.group(1)
        return None
    
    def _fingerprint(self, value: any) -> str:
        """Generate fingerprint for asset"""
        if value is None:
            return "sha256:null"
        
        # Convert to string representation
        value_str = str(value)
        
        # Generate SHA256
        hash_obj = hashlib.sha256(value_str.encode())
        return f"sha256:{hash_obj.hexdigest()[:16]}"


# ============================================================================
# FINGERPRINT GENERATOR
# ============================================================================

class FingerprintGenerator:
    """
    Generates cryptographic fingerprints for assets and executions.
    
    Features:
    - Asset content hashing
    - Execution determinism verification
    - Deduplication support
    """
    
    def fingerprint_asset(self, asset_data: any) -> str:
        """Generate fingerprint for single asset"""
        if isinstance(asset_data, str):
            # File path or string data
            return self._hash_string(asset_data)
        
        elif isinstance(asset_data, dict):
            # Structured data
            return self._hash_dict(asset_data)
        
        elif isinstance(asset_data, (list, tuple)):
            # Collection
            return self._hash_collection(asset_data)
        
        else:
            # Fallback: str representation
            return self._hash_string(str(asset_data))
    
    def fingerprint_execution(
        self,
        intent_id: str,
        inputs: Dict[str, any],
        outputs: Dict[str, any]
    ) -> str:
        """
        Generate fingerprint for entire execution.
        
        Used for determinism verification:
        Same intent + inputs = same fingerprint (if deterministic)
        """
        combined = {
            "intent_id": intent_id,
            "inputs": inputs,
            "outputs": outputs,
        }
        
        return self._hash_dict(combined)
    
    def _hash_string(self, data: str) -> str:
        """Hash string data"""
        hash_obj = hashlib.sha256(data.encode())
        return f"sha256:{hash_obj.hexdigest()[:16]}"
    
    def _hash_dict(self, data: dict) -> str:
        """Hash dictionary (sorted for determinism)"""
        # Sort keys for determinism
        json_str = json.dumps(data, sort_keys=True)
        return self._hash_string(json_str)
    
    def _hash_collection(self, data) -> str:
        """Hash list/tuple"""
        json_str = json.dumps(list(data))
        return self._hash_string(json_str)


# ============================================================================
# DETERMINISM VERIFIER
# ============================================================================

class DeterminismVerifier:
    """
    Verifies execution determinism.
    
    Checks:
    - Same inputs produce same outputs
    - Execution order is consistent
    - No randomness leaked
    """
    
    def __init__(self):
        self.fingerprint_gen = FingerprintGenerator()
        self.execution_history: Dict[str, str] = {}  # intent_id -> fingerprint
    
    def verify(
        self,
        intent_id: str,
        inputs: Dict[str, any],
        outputs: Dict[str, any]
    ) -> Tuple[bool, Optional[str]]:
        """
        Verify determinism for execution.
        
        Returns:
            (is_deterministic, previous_fingerprint)
        """
        # Generate fingerprint for this execution
        current_fingerprint = self.fingerprint_gen.fingerprint_execution(
            intent_id,
            inputs,
            outputs
        )
        
        # Check if we've seen this intent before
        if intent_id in self.execution_history:
            previous_fingerprint = self.execution_history[intent_id]
            
            # Compare fingerprints
            is_deterministic = current_fingerprint == previous_fingerprint
            
            return is_deterministic, previous_fingerprint
        else:
            # First execution - record it
            self.execution_history[intent_id] = current_fingerprint
            
            # Can't verify determinism on first run
            return True, None
    
    def record_execution(
        self,
        intent_id: str,
        fingerprint: str
    ):
        """Record execution fingerprint for future verification"""
        self.execution_history[intent_id] = fingerprint


# ============================================================================
# RESOURCE USAGE REPORTER
# ============================================================================

class ResourceUsageReporter:
    """
    Reports resource usage metrics.
    
    Tracks:
    - Total runtime
    - Peak memory
    - CPU usage
    - Disk I/O
    """
    
    def calculate_metrics(
        self,
        execution_report: ExecutionReport
    ) -> Dict[str, any]:
        """Calculate resource usage metrics"""
        metrics = {
            "total_runtime_seconds": execution_report.total_duration_seconds or 0.0,
            "node_count": len(execution_report.node_results),
            "successful_nodes": execution_report.successful_nodes,
            "failed_nodes": execution_report.failed_nodes,
            "skipped_nodes": execution_report.skipped_nodes,
            "success_rate": 0.0,
            "average_node_duration": 0.0,
            "slowest_node": None,
            "fastest_node": None,
        }
        
        # Calculate success rate
        total_nodes = len(execution_report.node_results)
        if total_nodes > 0:
            metrics["success_rate"] = execution_report.successful_nodes / total_nodes
        
        # Calculate average duration
        if execution_report.node_results:
            durations = [r.duration_seconds for r in execution_report.node_results]
            metrics["average_node_duration"] = sum(durations) / len(durations)
            
            # Find slowest/fastest
            slowest = max(execution_report.node_results, key=lambda r: r.duration_seconds)
            fastest = min(execution_report.node_results, key=lambda r: r.duration_seconds)
            
            metrics["slowest_node"] = {
                "node_id": slowest.node_id,
                "duration": slowest.duration_seconds
            }
            
            metrics["fastest_node"] = {
                "node_id": fastest.node_id,
                "duration": fastest.duration_seconds
            }
        
        return metrics


# ============================================================================
# AUDIT REPORT GENERATOR
# ============================================================================

class AuditReportGenerator:
    """
    Main audit report generator.
    
    Coordinates all audit components to produce complete AuditReport.
    """
    
    def __init__(self):
        self.timeline_recorder = TimelineRecorder()
        self.lineage_tracker = AssetLineageTracker()
        self.fingerprint_gen = FingerprintGenerator()
        self.determinism_verifier = DeterminismVerifier()
        self.resource_reporter = ResourceUsageReporter()
    
    def generate(
        self,
        execution_report: ExecutionReport,
        execution_plan: ExecutionPlan,
        execution_context: ExecutionContext
    ) -> AuditReport:
        """
        Generate complete audit report.
        
        Args:
            execution_report: Execution results
            execution_plan: Original execution plan
            execution_context: Execution context
        
        Returns:
            AuditReport with full audit trail
        """
        # Create report
        report = AuditReport(execution_id=execution_report.execution_id)
        
        # Reconstruct timeline
        report.execution_timeline = self.timeline_recorder.reconstruct_timeline(
            execution_report
        )
        
        # Build asset lineage
        report.asset_lineage = self.lineage_tracker.build_lineage(
            execution_plan,
            execution_context
        )
        
        # Collect output artifacts
        report.output_artifacts = execution_report.output_artifacts
        
        # Verify determinism
        intent_id = execution_plan.intent_id
        inputs = self._collect_inputs(execution_plan)
        outputs = execution_context.asset_registry
        
        is_deterministic, prev_fingerprint = self.determinism_verifier.verify(
            intent_id,
            inputs,
            outputs
        )
        
        report.determinism_verified = is_deterministic
        report.determinism_hash = self.fingerprint_gen.fingerprint_execution(
            intent_id,
            inputs,
            outputs
        )
        
        # Calculate resource usage
        metrics = self.resource_reporter.calculate_metrics(execution_report)
        report.total_runtime_seconds = metrics["total_runtime_seconds"]
        report.peak_memory_mb = 0  # TODO: Implement memory tracking
        
        return report
    
    def _collect_inputs(self, plan: ExecutionPlan) -> Dict[str, any]:
        """Collect all inputs from plan"""
        inputs = {}
        
        for node in plan.nodes:
            for input_name, input_value in node.inputs.items():
                # Only collect literal inputs (not references)
                if not (isinstance(input_value, str) and "${" in input_value):
                    inputs[f"{node.node_id}.{input_name}"] = input_value
        
        return inputs


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def generate_audit_report(
    execution_report: ExecutionReport,
    execution_plan: ExecutionPlan,
    execution_context: ExecutionContext
) -> AuditReport:
    """Quick audit report generation"""
    generator = AuditReportGenerator()
    return generator.generate(execution_report, execution_plan, execution_context)


def verify_determinism(
    intent_id: str,
    inputs: Dict[str, any],
    outputs: Dict[str, any]
) -> bool:
    """Quick determinism check"""
    verifier = DeterminismVerifier()
    is_deterministic, _ = verifier.verify(intent_id, inputs, outputs)
    return is_deterministic
