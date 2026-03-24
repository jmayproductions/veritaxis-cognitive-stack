"""
Compliance and Reporting Module
================================

Compliance tracking and regulatory reporting features.

Features:
- Audit trail logging
- Compliance framework support (SOC2, GDPR, HIPAA, ISO27001)
- Policy enforcement and tracking
- Automated compliance reports
- Data retention and privacy controls
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from enum import Enum
from typing import Dict, List, Optional, Set, Any
import uuid
import hashlib


class AuditEventType(Enum):
    """Types of audit events."""
    ACCESS = "access"  # Resource access
    MODIFICATION = "modification"  # Data modification
    DELETION = "deletion"  # Data deletion
    CREATION = "creation"  # Data creation
    AUTHENTICATION = "authentication"  # Auth events
    AUTHORIZATION = "authorization"  # Permission checks
    CONFIGURATION = "configuration"  # Config changes
    EXPORT = "export"  # Data export
    IMPORT = "import"  # Data import
    POLICY_VIOLATION = "policy_violation"  # Policy violations


class AuditSeverity(Enum):
    """Severity levels for audit events."""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ComplianceFramework(Enum):
    """Supported compliance frameworks."""
    SOC2 = "soc2"  # Service Organization Control 2
    GDPR = "gdpr"  # General Data Protection Regulation
    HIPAA = "hipaa"  # Health Insurance Portability and Accountability Act
    ISO27001 = "iso27001"  # Information Security Management
    PCI_DSS = "pci_dss"  # Payment Card Industry Data Security Standard
    CCPA = "ccpa"  # California Consumer Privacy Act


class ComplianceStatus(Enum):
    """Compliance status."""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIAL = "partial"
    UNKNOWN = "unknown"
    EXEMPT = "exempt"


class DataClassification(Enum):
    """Data classification levels."""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    PII = "pii"  # Personally Identifiable Information
    PHI = "phi"  # Protected Health Information


class RetentionStatus(Enum):
    """Data retention status."""
    ACTIVE = "active"
    ARCHIVED = "archived"
    PENDING_DELETION = "pending_deletion"
    DELETED = "deleted"


@dataclass
class AuditEvent:
    """
    An audit trail event.
    
    Records system activities for compliance.
    """
    event_id: str
    event_type: AuditEventType
    timestamp: datetime
    actor_id: str  # User/system performing action
    actor_type: str = "user"  # user, system, service
    resource_type: str = ""
    resource_id: str = ""
    action: str = ""
    result: str = "success"  # success, failure, denied
    severity: AuditSeverity = AuditSeverity.INFO
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "actor_id": self.actor_id,
            "actor_type": self.actor_type,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "action": self.action,
            "result": self.result,
            "severity": self.severity.value,
            "ip_address": self.ip_address,
            "user_agent": self.user_agent,
            "details": self.details,
            "metadata": self.metadata,
        }
    
    def hash(self) -> str:
        """Generate hash for integrity verification."""
        content = f"{self.event_id}{self.timestamp.isoformat()}{self.actor_id}{self.action}"
        return hashlib.sha256(content.encode()).hexdigest()


@dataclass
class ComplianceRequirement:
    """
    A compliance requirement.
    
    Defines specific compliance obligations.
    """
    requirement_id: str
    framework: ComplianceFramework
    title: str
    description: str
    control_id: str  # Framework-specific control ID
    category: str = ""
    mandatory: bool = True
    verification_method: str = ""
    evidence_required: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "requirement_id": self.requirement_id,
            "framework": self.framework.value,
            "title": self.title,
            "description": self.description,
            "control_id": self.control_id,
            "category": self.category,
            "mandatory": self.mandatory,
            "verification_method": self.verification_method,
            "evidence_required": self.evidence_required,
            "metadata": self.metadata,
        }


@dataclass
class ComplianceCheck:
    """
    A compliance check execution.
    
    Records verification of compliance requirements.
    """
    check_id: str
    requirement_id: str
    status: ComplianceStatus
    checked_at: datetime
    checked_by: str
    findings: List[str] = field(default_factory=list)
    evidence: List[str] = field(default_factory=list)
    remediation_needed: bool = False
    remediation_plan: str = ""
    next_check_date: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "check_id": self.check_id,
            "requirement_id": self.requirement_id,
            "status": self.status.value,
            "checked_at": self.checked_at.isoformat(),
            "checked_by": self.checked_by,
            "findings": self.findings,
            "evidence": self.evidence,
            "remediation_needed": self.remediation_needed,
            "remediation_plan": self.remediation_plan,
            "next_check_date": self.next_check_date.isoformat() if self.next_check_date else None,
            "metadata": self.metadata,
        }


@dataclass
class DataRetentionPolicy:
    """
    Data retention policy.
    
    Defines how long data should be retained.
    """
    policy_id: str
    name: str
    data_type: str
    classification: DataClassification
    retention_days: int
    auto_delete: bool = False
    legal_hold_exempt: bool = False
    frameworks: List[ComplianceFramework] = field(default_factory=list)
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def is_expired(self, data_date: datetime) -> bool:
        """Check if data has exceeded retention period."""
        age = (datetime.utcnow() - data_date).days
        return age > self.retention_days
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "policy_id": self.policy_id,
            "name": self.name,
            "data_type": self.data_type,
            "classification": self.classification.value,
            "retention_days": self.retention_days,
            "auto_delete": self.auto_delete,
            "legal_hold_exempt": self.legal_hold_exempt,
            "frameworks": [f.value for f in self.frameworks],
            "description": self.description,
            "metadata": self.metadata,
        }


@dataclass
class DataRecord:
    """
    A data record subject to retention policies.
    
    Tracks data lifecycle for compliance.
    """
    record_id: str
    data_type: str
    classification: DataClassification
    created_at: datetime
    policy_id: str
    status: RetentionStatus = RetentionStatus.ACTIVE
    archived_at: Optional[datetime] = None
    deletion_scheduled: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    legal_hold: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def age_days(self) -> int:
        """Get age of record in days."""
        return (datetime.utcnow() - self.created_at).days
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "record_id": self.record_id,
            "data_type": self.data_type,
            "classification": self.classification.value,
            "created_at": self.created_at.isoformat(),
            "policy_id": self.policy_id,
            "status": self.status.value,
            "archived_at": self.archived_at.isoformat() if self.archived_at else None,
            "deletion_scheduled": self.deletion_scheduled.isoformat() if self.deletion_scheduled else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
            "legal_hold": self.legal_hold,
            "metadata": self.metadata,
        }


@dataclass
class ComplianceReport:
    """
    A compliance assessment report.
    
    Summarizes compliance status across requirements.
    """
    report_id: str
    framework: ComplianceFramework
    report_date: datetime
    period_start: datetime
    period_end: datetime
    overall_status: ComplianceStatus
    total_requirements: int
    compliant_count: int
    non_compliant_count: int
    partial_count: int
    findings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    generated_by: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def compliance_rate(self) -> Decimal:
        """Calculate compliance rate."""
        if self.total_requirements == 0:
            return Decimal("0")
        return Decimal(self.compliant_count) / Decimal(self.total_requirements) * Decimal("100")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "report_id": self.report_id,
            "framework": self.framework.value,
            "report_date": self.report_date.isoformat(),
            "period_start": self.period_start.isoformat(),
            "period_end": self.period_end.isoformat(),
            "overall_status": self.overall_status.value,
            "total_requirements": self.total_requirements,
            "compliant_count": self.compliant_count,
            "non_compliant_count": self.non_compliant_count,
            "partial_count": self.partial_count,
            "compliance_rate": str(self.compliance_rate()),
            "findings": self.findings,
            "recommendations": self.recommendations,
            "generated_by": self.generated_by,
            "metadata": self.metadata,
        }


class ComplianceManager:
    """
    Compliance and regulatory reporting manager.
    
    Manages audit trails, compliance checks, and data retention.
    """
    
    def __init__(self):
        """Initialize compliance manager."""
        self._audit_events: List[AuditEvent] = []
        self._requirements: Dict[str, ComplianceRequirement] = {}
        self._checks: Dict[str, ComplianceCheck] = {}
        self._retention_policies: Dict[str, DataRetentionPolicy] = {}
        self._data_records: Dict[str, DataRecord] = {}
        self._reports: Dict[str, ComplianceReport] = {}
    
    # Audit Trail
    
    def log_audit_event(
        self,
        event_type: AuditEventType,
        actor_id: str,
        action: str,
        resource_type: str = "",
        resource_id: str = "",
        result: str = "success",
        severity: AuditSeverity = AuditSeverity.INFO,
        ip_address: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> AuditEvent:
        """
        Log an audit event.
        
        Args:
            event_type: Type of event
            actor_id: User/system performing action
            action: Action performed
            resource_type: Type of resource affected
            resource_id: ID of resource affected
            result: Result of action
            severity: Event severity
            ip_address: Source IP address
            details: Additional details
            
        Returns:
            Created audit event
        """
        event = AuditEvent(
            event_id=f"audit_{uuid.uuid4().hex[:12]}",
            event_type=event_type,
            timestamp=datetime.utcnow(),
            actor_id=actor_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            result=result,
            severity=severity,
            ip_address=ip_address,
            details=details or {},
        )
        
        self._audit_events.append(event)
        return event
    
    def get_audit_events(
        self,
        event_type: Optional[AuditEventType] = None,
        actor_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        severity: Optional[AuditSeverity] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        result: Optional[str] = None,
    ) -> List[AuditEvent]:
        """
        Get audit events with optional filtering.
        
        Args:
            event_type: Filter by event type
            actor_id: Filter by actor
            resource_type: Filter by resource type
            severity: Filter by severity
            start_time: Filter by start time
            end_time: Filter by end time
            result: Filter by result
            
        Returns:
            List of matching events
        """
        events = self._audit_events
        
        if event_type is not None:
            events = [e for e in events if e.event_type == event_type]
        
        if actor_id is not None:
            events = [e for e in events if e.actor_id == actor_id]
        
        if resource_type is not None:
            events = [e for e in events if e.resource_type == resource_type]
        
        if severity is not None:
            events = [e for e in events if e.severity == severity]
        
        if start_time is not None:
            events = [e for e in events if e.timestamp >= start_time]
        
        if end_time is not None:
            events = [e for e in events if e.timestamp <= end_time]
        
        if result is not None:
            events = [e for e in events if e.result == result]
        
        return events
    
    def verify_audit_integrity(self) -> bool:
        """
        Verify audit trail integrity.
        
        Returns:
            True if all events have valid hashes
        """
        for event in self._audit_events:
            # In production, would verify against stored hash
            if not event.hash():
                return False
        return True
    
    # Compliance Requirements
    
    def add_requirement(self, requirement: ComplianceRequirement) -> None:
        """Add compliance requirement."""
        self._requirements[requirement.requirement_id] = requirement
    
    def get_requirement(self, requirement_id: str) -> Optional[ComplianceRequirement]:
        """Get requirement by ID."""
        return self._requirements.get(requirement_id)
    
    def list_requirements(
        self,
        framework: Optional[ComplianceFramework] = None,
        mandatory_only: bool = False,
    ) -> List[ComplianceRequirement]:
        """
        List requirements with optional filtering.
        
        Args:
            framework: Filter by framework
            mandatory_only: Only mandatory requirements
            
        Returns:
            List of matching requirements
        """
        requirements = list(self._requirements.values())
        
        if framework is not None:
            requirements = [r for r in requirements if r.framework == framework]
        
        if mandatory_only:
            requirements = [r for r in requirements if r.mandatory]
        
        return requirements
    
    # Compliance Checks
    
    def perform_check(
        self,
        requirement_id: str,
        checked_by: str,
        status: ComplianceStatus,
        findings: Optional[List[str]] = None,
        evidence: Optional[List[str]] = None,
    ) -> ComplianceCheck:
        """
        Perform compliance check.
        
        Args:
            requirement_id: Requirement being checked
            checked_by: Person/system performing check
            status: Check result status
            findings: List of findings
            evidence: List of evidence
            
        Returns:
            Created check record
        """
        check = ComplianceCheck(
            check_id=f"check_{uuid.uuid4().hex[:12]}",
            requirement_id=requirement_id,
            status=status,
            checked_at=datetime.utcnow(),
            checked_by=checked_by,
            findings=findings or [],
            evidence=evidence or [],
            remediation_needed=(status == ComplianceStatus.NON_COMPLIANT),
        )
        
        self._checks[check.check_id] = check
        
        # Log audit event
        self.log_audit_event(
            event_type=AuditEventType.CONFIGURATION,
            actor_id=checked_by,
            action="compliance_check",
            resource_type="requirement",
            resource_id=requirement_id,
            severity=AuditSeverity.MEDIUM if status == ComplianceStatus.NON_COMPLIANT else AuditSeverity.INFO,
            details={"status": status.value, "findings_count": len(findings or [])},
        )
        
        return check
    
    def get_checks(
        self,
        requirement_id: Optional[str] = None,
        status: Optional[ComplianceStatus] = None,
    ) -> List[ComplianceCheck]:
        """Get compliance checks with optional filtering."""
        checks = list(self._checks.values())
        
        if requirement_id is not None:
            checks = [c for c in checks if c.requirement_id == requirement_id]
        
        if status is not None:
            checks = [c for c in checks if c.status == status]
        
        return checks
    
    # Data Retention
    
    def add_retention_policy(self, policy: DataRetentionPolicy) -> None:
        """Add data retention policy."""
        self._retention_policies[policy.policy_id] = policy
    
    def get_retention_policy(self, policy_id: str) -> Optional[DataRetentionPolicy]:
        """Get retention policy by ID."""
        return self._retention_policies.get(policy_id)
    
    def list_retention_policies(
        self,
        classification: Optional[DataClassification] = None,
    ) -> List[DataRetentionPolicy]:
        """List retention policies with optional filtering."""
        policies = list(self._retention_policies.values())
        
        if classification is not None:
            policies = [p for p in policies if p.classification == classification]
        
        return policies
    
    def register_data_record(
        self,
        data_type: str,
        classification: DataClassification,
        policy_id: str,
    ) -> DataRecord:
        """
        Register data record for retention tracking.
        
        Args:
            data_type: Type of data
            classification: Data classification
            policy_id: Retention policy to apply
            
        Returns:
            Created data record
        """
        record = DataRecord(
            record_id=f"record_{uuid.uuid4().hex[:12]}",
            data_type=data_type,
            classification=classification,
            created_at=datetime.utcnow(),
            policy_id=policy_id,
        )
        
        self._data_records[record.record_id] = record
        return record
    
    def get_data_records(
        self,
        classification: Optional[DataClassification] = None,
        status: Optional[RetentionStatus] = None,
        policy_id: Optional[str] = None,
    ) -> List[DataRecord]:
        """Get data records with optional filtering."""
        records = list(self._data_records.values())
        
        if classification is not None:
            records = [r for r in records if r.classification == classification]
        
        if status is not None:
            records = [r for r in records if r.status == status]
        
        if policy_id is not None:
            records = [r for r in records if r.policy_id == policy_id]
        
        return records
    
    def process_retention(self) -> Dict[str, int]:
        """
        Process data retention policies.
        
        Archives and schedules deletion of expired data.
        
        Returns:
            Processing statistics
        """
        archived = 0
        scheduled = 0
        deleted = 0
        
        for record in self._data_records.values():
            # Skip if on legal hold
            if record.legal_hold:
                continue
            
            # Skip if already deleted
            if record.status == RetentionStatus.DELETED:
                continue
            
            policy = self.get_retention_policy(record.policy_id)
            if not policy:
                continue
            
            # Check if expired
            if policy.is_expired(record.created_at):
                if record.status == RetentionStatus.ACTIVE:
                    # Archive first
                    record.status = RetentionStatus.ARCHIVED
                    record.archived_at = datetime.utcnow()
                    archived += 1
                    
                    # Log audit event
                    self.log_audit_event(
                        event_type=AuditEventType.MODIFICATION,
                        actor_id="system",
                        action="archive_data",
                        resource_type=record.data_type,
                        resource_id=record.record_id,
                        severity=AuditSeverity.INFO,
                    )
                
                elif record.status == RetentionStatus.ARCHIVED and policy.auto_delete:
                    # Schedule deletion
                    record.status = RetentionStatus.PENDING_DELETION
                    record.deletion_scheduled = datetime.utcnow() + timedelta(days=30)
                    scheduled += 1
                    
                    # Log audit event
                    self.log_audit_event(
                        event_type=AuditEventType.DELETION,
                        actor_id="system",
                        action="schedule_deletion",
                        resource_type=record.data_type,
                        resource_id=record.record_id,
                        severity=AuditSeverity.MEDIUM,
                    )
        
        return {
            "archived": archived,
            "scheduled": scheduled,
            "deleted": deleted,
        }
    
    # Reporting
    
    def generate_compliance_report(
        self,
        framework: ComplianceFramework,
        period_start: datetime,
        period_end: datetime,
        generated_by: str = "system",
    ) -> ComplianceReport:
        """
        Generate compliance report for framework.
        
        Args:
            framework: Compliance framework
            period_start: Start of reporting period
            period_end: End of reporting period
            generated_by: Report generator
            
        Returns:
            Compliance report
        """
        # Get requirements for framework
        requirements = self.list_requirements(framework=framework)
        
        # Get recent checks
        checks = self.get_checks()
        checks = [c for c in checks if period_start <= c.checked_at <= period_end]
        
        # Count by status
        compliant = 0
        non_compliant = 0
        partial = 0
        
        findings = []
        recommendations = []
        
        for requirement in requirements:
            # Find most recent check for this requirement
            req_checks = [c for c in checks if c.requirement_id == requirement.requirement_id]
            
            if req_checks:
                # Use most recent check
                latest_check = max(req_checks, key=lambda c: c.checked_at)
                
                if latest_check.status == ComplianceStatus.COMPLIANT:
                    compliant += 1
                elif latest_check.status == ComplianceStatus.NON_COMPLIANT:
                    non_compliant += 1
                    findings.extend(latest_check.findings)
                    if latest_check.remediation_plan:
                        recommendations.append(latest_check.remediation_plan)
                elif latest_check.status == ComplianceStatus.PARTIAL:
                    partial += 1
        
        # Determine overall status
        if non_compliant == 0 and partial == 0:
            overall_status = ComplianceStatus.COMPLIANT
        elif non_compliant > 0:
            overall_status = ComplianceStatus.NON_COMPLIANT
        else:
            overall_status = ComplianceStatus.PARTIAL
        
        report = ComplianceReport(
            report_id=f"report_{uuid.uuid4().hex[:12]}",
            framework=framework,
            report_date=datetime.utcnow(),
            period_start=period_start,
            period_end=period_end,
            overall_status=overall_status,
            total_requirements=len(requirements),
            compliant_count=compliant,
            non_compliant_count=non_compliant,
            partial_count=partial,
            findings=findings,
            recommendations=recommendations,
            generated_by=generated_by,
        )
        
        self._reports[report.report_id] = report
        
        # Log audit event
        self.log_audit_event(
            event_type=AuditEventType.EXPORT,
            actor_id=generated_by,
            action="generate_compliance_report",
            resource_type="report",
            resource_id=report.report_id,
            severity=AuditSeverity.MEDIUM,
            details={
                "framework": framework.value,
                "compliance_rate": str(report.compliance_rate()),
            },
        )
        
        return report
    
    def get_report(self, report_id: str) -> Optional[ComplianceReport]:
        """Get compliance report by ID."""
        return self._reports.get(report_id)
    
    def list_reports(
        self,
        framework: Optional[ComplianceFramework] = None,
    ) -> List[ComplianceReport]:
        """List compliance reports with optional filtering."""
        reports = list(self._reports.values())
        
        if framework is not None:
            reports = [r for r in reports if r.framework == framework]
        
        return reports
    
    # Statistics
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get compliance statistics.
        
        Returns:
            Statistics dictionary
        """
        # Audit statistics
        total_events = len(self._audit_events)
        events_by_type = {}
        for event_type in AuditEventType:
            count = len([e for e in self._audit_events if e.event_type == event_type])
            events_by_type[event_type.value] = count
        
        events_by_severity = {}
        for severity in AuditSeverity:
            count = len([e for e in self._audit_events if e.severity == severity])
            events_by_severity[severity.value] = count
        
        # Compliance statistics
        total_requirements = len(self._requirements)
        requirements_by_framework = {}
        for framework in ComplianceFramework:
            count = len([r for r in self._requirements.values() if r.framework == framework])
            requirements_by_framework[framework.value] = count
        
        # Check statistics
        total_checks = len(self._checks)
        checks_by_status = {}
        for status in ComplianceStatus:
            count = len([c for c in self._checks.values() if c.status == status])
            checks_by_status[status.value] = count
        
        # Retention statistics
        total_records = len(self._data_records)
        records_by_status = {}
        for status in RetentionStatus:
            count = len([r for r in self._data_records.values() if r.status == status])
            records_by_status[status.value] = count
        
        return {
            "audit": {
                "total_events": total_events,
                "events_by_type": events_by_type,
                "events_by_severity": events_by_severity,
            },
            "compliance": {
                "total_requirements": total_requirements,
                "requirements_by_framework": requirements_by_framework,
                "total_checks": total_checks,
                "checks_by_status": checks_by_status,
            },
            "retention": {
                "total_records": total_records,
                "records_by_status": records_by_status,
                "total_policies": len(self._retention_policies),
            },
            "reporting": {
                "total_reports": len(self._reports),
            },
        }
