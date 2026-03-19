"""
Failure taxonomy data model - formal classification of system failures.
Every failure has detection, response, and recovery strategies.
"""

from dataclasses import dataclass, field
from typing import Optional, Literal, List
from datetime import datetime
import json


FailureClass = Literal[
    "Input Failure",
    "Logic Failure",
    "Data Integrity Failure",
    "Dependency Failure",
    "Performance Failure",
    "Security / Abuse Failure",
    "User Harm Failure",
    "Business / Legal Failure",
    "Unknown / Emergent Failure"
]

DetectionTime = Literal["Immediate", "Delayed", "Silent"]

BlastRadius = Literal[
    "Local",
    "System-Wide",
    "External Users",
    "Legal / Reputational"
]

Severity = Literal["Low", "Medium", "High", "Critical", "Existential"]

AcceptabilityStatus = Literal["Yes", "No"]


@dataclass
class FailureTaxonomy:
    """
    Formal classification of a system failure.
    Defines detection, containment, response, and recovery.
    """
    
    # Identity
    failure_case_id: str
    originating_assumption_id: str
    failure_description: str
    
    # Classification
    failure_class: FailureClass
    trigger_signal: str
    detection_method: str
    time_to_detection: DetectionTime
    
    # Impact
    blast_radius: List[BlastRadius]
    severity: Severity
    is_acceptable: AcceptabilityStatus
    
    # Response (required)
    immediate_action: str
    degraded_mode_behavior: str
    escalation_condition: str

    # Recovery (required)
    automatic_recovery: str
    manual_recovery: str

    # Audit (required)
    logging_requirement: str
    retention_importance: str

    # Optional fields — must come last in dataclass definition
    hard_stop_condition: Optional[str] = None
    data_repair_required: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    notes: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary."""
        d = {
            "failure_case_id": self.failure_case_id,
            "originating_assumption_id": self.originating_assumption_id,
            "failure_description": self.failure_description,
            "failure_class": self.failure_class,
            "trigger_signal": self.trigger_signal,
            "detection_method": self.detection_method,
            "time_to_detection": self.time_to_detection,
            "blast_radius": self.blast_radius,
            "severity": self.severity,
            "is_acceptable": self.is_acceptable,
            "immediate_action": self.immediate_action,
            "degraded_mode_behavior": self.degraded_mode_behavior,
            "escalation_condition": self.escalation_condition,
            "hard_stop_condition": self.hard_stop_condition,
            "automatic_recovery": self.automatic_recovery,
            "manual_recovery": self.manual_recovery,
            "data_repair_required": self.data_repair_required,
            "logging_requirement": self.logging_requirement,
            "retention_importance": self.retention_importance,
            "created_at": self.created_at.isoformat(),
            "notes": self.notes
        }
        return d
    
    @classmethod
    def from_dict(cls, data: dict) -> "FailureTaxonomy":
        """Create from dictionary."""
        if isinstance(data.get("created_at"), str):
            data["created_at"] = datetime.fromisoformat(data["created_at"])
        return cls(**data)
    
    def to_yaml_like(self) -> str:
        """Export as YAML-like format."""
        lines = [
            f"Failure Case ID: {self.failure_case_id}",
            f"Originating Assumption: {self.originating_assumption_id}",
            f"Description: {self.failure_description}",
            "",
            f"Failure Class: {self.failure_class}",
            f"Trigger Signal: {self.trigger_signal}",
            f"Detection Method: {self.detection_method}",
            f"Time to Detection: {self.time_to_detection}",
            "",
            "Blast Radius:",
        ]
        
        for radius in self.blast_radius:
            lines.append(f"  - {radius}")
        
        lines.extend([
            "",
            f"Severity: {self.severity}",
            f"Is This Failure Acceptable? {self.is_acceptable}",
            "",
            "System Response:",
            f"  Immediate Action: {self.immediate_action}",
            f"  Degraded Mode: {self.degraded_mode_behavior}",
            f"  Escalation Condition: {self.escalation_condition}",
        ])
        
        if self.hard_stop_condition:
            lines.append(f"  Hard Stop: {self.hard_stop_condition}")
        
        lines.extend([
            "",
            "Recovery Strategy:",
            f"  Automatic: {self.automatic_recovery}",
            f"  Manual: {self.manual_recovery}",
            f"  Data Repair Required: {'Yes' if self.data_repair_required else 'No'}",
            "",
            "Audit / Logging:",
            f"  Requirement: {self.logging_requirement}",
            f"  Retention: {self.retention_importance}",
            ""
        ])
        
        if self.notes:
            lines.extend([
                f"Notes: {self.notes}",
                ""
            ])
        
        return "\n".join(lines)
    
    def to_incident_response(self) -> str:
        """Generate incident response runbook entry."""
        lines = [
            f"# Incident Response: {self.failure_case_id}",
            "",
            f"**Failure:** {self.failure_description}",
            f"**Severity:** {self.severity}",
            f"**Acceptable:** {self.is_acceptable}",
            "",
            "## Detection",
            f"- **Signal:** {self.trigger_signal}",
            f"- **Method:** {self.detection_method}",
            f"- **Time to Detection:** {self.time_to_detection}",
            "",
            "## Immediate Response",
            f"1. {self.immediate_action}",
            f"2. Verify blast radius: {', '.join(self.blast_radius)}",
            f"3. Escalate if: {self.escalation_condition}",
        ]
        
        if self.hard_stop_condition:
            lines.append(f"4. **HARD STOP IF:** {self.hard_stop_condition}")
        
        lines.extend([
            "",
            "## Degraded Operation",
            f"{self.degraded_mode_behavior}",
            "",
            "## Recovery",
            f"**Automatic:** {self.automatic_recovery}",
            f"**Manual:** {self.manual_recovery}",
            f"**Data Repair:** {'Required' if self.data_repair_required else 'Not required'}",
            "",
            "## Logging",
            f"{self.logging_requirement}",
            f"Retention: {self.retention_importance}",
            ""
        ])
        
        return "\n".join(lines)
    
    def is_critical(self) -> bool:
        """Check if failure is critical or existential."""
        return self.severity in ["Critical", "Existential"]
    
    def is_unacceptable(self) -> bool:
        """Check if failure is unacceptable."""
        return self.is_acceptable == "No"
    
    def is_silent(self) -> bool:
        """Check if failure is silent (worst case)."""
        return self.time_to_detection == "Silent"
    
    def requires_hard_stop(self) -> bool:
        """Check if failure requires system shutdown."""
        return bool(self.hard_stop_condition)
    
    def __str__(self) -> str:
        """CLI-friendly representation."""
        acceptable = "✅" if self.is_acceptable == "Yes" else "🚫"
        severity_emoji = {
            "Low": "🟢",
            "Medium": "🟡",
            "High": "🟠",
            "Critical": "🔴",
            "Existential": "💀"
        }.get(self.severity, "")
        
        detection_emoji = {
            "Immediate": "⚡",
            "Delayed": "⏱️",
            "Silent": "🔇"
        }.get(self.time_to_detection, "")
        
        return (
            f"{acceptable} {severity_emoji} {detection_emoji} "
            f"[{self.failure_case_id}] {self.failure_description[:50]}..."
        )
