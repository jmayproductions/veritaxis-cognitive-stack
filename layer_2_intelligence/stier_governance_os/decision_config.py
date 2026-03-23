"""
DecisionOS Configuration
=========================

Type-safe configuration with validation and builder pattern.

DESIGN PRINCIPLES:
- Immutable once built
- Validation at build time
- No hidden defaults
- Clear capability gates
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, Set, List
from enum import Enum

from S_TIER_LLM_CORE.governance.decision_errors import ConfigurationError, MissingDependencyError
from S_TIER_LLM_CORE.governance.decision_contracts import Capability, CapabilityGate


# ============================================================================
# CONFIGURATION ENUMS
# ============================================================================

class DeploymentMode(Enum):
    """Deployment mode for the engine."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class AuditLevel(Enum):
    """Audit trail detail level."""
    MINIMAL = "minimal"    # IDs and hashes only
    NORMAL = "normal"       # + decisions and strategies
    FULL = "full"           # + all intermediate steps
    DEBUG = "debug"         # + internal state snapshots


class DefenseLevel(Enum):
    """Adversarial defense level."""
    PARANOID = "paranoid"       # Maximum protection, high false positives
    BALANCED = "balanced"        # Balanced protection
    PERMISSIVE = "permissive"    # Minimal protection, low false positives


# ============================================================================
# MODULE CONFIGS
# ============================================================================

@dataclass(frozen=True)
class ConflictDetectionConfig:
    """Configuration for conflict detection module."""
    
    enabled: bool = True
    detect_signal_conflicts: bool = True
    detect_rule_contradictions: bool = True
    detect_agent_disagreement: bool = True
    detect_deadlocks: bool = True
    
    # Thresholds
    min_severity_to_report: float = 0.0  # 0.0 = report all
    max_conflicts_per_decision: Optional[int] = None


@dataclass(frozen=True)
class WeightingConfig:
    """Configuration for weight calculation module."""
    
    enabled: bool = True
    
    # Component weights
    authority_weight: float = 0.25
    confidence_weight: float = 0.20
    reliability_weight: float = 0.20
    context_fit_weight: float = 0.15
    temporal_decay_weight: float = 0.10
    diversity_weight: float = 0.10
    
    # Bias detection
    detect_bias: bool = True
    bias_threshold: float = 0.3
    
    def validate(self) -> List[str]:
        """Validate configuration."""
        errors = []
        
        # Check weights sum to 1.0
        total = (
            self.authority_weight +
            self.confidence_weight +
            self.reliability_weight +
            self.context_fit_weight +
            self.temporal_decay_weight +
            self.diversity_weight
        )
        
        if abs(total - 1.0) > 0.01:
            errors.append(f"Component weights must sum to 1.0 (got {total:.3f})")
        
        # Check all weights positive
        if any(w < 0 for w in [
            self.authority_weight, self.confidence_weight,
            self.reliability_weight, self.context_fit_weight,
            self.temporal_decay_weight, self.diversity_weight
        ]):
            errors.append("All component weights must be non-negative")
        
        return errors


@dataclass(frozen=True)
class DeadlockConfig:
    """Configuration for deadlock detection module."""
    
    enabled: bool = True
    detect_cycles: bool = True
    detect_fixed_points: bool = True
    max_state_history: int = 100
    
    # Detection thresholds
    min_cycle_length: int = 2
    max_cycle_length: int = 10


@dataclass(frozen=True)
class EscalationConfig:
    """Configuration for escalation module."""
    
    enabled: bool = True
    
    # Escalation triggers
    auto_escalate_on_deadlock: bool = True
    auto_escalate_on_high_severity: bool = True
    severity_threshold_for_escalation: float = 0.8
    
    # Authority levels
    available_authority_levels: Set[str] = field(default_factory=lambda: {
        "routine", "elevated", "urgent", "executive"
    })


