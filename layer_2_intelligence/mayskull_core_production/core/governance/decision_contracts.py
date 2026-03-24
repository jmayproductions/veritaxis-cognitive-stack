"""
DecisionOS Contracts
====================

Explicit input/output contracts for the public API.

DESIGN PRINCIPLES:
- Strict typing
- Immutable by default
- No hidden state
- Clear failure modes
- Versioned interfaces
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List, Set
from datetime import datetime
from enum import Enum


# Simple exception for contracts (to avoid circular imports)
class ConfigurationError(Exception):
    """Configuration error in DecisionOS."""
    pass


# ============================================================================
# DECISION INPUT
# ============================================================================

@dataclass(frozen=True)
class DecisionInput:
    """
    Complete input for a decision.
    
    GUARANTEE: This contains EVERYTHING needed for deterministic decision.
    No hidden context, no global state.
    
    Fields:
        signals: Observable inputs (sensor data, user actions, etc.)
        rules: Policy rules that should apply
        agents: AI/ML agent outputs
        state: Current system state
        constraints: Hard constraints that must be satisfied
        context: Additional context (non-deterministic data like timestamps)
    """
    
    # Core inputs (deterministic)
    signals: Dict[str, Any] = field(default_factory=dict)
    rules: Dict[str, Any] = field(default_factory=dict)
    agents: Dict[str, Any] = field(default_factory=dict)
    state: Dict[str, Any] = field(default_factory=dict)
    constraints: List[Dict[str, Any]] = field(default_factory=list)
    
    # Metadata (for audit, not decision-making)
    context: Dict[str, Any] = field(default_factory=dict)
    request_id: Optional[str] = None
    submitted_at: Optional[datetime] = None
    
    def validate(self) -> List[str]:
        """
        Validate input completeness.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        # Check required fields
        if not self.signals and not self.rules and not self.agents:
            errors.append("At least one of signals, rules, or agents must be provided")
        
        # Check types
        if not isinstance(self.signals, dict):
            errors.append("signals must be a dictionary")
        if not isinstance(self.rules, dict):
            errors.append("rules must be a dictionary")
        if not isinstance(self.agents, dict):
            errors.append("agents must be a dictionary")
        if not isinstance(self.state, dict):
            errors.append("state must be a dictionary")
        
        return errors
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize for storage/transmission."""
        return {
            'signals': self.signals,
            'rules': self.rules,
            'agents': self.agents,
            'state': self.state,
            'constraints': self.constraints,
            'context': self.context,
            'request_id': self.request_id,
            'submitted_at': self.submitted_at.isoformat() if self.submitted_at else None,
        }


# ============================================================================
# DECISION CONTEXT
# ============================================================================

@dataclass(frozen=True)
class DecisionContext:
    """
    Runtime context for decision execution.
    
    This is separate from DecisionInput because it's about HOW to decide,
    not WHAT to decide.
    
    Fields:
        allowed_strategies: Which resolution strategies are permitted
        escalation_enabled: Can this decision escalate?
        learning_enabled: Should outcomes be learned from?
        adversarial_defense_level: How paranoid should we be?
        approval_required: Does this need human approval?
        timeout_seconds: Max time for decision (None = no limit)
        audit_level: How detailed should audit trail be?
    """
    
    # Strategy control
    allowed_strategies: Optional[Set[str]] = None
    blocked_strategies: Set[str] = field(default_factory=set)
    
    # Module enablement
    escalation_enabled: bool = True
    learning_enabled: bool = True
    adversarial_defense_enabled: bool = True
    approval_required: bool = False
    
    # Defense configuration
    adversarial_defense_level: str = "balanced"  # paranoid, balanced, permissive
    
    # Performance
    timeout_seconds: Optional[float] = None
    max_iterations: int = 100
    
    # Audit
    audit_level: str = "full"  # minimal, normal, full, debug
    store_audit_trail: bool = True
    
    # Determinism control
    random_seed: Optional[int] = None  # For deterministic "randomness"
    
    def validate(self) -> List[str]:
        """Validate context configuration."""
        errors = []
        
        if self.adversarial_defense_level not in {"paranoid", "balanced", "permissive"}:
            errors.append(f"Invalid defense level: {self.adversarial_defense_level}")
        
        if self.audit_level not in {"minimal", "normal", "full", "debug"}:
            errors.append(f"Invalid audit level: {self.audit_level}")
        
        if self.timeout_seconds is not None and self.timeout_seconds <= 0:
            errors.append("timeout_seconds must be positive")
        
        if self.max_iterations <= 0:
            errors.append("max_iterations must be positive")
        
        return errors


# ============================================================================
# DECISION OUTPUT
# ============================================================================

class DecisionStatus(Enum):
    """Status of decision execution."""
    SUCCESS = "success"
    DEADLOCK = "deadlock"
    ESCALATED = "escalated"
    FAILED = "failed"
    TIMEOUT = "timeout"


@dataclass(frozen=True)
class DecisionOutput:
    """
    Complete output of a decision.
    
    GUARANTEE: This is IMMUTABLE and COMPLETE.
    You can replay this decision from the audit trail.
    
    Fields:
        status: Did the decision succeed?
        decision: The actual decision made (if successful)
        confidence: How confident are we? (0.0-1.0)
        strategy_used: Which resolution strategy won?
        winning_entity: Which entity/rule/agent won?
        audit_trail: Complete audit trail
        execution_time_ms: How long did this take?
        warnings: Non-fatal issues encountered
        requires_approval: Does this need human approval before applying?
    """
    
    # Status
    status: DecisionStatus
    request_id: Optional[str] = None
    completed_at: datetime = field(default_factory=datetime.utcnow)
    
    # Decision (if successful)
    decision: Optional[str] = None
    confidence: float = 0.0
    strategy_used: Optional[str] = None
    winning_entity: Optional[str] = None
    
    # Audit
    audit_trail: Dict[str, Any] = field(default_factory=dict)
    audit_hash: Optional[str] = None
    
    # Performance
    execution_time_ms: float = 0.0
    iterations_used: int = 0
    
    # Issues
    warnings: List[str] = field(default_factory=list)
    errors: List[Dict[str, Any]] = field(default_factory=list)
    
    # Governance
    requires_approval: bool = False
    approval_request_id: Optional[str] = None
    escalation_level: Optional[str] = None
    
    # Learning
    learning_suggestions: List[Dict[str, Any]] = field(default_factory=list)
    
    # Adversarial
    trust_score: Optional[float] = None
    threats_detected: List[str] = field(default_factory=list)
    
    def is_successful(self) -> bool:
        """Check if decision was successful."""
        return self.status == DecisionStatus.SUCCESS
    
    def needs_escalation(self) -> bool:
        """Check if decision needs escalation."""
        return self.status == DecisionStatus.ESCALATED
    
    def is_deadlocked(self) -> bool:
        """Check if decision reached deadlock."""
        return self.status == DecisionStatus.DEADLOCK
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize for storage/transmission."""
        return {
            'status': self.status.value,
            'request_id': self.request_id,
            'completed_at': self.completed_at.isoformat(),
            'decision': self.decision,
            'confidence': self.confidence,
            'strategy_used': self.strategy_used,
            'winning_entity': self.winning_entity,
            'audit_trail': self.audit_trail,
            'audit_hash': self.audit_hash,
            'execution_time_ms': self.execution_time_ms,
            'iterations_used': self.iterations_used,
            'warnings': self.warnings,
            'errors': self.errors,
            'requires_approval': self.requires_approval,
            'approval_request_id': self.approval_request_id,
            'escalation_level': self.escalation_level,
            'learning_suggestions': self.learning_suggestions,
            'trust_score': self.trust_score,
            'threats_detected': self.threats_detected,
        }


