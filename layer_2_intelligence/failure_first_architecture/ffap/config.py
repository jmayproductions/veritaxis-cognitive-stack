"""
Configuration loader and validator for FFAP.

Loads ffap.config.yaml and validates against ffap.config.schema.yaml.
Supports environment overrides and safe defaults.
"""

import os
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import jsonschema
import yaml


class FFAPMode(Enum):
    """FFAP enforcement modes."""
    STRICT = "strict"  # Block on violation
    PERMISSIVE = "permissive"  # Log on violation, don't block
    AUDIT_ONLY = "audit_only"  # Observe only, no enforcement


class Environment(Enum):
    """Deployment environments."""
    PRODUCTION = "production"
    STAGING = "staging"
    DEV = "dev"
    TEST = "test"


class DetectionProfile(Enum):
    """Pre-configured detection profiles."""
    PRODUCTION = "production"
    STAGING = "staging"
    DEV = "dev"
    CUSTOM = "custom"


class FailureMode(Enum):
    """System-wide failure modes."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    SOFT_FAIL = "soft_fail"
    HARD_STOP = "hard_stop"
    IMMEDIATE_ESCALATION = "immediate_escalation"


@dataclass
class DetectionConfig:
    """Detection subsystem configuration."""
    profile: DetectionProfile
    overrides: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResponseConfig:
    """Failure response configuration."""
    default: FailureMode
    overrides: Dict[str, FailureMode] = field(default_factory=dict)


@dataclass
class RecoveryConfig:
    """Recovery subsystem configuration."""
    enabled: bool
    max_attempts: int
    allowed_strategies: List[str]
    rollback_enabled: bool
    max_rollbacks_per_incident: int


@dataclass
class EscalationConfig:
    """Escalation subsystem configuration."""
    enabled: bool
    confidence_threshold: float
    channels: Dict[str, Dict[str, Any]]
    rate_limits: Dict[str, int]


@dataclass
class AgentPolicyConfig:
    """Agent policy configuration."""
    failure_awareness_required: bool
    self_reporting_required: bool
    recovery_compliance_required: bool
    permissions: Dict[str, Dict[str, Any]]


@dataclass
class PolicyEnforcementConfig:
    """Policy enforcement configuration."""
    block_on_violation: bool
    emit_violation_event: bool
    escalate_on_repeat: bool


@dataclass
class ObservabilityConfig:
    """Observability configuration."""
    audit_enabled: bool
    metrics_enabled: bool
    tracing_enabled: bool


@dataclass
class ChangeControlConfig:
    """Change control configuration."""
    hot_reload: bool
    require_approval: List[str]


@dataclass
class FFAPConfig:
    """Complete FFAP configuration."""
    enabled: bool
    mode: FFAPMode
    environment: Environment
    version: str
    detection: DetectionConfig
    responses: ResponseConfig
    recovery: RecoveryConfig
    escalation: EscalationConfig
    agent_policy: AgentPolicyConfig
    policy_enforcement: PolicyEnforcementConfig
    observability: ObservabilityConfig
    change_control: ChangeControlConfig


class ConfigValidationError(Exception):
    """Configuration validation failed."""
    pass


class ConfigLoader:
    """Loads FFAP configuration from YAML."""
    
    def __init__(self, config_path: Optional[str] = None, schema_path: Optional[str] = None):
        """
        Initialize config loader.
        
        Args:
            config_path: Path to ffap.config.yaml (default: ./ffap.config.yaml)
            schema_path: Path to ffap.config.schema.yaml (default: ./schemas/ffap.config.schema.yaml)
        """
        self.config_path = config_path or "ffap.config.yaml"
        
        if schema_path:
            self.schema_path = schema_path
        else:
            # Default: look for schema in schemas directory
            schemas_dir = Path(__file__).parent.parent / "schemas"
            self.schema_path = str(schemas_dir / "ffap.config.schema.yaml")
    
    def load(self) -> FFAPConfig:
        """
        Load and validate configuration.
        
        Returns:
            FFAPConfig: Validated configuration
        
        Raises:
            ConfigValidationError: If validation fails
            FileNotFoundError: If config file not found
        """
        # Load config YAML
        try:
            with open(self.config_path, 'r') as f:
                config_data = yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        except yaml.YAMLError as e:
            raise ConfigValidationError(f"Invalid YAML: {e}")
        
        # Load schema
        try:
            with open(self.schema_path, 'r') as f:
                schema_data = yaml.safe_load(f)
        except FileNotFoundError:
            raise FileNotFoundError(f"Schema file not found: {self.schema_path}")
        except yaml.YAMLError as e:
            raise ConfigValidationError(f"Invalid schema YAML: {e}")
        
        # Validate against schema
        try:
            jsonschema.validate(instance=config_data, schema=schema_data)
        except jsonschema.ValidationError as e:
            raise ConfigValidationError(f"Config validation failed: {e.message}")
        except jsonschema.SchemaError as e:
            raise ConfigValidationError(f"Invalid schema: {e.message}")
        
        # Apply environment overrides
        environment = config_data['ffap']['environment']
        if 'environment_overrides' in config_data and environment in config_data['environment_overrides']:
            overrides = config_data['environment_overrides'][environment]
            config_data = self._apply_overrides(config_data, overrides)
        
        # Parse into dataclasses
        return self._parse_config(config_data)
    
    def _apply_overrides(self, config: Dict[str, Any], overrides: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply environment-specific overrides.
        
        Args:
            config: Base configuration
            overrides: Environment-specific overrides
        
        Returns:
            Updated configuration
        """
        # Deep merge overrides
        import copy
        result = copy.deepcopy(config)
        
        def merge(target: Dict[str, Any], source: Dict[str, Any]):
            for key, value in source.items():
                if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                    merge(target[key], value)
                else:
                    target[key] = value
        
        merge(result, overrides)
        return result
    
    def _parse_config(self, data: Dict[str, Any]) -> FFAPConfig:
        """
        Parse config dictionary into typed dataclasses.
        
        Args:
            data: Validated config dictionary
        
        Returns:
            FFAPConfig object
        """
        ffap_data = data['ffap']
        
        return FFAPConfig(
            enabled=ffap_data['enabled'],
            mode=FFAPMode(ffap_data['mode']),
            environment=Environment(ffap_data['environment']),
            version=ffap_data['version'],
            detection=DetectionConfig(
                profile=DetectionProfile(data['detection']['profile']),
                overrides=data['detection'].get('override', {})  # Note: YAML uses 'override'
            ),
            responses=ResponseConfig(
                default=FailureMode(data['responses']['default']),
                overrides={
                    k: FailureMode(v) for k, v in data['responses'].get('overrides', {}).items()
                }
            ),
            recovery=RecoveryConfig(
                enabled=data['recovery']['enabled'],
                max_attempts=data['recovery'].get('retry', {}).get('max_attempts', 3),
                allowed_strategies=['retry', 'fallback', 'rollback', 'isolate', 'rehydrate'],  # Simplified
                rollback_enabled=data['recovery'].get('rollback', {}).get('enabled', True),
                max_rollbacks_per_incident=data['recovery'].get('rollback', {}).get('max_per_incident', 2)
            ),
            escalation=EscalationConfig(
                enabled=data['escalation']['enabled'],
                confidence_threshold=data['escalation']['confidence_threshold'],
                channels=data['escalation']['channels'],
                rate_limits=data['escalation']['rate_limits']
            ),
            agent_policy=AgentPolicyConfig(
                failure_awareness_required=data['agent_policy'].get('requirements', {}).get('failure_awareness') == 'required',
                self_reporting_required=data['agent_policy'].get('requirements', {}).get('self_reporting') == 'required',
                recovery_compliance_required=data['agent_policy'].get('requirements', {}).get('recovery_compliance') in ['required', 'mandatory'],
                permissions={
                    "healthy": {
                        "read": True,
                        "write": True,
                        "tool_use": True,
                        "emit_report": True
                    },
                    "degraded": {
                        "read": True,
                        "write": False,
                        "tool_use": False,
                        "emit_report": True
                    },
                    "hard_stop": {
                        "read": False,
                        "write": False,
                        "tool_use": False,
                        "emit_report": True
                    }
                }
            ),
            policy_enforcement=PolicyEnforcementConfig(
                block_on_violation=data['policy_enforcement'].get('on_violation', {}).get('block', True),
                emit_violation_event=data['policy_enforcement'].get('on_violation', {}).get('emit_event', True),
                escalate_on_repeat=data['policy_enforcement'].get('on_violation', {}).get('escalate_on_repeat', True)
            ),
            observability=ObservabilityConfig(
                audit_enabled=data['observability'].get('logging', {}).get('enabled', True),
                metrics_enabled=data['observability'].get('metrics', {}).get('enabled', True),
                tracing_enabled=data['observability'].get('tracing', {}).get('enabled', True)
            ),
            change_control=ChangeControlConfig(
                hot_reload=data['change_control']['hot_reload'],
                require_approval=data['change_control']['require_approval']
            )
        )


