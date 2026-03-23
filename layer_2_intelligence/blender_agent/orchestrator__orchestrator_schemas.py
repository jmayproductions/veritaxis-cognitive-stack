"""
INTENT-PLAN-EXECUTE ORCHESTRATOR: JSON SCHEMAS
Production-grade type-safe data structures for orchestration.

All schemas support:
- JSON serialization/deserialization
- Validation
- Immutability where appropriate
- Human-readable formats
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Union
from enum import Enum
from datetime import datetime
import json
import uuid


# ============================================================================
# ENUMS
# ============================================================================

class ActionType(Enum):
    """High-level action categories"""
    GENERATE_SPRITES = "generate_sprites"
    VALIDATE_ASSET = "validate_asset"
    INGEST_MESH = "ingest_mesh"
    BATCH_PROCESS = "batch_process"
    EXPORT_ASSET = "export_asset"
    OPTIMIZE_MESH = "optimize_mesh"
    CUSTOM = "custom"

class PipelineType(Enum):
    """Target pipeline for assets"""
    PIXEL = "pixel"
    GAME = "game"
    ML = "ml"
    CINEMATIC = "cinematic"
    GENERIC = "generic"

class ExecutionStrategy(Enum):
    """Execution mode"""
    DETERMINISTIC = "deterministic"      # Strict reproducibility
    BEST_EFFORT = "best_effort"          # Allow partial failures
    DRY_RUN = "dry_run"                  # Validation only

class NodeStatus(Enum):
    """Status of individual DAG node"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    SKIPPED = "skipped"

class ExecutionStatus(Enum):
    """Overall execution status"""
    NOT_STARTED = "not_started"
    DRY_RUN_PASSED = "dry_run_passed"
    DRY_RUN_FAILED = "dry_run_failed"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"

class FailureType(Enum):
    """Taxonomy of failure modes"""
    PRECONDITION_FAILURE = "precondition_failure"
    EXECUTION_FAILURE = "execution_failure"
    VALIDATION_FAILURE = "validation_failure"
    POLICY_VIOLATION = "policy_violation"
    TIMEOUT = "timeout"
    OUT_OF_MEMORY = "out_of_memory"

class ConstraintType(Enum):
    """Types of constraints"""
    POLY_BUDGET = "poly_budget"
    RUNTIME_BUDGET = "runtime_budget"
    MEMORY_BUDGET = "memory_budget"
    STYLE = "style"
    ENGINE = "engine"
    CUSTOM = "custom"


# ============================================================================
# PHASE 1: INTENT PARSING
# ============================================================================

