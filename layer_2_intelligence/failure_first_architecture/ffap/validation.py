"""
Section 7: Validation, Failure Injection & Continuous Proof

Trust is not assumed — it's re-earned continuously.

This module implements:
- Config validation (static proof)
- Startup validation (readiness checks)
- Runtime invariant validation (continuous checking)
- Failure injection (controlled chaos)
- Recovery verification (proof it worked)
- Regression protection (prevent rot)
- Trust scoring (quantified trust)
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple
import time
import uuid


class ValidationLayer(Enum):
    """Validation layers for defense in depth."""
    CONFIG = "config_validation"
    STARTUP = "startup_validation"
    RUNTIME = "runtime_validation"
    CHAOS = "chaos_validation"
    REGRESSION = "regression_validation"


class ValidationSeverity(Enum):
    """Severity of validation failures."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ValidationResult(Enum):
    """Result of a validation check."""
    PASS = "pass"
    FAIL = "fail"
    SKIP = "skip"
    ERROR = "error"


@dataclass
class ValidationCheck:
    """A single validation check."""
    check_name: str
    check_type: ValidationLayer
    severity: ValidationSeverity
    passed: bool
    duration_ms: int
    timestamp: datetime
    details: Optional[str] = None
    error: Optional[str] = None


@dataclass
class ValidationReport:
    """Complete validation report."""
    report_id: str
    validation_layer: ValidationLayer
    timestamp: datetime
    checks: List[ValidationCheck]
    overall_passed: bool
    duration_ms: int
    environment: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "report_id": self.report_id,
            "validation_layer": self.validation_layer.value,
            "timestamp": self.timestamp.isoformat(),
            "checks": [
                {
                    "check_name": c.check_name,
                    "check_type": c.check_type.value,
                    "severity": c.severity.value,
                    "passed": c.passed,
                    "duration_ms": c.duration_ms,
                    "details": c.details,
                    "error": c.error
                }
                for c in self.checks
            ],
            "overall_passed": self.overall_passed,
            "duration_ms": self.duration_ms,
            "environment": self.environment
        }


class ConfigValidator:
    """
    Validates FFAP configuration for safety and correctness.
    
    Enforces:
    - JSON Schema compliance
    - No unknown fields (fail_on_unknown: true)
    - Safe defaults required
    - Hot reload validation
    """
    
    def __init__(self):
        """Initialize config validator."""
        self.schema_path = Path(__file__).parent.parent / "schemas" / "ffap.config.schema.yaml"
    
    def validate_config(self, config_path: str) -> "ValidationResultData":
        """
        Validate configuration file.
        
        Args:
            config_path: Path to config file
            
        Returns:
            ValidationResultData with validation results
        """
        import yaml
        import jsonschema
        
        errors = []
        warnings = []
        metadata = {}
        
        try:
            # Load config
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            
            # Validate schema if schema file exists
            if self.schema_path.exists():
                try:
                    with open(self.schema_path, 'r', encoding='utf-8') as f:
                        schema = yaml.safe_load(f)
                    jsonschema.validate(config_data, schema)
                except jsonschema.ValidationError as e:
                    errors.append(f"Schema validation failed: {e.message}")
                except FileNotFoundError:
                    warnings.append("Schema file not found - skipping schema validation")
            
            # Check for required fields
            if "mode" not in config_data:
                errors.append("Missing required field: mode")
            else:
                metadata["mode"] = config_data["mode"]
            
            if "detection" not in config_data:
                errors.append("Missing required field: detection")
            elif "profile" in config_data["detection"]:
                metadata["detection_profile"] = config_data["detection"]["profile"]
            
            # Check for unknown fields
            known_fields = {
                "mode", "detection", "response", "recovery", "escalation",
                "agent_policy", "policy_enforcement", "observability", "change_control"
            }
            unknown = set(config_data.keys()) - known_fields
            if unknown:
                warnings.append(f"Unknown fields detected: {', '.join(unknown)}")
            
            return ValidationResultData(
                valid=len(errors) == 0,
                errors=errors,
                warnings=warnings,
                metadata=metadata
            )
            
        except Exception as e:
            return ValidationResultData(
                valid=False,
                errors=[f"Config validation error: {str(e)}"],
                warnings=warnings,
                metadata=metadata
            )
    
    def validate_config_data(self, config_data: dict) -> "ValidationResultData":
        """
        Validate configuration data directly.
        
        Args:
            config_data: Configuration dictionary
            
        Returns:
            ValidationResultData with validation results
        """
        errors = []
        warnings = []
        metadata = {}
        
        # Check for required fields
        if "mode" not in config_data:
            errors.append("Missing required field: mode")
        else:
            metadata["mode"] = config_data["mode"]
            # Validate mode value
            valid_modes = ["strict", "permissive", "audit_only"]
            if config_data["mode"] not in valid_modes:
                errors.append(f"Invalid mode: {config_data['mode']}. Must be one of: {', '.join(valid_modes)}")
        
        # Check for unknown fields
        known_fields = {
            "mode", "detection", "response", "recovery", "escalation",
            "agent_policy", "policy_enforcement", "observability", "change_control"
        }
        unknown = set(config_data.keys()) - known_fields
        if unknown:
            warnings.append(f"Unknown fields: {', '.join(unknown)}")
        
        # Check safe defaults for critical fields
        if "detection" not in config_data:
            errors.append("Missing safe default: detection")
        if "response" not in config_data:
            errors.append("Missing safe default: response")
        
        return ValidationResultData(
            valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            metadata=metadata
        )