@dataclass(frozen=True)
class ResolutionConfig:
    """Configuration for resolution module."""
    
    enabled: bool = True
    
    # Available strategies
    allowed_strategies: Optional[Set[str]] = None  # None = all
    blocked_strategies: Set[str] = field(default_factory=set)
    
    # Strategy preferences
    prefer_weighted_dominance: bool = True
    prefer_consensus: bool = True
    allow_deferral: bool = True


@dataclass(frozen=True)
class LearningConfig:
    """Configuration for learning module."""
    
    enabled: bool = False  # Disabled by default (requires license)
    
    # Learning hooks
    record_outcomes: bool = True
    adjust_confidence: bool = True
    update_reliability: bool = True
    learn_from_escalations: bool = True
    
    # Bounds
    max_confidence_adjustment: float = 0.1
    max_reliability_adjustment: float = 0.05
    
    # Aggressiveness
    learning_rate: float = 0.1  # Conservative


@dataclass(frozen=True)
class AdversarialConfig:
    """Configuration for adversarial defense module."""
    
    enabled: bool = False  # Disabled by default (requires license)
    defense_level: DefenseLevel = DefenseLevel.BALANCED
    
    # Trust scoring
    initial_trust: float = 0.5
    trust_decay_rate: float = 0.01
    
    # Quarantine
    quarantine_enabled: bool = True
    quarantine_auto_release_days: int = 7
    
    # Influence caps
    max_influence_per_source: float = 0.3
    max_influence_per_cluster: float = 0.5


@dataclass(frozen=True)
class GovernanceConfig:
    """Configuration for human governance module."""
    
    enabled: bool = False  # Disabled by default (requires license)
    
    # Approval requirements
    require_approval_for_learning: bool = True
    require_approval_for_high_risk: bool = True
    risk_threshold_for_approval: float = 0.7
    
    # Version management
    maintain_version_history: bool = True
    max_version_history: Optional[int] = None


@dataclass(frozen=True)
class AuditConfig:
    """Configuration for audit trail module."""
    
    enabled: bool = True
    audit_level: AuditLevel = AuditLevel.FULL
    
    # Storage
    store_locally: bool = True
    storage_backend: Optional[str] = None
    
    # Verification
    verify_on_replay: bool = True
    cryptographic_hashing: bool = True


# ============================================================================
# MAIN CONFIGURATION
# ============================================================================

