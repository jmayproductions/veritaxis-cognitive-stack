"""
Intent-Plan-Execute Orchestrator Package
Production-grade orchestration control plane for Blender pipeline.
"""

# Core orchestrator
from .orchestrator import IntentPlanExecuteOrchestrator

# Schemas
from .orchestrator_schemas import (
    # Main schemas
    ParsedIntent,
    ExecutionPlan,
    DryRunReport,
    ExecutionReport,
    AuditReport,
    FailureDiagnostic,
    
    # Sub-schemas
    IntentConstraint,
    DAGNode,
    ValidationIssue,
    NodeExecutionResult,
    AssetLineage,
    
    # Enums
    ActionType,
    PipelineType,
    ExecutionStrategy,
    NodeStatus,
    ExecutionStatus,
    FailureType,
    ConstraintType,
    
    # Convenience functions
    create_simple_intent,
    create_dag_node,
    create_validation_issue,
)

# Intent parsing
from .intent_parser import (
    IntentParser,
    EntityExtractor,
    ConstraintResolver,
    parse_intent,
    parse_structured_intent,
)

# DAG planning
from .dag_planner import (
    DAGPlanner,
    ModuleRegistry,
    DependencyResolver,
    DataFlowValidator,
    create_execution_plan,
    validate_plan,
)

# Dry-run validation
from .dry_run_validator import (
    DryRunValidator,
    PreconditionValidator,
    SchemaValidator,
    ResourceEstimator,
    PolicyEnforcer,
    dry_run,
    is_plan_executable,
)

# Execution
from .dag_executor import (
    DAGExecutor,
    ModuleExecutor,
    ExecutionContext,
    CheckpointManager,
    execute_plan,
)

# Failure handling
from .failure_handler import (
    FailureHandler,
    FailureClassifier,
    RootCauseAnalyzer,
    RollbackManager,
    RemediationSuggester,
    RetryManager,
    create_failure_diagnostic,
)

# Audit reporting
from .audit_reporter import (
    AuditReportGenerator,
    TimelineRecorder,
    AssetLineageTracker,
    FingerprintGenerator,
    DeterminismVerifier,
    ResourceUsageReporter,
    generate_audit_report,
    verify_determinism,
)

# Convenience
from .orchestrator import orchestrate, dry_run as quick_dry_run


__all__ = [
    # Main orchestrator
    "IntentPlanExecuteOrchestrator",
    "orchestrate",
    "quick_dry_run",
    
    # Schemas
    "ParsedIntent",
    "ExecutionPlan",
    "DryRunReport",
    "ExecutionReport",
    "AuditReport",
    "FailureDiagnostic",
    "IntentConstraint",
    "DAGNode",
    "ValidationIssue",
    "NodeExecutionResult",
    "AssetLineage",
    
    # Enums
    "ActionType",
    "PipelineType",
    "ExecutionStrategy",
    "NodeStatus",
    "ExecutionStatus",
    "FailureType",
    "ConstraintType",
    
    # Components
    "IntentParser",
    "DAGPlanner",
    "DryRunValidator",
    "DAGExecutor",
    "FailureHandler",
    "AuditReportGenerator",
    "ModuleRegistry",
    "PolicyEnforcer",
    "CheckpointManager",
    
    # Helpers
    "parse_intent",
    "create_execution_plan",
    "dry_run",
    "execute_plan",
    "generate_audit_report",
]

__version__ = "1.0.0"
__author__ = "MaySkull Team"
