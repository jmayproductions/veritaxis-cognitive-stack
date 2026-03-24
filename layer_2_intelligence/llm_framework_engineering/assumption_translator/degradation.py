"""
Data model for degraded mode architecture (PROMPT 4).
Defines survival postures when systems are under stress or partially broken.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class FallbackPriority(Enum):
    """Priority strategy for handling failure."""
    DEGRADE = "Degrade"  # Reduce capabilities but continue
    FREEZE = "Freeze"  # Stop accepting new work, finish existing
    ROLLBACK = "Rollback"  # Revert to last known good state
    SHUT_DOWN = "Shut Down"  # Complete halt


@dataclass
class SystemMode:
    """Operating mode definition."""
    mode_name: str
    allowed_capabilities: List[str]
    disallowed_capabilities: List[str]
    
    def to_dict(self) -> dict:
        return {
            "mode_name": self.mode_name,
            "allowed_capabilities": self.allowed_capabilities,
            "disallowed_capabilities": self.disallowed_capabilities
        }


@dataclass
class DegradedMode:
    """Degraded operating mode specification."""
    entry_condition: str
    allowed_capabilities: List[str]
    disabled_capabilities: List[str]
    user_facing_behavior: str
    data_handling_rules: str
    time_limit_minutes: Optional[int]  # None = indefinite
    
    def to_dict(self) -> dict:
        return {
            "entry_condition": self.entry_condition,
            "allowed_capabilities": self.allowed_capabilities,
            "disabled_capabilities": self.disabled_capabilities,
            "user_facing_behavior": self.user_facing_behavior,
            "data_handling_rules": self.data_handling_rules,
            "time_limit_minutes": self.time_limit_minutes
        }


@dataclass
class ExitCriteria:
    """Conditions for restoring normal operation."""
    signals_required: List[str]
    manual_approval_required: bool
    verification_steps: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return {
            "signals_required": self.signals_required,
            "manual_approval_required": self.manual_approval_required,
            "verification_steps": self.verification_steps
        }


@dataclass
class DegradationStrategy:
    """
    Complete degradation strategy for a failure case.
    
    This defines how a system transitions from healthy → degraded → recovered,
    preserving trust and data while limiting damage.
    """
    
    # Identity
    degradation_id: str  # D1, D2, etc.
    failure_case_id: str  # Links to FailureTaxonomy from PROMPT 3
    failure_class: str
    severity: str
    
    # Operating modes
    primary_mode: SystemMode
    degraded_mode: DegradedMode
    
    # Recovery
    fallback_priority: FallbackPriority
    exit_criteria: ExitCriteria
    
    # Additional context
    notes: Optional[str] = None
    prevents_cascading_to: List[str] = field(default_factory=list)  # Other failure IDs
    data_preservation_priority: str = "High"  # High/Medium/Low
    trust_preservation_priority: str = "High"  # High/Medium/Low
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "degradation_id": self.degradation_id,
            "failure_case_id": self.failure_case_id,
            "failure_class": self.failure_class,
            "severity": self.severity,
            "primary_mode": self.primary_mode.to_dict(),
            "degraded_mode": self.degraded_mode.to_dict(),
            "fallback_priority": self.fallback_priority.value,
            "exit_criteria": self.exit_criteria.to_dict(),
            "notes": self.notes,
            "prevents_cascading_to": self.prevents_cascading_to,
            "data_preservation_priority": self.data_preservation_priority,
            "trust_preservation_priority": self.trust_preservation_priority
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "DegradationStrategy":
        """Create from dictionary."""
        return cls(
            degradation_id=data["degradation_id"],
            failure_case_id=data["failure_case_id"],
            failure_class=data["failure_class"],
            severity=data["severity"],
            primary_mode=SystemMode(
                mode_name=data["primary_mode"]["mode_name"],
                allowed_capabilities=data["primary_mode"]["allowed_capabilities"],
                disallowed_capabilities=data["primary_mode"]["disallowed_capabilities"]
            ),
            degraded_mode=DegradedMode(
                entry_condition=data["degraded_mode"]["entry_condition"],
                allowed_capabilities=data["degraded_mode"]["allowed_capabilities"],
                disabled_capabilities=data["degraded_mode"]["disabled_capabilities"],
                user_facing_behavior=data["degraded_mode"]["user_facing_behavior"],
                data_handling_rules=data["degraded_mode"]["data_handling_rules"],
                time_limit_minutes=data["degraded_mode"]["time_limit_minutes"]
            ),
            fallback_priority=FallbackPriority(data["fallback_priority"]),
            exit_criteria=ExitCriteria(
                signals_required=data["exit_criteria"]["signals_required"],
                manual_approval_required=data["exit_criteria"]["manual_approval_required"],
                verification_steps=data["exit_criteria"].get("verification_steps", [])
            ),
            notes=data.get("notes"),
            prevents_cascading_to=data.get("prevents_cascading_to", []),
            data_preservation_priority=data.get("data_preservation_priority", "High"),
            trust_preservation_priority=data.get("trust_preservation_priority", "High")
        )
    
    def to_spec(self) -> str:
        """Convert to specification format."""
        spec = f"""