class ConfigValidator:
    """Validates FFAP configuration for correctness and safety."""
    
    @staticmethod
    def validate_safety(config: FFAPConfig) -> Tuple[bool, List[str]]:
        """
        Validate configuration for safety requirements.
        
        Args:
            config: Configuration to validate
        
        Returns:
            (valid, list_of_warnings_or_errors)
        """
        errors = []
        warnings = []
        
        # Ensure enabled
        if not config.enabled:
            warnings.append("FFAP is disabled - unsafe mode")
        
        # Mode checks
        if config.mode == FFAPMode.PERMISSIVE and config.environment == Environment.PRODUCTION:
            warnings.append("Permissive mode in production is discouraged")
        
        # Escalation checks
        if not config.escalation.enabled:
            errors.append("Escalation must be enabled")
        
        if config.escalation.confidence_threshold < 0.8:
            warnings.append(f"Low escalation threshold {config.escalation.confidence_threshold} may cause alert fatigue")
        
        # Recovery checks
        if not config.recovery.enabled:
            warnings.append("Recovery disabled - manual intervention required for all failures")
        
        if config.recovery.max_attempts < 1:
            errors.append("Recovery max_attempts must be >= 1")
        
        # Agent policy checks
        if not config.agent_policy.failure_awareness_required:
            errors.append("Agent failure_awareness_required must be true")
        
        if not config.agent_policy.self_reporting_required:
            errors.append("Agent self_reporting_required must be true")
        
        # Policy enforcement checks
        if not config.policy_enforcement.block_on_violation and config.mode == FFAPMode.STRICT:
            errors.append("Strict mode requires block_on_violation=true")
        
        # Observability checks
        if not config.observability.audit_enabled:
            errors.append("Audit logging must be enabled")
        
        # All validation messages
        all_messages = errors + warnings
        valid = len(errors) == 0
        
        return valid, all_messages
    
    @staticmethod
    def validate_hot_reload(old_config: FFAPConfig, new_config: FFAPConfig) -> Tuple[bool, List[str]]:
        """
        Validate hot reload is safe.
        
        Args:
            old_config: Current configuration
            new_config: New configuration to apply
        
        Returns:
            (allowed, list_of_reasons_if_blocked)
        """
        reasons = []
        
        # Check forbidden changes
        if old_config.mode != new_config.mode:
            if old_config.mode == FFAPMode.STRICT and new_config.mode in [FFAPMode.PERMISSIVE, FFAPMode.AUDIT_ONLY]:
                reasons.append("Mode downgrade requires approval (strict → permissive/audit_only)")
        
        if old_config.escalation.confidence_threshold != new_config.escalation.confidence_threshold:
            if new_config.escalation.confidence_threshold < old_config.escalation.confidence_threshold:
                reasons.append("Lowering escalation threshold requires approval")
        
        if old_config.agent_policy.failure_awareness_required != new_config.agent_policy.failure_awareness_required:
            if not new_config.agent_policy.failure_awareness_required:
                reasons.append("Disabling agent failure_awareness requires approval")
        
        if old_config.observability.audit_enabled != new_config.observability.audit_enabled:
            if not new_config.observability.audit_enabled:
                reasons.append("Disabling audit logging is forbidden")
        
        allowed = len(reasons) == 0
        return allowed, reasons