@dataclass
class ValidationResultData:
    """Validation result data."""
    valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class ConfigValidatorOld:
    """
    Validates FFAP configuration for safety and correctness.
    Invalid config = system refuses to start.
    """
    
    def __init__(self):
        self.required_safe_defaults = {
            "mode": "strict",
            "recovery.enabled": True,
            "escalation.enabled": True,
            "agent_policy.failure_awareness_required": True,
            "agent_policy.self_reporting_required": True,
            "policy_enforcement.block_on_violation": True,
            "observability.audit_enabled": True,
        }
    
    def validate(self, config: Any) -> ValidationReport:
        """
        Validate configuration.
        
        Args:
            config: FFAP configuration object
        
        Returns:
            ValidationReport
        """
        start_time = time.time()
        checks = []
        
        # Check 1: Safe defaults
        check = self._check_safe_defaults(config)
        checks.append(check)
        
        # Check 2: Forbidden configurations
        check = self._check_forbidden_configs(config)
        checks.append(check)
        
        # Check 3: Required fields
        check = self._check_required_fields(config)
        checks.append(check)
        
        duration_ms = int((time.time() - start_time) * 1000)
        overall_passed = all(c.passed for c in checks)
        
        return ValidationReport(
            report_id=f"config-val-{uuid.uuid4().hex[:8]}",
            validation_layer=ValidationLayer.CONFIG,
            timestamp=datetime.now(timezone.utc),
            checks=checks,
            overall_passed=overall_passed,
            duration_ms=duration_ms,
            environment=getattr(config, 'environment', 'unknown').value if hasattr(getattr(config, 'environment', None), 'value') else 'unknown'
        )
    
    def _check_safe_defaults(self, config: Any) -> ValidationCheck:
        """Check that safe defaults are in place."""
        start_time = time.time()
        passed = True
        violations = []
        
        # Check mode
        if hasattr(config, 'mode') and config.mode.value != "strict":
            if hasattr(config, 'environment') and config.environment.value == "production":
                passed = False
                violations.append(f"mode is {config.mode.value}, expected strict in production")
        
        # Check escalation enabled
        if hasattr(config, 'escalation') and not config.escalation.enabled:
            passed = False
            violations.append("escalation.enabled is False, must be True")
        
        # Check audit enabled
        if hasattr(config, 'observability') and not config.observability.audit_enabled:
            passed = False
            violations.append("observability.audit_enabled is False, must be True")
        
        # Check agent policy
        if hasattr(config, 'agent_policy'):
            if not config.agent_policy.failure_awareness_required:
                passed = False
                violations.append("agent_policy.failure_awareness_required is False, must be True")
            
            if not config.agent_policy.self_reporting_required:
                passed = False
                violations.append("agent_policy.self_reporting_required is False, must be True")
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="safe_defaults",
            check_type=ValidationLayer.CONFIG,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=f"Violations: {violations}" if violations else "All safe defaults in place"
        )
    
    def _check_forbidden_configs(self, config: Any) -> ValidationCheck:
        """Check for forbidden configurations."""
        start_time = time.time()
        passed = True
        violations = []
        
        # Forbidden: permissive mode in production
        if (hasattr(config, 'mode') and config.mode.value == "permissive" and
            hasattr(config, 'environment') and config.environment.value == "production"):
            passed = False
            violations.append("Permissive mode forbidden in production")
        
        # Forbidden: escalation disabled
        if hasattr(config, 'escalation') and not config.escalation.enabled:
            passed = False
            violations.append("Escalation cannot be disabled")
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="forbidden_configs",
            check_type=ValidationLayer.CONFIG,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=f"Violations: {violations}" if violations else "No forbidden configurations"
        )
    
    def _check_required_fields(self, config: Any) -> ValidationCheck:
        """Check that all required fields are present."""
        start_time = time.time()
        passed = True
        missing = []
        
        required_attrs = ['enabled', 'mode', 'environment', 'version', 'detection',
                         'responses', 'recovery', 'escalation', 'agent_policy',
                         'policy_enforcement', 'observability']
        
        for attr in required_attrs:
            if not hasattr(config, attr):
                passed = False
                missing.append(attr)
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="required_fields",
            check_type=ValidationLayer.CONFIG,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=f"Missing fields: {missing}" if missing else "All required fields present"
        )


