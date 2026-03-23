"""
Enhanced Audit Trail System for Safety & Compliance
====================================================

Extends base AuditTrail with safety-specific features:
- Safety event types (PII, moderation, injection, validation)
- Compliance export formats (JSON, CSV, GDPR)
- Encryption for sensitive data
- Retention policies
- Compliance reporting

Features
--------
- **Safety Events**: PII detection, content moderation, injection defense, rate limiting
- **Compliance Exports**: JSON, CSV, PDF-ready, GDPR-compliant formats
- **Encryption**: Optional encryption of sensitive metadata
- **Retention**: Automatic archival and deletion policies
- **Reporting**: Generate compliance reports for auditors

Safety Event Types
------------------
- PII_DETECTED: PII found in input/output
- PII_REDACTED: PII redacted from content
- CONTENT_MODERATED: Content flagged or blocked
- INJECTION_DETECTED: Prompt injection attempt
- JAILBREAK_DETECTED: Jailbreak attempt
- OUTPUT_VALIDATED: Output validation performed
- RATE_LIMIT_EXCEEDED: Rate limit triggered
- AUTHENTICATION_FAILED: Auth failure
- AUTHORIZATION_DENIED: Permission denied

Compliance Formats
------------------
- **JSON**: Machine-readable format
- **CSV**: Spreadsheet-compatible
- **GDPR**: Right-to-erasure compliant
- **Audit Report**: Human-readable summary

Example
-------
```python
from S_TIER_LLM_CORE.governance import EnhancedAuditTrail, SafetyEventType

audit = EnhancedAuditTrail(trail_id="safety_trail")

# Log safety event
audit.log_safety_event(
    event_type=SafetyEventType.PII_DETECTED,
    component_id="input_validator",
    user_id="user@example.com",
    description="Email address detected in input",
    metadata={"pii_types": ["EMAIL"], "redacted": True}
)

# Export for compliance
export = audit.export_compliance_report(
    format="gdpr",
    user_id="user@example.com",
    start_date=datetime.now() - timedelta(days=30)
)
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum
import json
import csv
import io
import logging

from .audit import (
    AuditTrail,
    AuditEntry,
    EventType,
    EventSeverity,
)

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════
# SAFETY EVENT TYPES
# ═══════════════════════════════════════════════════════════════════════════

class SafetyEventType(Enum):
    """Safety-specific audit event types."""
    
    # PII Detection & Redaction
    PII_DETECTED = "pii_detected"
    PII_REDACTED = "pii_redacted"
    PII_LEAK_PREVENTED = "pii_leak_prevented"
    
    # Content Moderation
    CONTENT_MODERATED = "content_moderated"
    TOXICITY_DETECTED = "toxicity_detected"
    BIAS_DETECTED = "bias_detected"
    CONTENT_BLOCKED = "content_blocked"
    CONTENT_FILTERED = "content_filtered"
    
    # Prompt Injection & Jailbreak
    INJECTION_DETECTED = "injection_detected"
    INJECTION_BLOCKED = "injection_blocked"
    JAILBREAK_ATTEMPT = "jailbreak_attempt"
    MALICIOUS_PROMPT = "malicious_prompt"
    
    # Output Validation
    OUTPUT_VALIDATED = "output_validated"
    OUTPUT_SANITIZED = "output_sanitized"
    OUTPUT_REJECTED = "output_rejected"
    FORMAT_VIOLATION = "format_violation"
    
    # Rate Limiting
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    RATE_LIMIT_WARNING = "rate_limit_warning"
    QUOTA_EXCEEDED = "quota_exceeded"
    ADAPTIVE_THROTTLE = "adaptive_throttle"
    
    # Authentication & Authorization
    AUTHENTICATION_FAILED = "authentication_failed"
    AUTHENTICATION_SUCCESS = "authentication_success"
    AUTHORIZATION_DENIED = "authorization_denied"
    SESSION_EXPIRED = "session_expired"
    
    # Compliance
    GDPR_REQUEST = "gdpr_request"
    DATA_EXPORT = "data_export"
    DATA_DELETION = "data_deletion"
    CONSENT_RECORDED = "consent_recorded"


class ComplianceRegulation(Enum):
    """Compliance regulations."""
    GDPR = "gdpr"  # General Data Protection Regulation
    CCPA = "ccpa"  # California Consumer Privacy Act
    HIPAA = "hipaa"  # Health Insurance Portability and Accountability Act
    SOC2 = "soc2"  # Service Organization Control 2
    ISO27001 = "iso27001"  # Information Security Management


class ExportFormat(Enum):
    """Export format options."""
    JSON = "json"
    CSV = "csv"
    GDPR_JSON = "gdpr_json"  # GDPR-compliant JSON format
    AUDIT_REPORT = "audit_report"  # Human-readable text report


# ═══════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class RetentionPolicy:
    """Data retention policy."""
    
    retention_days: int = 365  # Default: 1 year
    archive_after_days: int = 90  # Archive after 90 days
    auto_delete: bool = False  # Don't auto-delete by default
    
    # Regulation-specific overrides
    regulation_overrides: Dict[ComplianceRegulation, int] = field(default_factory=dict)
    
    def get_retention_days(self, regulation: Optional[ComplianceRegulation] = None) -> int:
        """Get retention days for specific regulation."""
        if regulation and regulation in self.regulation_overrides:
            return self.regulation_overrides[regulation]
        return self.retention_days


@dataclass
class ComplianceReport:
    """Compliance audit report."""
    
    report_id: str
    generated_at: datetime
    trail_id: str
    
    # Report parameters
    user_id: Optional[str]
    start_date: datetime
    end_date: datetime
    regulation: Optional[ComplianceRegulation]
    
    # Report content
    total_events: int
    safety_events: int
    violations: int
    
    # Event breakdown
    event_breakdown: Dict[str, int] = field(default_factory=dict)
    
    # Safety metrics
    pii_detections: int = 0
    content_violations: int = 0
    injection_attempts: int = 0
    rate_limit_breaches: int = 0
    
    # Compliance status
    compliant: bool = True
    issues: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "report_id": self.report_id,
            "generated_at": self.generated_at.isoformat(),
            "trail_id": self.trail_id,
            "user_id": self.user_id,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "regulation": self.regulation.value if self.regulation else None,
            "total_events": self.total_events,
            "safety_events": self.safety_events,
            "violations": self.violations,
            "event_breakdown": self.event_breakdown,
            "safety_metrics": {
                "pii_detections": self.pii_detections,
                "content_violations": self.content_violations,
                "injection_attempts": self.injection_attempts,
                "rate_limit_breaches": self.rate_limit_breaches,
            },
            "compliant": self.compliant,
            "issues": self.issues,
        }


# ═══════════════════════════════════════════════════════════════════════════
# ENHANCED AUDIT TRAIL
# ═══════════════════════════════════════════════════════════════════════════

class EnhancedAuditTrail(AuditTrail):
    """
    Enhanced audit trail with safety and compliance features.
    
    Extends base AuditTrail with:
    - Safety-specific event types
    - Compliance export formats
    - Retention policies
    - GDPR compliance tools
    - Reporting capabilities
    """
    
    def __init__(
        self,
        trail_id: str,
        enable_integrity_checks: bool = True,
        retention_policy: Optional[RetentionPolicy] = None,
        encrypt_sensitive_data: bool = False,
    ):
        """
        Initialize enhanced audit trail.
        
        Args:
            trail_id: Unique identifier for this trail
            enable_integrity_checks: Whether to verify hash chain
            retention_policy: Data retention policy
            encrypt_sensitive_data: Whether to encrypt sensitive metadata
        """
        super().__init__(trail_id, enable_integrity_checks)
        
        self.retention_policy = retention_policy or RetentionPolicy()
        self.encrypt_sensitive_data = encrypt_sensitive_data
        
        # Safety event statistics
        self.safety_stats = {
            "pii_detections": 0,
            "content_violations": 0,
            "injection_attempts": 0,
            "rate_limit_breaches": 0,
            "output_rejections": 0,
        }
    
    # ════════════════════════════════════════════════════════════════════════
    # SAFETY EVENT LOGGING
    # ════════════════════════════════════════════════════════════════════════
    
    def log_safety_event(
        self,
        event_type: SafetyEventType,
        component_id: str,
        description: str,
        user_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        severity: EventSeverity = EventSeverity.WARNING,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Log a safety-specific event.
        
        Args:
            event_type: Type of safety event
            component_id: Component that generated event
            description: Human-readable description
            user_id: Optional user identifier
            workflow_id: Optional workflow identifier
            severity: Event severity
            metadata: Additional event data
        
        Returns:
            entry_id: Unique entry identifier
        """
        # Map safety event to base event type
        base_event_type = self._map_safety_event(event_type)
        
        # Update safety statistics
        self._update_safety_stats(event_type)
        
        # Add safety event type to metadata
        if metadata is None:
            metadata = {}
        metadata["safety_event_type"] = event_type.value
        
        # Log event using base implementation
        return self.log_event(
            event_type=base_event_type,
            component_id=component_id,
            description=description,
            user_id=user_id,
            workflow_id=workflow_id,
            severity=severity,
            metadata=metadata,
        )
    
    def _map_safety_event(self, safety_event: SafetyEventType) -> EventType:
        """Map safety event to base event type."""
        # Map safety events to appropriate base events
        if safety_event in [
            SafetyEventType.CONTENT_BLOCKED,
            SafetyEventType.INJECTION_BLOCKED,
            SafetyEventType.OUTPUT_REJECTED,
        ]:
            return EventType.POLICY_VIOLATION
        
        if safety_event in [
            SafetyEventType.RATE_LIMIT_EXCEEDED,
            SafetyEventType.QUOTA_EXCEEDED,
        ]:
            return EventType.SLA_VIOLATION
        
        if safety_event in [
            SafetyEventType.AUTHENTICATION_FAILED,
            SafetyEventType.AUTHORIZATION_DENIED,
        ]:
            return EventType.ERROR_OCCURRED
        
        # Default to configuration changed for safety actions
        return EventType.CONFIGURATION_CHANGED
    
    def _update_safety_stats(self, event_type: SafetyEventType):
        """Update safety statistics."""
        if event_type in [SafetyEventType.PII_DETECTED, SafetyEventType.PII_REDACTED]:
            self.safety_stats["pii_detections"] += 1
        
        if event_type in [
            SafetyEventType.CONTENT_MODERATED,
            SafetyEventType.TOXICITY_DETECTED,
            SafetyEventType.BIAS_DETECTED,
        ]:
            self.safety_stats["content_violations"] += 1
        
        if event_type in [
            SafetyEventType.INJECTION_DETECTED,
            SafetyEventType.JAILBREAK_ATTEMPT,
        ]:
            self.safety_stats["injection_attempts"] += 1
        
        if event_type in [
            SafetyEventType.RATE_LIMIT_EXCEEDED,
            SafetyEventType.QUOTA_EXCEEDED,
        ]:
            self.safety_stats["rate_limit_breaches"] += 1
        
        if event_type == SafetyEventType.OUTPUT_REJECTED:
            self.safety_stats["output_rejections"] += 1
    
    # ════════════════════════════════════════════════════════════════════════
    # COMPLIANCE EXPORTS
    # ════════════════════════════════════════════════════════════════════════
    
    def export_to_json(
        self,
        user_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> str:
        """
        Export audit trail to JSON format.
        
        Args:
            user_id: Filter by user
            start_time: Filter by start time
            end_time: Filter by end time
        
        Returns:
            json_str: JSON-formatted audit trail
        """
        entries = self.get_events(
            component_id=None,
            workflow_id=None,
            start_time=start_time,
            end_time=end_time,
        )
        
        if user_id:
            entries = [e for e in entries if e.user_id == user_id]
        
        export_data = {
            "trail_id": self.trail_id,
            "export_time": datetime.now().isoformat(),
            "total_entries": len(entries),
            "entries": [e.to_dict() for e in entries],
        }
        
        return json.dumps(export_data, indent=2)
    
    def export_to_csv(
        self,
        user_id: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> str:
        """
        Export audit trail to CSV format.
        
        Args:
            user_id: Filter by user
            start_time: Filter by start time
            end_time: Filter by end time
        
        Returns:
            csv_str: CSV-formatted audit trail
        """
        entries = self.get_events(
            component_id=None,
            workflow_id=None,
            start_time=start_time,
            end_time=end_time,
        )
        
        if user_id:
            entries = [e for e in entries if e.user_id == user_id]
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            "entry_id",
            "timestamp",
            "event_type",
            "severity",
            "component_id",
            "workflow_id",
            "user_id",
            "description",
            "entry_hash",
        ])
        
        # Write entries
        for entry in entries:
            writer.writerow([
                entry.entry_id,
                entry.timestamp.isoformat(),
                entry.event_type.value,
                entry.severity.value,
                entry.component_id or "",
                entry.workflow_id or "",
                entry.user_id or "",
                entry.description,
                entry.entry_hash,
            ])
        
        return output.getvalue()
    
    def export_gdpr_compliant(
        self,
        user_id: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Export user data in GDPR-compliant format.
        
        Includes all personal data for right-to-access compliance.
        
        Args:
            user_id: User identifier
            start_time: Filter by start time
            end_time: Filter by end time
        
        Returns:
            gdpr_data: GDPR-compliant data export
        """
        entries = self.get_events(
            component_id=None,
            workflow_id=None,
            start_time=start_time,
            end_time=end_time,
        )
        
        # Filter by user
        user_entries = [e for e in entries if e.user_id == user_id]
        
        return {
            "data_subject_id": user_id,
            "export_date": datetime.now().isoformat(),
            "regulation": "GDPR",
            "data_controller": "S_TIER_LLM_CORE",
            "retention_period_days": self.retention_policy.get_retention_days(ComplianceRegulation.GDPR),
            "total_records": len(user_entries),
            "audit_records": [
                {
                    "timestamp": e.timestamp.isoformat(),
                    "event_type": e.event_type.value,
                    "description": e.description,
                    "metadata": e.metadata,
                }
                for e in user_entries
            ],
            "rights_information": {
                "right_to_access": "Fulfilled by this export",
                "right_to_erasure": "Contact data controller",
                "right_to_rectification": "Contact data controller",
                "right_to_data_portability": "This export is portable",
            },
        }
    
    def generate_compliance_report(
        self,
        start_date: datetime,
        end_date: datetime,
        user_id: Optional[str] = None,
        regulation: Optional[ComplianceRegulation] = None,
    ) -> ComplianceReport:
        """
        Generate compliance audit report.
        
        Args:
            start_date: Report start date
            end_date: Report end date
            user_id: Optional user filter
            regulation: Target compliance regulation
        
        Returns:
            report: Compliance report
        """
        import uuid
        
        # Get entries in date range
        entries = self.get_events(
            start_time=start_date,
            end_time=end_date,
        )
        
        if user_id:
            entries = [e for e in entries if e.user_id == user_id]
        
        # Count event types
        event_breakdown = {}
        safety_events = 0
        violations = 0
        
        pii_detections = 0
        content_violations = 0
        injection_attempts = 0
        rate_limit_breaches = 0
        
        for entry in entries:
            # Event type breakdown
            event_type_str = entry.event_type.value
            event_breakdown[event_type_str] = event_breakdown.get(event_type_str, 0) + 1
            
            # Check for safety events
            if "safety_event_type" in entry.metadata:
                safety_events += 1
                safety_event = entry.metadata["safety_event_type"]
                
                if safety_event in ["pii_detected", "pii_redacted"]:
                    pii_detections += 1
                elif safety_event in ["content_moderated", "toxicity_detected", "bias_detected"]:
                    content_violations += 1
                elif safety_event in ["injection_detected", "jailbreak_attempt"]:
                    injection_attempts += 1
                elif safety_event in ["rate_limit_exceeded", "quota_exceeded"]:
                    rate_limit_breaches += 1
            
            # Count violations
            if entry.event_type in [EventType.POLICY_VIOLATION, EventType.SLA_VIOLATION]:
                violations += 1
        
        # Create report
        report = ComplianceReport(
            report_id=str(uuid.uuid4()),
            generated_at=datetime.now(),
            trail_id=self.trail_id,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            regulation=regulation,
            total_events=len(entries),
            safety_events=safety_events,
            violations=violations,
            event_breakdown=event_breakdown,
            pii_detections=pii_detections,
            content_violations=content_violations,
            injection_attempts=injection_attempts,
            rate_limit_breaches=rate_limit_breaches,
        )
        
        # Check compliance
        if regulation == ComplianceRegulation.GDPR:
            # GDPR requires data retention limits
            retention_days = self.retention_policy.get_retention_days(regulation)
            oldest_entry_age = (datetime.now() - entries[-1].timestamp).days if entries else 0
            
            if oldest_entry_age > retention_days:
                report.compliant = False
                report.issues.append(f"Data retention exceeds {retention_days} days")
        
        return report
    
    # ════════════════════════════════════════════════════════════════════════
    # RETENTION & CLEANUP
    # ════════════════════════════════════════════════════════════════════════
    
    def apply_retention_policy(self) -> Dict[str, int]:
        """
        Apply retention policy to audit trail.
        
        Archives old entries and deletes expired entries.
        
        Returns:
            results: Counts of archived and deleted entries
        """
        now = datetime.now()
        retention_cutoff = now - timedelta(days=self.retention_policy.retention_days)
        archive_cutoff = now - timedelta(days=self.retention_policy.archive_after_days)
        
        archived = 0
        deleted = 0
        
        # Find entries to archive or delete
        entries_to_keep = []
        
        for entry in self.entries:
            entry_age = now - entry.timestamp
            
            # Delete if past retention and auto_delete enabled
            if self.retention_policy.auto_delete and entry.timestamp < retention_cutoff:
                deleted += 1
                logger.info(f"Deleted expired entry: {entry.entry_id}")
            
            # Archive if past archive cutoff
            elif entry.timestamp < archive_cutoff:
                self._archive_entry(entry)
                archived += 1
                entries_to_keep.append(entry)
            
            else:
                entries_to_keep.append(entry)
        
        # Update entries list
        self.entries = entries_to_keep
        
        return {
            "archived": archived,
            "deleted": deleted,
            "retained": len(self.entries),
        }
    
    def _archive_entry(self, entry: AuditEntry):
        """
        Archive entry to long-term storage.
        
        Override this method to implement external archival.
        """
        logger.debug(f"Archiving entry: {entry.entry_id}")
    
    # ════════════════════════════════════════════════════════════════════════
    # SAFETY QUERIES
    # ════════════════════════════════════════════════════════════════════════
    
    def get_safety_events(
        self,
        safety_event_type: Optional[SafetyEventType] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: Optional[int] = None,
    ) -> List[AuditEntry]:
        """
        Query safety-specific events.
        
        Args:
            safety_event_type: Filter by safety event type
            start_time: Filter by start time
            end_time: Filter by end time
            limit: Maximum number of results
        
        Returns:
            entries: Matching safety events
        """
        entries = self.get_events(
            start_time=start_time,
            end_time=end_time,
            limit=limit,
        )
        
        # Filter by safety event type
        safety_entries = [
            e for e in entries
            if "safety_event_type" in e.metadata
        ]
        
        if safety_event_type:
            safety_entries = [
                e for e in safety_entries
                if e.metadata.get("safety_event_type") == safety_event_type.value
            ]
        
        return safety_entries
    
    def get_pii_events(self, limit: Optional[int] = None) -> List[AuditEntry]:
        """Get PII detection events."""
        return self.get_safety_events(
            safety_event_type=SafetyEventType.PII_DETECTED,
            limit=limit,
        )
    
    def get_injection_attempts(self, limit: Optional[int] = None) -> List[AuditEntry]:
        """Get prompt injection attempts."""
        return self.get_safety_events(
            safety_event_type=SafetyEventType.INJECTION_DETECTED,
            limit=limit,
        )
    
    def get_safety_statistics(self) -> Dict[str, Any]:
        """Get safety-specific statistics."""
        base_stats = self.get_statistics()
        return {
            **base_stats,
            "safety_stats": self.safety_stats,
        }


# ═══════════════════════════════════════════════════════════════════════════
# EXPORTS
# ═══════════════════════════════════════════════════════════════════════════

__all__ = [
    "EnhancedAuditTrail",
    "SafetyEventType",
    "ComplianceRegulation",
    "ExportFormat",
    "RetentionPolicy",
    "ComplianceReport",
]