Failure Case ID: {self.failure_case_id}
Failure Class: {self.failure_class}
Severity: {self.severity}

Primary System Mode ({self.primary_mode.mode_name}):
- Allowed Capabilities:
"""
        for cap in self.primary_mode.allowed_capabilities:
            spec += f"  • {cap}\n"
        
        spec += "- Disallowed Capabilities:\n"
        for cap in self.primary_mode.disallowed_capabilities:
            spec += f"  • {cap}\n"
        
        spec += f"""
Degraded Mode:
- Entry Condition: {self.degraded_mode.entry_condition}
- Allowed Capabilities:
"""
        for cap in self.degraded_mode.allowed_capabilities:
            spec += f"  • {cap}\n"
        
        spec += "- Disabled Capabilities:\n"
        for cap in self.degraded_mode.disabled_capabilities:
            spec += f"  • {cap}\n"
        
        time_limit = f"{self.degraded_mode.time_limit_minutes} minutes" if self.degraded_mode.time_limit_minutes else "Indefinite"
        
        spec += f"""- User-Facing Behavior: {self.degraded_mode.user_facing_behavior}
- Data Handling Rules: {self.degraded_mode.data_handling_rules}
- Time Limit in Degraded Mode: {time_limit}

Fallback Priority: {self.fallback_priority.value}

Exit Criteria:
- Signals Required to Restore Normal Operation:
"""
        for signal in self.exit_criteria.signals_required:
            spec += f"  • {signal}\n"
        
        spec += f"- Manual Approval Required: {'Yes' if self.exit_criteria.manual_approval_required else 'No'}\n"
        
        if self.exit_criteria.verification_steps:
            spec += "- Verification Steps:\n"
            for step in self.exit_criteria.verification_steps:
                spec += f"  • {step}\n"
        
        if self.notes:
            spec += f"\nNotes: {self.notes}\n"
        
        return spec
    
    def __str__(self) -> str:
        """String representation."""
        return f"[{self.degradation_id}] {self.failure_case_id} → {self.fallback_priority.value}"
    
    def is_time_limited(self) -> bool:
        """Check if degraded mode has time limit."""
        return self.degraded_mode.time_limit_minutes is not None
    
    def requires_manual_recovery(self) -> bool:
        """Check if manual approval needed for recovery."""
        return self.exit_criteria.manual_approval_required
    
    def is_shutdown_priority(self) -> bool:
        """Check if fallback is complete shutdown."""
        return self.fallback_priority == FallbackPriority.SHUT_DOWN
    
    def preserves_data(self) -> bool:
        """Check if data preservation is high priority."""
        return self.data_preservation_priority == "High"
    
    def preserves_trust(self) -> bool:
        """Check if trust preservation is high priority."""
        return self.trust_preservation_priority == "High"