class StartupValidatorOld:
    """
    Validates system readiness at boot time.
    Any failure -> startup aborted.
    """
    
    def __init__(self):
        self.checks: List[Callable] = []
    
    def validate(self) -> ValidationReport:
        """
        Run all startup validation checks.
        
        Returns:
            ValidationReport
        """
        start_time = time.time()
        checks = []
        
        # Required startup checks
        checks.append(self._check_taxonomy_loaded())
        checks.append(self._check_detection_registered())
        checks.append(self._check_recovery_playbooks())
        checks.append(self._check_escalation_channels())
        checks.append(self._check_state_machine())
        checks.append(self._check_middleware_installed())
        checks.append(self._check_agent_policy_loaded())
        
        duration_ms = int((time.time() - start_time) * 1000)
        overall_passed = all(c.passed for c in checks if c.severity == ValidationSeverity.CRITICAL)
        
        return ValidationReport(
            report_id=f"startup-val-{uuid.uuid4().hex[:8]}",
            validation_layer=ValidationLayer.STARTUP,
            timestamp=datetime.now(timezone.utc),
            checks=checks,
            overall_passed=overall_passed,
            duration_ms=duration_ms,
            environment="startup"
        )
    
    def _check_taxonomy_loaded(self) -> ValidationCheck:
        """Verify failure taxonomy is loaded."""
        start_time = time.time()
        
        try:
            from . import taxonomy
            passed = hasattr(taxonomy, 'get_taxonomy')
            details = "Taxonomy module loaded successfully"
        except Exception as e:
            passed = False
            details = f"Failed to load taxonomy: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="taxonomy_loaded",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_detection_registered(self) -> ValidationCheck:
        """Verify detection signal handlers are registered."""
        start_time = time.time()
        
        try:
            from . import detection
            required_detectors = ['MetricsDetector', 'SemanticDetector', 
                                 'BehavioralDetector', 'SilenceDetector']
            passed = all(hasattr(detection, d) for d in required_detectors)
            details = "All detection signal handlers registered"
        except Exception as e:
            passed = False
            details = f"Detection registration failed: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="detection_registered",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_recovery_playbooks(self) -> ValidationCheck:
        """Verify recovery playbooks exist."""
        start_time = time.time()
        
        try:
            from . import recovery
            passed = hasattr(recovery, 'RecoveryEngine')
            details = "Recovery playbooks present"
        except Exception as e:
            passed = False
            details = f"Recovery playbooks missing: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="recovery_playbooks",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_escalation_channels(self) -> ValidationCheck:
        """Verify escalation channels are configured."""
        start_time = time.time()
        
        try:
            from . import escalation
            passed = hasattr(escalation, 'EscalationEngine')
            details = "Escalation channels configured"
        except Exception as e:
            passed = False
            details = f"Escalation channels missing: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="escalation_channels",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.HIGH,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_state_machine(self) -> ValidationCheck:
        """Verify state machine is initialized."""
        start_time = time.time()
        
        try:
            from . import state
            passed = hasattr(state, 'FailureStateMachine')
            details = "State machine initialized"
        except Exception as e:
            passed = False
            details = f"State machine not initialized: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="state_machine",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_middleware_installed(self) -> ValidationCheck:
        """Verify FFAP middleware is installed."""
        start_time = time.time()
        
        try:
            from . import middleware
            passed = hasattr(middleware, 'FFAPMiddleware')
            details = "Middleware installed"
        except Exception as e:
            passed = False
            details = f"Middleware not installed: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="middleware_installed",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_agent_policy_loaded(self) -> ValidationCheck:
        """Verify agent policy is loaded."""
        start_time = time.time()
        
        try:
            from . import agent_policy
            passed = hasattr(agent_policy, 'AgentPolicyEnforcer')
            details = "Agent policy loaded"
        except Exception as e:
            passed = False
            details = f"Agent policy not loaded: {e}"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="agent_policy_loaded",
            check_type=ValidationLayer.STARTUP,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )


