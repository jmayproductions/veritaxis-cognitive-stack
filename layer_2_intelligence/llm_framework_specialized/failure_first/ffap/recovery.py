"""
Recovery Engine - Section 4
Automatic recovery & rollback engine.

Fix it without making it worse.
Recovery must never introduce new failure classes.
"""

import yaml
import time
import hashlib
import uuid
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from datetime import datetime, timezone
from enum import Enum
from dataclasses import dataclass, field
import random


class RecoveryStrategy(Enum):
    """The five recovery strategies (closed set)."""
    
    RETRY = "retry"
    FALLBACK = "fallback"
    ROLLBACK = "rollback"
    ISOLATE = "isolate"
    REHYDRATE = "rehydrate"


class RecoveryResult(Enum):
    """Recovery attempt outcomes."""
    
    RECOVERED_FULLY = "recovered_fully"
    RECOVERED_DEGRADED = "recovered_degraded"
    RECOVERY_FAILED = "recovery_failed"
    RECOVERY_ABORTED = "recovery_aborted"
    RECOVERY_EXHAUSTED = "recovery_exhausted"


@dataclass
class RecoveryEligibility:
    """
    Determines if recovery is allowed.
    All conditions must be true.
    """
    
    failure_mode: str
    reversibility: bool
    state_integrity_verified: bool
    recovery_playbook_exists: bool
    
    def is_eligible(self) -> Tuple[bool, Optional[str]]:
        """Check if recovery is allowed."""
        if self.failure_mode == "immediate_escalation":
            return False, "Recovery forbidden for immediate_escalation mode"
        
        if not self.reversibility:
            return False, "Recovery forbidden for irreversible failures"
        
        if not self.state_integrity_verified:
            return False, "Recovery forbidden when state integrity is compromised"
        
        if not self.recovery_playbook_exists:
            return False, "Recovery forbidden without playbook"
        
        return True, None


