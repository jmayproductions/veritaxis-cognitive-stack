"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: Dry-Run Validation System
Mandatory pre-flight validation before execution.

This module handles Phase 3 of orchestration:
- Precondition validation
- Schema validation
- Resource estimation
- Policy enforcement
- Blocking issue detection

⚠️ CRITICAL: NO Blender execution allowed during dry-run
"""

from typing import List, Dict, Optional, Tuple
from orchestrator_schemas import (
    ExecutionPlan, DryRunReport, ValidationIssue, DAGNode
)
from dag_planner import ModuleRegistry
import os
from pathlib import Path


# ============================================================================
# PRECONDITION VALIDATOR
# ============================================================================

class PreconditionValidator:
    """
    Validates preconditions for all DAG nodes.
    
    Checks:
    - Input files exist
    - Modules are available
    - Required assets present
    - No syntax errors in inputs
    """
    
    def __init__(self, registry: ModuleRegistry):
        self.registry = registry
    
    def validate(self, plan: ExecutionPlan) -> List[ValidationIssue]:
        """Validate all preconditions"""
        issues = []
        
        for node in plan.nodes:
            # Check module availability
            if not self.registry.is_available(node.module_name):
                issues.append(ValidationIssue(
                    severity="BLOCKING",
                    category="module",
                    message=f"Module not available: {node.module_name}",
                    node_id=node.node_id,
                    remediation=f"Install or register module: {node.module_name}"
                ))
            
            # Check preconditions
            for precondition in node.preconditions:
                if not self._check_precondition(precondition, node):
                    issues.append(ValidationIssue(
                        severity="BLOCKING",
                        category="input",
                        message=f"Precondition failed: {precondition}",
                        node_id=node.node_id,
                        remediation=f"Ensure precondition is met: {precondition}"
                    ))
            
            # Check input files
            file_issues = self._validate_input_files(node)
            issues.extend(file_issues)
        
        return issues
    
    def _check_precondition(self, precondition: str, node: DAGNode) -> bool:
        """Check a single precondition"""
        
        if precondition == "file_exists":
            # Check if file_path input exists
            file_path = node.inputs.get("file_path")
            if file_path and isinstance(file_path, str):
                return os.path.exists(file_path)
            return True  # No file path specified
        
        elif precondition == "blender_available":
            # Check if Blender is available (without executing)
            try:
                import bpy
                return True
            except ImportError:
                return False
        
        elif precondition == "object_exists":
            # Will be validated at runtime
            return True
        
        else:
            # Unknown precondition - assume OK
            return True
    
    def _validate_input_files(self, node: DAGNode) -> List[ValidationIssue]:
        """Validate input file existence"""
        issues = []
        
        for input_name, input_value in node.inputs.items():
            if "file" in input_name or "path" in input_name:
                # This is a file path input
                if isinstance(input_value, str) and not input_value.startswith("${"):
                    # Not a reference, should be a file path
                    if not os.path.exists(input_value):
                        issues.append(ValidationIssue(
                            severity="BLOCKING",
                            category="input",
                            message=f"Input file not found: {input_value}",
                            node_id=node.node_id,
                            remediation=f"Ensure file exists at: {input_value}"
                        ))
        
        return issues


# ============================================================================
# SCHEMA VALIDATOR
# ============================================================================

class SchemaValidator:
    """
    Validates input/output schemas match module expectations.
    
    Checks:
    - Required inputs present
    - Input types correct
    - No extra unexpected inputs
    """
    
    def __init__(self, registry: ModuleRegistry):
        self.registry = registry
    
    def validate(self, plan: ExecutionPlan) -> List[ValidationIssue]:
        """Validate all schemas"""
        issues = []
        
        for node in plan.nodes:
            metadata = self.registry.get_metadata(node.module_name)
            
            # Check required inputs
            for input_name, input_type in metadata["inputs"].items():
                if input_name not in node.inputs:
                    issues.append(ValidationIssue(
                        severity="BLOCKING",
                        category="schema",
                        message=f"Missing required input: {input_name}",
                        node_id=node.node_id,
                        remediation=f"Provide input: {input_name} (type: {input_type})"
                    ))
            
            # Check input types (basic validation)
            type_issues = self._validate_types(node, metadata)
            issues.extend(type_issues)
        
        return issues
    
    def _validate_types(
        self,
        node: DAGNode,
        metadata: Dict
    ) -> List[ValidationIssue]:
        """Validate input types"""
        issues = []
        
        for input_name, input_value in node.inputs.items():
            if input_name not in metadata["inputs"]:
                # Unexpected input (warn only)
                issues.append(ValidationIssue(
                    severity="WARNING",
                    category="schema",
                    message=f"Unexpected input: {input_name}",
                    node_id=node.node_id,
                    remediation="Remove unexpected input or update module schema"
                ))
                continue
            
            expected_type = metadata["inputs"][input_name]
            
            # Skip references (validated at runtime)
            if isinstance(input_value, str) and "${" in input_value:
                continue
            
            # Basic type checking
            if not self._type_matches(input_value, expected_type):
                issues.append(ValidationIssue(
                    severity="ERROR",
                    category="schema",
                    message=f"Type mismatch for {input_name}: expected {expected_type}, got {type(input_value).__name__}",
                    node_id=node.node_id,
                    remediation=f"Provide {input_name} as {expected_type}"
                ))
        
        return issues
    
    def _type_matches(self, value: any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        type_map = {
            "str": str,
            "int": int,
            "float": float,
            "bool": bool,
            "dict": dict,
            "list": list,
        }
        
        if expected_type in type_map:
            return isinstance(value, type_map[expected_type])
        
        # Unknown type - assume OK
        return True


# ============================================================================
# RESOURCE ESTIMATOR
# ============================================================================

class ResourceEstimator:
    """
    Estimates resource requirements for execution plan.
    
    Calculates:
    - Total runtime
    - Peak memory
    - Disk space
    - Budget compliance
    """
    
    def __init__(self):
        self.default_runtime_budget = 600  # 10 minutes
        self.default_memory_budget = 4096  # 4 GB
    
    def estimate(
        self,
        plan: ExecutionPlan,
        runtime_budget: Optional[int] = None,
        memory_budget: Optional[int] = None
    ) -> Tuple[float, int, bool, bool, List[ValidationIssue]]:
        """
        Estimate resources and check budgets.
        
        Returns:
            (estimated_runtime, estimated_memory, within_runtime, within_memory, issues)
        """
        issues = []
        
        # Calculate estimates
        estimated_runtime = plan.estimated_total_runtime_seconds
        estimated_memory = plan.estimated_peak_memory_mb
        
        # Apply budgets
        runtime_budget = runtime_budget or self.default_runtime_budget
        memory_budget = memory_budget or self.default_memory_budget
        
        # Check runtime budget
        within_runtime = estimated_runtime <= runtime_budget
        if not within_runtime:
            issues.append(ValidationIssue(
                severity="BLOCKING",
                category="resource",
                message=f"Estimated runtime ({estimated_runtime:.1f}s) exceeds budget ({runtime_budget}s)",
                remediation="Reduce scope, increase budget, or optimize modules"
            ))
        
        # Check memory budget
        within_memory = estimated_memory <= memory_budget
        if not within_memory:
            issues.append(ValidationIssue(
                severity="BLOCKING",
                category="resource",
                message=f"Estimated memory ({estimated_memory}MB) exceeds budget ({memory_budget}MB)",
                remediation="Reduce poly count, increase budget, or use streaming"
            ))
        
        # Warn if resources are high
        if estimated_runtime > runtime_budget * 0.8:
            issues.append(ValidationIssue(
                severity="WARNING",
                category="resource",
                message=f"Runtime approaching budget limit (80%+)",
                remediation="Consider reducing scope"
            ))
        
        if estimated_memory > memory_budget * 0.8:
            issues.append(ValidationIssue(
                severity="WARNING",
                category="resource",
                message=f"Memory approaching budget limit (80%+)",
                remediation="Consider reducing asset complexity"
            ))
        
        return (
            estimated_runtime,
            estimated_memory,
            within_runtime,
            within_memory,
            issues
        )


# ============================================================================
# POLICY ENFORCER
# ============================================================================

class PolicyEnforcer:
    """
    Enforces organizational policies on execution plans.
    
    Policies:
    - Allowed modules
    - Maximum runtime
    - Maximum memory
    - Asset size limits
    - Security constraints
    """
    
    def __init__(self):
        self.policies = {
            "max_runtime_seconds": 3600,  # 1 hour
            "max_memory_mb": 8192,        # 8 GB
            "max_poly_count": 100000,
            "allowed_modules": None,      # None = all allowed
            "forbidden_modules": [],
        }
    
    def set_policy(self, key: str, value: any):
        """Set a policy"""
        self.policies[key] = value
    
    def enforce(self, plan: ExecutionPlan) -> List[str]:
        """
        Enforce policies on execution plan.
        
        Returns:
            List of policy violations
        """
        violations = []
        
        # Check runtime policy
        if plan.estimated_total_runtime_seconds > self.policies["max_runtime_seconds"]:
            violations.append(
                f"Runtime exceeds policy limit: {plan.estimated_total_runtime_seconds:.1f}s > {self.policies['max_runtime_seconds']}s"
            )
        
        # Check memory policy
        if plan.estimated_peak_memory_mb > self.policies["max_memory_mb"]:
            violations.append(
                f"Memory exceeds policy limit: {plan.estimated_peak_memory_mb}MB > {self.policies['max_memory_mb']}MB"
            )
        
        # Check allowed modules
        if self.policies["allowed_modules"] is not None:
            for node in plan.nodes:
                if node.module_name not in self.policies["allowed_modules"]:
                    violations.append(
                        f"Module not allowed by policy: {node.module_name}"
                    )
        
        # Check forbidden modules
        for node in plan.nodes:
            if node.module_name in self.policies["forbidden_modules"]:
                violations.append(
                    f"Module forbidden by policy: {node.module_name}"
                )
        
        return violations


# ============================================================================
# DRY-RUN ORCHESTRATOR
# ============================================================================

class DryRunValidator:
    """
    Main dry-run validation orchestrator.
    
    Coordinates all validation phases and produces DryRunReport.
    """
    
    def __init__(
        self,
        registry: Optional[ModuleRegistry] = None,
        enforcer: Optional[PolicyEnforcer] = None
    ):
        self.registry = registry or ModuleRegistry()
        self.enforcer = enforcer or PolicyEnforcer()
        
        self.precondition_validator = PreconditionValidator(self.registry)
        self.schema_validator = SchemaValidator(self.registry)
        self.resource_estimator = ResourceEstimator()
    
    def validate(
        self,
        plan: ExecutionPlan,
        runtime_budget: Optional[int] = None,
        memory_budget: Optional[int] = None
    ) -> DryRunReport:
        """
        Perform complete dry-run validation.
        
        ⚠️ NO Blender execution occurs during this phase
        
        Args:
            plan: Execution plan to validate
            runtime_budget: Optional runtime limit (seconds)
            memory_budget: Optional memory limit (MB)
        
        Returns:
            DryRunReport with all validation results
        """
        report = DryRunReport(plan_id=plan.plan_id)
        
        # Phase 1: Precondition validation
        precondition_issues = self.precondition_validator.validate(plan)
        report.issues.extend(precondition_issues)
        
        # Phase 2: Schema validation
        schema_issues = self.schema_validator.validate(plan)
        report.issues.extend(schema_issues)
        
        # Phase 3: Resource estimation
        (
            estimated_runtime,
            estimated_memory,
            within_runtime,
            within_memory,
            resource_issues
        ) = self.resource_estimator.estimate(plan, runtime_budget, memory_budget)
        
        report.estimated_runtime_seconds = estimated_runtime
        report.estimated_memory_mb = estimated_memory
        report.within_runtime_budget = within_runtime
        report.within_memory_budget = within_memory
        report.issues.extend(resource_issues)
        
        # Phase 4: Policy enforcement
        policy_violations = self.enforcer.enforce(plan)
        report.policy_violations = policy_violations
        
        # Classify issues
        report.blocking_issues = [
            issue for issue in report.issues
            if issue.severity == "BLOCKING"
        ]
        
        report.warnings = [
            issue for issue in report.issues
            if issue.severity == "WARNING"
        ]
        
        # Determine if ready for execution
        report.plan_valid = len(report.blocking_issues) == 0 and len(policy_violations) == 0
        report.ready_for_execution = (
            report.plan_valid and
            within_runtime and
            within_memory
        )
        
        return report


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def dry_run(
    plan: ExecutionPlan,
    runtime_budget: Optional[int] = None,
    memory_budget: Optional[int] = None
) -> DryRunReport:
    """Quick dry-run validation"""
    validator = DryRunValidator()
    return validator.validate(plan, runtime_budget, memory_budget)


def is_plan_executable(report: DryRunReport) -> bool:
    """Check if plan is ready for execution"""
    return report.ready_for_execution and report.plan_valid