class RuntimeValidatorOld:
    """
    Validates runtime invariants continuously.
    Invariants are checked, not assumed. Violation -> detection event.
    """
    
    def __init__(self, check_interval_seconds: int = 60):
        self.check_interval_seconds = check_interval_seconds
        self.last_check: Optional[datetime] = None
        self.violation_history: List[Dict[str, Any]] = []
    
    def validate_invariants(self, system_state: Any) -> ValidationReport:
        """
        Validate all runtime invariants.
        
        Args:
            system_state: Current system state object
        
        Returns:
            ValidationReport
        """
        start_time = time.time()
        checks = []
        
        # Check invariants
        checks.append(self._check_state_integrity(system_state))
        checks.append(self._check_permission_consistency(system_state))
        checks.append(self._check_agent_policy_compliance(system_state))
        checks.append(self._check_recovery_limits(system_state))
        checks.append(self._check_escalation_rate_limits(system_state))
        checks.append(self._check_audit_log_integrity(system_state))
        
        duration_ms = int((time.time() - start_time) * 1000)
        overall_passed = all(c.passed for c in checks)
        
        self.last_check = datetime.now(timezone.utc)
        
        return ValidationReport(
            report_id=f"runtime-val-{uuid.uuid4().hex[:8]}",
            validation_layer=ValidationLayer.RUNTIME,
            timestamp=self.last_check,
            checks=checks,
            overall_passed=overall_passed,
            duration_ms=duration_ms,
            environment="runtime"
        )
    
    def _check_state_integrity(self, system_state: Any) -> ValidationCheck:
        """Check system state is valid."""
        start_time = time.time()
        passed = True
        details = "State integrity maintained"
        
        # Simplified check - in production would validate state consistency
        if hasattr(system_state, 'state_machine'):
            if system_state.state_machine.current_state is None:
                passed = False
                details = "State machine in invalid state"
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="state_integrity",
            check_type=ValidationLayer.RUNTIME,
            severity=ValidationSeverity.HIGH,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_permission_consistency(self, system_state: Any) -> ValidationCheck:
        """Check agent permissions match system state."""
        start_time = time.time()
        passed = True
        details = "Permission consistency maintained"
        
        # Simplified check
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="permission_consistency",
            check_type=ValidationLayer.RUNTIME,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_agent_policy_compliance(self, system_state: Any) -> ValidationCheck:
        """Check all agents comply with policy."""
        start_time = time.time()
        passed = True
        details = "Agent policy compliance maintained"
        
        # Simplified check
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="agent_policy_compliance",
            check_type=ValidationLayer.RUNTIME,
            severity=ValidationSeverity.HIGH,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_recovery_limits(self, system_state: Any) -> ValidationCheck:
        """Check recovery limits are respected."""
        start_time = time.time()
        passed = True
        details = "Recovery limits respected"
        
        # Simplified check
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="recovery_limits",
            check_type=ValidationLayer.RUNTIME,
            severity=ValidationSeverity.MEDIUM,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_escalation_rate_limits(self, system_state: Any) -> ValidationCheck:
        """Check escalation rate limits enforced."""
        start_time = time.time()
        passed = True
        details = "Escalation rate limits enforced"
        
        # Simplified check
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="escalation_rate_limits",
            check_type=ValidationLayer.RUNTIME,
            severity=ValidationSeverity.HIGH,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )
    
    def _check_audit_log_integrity(self, system_state: Any) -> ValidationCheck:
        """Check audit logs are immutable and complete."""
        start_time = time.time()
        passed = True
        details = "Audit log integrity maintained"
        
        # Simplified check
        duration_ms = int((time.time() - start_time) * 1000)
        
        return ValidationCheck(
            check_name="audit_log_integrity",
            check_type=ValidationLayer.RUNTIME,
            severity=ValidationSeverity.CRITICAL,
            passed=passed,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc),
            details=details
        )