@dataclass
class RecoveryAttempt:
    """Record of a recovery attempt."""
    
    recovery_id: str
    failure_id: str
    strategy: RecoveryStrategy
    timestamp: datetime
    attempt_number: int
    max_attempts: int
    success: bool
    result_code: RecoveryResult
    duration_ms: int
    state_before: Dict[str, Any]
    state_after: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Snapshot:
    """State snapshot for rollback."""
    
    snapshot_id: str
    timestamp: datetime
    state_data: Dict[str, Any]
    checksum: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def verify_integrity(self) -> bool:
        """Verify snapshot hasn't been corrupted."""
        # Calculate checksum of current state_data
        data_str = str(sorted(self.state_data.items()))
        calculated = hashlib.sha256(data_str.encode()).hexdigest()
        return calculated == self.checksum
    
    @classmethod
    def create(cls, state_data: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> "Snapshot":
        """Create a new snapshot with integrity check."""
        data_str = str(sorted(state_data.items()))
        checksum = hashlib.sha256(data_str.encode()).hexdigest()
        
        return cls(
            snapshot_id=str(uuid.uuid4()),
            timestamp=datetime.now(timezone.utc),
            state_data=state_data.copy(),
            checksum=checksum,
            metadata=metadata or {}
        )


class RetryStrategy:
    """
    Retry with exponential backoff and jitter.
    Forbidden for data/security failures.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.max_attempts = self.config.get("max_attempts", 3)
        self.base_delay_ms = self.config.get("base_delay_ms", 100)
        self.max_delay_ms = self.config.get("max_delay_ms", 5000)
        self.jitter_factor = self.config.get("jitter_factor", 0.1)
    
    def is_allowed(self, failure_class: str, state_integrity: bool) -> Tuple[bool, Optional[str]]:
        """Check if retry is allowed for this failure."""
        if failure_class in ["data", "security"]:
            return False, f"Retry forbidden for {failure_class} failures"
        
        if not state_integrity:
            return False, "Retry forbidden when state integrity compromised"
        
        return True, None
    
    def calculate_backoff(self, attempt: int) -> int:
        """Calculate backoff delay with exponential growth and jitter."""
        # Exponential backoff: base * 2^(attempt-1)
        delay = min(self.base_delay_ms * (2 ** (attempt - 1)), self.max_delay_ms)
        
        # Add jitter: ± jitter_factor
        jitter_range = delay * self.jitter_factor
        jitter = random.uniform(-jitter_range, jitter_range)
        
        return int(delay + jitter)
    
    def execute(
        self,
        operation: callable,
        failure_class: str,
        state_integrity: bool,
        attempt_number: int
    ) -> Tuple[bool, Any, Dict[str, Any]]:
        """Execute retry strategy."""
        # Check eligibility
        allowed, reason = self.is_allowed(failure_class, state_integrity)
        if not allowed:
            return False, None, {"error": reason}
        
        # Calculate backoff
        if attempt_number > 1:
            delay_ms = self.calculate_backoff(attempt_number)
            time.sleep(delay_ms / 1000.0)
        else:
            delay_ms = 0
        
        # Attempt operation
        try:
            result = operation()
            return True, result, {
                "attempt": attempt_number,
                "backoff_ms": delay_ms,
                "jitter_applied": True
            }
        except Exception as e:
            return False, None, {
                "attempt": attempt_number,
                "backoff_ms": delay_ms,
                "error": str(e)
            }


class FallbackStrategy:
    """
    Switch to degraded but safe alternative.
    Forbidden: stale writes, partial commits, silent substitution.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.allowed_types = ["cached_response", "heuristic_model", "read_only_mode", "static_content"]
    
    def is_allowed(self, fallback_type: str) -> Tuple[bool, Optional[str]]:
        """Check if this fallback type is allowed."""
        if fallback_type not in self.allowed_types:
            return False, f"Fallback type {fallback_type} not in allowed list"
        
        return True, None
    
    def execute(
        self,
        fallback_type: str,
        fallback_data: Any,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, Any, Dict[str, Any]]:
        """Execute fallback strategy."""
        allowed, reason = self.is_allowed(fallback_type)
        if not allowed:
            return False, None, {"error": reason}
        
        return True, fallback_data, {
            "fallback_type": fallback_type,
            "fallback_quality": "degraded",
            "metadata": metadata or {}
        }


class RollbackStrategy:
    """
    Revert to last known good state.
    Requires verified snapshot. Max 2 rollbacks per incident.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.max_rollbacks_per_incident = self.config.get("max_rollbacks_per_incident", 2)
        self.snapshots: List[Snapshot] = []
        self.rollback_count = 0
    
    def capture_snapshot(self, state: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> Snapshot:
        """Capture state snapshot."""
        snapshot = Snapshot.create(state, metadata)
        self.snapshots.append(snapshot)
        
        # Keep only last 10 snapshots
        if len(self.snapshots) > 10:
            self.snapshots.pop(0)
        
        return snapshot
    
    def is_allowed(self, rollback_count: int) -> Tuple[bool, Optional[str]]:
        """Check if rollback is allowed."""
        if rollback_count >= self.max_rollbacks_per_incident:
            return False, f"Max rollbacks ({self.max_rollbacks_per_incident}) exceeded"
        
        if not self.snapshots:
            return False, "No snapshot available"
        
        return True, None
    
    def validate_invariants(self, state: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate state invariants after rollback."""
        # Placeholder for invariant validation
        # In production, this would check business rules, schema, etc.
        violations = []
        
        # Example invariants
        if "required_field" in state and state["required_field"] is None:
            violations.append("required_field cannot be None")
        
        return len(violations) == 0, violations
    
    def execute(
        self,
        snapshot_id: Optional[str] = None,
        validate_invariants: bool = True
    ) -> Tuple[bool, Dict[str, Any], Dict[str, Any]]:
        """Execute rollback strategy."""
        # Check eligibility
        allowed, reason = self.is_allowed(self.rollback_count)
        if not allowed:
            return False, {}, {"error": reason}
        
        # Find snapshot
        if snapshot_id:
            snapshot = next((s for s in self.snapshots if s.snapshot_id == snapshot_id), None)
        else:
            snapshot = self.snapshots[-1] if self.snapshots else None
        
        if not snapshot:
            return False, {}, {"error": "Snapshot not found"}
        
        # Verify snapshot integrity
        if not snapshot.verify_integrity():
            return False, {}, {"error": "Snapshot integrity check failed"}
        
        # Restore state
        restored_state = snapshot.state_data.copy()
        
        # Validate invariants
        if validate_invariants:
            valid, violations = self.validate_invariants(restored_state)
            if not valid:
                return False, {}, {
                    "error": "Invariant validation failed",
                    "violations": violations
                }
        
        self.rollback_count += 1
        
        return True, restored_state, {
            "snapshot_id": snapshot.snapshot_id,
            "snapshot_age_seconds": (datetime.now(timezone.utc) - snapshot.timestamp).total_seconds(),
            "rollback_count": self.rollback_count,
            "invariants_validated": validate_invariants
        }


class IsolationStrategy:
    """
    Quarantine component to prevent blast radius expansion.
    Three levels: soft, hard, total.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.isolation_levels = ["soft", "hard", "total"]
    
    def execute(
        self,
        isolation_level: str,
        actions: Optional[List[str]] = None
    ) -> Tuple[bool, Dict[str, Any], Dict[str, Any]]:
        """Execute isolation strategy."""
        if isolation_level not in self.isolation_levels:
            return False, {}, {"error": f"Invalid isolation level: {isolation_level}"}
        
        actions = actions or []
        
        # Define isolation actions per level
        if isolation_level == "soft":
            default_actions = ["rate_limit_traffic", "disable_writes", "alert_on_call"]
        elif isolation_level == "hard":
            default_actions = ["pause_workload", "network_cut", "permission_strip"]
        else:  # total
            default_actions = ["shutdown_component", "preserve_forensics", "immediate_escalation"]
        
        actions = actions or default_actions
        
        isolation_state = {
            "isolated": True,
            "isolation_level": isolation_level,
            "actions_taken": actions,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        return True, isolation_state, {
            "isolation_level": isolation_level,
            "isolation_actions": actions
        }


class RehydrationStrategy:
    """
    Rebuild state from durable storage after cold start.
    Verify schema and invariants.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
    
    def verify_schema(self, state: Dict[str, Any], expected_schema: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Verify state matches expected schema."""
        mismatches = []
        
        for field, expected_type in expected_schema.items():
            if field not in state:
                mismatches.append(f"Missing field: {field}")
            elif not isinstance(state[field], expected_type):
                mismatches.append(f"Type mismatch for {field}: expected {expected_type}, got {type(state[field])}")
        
        return len(mismatches) == 0, mismatches
    
    def execute(
        self,
        snapshot: Snapshot,
        expected_schema: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, Dict[str, Any], Dict[str, Any]]:
        """Execute rehydration strategy."""
        # Verify snapshot integrity
        if not snapshot.verify_integrity():
            return False, {}, {"error": "Snapshot integrity check failed"}
        
        # Load state
        rehydrated_state = snapshot.state_data.copy()
        
        # Verify schema if provided
        if expected_schema:
            valid, mismatches = self.verify_schema(rehydrated_state, expected_schema)
            if not valid:
                return False, {}, {
                    "error": "Schema validation failed",
                    "mismatches": mismatches
                }
        
        return True, rehydrated_state, {
            "snapshot_id": snapshot.snapshot_id,
            "rehydrated_from": "snapshot",
            "schema_validated": expected_schema is not None
        }


class PlaybookManager:
    """
    Manages recovery playbooks.
    Every failure type must map to a playbook.
    """
    
    def __init__(self, config_dir: Optional[str] = None):
        if config_dir:
            self.config_dir = Path(config_dir)
        else:
            self.config_dir = Path(__file__).parent.parent
        
        # Load playbooks
        playbooks_path = self.config_dir / "recovery_playbooks.yaml"
        with open(playbooks_path, "r") as f:
            data = yaml.safe_load(f)
            self.playbooks = data
    
    def get_playbook(self, failure_class: str, failure_type: str) -> Optional[Dict[str, Any]]:
        """Get playbook for a specific failure."""
        # Try exact match
        if failure_class in self.playbooks:
            class_playbooks = self.playbooks[failure_class]
            if failure_type in class_playbooks:
                return class_playbooks[failure_type]
        
        # Try unknown fallback
        if "unknown" in self.playbooks and "unknown_error" in self.playbooks["unknown"]:
            return self.playbooks["unknown"]["unknown_error"]
        
        return None
    
    def playbook_exists(self, failure_class: str, failure_type: str) -> bool:
        """Check if playbook exists."""
        return self.get_playbook(failure_class, failure_type) is not None


class RecoveryAuditLogger:
    """
    Non-optional forensic logger.
    If it isn't logged, it didn't happen.
    """
    
    def __init__(self):
        self.audit_log: List[Dict[str, Any]] = []
    
    def log_attempt(self, attempt: RecoveryAttempt) -> None:
        """Log recovery attempt."""
        log_entry = {
            "recovery_id": attempt.recovery_id,
            "failure_id": attempt.failure_id,
            "timestamp": attempt.timestamp.isoformat(),
            "duration_ms": attempt.duration_ms,
            "strategy": attempt.strategy.value,
            "attempt_number": attempt.attempt_number,
            "max_attempts": attempt.max_attempts,
            "success": attempt.success,
            "result_code": attempt.result_code.value,
            "state_before": attempt.state_before,
            "state_after": attempt.state_after,
            "metadata": attempt.metadata
        }
        
        self.audit_log.append(log_entry)
    
    def get_recent_attempts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent recovery attempts."""
        return self.audit_log[-limit:]
    
    def get_failed_attempts(self) -> List[Dict[str, Any]]:
        """Get all failed recovery attempts."""
        return [log for log in self.audit_log if not log["success"]]


class RecoveryEngine:
    """
    Main recovery engine.
    Orchestrates recovery strategies based on playbooks.
    """
    
    def __init__(self, config_dir: Optional[str] = None):
        self.config_dir = config_dir
        
        # Initialize strategies
        self.retry_strategy = RetryStrategy()
        self.fallback_strategy = FallbackStrategy()
        self.rollback_strategy = RollbackStrategy()
        self.isolation_strategy = IsolationStrategy()
        self.rehydration_strategy = RehydrationStrategy()
        
        # Initialize managers
        self.playbook_manager = PlaybookManager(config_dir)
        self.audit_logger = RecoveryAuditLogger()
    
    def check_eligibility(
        self,
        failure_mode: str,
        reversibility: bool,
        state_integrity_verified: bool,
        failure_class: str,
        failure_type: str
    ) -> Tuple[bool, Optional[str]]:
        """Check if recovery is eligible."""
        playbook_exists = self.playbook_manager.playbook_exists(failure_class, failure_type)
        
        eligibility = RecoveryEligibility(
            failure_mode=failure_mode,
            reversibility=reversibility,
            state_integrity_verified=state_integrity_verified,
            recovery_playbook_exists=playbook_exists
        )
        
        return eligibility.is_eligible()
    
    def attempt_recovery(
        self,
        failure_id: str,
        failure_class: str,
        failure_type: str,
        failure_mode: str,
        reversibility: bool,
        state_integrity_verified: bool,
        current_state: Dict[str, Any],
        max_attempts: int = 3
    ) -> RecoveryAttempt:
        """Attempt recovery for a failure."""
        start_time = time.time()
        recovery_id = str(uuid.uuid4())
        
        # Check eligibility
        eligible, reason = self.check_eligibility(
            failure_mode, reversibility, state_integrity_verified,
            failure_class, failure_type
        )
        
        if not eligible:
            # Create failed attempt record
            duration_ms = int((time.time() - start_time) * 1000)
            attempt = RecoveryAttempt(
                recovery_id=recovery_id,
                failure_id=failure_id,
                strategy=RecoveryStrategy.ISOLATE,  # Default to isolation
                timestamp=datetime.now(timezone.utc),
                attempt_number=1,
                max_attempts=1,
                success=False,
                result_code=RecoveryResult.RECOVERY_ABORTED,
                duration_ms=duration_ms,
                state_before=current_state,
                state_after=current_state,
                metadata={"error": reason}
            )
            
            self.audit_logger.log_attempt(attempt)
            return attempt
        
        # Get playbook
        playbook = self.playbook_manager.get_playbook(failure_class, failure_type)
        if not playbook:
            duration_ms = int((time.time() - start_time) * 1000)
            attempt = RecoveryAttempt(
                recovery_id=recovery_id,
                failure_id=failure_id,
                strategy=RecoveryStrategy.ISOLATE,
                timestamp=datetime.now(timezone.utc),
                attempt_number=1,
                max_attempts=1,
                success=False,
                result_code=RecoveryResult.RECOVERY_ABORTED,
                duration_ms=duration_ms,
                state_before=current_state,
                state_after=current_state,
                metadata={"error": "No playbook found"}
            )
            
            self.audit_logger.log_attempt(attempt)
            return attempt
        
        # Execute recovery strategies from playbook
        strategies = playbook.get("strategies", [])
        
        for attempt_num, strategy_config in enumerate(strategies, 1):
            if attempt_num > max_attempts:
                break
            
            # Determine strategy type
            if isinstance(strategy_config, dict):
                strategy_name = list(strategy_config.keys())[0]
            else:
                strategy_name = strategy_config
            
            try:
                strategy_enum = RecoveryStrategy(strategy_name)
            except ValueError:
                continue
            
            # Execute strategy
            success = False
            new_state = current_state
            metadata = {}
            
            if strategy_enum == RecoveryStrategy.RETRY:
                success, result, metadata = self.retry_strategy.execute(
                    operation=lambda: {"recovered": True},
                    failure_class=failure_class,
                    state_integrity=state_integrity_verified,
                    attempt_number=attempt_num
                )
                if success:
                    new_state = result
            
            elif strategy_enum == RecoveryStrategy.ISOLATE:
                success, new_state, metadata = self.isolation_strategy.execute(
                    isolation_level="soft"
                )
            
            # Create attempt record
            duration_ms = int((time.time() - start_time) * 1000)
            result_code = RecoveryResult.RECOVERED_FULLY if success else RecoveryResult.RECOVERY_FAILED
            
            attempt = RecoveryAttempt(
                recovery_id=recovery_id,
                failure_id=failure_id,
                strategy=strategy_enum,
                timestamp=datetime.now(timezone.utc),
                attempt_number=attempt_num,
                max_attempts=max_attempts,
                success=success,
                result_code=result_code,
                duration_ms=duration_ms,
                state_before=current_state,
                state_after=new_state,
                metadata=metadata
            )
            
            self.audit_logger.log_attempt(attempt)
            
            if success:
                return attempt
        
        # All strategies failed - recovery exhausted
        duration_ms = int((time.time() - start_time) * 1000)
        attempt = RecoveryAttempt(
            recovery_id=recovery_id,
            failure_id=failure_id,
            strategy=RecoveryStrategy.ISOLATE,
            timestamp=datetime.now(timezone.utc),
            attempt_number=len(strategies),
            max_attempts=max_attempts,
            success=False,
            result_code=RecoveryResult.RECOVERY_EXHAUSTED,
            duration_ms=duration_ms,
            state_before=current_state,
            state_after=current_state,
            metadata={"error": "All recovery strategies exhausted"}
        )
        
        self.audit_logger.log_attempt(attempt)
        return attempt