@dataclass(frozen=True)
class Config:
    """
    Complete DecisionOS configuration.
    
    GUARANTEE: Once built, this is immutable.
    All validation happens at build time.
    """
    
    # System
    deployment_mode: DeploymentMode = DeploymentMode.PRODUCTION
    deterministic: bool = True
    random_seed: Optional[int] = None
    
    # Performance
    timeout_seconds: Optional[float] = None
    max_iterations: int = 100
    
    # Module configs
    conflict_detection: ConflictDetectionConfig = field(default_factory=ConflictDetectionConfig)
    weighting: WeightingConfig = field(default_factory=WeightingConfig)
    deadlock: DeadlockConfig = field(default_factory=DeadlockConfig)
    escalation: EscalationConfig = field(default_factory=EscalationConfig)
    resolution: ResolutionConfig = field(default_factory=ResolutionConfig)
    learning: LearningConfig = field(default_factory=LearningConfig)
    adversarial: AdversarialConfig = field(default_factory=AdversarialConfig)
    governance: GovernanceConfig = field(default_factory=GovernanceConfig)
    audit: AuditConfig = field(default_factory=AuditConfig)
    
    # Capabilities (for open-core licensing)
    enabled_capabilities: Set[Capability] = field(default_factory=lambda: {
        Capability.BASIC_CONFLICT_DETECTION,
        Capability.BASIC_RESOLUTION,
        Capability.BASIC_AUDIT,
    })
    
    # Extension points
    extensions: Dict[str, Any] = field(default_factory=dict)
    
    def validate(self) -> None:
        """
        Validate configuration.
        
        Raises:
            ConfigurationError: If configuration is invalid
        """
        errors = []
        
        # Validate module configs
        errors.extend(self.weighting.validate())
        
        # Check capability requirements
        if self.learning.enabled:
            if Capability.ADVANCED_LEARNING not in self.enabled_capabilities:
                errors.append("Learning requires ADVANCED_LEARNING capability")
        
        if self.adversarial.enabled:
            if Capability.ADVERSARIAL_DEFENSE not in self.enabled_capabilities:
                errors.append("Adversarial defense requires ADVERSARIAL_DEFENSE capability")
        
        if self.governance.enabled:
            if Capability.HUMAN_GOVERNANCE not in self.enabled_capabilities:
                errors.append("Governance requires HUMAN_GOVERNANCE capability")
        
        # Check dependencies
        if self.learning.enabled and not self.audit.enabled:
            errors.append("Learning module requires audit module")
        
        if self.governance.enabled and not self.learning.enabled:
            errors.append("Governance module requires learning module")
        
        # Performance checks
        if self.timeout_seconds is not None and self.timeout_seconds <= 0:
            errors.append("timeout_seconds must be positive")
        
        if self.max_iterations <= 0:
            errors.append("max_iterations must be positive")
        
        if errors:
            raise ConfigurationError(
                f"Configuration validation failed: {'; '.join(errors)}",
                invalid_fields=errors
            )
    
    def check_capability(self, capability: Capability) -> bool:
        """Check if capability is enabled."""
        return capability in self.enabled_capabilities
    
    def require_capability(self, capability: Capability) -> None:
        """
        Require capability or raise error.
        
        Raises:
            ConfigurationError: If capability not enabled
        """
        if not self.check_capability(capability):
            raise ConfigurationError(
                f"Operation requires capability: {capability.value}"
            )


# ============================================================================
# CONFIG BUILDER
# ============================================================================