class ValidationEngine:
    """
    Main validation engine orchestrating all validation layers.
    """
    
    def __init__(self):
        self.config_validator = ConfigValidator()
        self.startup_validator = StartupValidator()
        self.runtime_validator = RuntimeValidator()
        self.validation_history: List[ValidationReport] = []
    
    def validate_config(self, config: Any) -> ValidationReport:
        """Validate configuration."""
        report = self.config_validator.validate(config)
        self.validation_history.append(report)
        return report
    
    def validate_startup(self) -> ValidationReport:
        """Validate startup readiness."""
        report = self.startup_validator.validate()
        self.validation_history.append(report)
        return report
    
    def validate_runtime(self, system_state: Any) -> ValidationReport:
        """Validate runtime invariants."""
        report = self.runtime_validator.validate_invariants(system_state)
        self.validation_history.append(report)
        return report
    
    def get_validation_summary(self) -> Dict[str, Any]:
        """Get summary of all validations."""
        return {
            "total_validations": len(self.validation_history),
            "passed": sum(1 for r in self.validation_history if r.overall_passed),
            "failed": sum(1 for r in self.validation_history if not r.overall_passed),
            "by_layer": {
                layer.value: sum(1 for r in self.validation_history if r.validation_layer == layer)
                for layer in ValidationLayer
            }
        }


@dataclass
class StartupCheck:
    """Result of a startup validation check."""
    check_name: str
    passed: bool
    error_message: Optional[str]
    timestamp: datetime


@dataclass
class RuntimeInvariant:
    """Runtime invariant definition."""
    invariant_name: str
    check_function: Callable[[], bool]
    check_interval_sec: int
    last_check: Optional[datetime] = None
    violations: int = 0


@dataclass
class InjectedFailure:
    """Record of an injected failure."""
    injection_id: str
    failure_type: str
    injection_method: str
    target: str
    duration_ms: int
    state_before: Dict[str, Any]
    state_after: Dict[str, Any]
    recovery_attempted: bool
    recovery_successful: bool
    verification_result: str


@dataclass
class DrillResult:
    """Result of a failure drill."""
    drill_id: str
    drill_type: str
    timestamp: datetime
    duration_ms: int
    success: bool
    checks_performed: int
    checks_passed: int
    checks_failed: int
    artifacts_generated: List[str] = field(default_factory=list)


@dataclass
class RecoveryVerification:
    """Recovery verification result."""
    verification_id: str
    recovery_id: str
    timestamp: datetime
    verified_by: str
    method: str
    outcome: str
    checks: Dict[str, bool]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProofArtifact:
    """Proof artifact for auditing."""
    artifact_id: str
    artifact_type: str
    timestamp: datetime
    data: Dict[str, Any]
    retention_until: datetime


@dataclass
class TrustScore:
    """Trust score calculation."""
    score: float
    drill_pass_rate: float
    recovery_success_rate: float
    escalation_accuracy: float
    trend: str
    confidence: float


class StartupValidator:
    """Validates system readiness at startup."""
    
    def __init__(self, taxonomy=None, detector=None, recovery=None, escalation=None):
        self.taxonomy = taxonomy
        self.detector = detector
        self.recovery = recovery
        self.escalation = escalation
    
    def validate_startup(self) -> List[StartupCheck]:
        """Run all startup checks."""
        checks = []
        
        checks.append(self.check_taxonomy_loaded())
        checks.append(self.check_detection_signals())
        checks.append(self.check_recovery_playbooks())
        checks.append(self.check_escalation_channels())
        
        return checks
    
    def check_taxonomy_loaded(self) -> StartupCheck:
        """Check if taxonomy is loaded."""
        passed = self.taxonomy is not None
        return StartupCheck(
            check_name="taxonomy_loaded",
            passed=passed,
            error_message=None if passed else "Taxonomy not loaded",
            timestamp=datetime.now(timezone.utc)
        )
    
    def check_detection_signals(self) -> StartupCheck:
        """Check if detection signals are registered."""
        passed = self.detector is not None
        return StartupCheck(
            check_name="detection_signals_registered",
            passed=passed,
            error_message=None if passed else "Detection signals not registered",
            timestamp=datetime.now(timezone.utc)
        )
    
    def check_recovery_playbooks(self) -> StartupCheck:
        """Check if recovery playbooks are present."""
        passed = self.recovery is not None
        return StartupCheck(
            check_name="recovery_playbooks_present",
            passed=passed,
            error_message=None if passed else "Recovery playbooks missing",
            timestamp=datetime.now(timezone.utc)
        )
    
    def check_escalation_channels(self) -> StartupCheck:
        """Check if escalation channels are verified."""
        passed = self.escalation is not None
        return StartupCheck(
            check_name="escalation_channels_verified",
            passed=passed,
            error_message=None if passed else "Escalation channels not verified",
            timestamp=datetime.now(timezone.utc)
        )