# ============================================================================
# REPLAY CONTRACT
# ============================================================================

@dataclass(frozen=True)
class ReplayInput:
    """
    Input for replaying a decision.
    
    GUARANTEE: If you provide the same ReplayInput twice,
    you MUST get the same DecisionOutput twice.
    """
    
    original_input: DecisionInput
    original_context: DecisionContext
    original_audit_hash: str
    
    # Replay config
    verify_hash: bool = True
    fail_on_divergence: bool = True
    
    def validate(self) -> List[str]:
        """Validate replay input."""
        errors = []
        
        input_errors = self.original_input.validate()
        context_errors = self.original_context.validate()
        
        errors.extend(input_errors)
        errors.extend(context_errors)
        
        if not self.original_audit_hash:
            errors.append("original_audit_hash is required")
        
        return errors


# ============================================================================
# EXTENSION CONTRACTS
# ============================================================================

@dataclass(frozen=True)
class ExtensionPoint:
    """
    Contract for extending DecisionOS behavior.
    
    This defines what extensions can/cannot do.
    """
    
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    
    # Capabilities
    can_modify_input: bool = False
    can_modify_output: bool = False
    can_fail_decision: bool = False
    
    # Guarantees
    must_be_deterministic: bool = True
    must_be_auditable: bool = True
    
    def validate_extension(self, extension: Any) -> List[str]:
        """Validate that an extension meets this contract."""
        errors = []
        
        # Check required methods
        if not hasattr(extension, 'execute'):
            errors.append("Extension must have 'execute' method")
        
        # Check determinism
        if self.must_be_deterministic and not hasattr(extension, 'is_deterministic'):
            errors.append("Extension must declare determinism via 'is_deterministic' property")
        
        return errors