@dataclass
class IntentConstraint:
    """Single constraint from user intent"""
    constraint_type: ConstraintType
    key: str
    value: Any
    required: bool = True
    
    def to_dict(self) -> dict:
        return {
            "constraint_type": self.constraint_type.value,
            "key": self.key,
            "value": self.value,
            "required": self.required
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'IntentConstraint':
        return cls(
            constraint_type=ConstraintType(data["constraint_type"]),
            key=data["key"],
            value=data["value"],
            required=data.get("required", True)
        )


@dataclass
class ParsedIntent:
    """Structured representation of user intent after parsing"""
    
    # Core intent
    action: ActionType
    target_pipeline: PipelineType
    entities: List[str]  # e.g., ["hero_character", "weapon"]
    
    # Constraints
    constraints: List[IntentConstraint] = field(default_factory=list)
    
    # Execution preferences
    execution_strategy: ExecutionStrategy = ExecutionStrategy.DETERMINISTIC
    max_runtime_seconds: Optional[int] = None
    max_memory_mb: Optional[int] = None
    
    # Module selection
    modules_required: List[str] = field(default_factory=list)
    modules_forbidden: List[str] = field(default_factory=list)
    
    # Metadata
    intent_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    raw_intent: Optional[str] = None  # Original natural language
    confidence: float = 1.0  # 0.0 to 1.0
    ambiguities: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        return {
            "intent_id": self.intent_id,
            "action": self.action.value,
            "target_pipeline": self.target_pipeline.value,
            "entities": self.entities,
            "constraints": [c.to_dict() for c in self.constraints],
            "execution_strategy": self.execution_strategy.value,
            "max_runtime_seconds": self.max_runtime_seconds,
            "max_memory_mb": self.max_memory_mb,
            "modules_required": self.modules_required,
            "modules_forbidden": self.modules_forbidden,
            "raw_intent": self.raw_intent,
            "confidence": self.confidence,
            "ambiguities": self.ambiguities,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ParsedIntent':
        return cls(
            intent_id=data["intent_id"],
            action=ActionType(data["action"]),
            target_pipeline=PipelineType(data["target_pipeline"]),
            entities=data["entities"],
            constraints=[IntentConstraint.from_dict(c) for c in data.get("constraints", [])],
            execution_strategy=ExecutionStrategy(data.get("execution_strategy", "deterministic")),
            max_runtime_seconds=data.get("max_runtime_seconds"),
            max_memory_mb=data.get("max_memory_mb"),
            modules_required=data.get("modules_required", []),
            modules_forbidden=data.get("modules_forbidden", []),
            raw_intent=data.get("raw_intent"),
            confidence=data.get("confidence", 1.0),
            ambiguities=data.get("ambiguities", []),
            timestamp=data.get("timestamp", datetime.utcnow().isoformat() + "Z")
        )
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# PHASE 2: EXECUTION PLANNING (DAG)
# ============================================================================

@dataclass
class DAGNode:
    """Single node in execution DAG (represents one module execution)"""
    
    # Identity
    node_id: str
    module_name: str
    
    # Data flow
    inputs: Dict[str, Any]  # Input parameters
    outputs: Dict[str, str]  # Output asset names (canonical registry keys)
    
    # Command to execute
    command: str = "execute"  # Module method to invoke (e.g. "validate", "capture", "export")
    
    # Dependencies
    depends_on: List[str] = field(default_factory=list)  # Node IDs
    
    # Validation
    preconditions: List[str] = field(default_factory=list)
    postconditions: List[str] = field(default_factory=list)
    
    # Resource estimates
    estimated_runtime_seconds: float = 10.0
    estimated_memory_mb: int = 512
    
    # Failure handling
    allow_failure: bool = False
    retry_count: int = 0
    max_retries: int = 0
    
    # Status (runtime)
    status: NodeStatus = NodeStatus.PENDING
    actual_runtime_seconds: Optional[float] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "node_id": self.node_id,
            "module_name": self.module_name,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "depends_on": self.depends_on,
            "preconditions": self.preconditions,
            "postconditions": self.postconditions,
            "estimated_runtime_seconds": self.estimated_runtime_seconds,
            "estimated_memory_mb": self.estimated_memory_mb,
            "allow_failure": self.allow_failure,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
            "status": self.status.value,
            "actual_runtime_seconds": self.actual_runtime_seconds,
            "error_message": self.error_message
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'DAGNode':
        return cls(
            node_id=data["node_id"],
            module_name=data["module_name"],
            inputs=data["inputs"],
            outputs=data["outputs"],
            depends_on=data.get("depends_on", []),
            preconditions=data.get("preconditions", []),
            postconditions=data.get("postconditions", []),
            estimated_runtime_seconds=data.get("estimated_runtime_seconds", 10.0),
            estimated_memory_mb=data.get("estimated_memory_mb", 512),
            allow_failure=data.get("allow_failure", False),
            retry_count=data.get("retry_count", 0),
            max_retries=data.get("max_retries", 0),
            status=NodeStatus(data.get("status", "pending")),
            actual_runtime_seconds=data.get("actual_runtime_seconds"),
            error_message=data.get("error_message")
        )


@dataclass
class ExecutionPlan:
    """Complete execution plan (DAG of module invocations)"""
    
    # Identity
    plan_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    intent_id: str = ""
    
    # DAG structure
    nodes: List[DAGNode] = field(default_factory=list)
    edges: List[tuple[str, str]] = field(default_factory=list)  # (from_node_id, to_node_id)
    
    # Planning metadata
    topological_order: List[str] = field(default_factory=list)  # Node IDs in execution order
    is_valid: bool = True
    validation_errors: List[str] = field(default_factory=list)
    
    # Resource estimates
    estimated_total_runtime_seconds: float = 0.0
    estimated_peak_memory_mb: int = 0
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        return {
            "plan_id": self.plan_id,
            "intent_id": self.intent_id,
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [[e[0], e[1]] for e in self.edges],
            "topological_order": self.topological_order,
            "is_valid": self.is_valid,
            "validation_errors": self.validation_errors,
            "estimated_total_runtime_seconds": self.estimated_total_runtime_seconds,
            "estimated_peak_memory_mb": self.estimated_peak_memory_mb,
            "created_at": self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ExecutionPlan':
        return cls(
            plan_id=data["plan_id"],
            intent_id=data["intent_id"],
            nodes=[DAGNode.from_dict(n) for n in data["nodes"]],
            edges=[tuple(e) for e in data["edges"]],
            topological_order=data.get("topological_order", []),
            is_valid=data.get("is_valid", True),
            validation_errors=data.get("validation_errors", []),
            estimated_total_runtime_seconds=data.get("estimated_total_runtime_seconds", 0.0),
            estimated_peak_memory_mb=data.get("estimated_peak_memory_mb", 0),
            created_at=data.get("created_at", datetime.utcnow().isoformat() + "Z")
        )
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# PHASE 3: DRY-RUN VALIDATION
# ============================================================================

@dataclass
class ValidationIssue:
    """Single validation issue from dry-run"""
    severity: str  # "INFO", "WARNING", "ERROR", "BLOCKING"
    category: str  # "module", "input", "schema", "resource", "policy"
    message: str
    node_id: Optional[str] = None
    remediation: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            "severity": self.severity,
            "category": self.category,
            "message": self.message,
            "node_id": self.node_id,
            "remediation": self.remediation
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ValidationIssue':
        return cls(
            severity=data["severity"],
            category=data["category"],
            message=data["message"],
            node_id=data.get("node_id"),
            remediation=data.get("remediation")
        )


@dataclass
class DryRunReport:
    """Result of dry-run validation (MANDATORY before execution)"""
    
    # Identity
    dry_run_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    plan_id: str = ""
    
    # Validation results
    plan_valid: bool = True
    ready_for_execution: bool = True
    
    # Issues
    issues: List[ValidationIssue] = field(default_factory=list)
    blocking_issues: List[ValidationIssue] = field(default_factory=list)
    warnings: List[ValidationIssue] = field(default_factory=list)
    
    # Resource estimates
    estimated_runtime_seconds: float = 0.0
    estimated_memory_mb: int = 0
    within_runtime_budget: bool = True
    within_memory_budget: bool = True
    
    # Policy checks
    policy_violations: List[str] = field(default_factory=list)
    
    # Metadata
    validated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        return {
            "dry_run_id": self.dry_run_id,
            "plan_id": self.plan_id,
            "plan_valid": self.plan_valid,
            "ready_for_execution": self.ready_for_execution,
            "issues": [i.to_dict() for i in self.issues],
            "blocking_issues": [i.to_dict() for i in self.blocking_issues],
            "warnings": [i.to_dict() for i in self.warnings],
            "estimated_runtime_seconds": self.estimated_runtime_seconds,
            "estimated_memory_mb": self.estimated_memory_mb,
            "within_runtime_budget": self.within_runtime_budget,
            "within_memory_budget": self.within_memory_budget,
            "policy_violations": self.policy_violations,
            "validated_at": self.validated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'DryRunReport':
        return cls(
            dry_run_id=data["dry_run_id"],
            plan_id=data["plan_id"],
            plan_valid=data.get("plan_valid", True),
            ready_for_execution=data.get("ready_for_execution", True),
            issues=[ValidationIssue.from_dict(i) for i in data.get("issues", [])],
            blocking_issues=[ValidationIssue.from_dict(i) for i in data.get("blocking_issues", [])],
            warnings=[ValidationIssue.from_dict(i) for i in data.get("warnings", [])],
            estimated_runtime_seconds=data.get("estimated_runtime_seconds", 0.0),
            estimated_memory_mb=data.get("estimated_memory_mb", 0),
            within_runtime_budget=data.get("within_runtime_budget", True),
            within_memory_budget=data.get("within_memory_budget", True),
            policy_violations=data.get("policy_violations", []),
            validated_at=data.get("validated_at", datetime.utcnow().isoformat() + "Z")
        )
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# PHASE 4: EXECUTION
# ============================================================================

@dataclass
@dataclass
class NodeExecutionResult:
    """Result of executing a single DAG node"""
    node_id: str
    status: NodeStatus
    start_time: str
    end_time: str
    duration_seconds: float
    outputs: Dict[str, Any]  # Produced assets
    error_message: Optional[str] = None
    checkpoint_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None  # Trace metadata (module name, hashes, etc.)
    
    def to_dict(self) -> dict:
        return {
            "node_id": self.node_id,
            "status": self.status.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.duration_seconds,
            "outputs": self.outputs,
            "error_message": self.error_message,
            "checkpoint_id": self.checkpoint_id,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'NodeExecutionResult':
        return cls(
            node_id=data["node_id"],
            status=NodeStatus(data["status"]),
            start_time=data["start_time"],
            end_time=data["end_time"],
            duration_seconds=data["duration_seconds"],
            outputs=data["outputs"],
            error_message=data.get("error_message"),
            checkpoint_id=data.get("checkpoint_id"),
            metadata=data.get("metadata")
        )


@dataclass
class ExecutionReport:
    """Complete execution report"""
    
    # Identity
    execution_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    plan_id: str = ""
    dry_run_id: str = ""
    
    # Status
    status: ExecutionStatus = ExecutionStatus.NOT_STARTED
    
    # Timeline
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    total_duration_seconds: Optional[float] = None
    
    # Results
    node_results: List[NodeExecutionResult] = field(default_factory=list)
    successful_nodes: int = 0
    failed_nodes: int = 0
    skipped_nodes: int = 0
    
    # Outputs
    output_artifacts: List[Dict[str, Any]] = field(default_factory=list)
    
    # Execution Trace (first-class artifact)
    execution_trace: Optional[Dict[str, Any]] = None
    
    # Failures
    failure_diagnostic: Optional['FailureDiagnostic'] = None
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        return {
            "execution_id": self.execution_id,
            "plan_id": self.plan_id,
            "dry_run_id": self.dry_run_id,
            "status": self.status.value,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_duration_seconds": self.total_duration_seconds,
            "node_results": [r.to_dict() for r in self.node_results],
            "successful_nodes": self.successful_nodes,
            "failed_nodes": self.failed_nodes,
            "skipped_nodes": self.skipped_nodes,
            "output_artifacts": self.output_artifacts,
            "execution_trace": self.execution_trace,
            "failure_diagnostic": self.failure_diagnostic.to_dict() if self.failure_diagnostic else None,
            "created_at": self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ExecutionReport':
        return cls(
            execution_id=data["execution_id"],
            plan_id=data["plan_id"],
            dry_run_id=data["dry_run_id"],
            status=ExecutionStatus(data["status"]),
            start_time=data.get("start_time"),
            end_time=data.get("end_time"),
            total_duration_seconds=data.get("total_duration_seconds"),
            node_results=[NodeExecutionResult.from_dict(r) for r in data.get("node_results", [])],
            successful_nodes=data.get("successful_nodes", 0),
            failed_nodes=data.get("failed_nodes", 0),
            skipped_nodes=data.get("skipped_nodes", 0),
            output_artifacts=data.get("output_artifacts", []),
            failure_diagnostic=FailureDiagnostic.from_dict(data["failure_diagnostic"]) if data.get("failure_diagnostic") else None,
            created_at=data.get("created_at", datetime.utcnow().isoformat() + "Z")
        )
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# PHASE 5: FAILURE HANDLING
# ============================================================================

@dataclass
class FailureDiagnostic:
    """Structured diagnostic for execution failures"""
    
    # Identity
    failure_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    execution_id: str = ""
    
    # Failure classification
    failure_type: FailureType = FailureType.EXECUTION_FAILURE
    failed_node_id: str = ""
    failed_module: str = ""
    
    # Root cause
    root_cause: str = ""
    error_message: str = ""
    stack_trace: Optional[str] = None
    
    # Context
    execution_trace: List[str] = field(default_factory=list)  # Sequence of executed nodes
    
    # Remediation
    remediation_steps: List[str] = field(default_factory=list)
    retry_suggested: bool = False
    retry_with_different_params: Optional[Dict[str, Any]] = None
    
    # Recovery
    rollback_checkpoint_id: Optional[str] = None
    rollback_succeeded: bool = False
    
    # Metadata
    occurred_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        return {
            "failure_id": self.failure_id,
            "execution_id": self.execution_id,
            "failure_type": self.failure_type.value,
            "failed_node_id": self.failed_node_id,
            "failed_module": self.failed_module,
            "root_cause": self.root_cause,
            "error_message": self.error_message,
            "stack_trace": self.stack_trace,
            "execution_trace": self.execution_trace,
            "remediation_steps": self.remediation_steps,
            "retry_suggested": self.retry_suggested,
            "retry_with_different_params": self.retry_with_different_params,
            "rollback_checkpoint_id": self.rollback_checkpoint_id,
            "rollback_succeeded": self.rollback_succeeded,
            "occurred_at": self.occurred_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'FailureDiagnostic':
        return cls(
            failure_id=data["failure_id"],
            execution_id=data["execution_id"],
            failure_type=FailureType(data["failure_type"]),
            failed_node_id=data["failed_node_id"],
            failed_module=data["failed_module"],
            root_cause=data["root_cause"],
            error_message=data["error_message"],
            stack_trace=data.get("stack_trace"),
            execution_trace=data.get("execution_trace", []),
            remediation_steps=data.get("remediation_steps", []),
            retry_suggested=data.get("retry_suggested", False),
            retry_with_different_params=data.get("retry_with_different_params"),
            rollback_checkpoint_id=data.get("rollback_checkpoint_id"),
            rollback_succeeded=data.get("rollback_succeeded", False),
            occurred_at=data.get("occurred_at", datetime.utcnow().isoformat() + "Z")
        )
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# PHASE 6: AUDIT
# ============================================================================

@dataclass
class AssetLineage:
    """Tracks asset transformations through pipeline"""
    asset_name: str
    fingerprint: str  # SHA256
    produced_by_node: Optional[str] = None
    transformed_from: List[str] = field(default_factory=list)  # Parent asset names
    transformed_to: List[str] = field(default_factory=list)    # Child asset names
    
    def to_dict(self) -> dict:
        return {
            "asset_name": self.asset_name,
            "fingerprint": self.fingerprint,
            "produced_by_node": self.produced_by_node,
            "transformed_from": self.transformed_from,
            "transformed_to": self.transformed_to
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AssetLineage':
        return cls(
            asset_name=data["asset_name"],
            fingerprint=data["fingerprint"],
            produced_by_node=data.get("produced_by_node"),
            transformed_from=data.get("transformed_from", []),
            transformed_to=data.get("transformed_to", [])
        )


@dataclass
class AuditReport:
    """Complete audit trail for execution"""
    
    # Identity
    audit_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    execution_id: str = ""
    
    # Timeline
    execution_timeline: List[NodeExecutionResult] = field(default_factory=list)
    
    # Asset lineage
    asset_lineage: List[AssetLineage] = field(default_factory=list)
    
    # Output artifacts
    output_artifacts: List[Dict[str, Any]] = field(default_factory=list)
    
    # Determinism verification
    determinism_verified: bool = False
    determinism_hash: Optional[str] = None  # Hash of (intent + inputs + outputs)
    
    # Resource usage
    total_runtime_seconds: float = 0.0
    peak_memory_mb: int = 0
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    def to_dict(self) -> dict:
        return {
            "audit_id": self.audit_id,
            "execution_id": self.execution_id,
            "execution_timeline": [r.to_dict() for r in self.execution_timeline],
            "asset_lineage": [a.to_dict() for a in self.asset_lineage],
            "output_artifacts": self.output_artifacts,
            "determinism_verified": self.determinism_verified,
            "determinism_hash": self.determinism_hash,
            "total_runtime_seconds": self.total_runtime_seconds,
            "peak_memory_mb": self.peak_memory_mb,
            "created_at": self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AuditReport':
        return cls(
            audit_id=data["audit_id"],
            execution_id=data["execution_id"],
            execution_timeline=[NodeExecutionResult.from_dict(r) for r in data.get("execution_timeline", [])],
            asset_lineage=[AssetLineage.from_dict(a) for a in data.get("asset_lineage", [])],
            output_artifacts=data.get("output_artifacts", []),
            determinism_verified=data.get("determinism_verified", False),
            determinism_hash=data.get("determinism_hash"),
            total_runtime_seconds=data.get("total_runtime_seconds", 0.0),
            peak_memory_mb=data.get("peak_memory_mb", 0),
            created_at=data.get("created_at", datetime.utcnow().isoformat() + "Z")
        )
    
    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_simple_intent(
    action: str,
    pipeline: str,
    entity: str,
    raw_intent: Optional[str] = None
) -> ParsedIntent:
    """Quick intent creation for common use cases"""
    return ParsedIntent(
        action=ActionType(action),
        target_pipeline=PipelineType(pipeline),
        entities=[entity],
        raw_intent=raw_intent or f"{action} {entity} for {pipeline}"
    )


def create_dag_node(
    node_id: str,
    module: str,
    inputs: dict,
    outputs: dict,
    depends_on: Optional[List[str]] = None
) -> DAGNode:
    """Quick DAG node creation"""
    return DAGNode(
        node_id=node_id,
        module_name=module,
        inputs=inputs,
        outputs=outputs,
        depends_on=depends_on or []
    )


def create_validation_issue(
    severity: str,
    category: str,
    message: str,
    node_id: Optional[str] = None
) -> ValidationIssue:
    """Quick validation issue creation"""
    return ValidationIssue(
        severity=severity,
        category=category,
        message=message,
        node_id=node_id
    )