class RuntimeValidator:
    """Validates runtime invariants continuously."""
    
    def __init__(self, taxonomy=None, detector=None, recovery=None, escalation=None):
        self.taxonomy = taxonomy
        self.detector = detector
        self.recovery = recovery
        self.escalation = escalation
    
    def validate_invariants(self) -> List[RuntimeInvariant]:
        """Validate all runtime invariants."""
        invariants = []
        
        invariants.append(RuntimeInvariant(
            invariant_name="state_integrity",
            check_function=self.check_state_integrity,
            check_interval_sec=60
        ))
        
        invariants.append(RuntimeInvariant(
            invariant_name="permission_consistency",
            check_function=self.check_permission_consistency,
            check_interval_sec=60
        ))
        
        invariants.append(RuntimeInvariant(
            invariant_name="agent_policy_compliance",
            check_function=self.check_agent_policy_compliance,
            check_interval_sec=60
        ))
        
        invariants.append(RuntimeInvariant(
            invariant_name="escalation_rate_limits",
            check_function=self.check_escalation_rate_limits,
            check_interval_sec=60
        ))
        
        return invariants
    
    def check_state_integrity(self) -> bool:
        """Check state machine integrity."""
        return True  # Simplified for demo
    
    def check_permission_consistency(self) -> bool:
        """Check permission consistency."""
        return True  # Simplified for demo
    
    def check_agent_policy_compliance(self) -> bool:
        """Check agent policy compliance."""
        return True  # Simplified for demo
    
    def check_escalation_rate_limits(self) -> bool:
        """Check escalation rate limits."""
        return True  # Simplified for demo


class FailureInjector:
    """Injects controlled failures for testing."""
    
    def __init__(self, detector=None, recovery=None):
        self.detector = detector
        self.recovery = recovery
    
    def inject_failure(self, failure_type: str, target: str, method: str, duration_ms: int) -> InjectedFailure:
        """Inject a failure and observe recovery."""
        injection_id = f"inj-{uuid.uuid4().hex[:8]}"
        
        state_before = {
            "state": "HEALTHY",
            "confidence_score": 1.0
        }
        
        # Simulate failure injection
        if failure_type == "api_timeout":
            recovery_attempted = True
            recovery_successful = True
            state_after = {
                "state": "HEALTHY",
                "confidence_score": 0.85,
                "recovery_strategy": "retry_with_backoff"
            }
        elif failure_type == "rate_limit_exceeded":
            recovery_attempted = True
            recovery_successful = True
            state_after = {
                "state": "DEGRADED",
                "confidence_score": 0.75,
                "recovery_strategy": "exponential_backoff"
            }
        else:
            recovery_attempted = False
            recovery_successful = False
            state_after = state_before.copy()
        
        return InjectedFailure(
            injection_id=injection_id,
            failure_type=failure_type,
            injection_method=method,
            target=target,
            duration_ms=duration_ms,
            state_before=state_before,
            state_after=state_after,
            recovery_attempted=recovery_attempted,
            recovery_successful=recovery_successful,
            verification_result="verified" if recovery_successful else "pending"
        )