class ConfigBuilder:
    """
    Builder for DecisionOS configuration.
    
    Usage:
        config = (ConfigBuilder()
            .deployment_mode(DeploymentMode.PRODUCTION)
            .enable_learning()
            .enable_adversarial_defense()
            .build())
    """
    
    def __init__(self):
        self._deployment_mode = DeploymentMode.PRODUCTION
        self._deterministic = True
        self._random_seed = None
        self._timeout_seconds = None
        self._max_iterations = 100
        
        # Module configs (start with defaults)
        self._conflict_detection = ConflictDetectionConfig()
        self._weighting = WeightingConfig()
        self._deadlock = DeadlockConfig()
        self._escalation = EscalationConfig()
        self._resolution = ResolutionConfig()
        self._learning = LearningConfig()
        self._adversarial = AdversarialConfig()
        self._governance = GovernanceConfig()
        self._audit = AuditConfig()
        
        # Capabilities
        self._enabled_capabilities: Set[Capability] = {
            Capability.BASIC_CONFLICT_DETECTION,
            Capability.BASIC_RESOLUTION,
            Capability.BASIC_AUDIT,
        }
        
        # Extensions
        self._extensions: Dict[str, Any] = {}
    
    def deployment_mode(self, mode: DeploymentMode) -> 'ConfigBuilder':
        """Set deployment mode."""
        self._deployment_mode = mode
        return self
    
    def deterministic(self, enabled: bool = True, seed: Optional[int] = None) -> 'ConfigBuilder':
        """Enable deterministic mode with optional seed."""
        self._deterministic = enabled
        self._random_seed = seed
        return self
    
    def timeout(self, seconds: float) -> 'ConfigBuilder':
        """Set timeout."""
        self._timeout_seconds = seconds
        return self
    
    def max_iterations(self, iterations: int) -> 'ConfigBuilder':
        """Set max iterations."""
        self._max_iterations = iterations
        return self
    
    # Module enablers
    
    def enable_learning(
        self,
        learning_rate: float = 0.1,
        max_confidence_adjustment: float = 0.1
    ) -> 'ConfigBuilder':
        """Enable learning module."""
        self._learning = LearningConfig(
            enabled=True,
            learning_rate=learning_rate,
            max_confidence_adjustment=max_confidence_adjustment,
        )
        self._enabled_capabilities.add(Capability.ADVANCED_LEARNING)
        return self
    
    def enable_adversarial_defense(
        self,
        level: DefenseLevel = DefenseLevel.BALANCED
    ) -> 'ConfigBuilder':
        """Enable adversarial defense."""
        self._adversarial = AdversarialConfig(
            enabled=True,
            defense_level=level,
        )
        self._enabled_capabilities.add(Capability.ADVERSARIAL_DEFENSE)
        return self
    
    def enable_governance(self) -> 'ConfigBuilder':
        """Enable human governance."""
        self._governance = GovernanceConfig(enabled=True)
        self._enabled_capabilities.add(Capability.HUMAN_GOVERNANCE)
        return self
    
    def audit_level(self, level: AuditLevel) -> 'ConfigBuilder':
        """Set audit level."""
        self._audit = AuditConfig(
            enabled=True,
            audit_level=level,
        )
        return self
    
    def with_conflict_detection(self, config: ConflictDetectionConfig) -> 'ConfigBuilder':
        """Set conflict detection config."""
        self._conflict_detection = config
        return self
    
    def with_weighting(self, config: WeightingConfig) -> 'ConfigBuilder':
        """Set weighting config."""
        self._weighting = config
        return self
    
    def with_resolution(self, config: ResolutionConfig) -> 'ConfigBuilder':
        """Set resolution config."""
        self._resolution = config
        return self
    
    def add_extension(self, name: str, extension: Any) -> 'ConfigBuilder':
        """Add custom extension."""
        self._extensions[name] = extension
        self._enabled_capabilities.add(Capability.CUSTOM_EXTENSIONS)
        return self
    
    def build(self) -> Config:
        """
        Build and validate configuration.
        
        Returns:
            Validated Config instance
            
        Raises:
            ConfigurationError: If configuration is invalid
        """
        config = Config(
            deployment_mode=self._deployment_mode,
            deterministic=self._deterministic,
            random_seed=self._random_seed,
            timeout_seconds=self._timeout_seconds,
            max_iterations=self._max_iterations,
            conflict_detection=self._conflict_detection,
            weighting=self._weighting,
            deadlock=self._deadlock,
            escalation=self._escalation,
            resolution=self._resolution,
            learning=self._learning,
            adversarial=self._adversarial,
            governance=self._governance,
            audit=self._audit,
            enabled_capabilities=self._enabled_capabilities,
            extensions=self._extensions,
        )
        
        # Validate before returning
        config.validate()
        
        return config


# ============================================================================
# PRESET CONFIGS
# ============================================================================

def minimal_config() -> Config:
    """Minimal OSS configuration."""
    return (ConfigBuilder()
        .deployment_mode(DeploymentMode.PRODUCTION)
        .audit_level(AuditLevel.MINIMAL)
        .build())


def standard_config() -> Config:
    """Standard production configuration."""
    return (ConfigBuilder()
        .deployment_mode(DeploymentMode.PRODUCTION)
        .audit_level(AuditLevel.FULL)
        .build())


def enterprise_config() -> Config:
    """Full enterprise configuration with all features."""
    return (ConfigBuilder()
        .deployment_mode(DeploymentMode.PRODUCTION)
        .enable_learning()
        .enable_adversarial_defense(DefenseLevel.BALANCED)
        .enable_governance()
        .audit_level(AuditLevel.FULL)
        .build())


def development_config() -> Config:
    """Development configuration with debug features."""
    return (ConfigBuilder()
        .deployment_mode(DeploymentMode.DEVELOPMENT)
        .deterministic(enabled=True, seed=42)
        .audit_level(AuditLevel.DEBUG)
        .timeout(30.0)
        .build())