# ============================================================================
# MODULE BOUNDARY CONTRACTS
# ============================================================================

class ModuleInterface:
    """
    Abstract interface that all modules must implement.
    
    This enforces clean boundaries between modules.
    """
    
    @property
    def name(self) -> str:
        """Module name."""
        raise NotImplementedError(
            "ModuleInterface.name is abstract. Subclasses MUST implement to return module name string. "
            "E.g.: return 'conflict_resolver' or 'audit_logger'."
        )
    
    @property
    def version(self) -> str:
        """Module version."""
        raise NotImplementedError(
            "ModuleInterface.version is abstract. Subclasses MUST implement to return version string. "
            "E.g.: return '1.0.0' or VERSION = '2.1.3'."
        )
    
    def initialize(self, config: Dict[str, Any]) -> None:
        """Initialize module with configuration."""
        raise NotImplementedError(
            "ModuleInterface.initialize() is abstract. Subclasses MUST implement initialization logic. "
            "Should set up resources, validate config, and prepare for execute() calls."
        )
    
    def validate_input(self, input_data: Any) -> List[str]:
        """Validate input data. Return list of errors."""
        raise NotImplementedError(
            "ModuleInterface.validate_input() is abstract. Subclasses MUST implement validation logic. "
            "Should return empty list [] if valid, or list of error strings if invalid."
        )
    
    def execute(self, input_data: Any, context: DecisionContext) -> Any:
        """Execute module logic."""
        raise NotImplementedError(
            "ModuleInterface.execute() is abstract. Subclasses MUST implement the core business logic. "
            "Takes input_data and context, returns result matching module's contract."
        )
    
    def shutdown(self) -> None:
        """Clean shutdown."""
        pass


# ============================================================================
# STORAGE CONTRACTS
# ============================================================================

class StorageBackend:
    """
    Abstract storage backend.
    
    Allows external storage implementations without breaking determinism.
    """
    
    def store_decision(self, output: DecisionOutput) -> str:
        """
        Store decision output.
        
        Returns: Storage ID
        """
        raise NotImplementedError(
            "StorageBackend.store_decision() is abstract. Subclasses MUST persist DecisionOutput. "
            "Implement using database (PostgreSQL), cloud storage (S3), or other backend. "
            "Must return unique storage ID for later retrieval."
        )
    
    def retrieve_decision(self, decision_id: str) -> DecisionOutput:
        """Retrieve decision by ID."""
        raise NotImplementedError(
            "StorageBackend.retrieve_decision() is abstract. Subclasses MUST fetch DecisionOutput by ID. "
            "Implement lookup in configured backend (database, S3, etc). "
            "Should raise KeyError if decision not found."
        )
    
    def store_audit_trail(self, audit_trail: Dict[str, Any]) -> str:
        """Store audit trail."""
        raise NotImplementedError(
            "StorageBackend.store_audit_trail() is abstract. Subclasses MUST persist audit trails. "
            "Audit trails are immutable records of all decisions. Must return unique trail ID."
        )
    
    def verify_audit_chain(self, decision_id: str) -> bool:
        """Verify audit trail integrity."""
        raise NotImplementedError(
            "StorageBackend.verify_audit_chain() is abstract. Subclasses MUST validate audit chain integrity. "
            "Implement cryptographic verification (hash chain) to detect tampering. "
            "Return True if chain is unbroken, False if compromised."
        )


# ============================================================================
# CAPABILITY GATING (OPEN-CORE)
# ============================================================================

class Capability(Enum):
    """
    System capabilities that can be gated.
    
    OSS: Basic capabilities
    Enterprise: Advanced capabilities
    """
    
    # OSS (Open Source)
    BASIC_CONFLICT_DETECTION = "conflict.basic"
    BASIC_RESOLUTION = "resolution.basic"
    BASIC_AUDIT = "audit.basic"
    
    # Enterprise
    ADVANCED_LEARNING = "learning.advanced"
    ADVERSARIAL_DEFENSE = "adversarial.defense"
    HUMAN_GOVERNANCE = "governance.human"
    DISTRIBUTED_CONSENSUS = "distributed.consensus"
    ADVANCED_ANALYTICS = "analytics.advanced"
    CUSTOM_EXTENSIONS = "extensions.custom"


@dataclass(frozen=True)
class CapabilityGate:
    """
    Gate for capability checking.
    
    This allows enterprise features without dark patterns.
    """
    
    capability: Capability
    enabled: bool
    license_required: Optional[str] = None
    
    def check(self) -> bool:
        """Check if capability is enabled."""
        return self.enabled
    
    def require(self) -> None:
        """Require capability or raise error."""
        if not self.enabled:
            raise ConfigurationError(
                f"Capability {self.capability.value} requires license: {self.license_required}"
            )