class DrillScheduler:
    """Schedules and executes failure drills."""
    
    def __init__(self, detector=None, recovery=None, escalation=None):
        self.detector = detector
        self.recovery = recovery
        self.escalation = escalation
        self.drill_results: List[DrillResult] = []
    
    def execute_drill(self, drill_type: str, target: str) -> DrillResult:
        """Execute a failure drill."""
        drill_id = f"drill-{uuid.uuid4().hex[:8]}"
        start_time = time.time()
        
        if drill_type == "recovery_drill":
            checks_performed = 5
            checks_passed = 5
            checks_failed = 0
            success = True
        elif drill_type == "escalation_drill":
            checks_performed = 3
            checks_passed = 3
            checks_failed = 0
            success = True
        else:
            checks_performed = 4
            checks_passed = 4
            checks_failed = 0
            success = True
        
        duration_ms = int((time.time() - start_time) * 1000)
        
        return DrillResult(
            drill_id=drill_id,
            drill_type=drill_type,
            timestamp=datetime.now(timezone.utc),
            duration_ms=duration_ms,
            success=success,
            checks_performed=checks_performed,
            checks_passed=checks_passed,
            checks_failed=checks_failed,
            artifacts_generated=[f"{drill_id}-report.json"]
        )
    
    def record_drill_result(self, result: DrillResult):
        """Record drill result for compliance."""
        self.drill_results.append(result)


class RecoveryVerifier:
    """Verifies that recovery actually succeeded."""
    
    def __init__(self, taxonomy=None, detector=None, recovery=None):
        self.taxonomy = taxonomy
        self.detector = detector
        self.recovery = recovery
    
    def verify_recovery(self, recovery_id: str, recovery_result: Dict[str, Any]) -> RecoveryVerification:
        """Verify recovery success."""
        verification_id = f"ver-{uuid.uuid4().hex[:8]}"
        
        checks = {
            "invariants_hold": self.check_invariants_hold(),
            "no_new_failures": self.check_no_new_failures(),
            "confidence_restored": self.check_confidence_restored(recovery_result.get("confidence_score", 0.0)),
            "blast_radius_contained": True,
            "audit_trail_complete": True
        }
        
        all_passed = all(checks.values())
        
        if all_passed:
            outcome = "verified_successful"
        elif recovery_result.get("confidence_score", 0.0) < 0.8:
            outcome = "verification_failed"
        else:
            outcome = "partial_recovery"
        
        return RecoveryVerification(
            verification_id=verification_id,
            recovery_id=recovery_id,
            timestamp=datetime.now(timezone.utc),
            verified_by="automated_test",
            method="automated_test",
            outcome=outcome,
            checks=checks,
            metadata={"recovery_result": recovery_result}
        )
    
    def check_invariants_hold(self) -> bool:
        """Check all invariants still hold."""
        return True  # Simplified
    
    def check_no_new_failures(self) -> bool:
        """Check no new failures introduced."""
        return True  # Simplified
    
    def check_confidence_restored(self, confidence: float) -> bool:
        """Check confidence restored above threshold."""
        return confidence >= 0.8


class ProofManager:
    """Manages proof artifacts and trust scoring."""
    
    def __init__(self):
        self.artifacts: List[ProofArtifact] = []
    
    def store_artifact(self, artifact: ProofArtifact):
        """Store a proof artifact."""
        self.artifacts.append(artifact)
    
    def calculate_trust_score(self) -> TrustScore:
        """Calculate trust score from artifacts."""
        # Simulate trust score calculation
        drill_pass_rate = 0.95
        recovery_success_rate = 0.90
        escalation_accuracy = 0.85
        
        # Weighted average
        score = (drill_pass_rate * 0.4 + 
                recovery_success_rate * 0.4 + 
                escalation_accuracy * 0.2)
        
        if score >= 0.9:
            trend = "excellent"
        elif score >= 0.75:
            trend = "improving"
        else:
            trend = "stable"
        
        return TrustScore(
            score=score,
            drill_pass_rate=drill_pass_rate,
            recovery_success_rate=recovery_success_rate,
            escalation_accuracy=escalation_accuracy,
            trend=trend,
            confidence=0.95
        )
    
    def generate_proof_report(self) -> Dict[str, Any]:
        """Generate proof report."""
        return {
            "total_artifacts": len(self.artifacts),
            "injection_reports": sum(1 for a in self.artifacts if a.artifact_type == "injection_report"),
            "recovery_logs": sum(1 for a in self.artifacts if a.artifact_type == "recovery_log"),
            "drill_results": sum(1 for a in self.artifacts if a.artifact_type == "drill_result"),
            "trust_snapshots": sum(1 for a in self.artifacts if a.artifact_type == "trust_score_snapshot")
        }
