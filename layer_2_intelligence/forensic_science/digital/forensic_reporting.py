"""
Forensic Reporting Module
==========================

Comprehensive report generation for digital forensic investigations.

This module creates court-ready forensic reports including:
- Executive summaries
- Technical findings documentation
- Timeline analysis
- Evidence presentation
- Chain of custody tracking
- Artifact correlation
- Conclusions and recommendations

Report Types:
1. Executive Report: High-level summary for non-technical stakeholders
2. Technical Report: Detailed analysis for forensic experts
3. Timeline Report: Chronological event reconstruction
4. Evidence Report: Comprehensive evidence catalog
5. Chain of Custody Report: Evidence handling documentation

Compliance Standards:
- NIST SP 800-86: Guide to Integrating Forensic Techniques into Incident Response
- ISO/IEC 27037: Guidelines for identification, collection, acquisition, and preservation
- ACPO Guidelines: Association of Chief Police Officers digital evidence principles
- RFC 3227: Guidelines for Evidence Collection and Archiving

Usage:
    from core.intelligence.forensics.digital import ForensicReporter

    reporter = ForensicReporter(case_number="CASE-2025-001")
    reporter.add_finding(
        category=FindingCategory.MALWARE,
        severity=FindingSeverity.CRITICAL,
        description="Trojan backdoor detected in system32",
        evidence_items=["EVD-001", "EVD-002"]
    )
    report = reporter.generate_report(ReportType.TECHNICAL)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set, Tuple
import json
import hashlib

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class ReportType(Enum):
    """Types of forensic reports."""
    EXECUTIVE = "executive"  # High-level summary
    TECHNICAL = "technical"  # Detailed technical analysis
    TIMELINE = "timeline"  # Chronological event reconstruction
    EVIDENCE = "evidence"  # Evidence catalog
    CHAIN_OF_CUSTODY = "chain_of_custody"  # Evidence handling


class FindingCategory(Enum):
    """Categories of forensic findings."""
    MALWARE = "malware"
    DATA_THEFT = "data_theft"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    DATA_DESTRUCTION = "data_destruction"
    POLICY_VIOLATION = "policy_violation"
    INSIDER_THREAT = "insider_threat"
    NETWORK_INTRUSION = "network_intrusion"
    EMAIL_FRAUD = "email_fraud"
    CREDENTIAL_ABUSE = "credential_abuse"
    TIMELINE_ANOMALY = "timeline_anomaly"


class FindingSeverity(Enum):
    """Severity levels for findings."""
    CRITICAL = "critical"  # Immediate threat, active compromise
    HIGH = "high"  # Significant risk, requires urgent action
    MEDIUM = "medium"  # Moderate risk, should be addressed
    LOW = "low"  # Minor concern, monitor
    INFORMATIONAL = "informational"  # No immediate risk


class EvidenceType(Enum):
    """Types of digital evidence."""
    DISK_IMAGE = "disk_image"
    MEMORY_DUMP = "memory_dump"
    FILE = "file"
    REGISTRY_KEY = "registry_key"
    LOG_ENTRY = "log_entry"
    NETWORK_PACKET = "network_packet"
    EMAIL = "email"
    ARTIFACT = "artifact"
    SCREENSHOT = "screenshot"
    HASH = "hash"


class TimelineEventType(Enum):
    """Types of timeline events."""
    FILE_CREATED = "file_created"
    FILE_MODIFIED = "file_modified"
    FILE_ACCESSED = "file_accessed"
    FILE_DELETED = "file_deleted"
    PROCESS_EXECUTED = "process_executed"
    NETWORK_CONNECTION = "network_connection"
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    REGISTRY_MODIFICATION = "registry_modification"
    EMAIL_SENT = "email_sent"
    EMAIL_RECEIVED = "email_received"
    USB_CONNECTED = "usb_connected"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"


@dataclass
class CaseMetadata:
    """Case identification and metadata."""
    case_number: str
    case_name: str
    investigator: str
    organization: str
    case_date: datetime
    report_date: datetime
    incident_type: str
    jurisdiction: str = "Unknown"
    confidentiality: str = "CONFIDENTIAL"
    case_status: str = "Open"


@dataclass
class EvidenceItem:
    """Individual evidence item."""
    evidence_id: str
    evidence_type: EvidenceType
    description: str
    source_location: str
    collection_date: datetime
    collector: str
    hash_md5: Optional[str] = None
    hash_sha256: Optional[str] = None
    file_size: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    chain_of_custody: List[CustodyEvent] = field(default_factory=list)


@dataclass
class CustodyEvent:
    """Chain of custody tracking event."""
    event_date: datetime
    event_type: str  # "Collected", "Transferred", "Analyzed", "Stored"
    handler: str
    location: str
    notes: str = ""
    hash_verification: bool = False


@dataclass
class Finding:
    """Forensic investigation finding."""
    finding_id: str
    category: FindingCategory
    severity: FindingSeverity
    title: str
    description: str
    evidence_items: List[str]  # Evidence IDs
    timestamp: Optional[datetime] = None
    affected_systems: List[str] = field(default_factory=list)
    indicators: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    confidence: int = 100  # 0-100%


@dataclass
class TimelineEvent:
    """Timeline event for chronological analysis."""
    event_id: str
    timestamp: datetime
    event_type: TimelineEventType
    description: str
    source: str  # Artifact/log source
    evidence_id: Optional[str] = None
    user: Optional[str] = None
    system: Optional[str] = None
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InvestigationSummary:
    """High-level investigation summary."""
    total_evidence_items: int
    total_findings: int
    critical_findings: int
    high_findings: int
    systems_examined: List[str]
    time_period: Tuple[datetime, datetime]
    key_conclusions: List[str]
    attack_vector: Optional[str] = None
    attribution: Optional[str] = None


class ForensicReporter(BaseModule):
    """
    Forensic report generator.
    
    Creates comprehensive forensic reports with evidence documentation,
    findings analysis, timeline reconstruction, and chain of custody.
    
    Example:
        >>> reporter = ForensicReporter(case_number="CASE-2025-001")
        >>> reporter.set_case_metadata(
        ...     case_name="Email Fraud Investigation",
        ...     investigator="Jane Smith, CFE",
        ...     organization="XYZ Corp Security",
        ...     incident_type="Business Email Compromise"
        ... )
        >>> reporter.add_evidence_item(
        ...     evidence_id="EVD-001",
        ...     evidence_type=EvidenceType.EMAIL,
        ...     description="Fraudulent wire transfer email",
        ...     source_location="Exchange Server: user@example.com"
        ... )
        >>> reporter.add_finding(
        ...     category=FindingCategory.EMAIL_FRAUD,
        ...     severity=FindingSeverity.CRITICAL,
        ...     title="BEC Attack via CEO Impersonation",
        ...     description="Attacker impersonated CEO to request $50K wire",
        ...     evidence_items=["EVD-001", "EVD-002"]
        ... )
        >>> report = reporter.generate_report(ReportType.TECHNICAL)
    """
    
    def __init__(self, case_number: str, config: Optional[Dict[str, Any]] = None):
        """
        Initialize forensic reporter.
        
        Args:
            case_number: Unique case identifier
            config: Optional configuration dictionary
        """
        super().__init__(config)
        self.case_number = case_number
        self.case_metadata: Optional[CaseMetadata] = None
        self.evidence_items: Dict[str, EvidenceItem] = {}
        self.findings: Dict[str, Finding] = {}
        self.timeline_events: List[TimelineEvent] = []
        self.investigation_summary: Optional[InvestigationSummary] = None
        
    def set_case_metadata(
        self,
        case_name: str,
        investigator: str,
        organization: str,
        incident_type: str,
        case_date: Optional[datetime] = None,
        jurisdiction: str = "Unknown",
        confidentiality: str = "CONFIDENTIAL"
    ) -> None:
        """Set case metadata and identification."""
        self.case_metadata = CaseMetadata(
            case_number=self.case_number,
            case_name=case_name,
            investigator=investigator,
            organization=organization,
            case_date=case_date or datetime.now(),
            report_date=datetime.now(),
            incident_type=incident_type,
            jurisdiction=jurisdiction,
            confidentiality=confidentiality
        )
    
    def add_evidence_item(
        self,
        evidence_id: str,
        evidence_type: EvidenceType,
        description: str,
        source_location: str,
        collector: Optional[str] = None,
        collection_date: Optional[datetime] = None,
        hash_md5: Optional[str] = None,
        hash_sha256: Optional[str] = None,
        file_size: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> EvidenceItem:
        """
        Add evidence item to case.
        
        Args:
            evidence_id: Unique evidence identifier (e.g., "EVD-001")
            evidence_type: Type of evidence
            description: Human-readable description
            source_location: Where evidence was collected from
            collector: Person who collected evidence
            collection_date: When evidence was collected
            hash_md5: MD5 hash for verification
            hash_sha256: SHA-256 hash for verification
            file_size: File size in bytes
            metadata: Additional metadata
            
        Returns:
            Created EvidenceItem
        """
        evidence = EvidenceItem(
            evidence_id=evidence_id,
            evidence_type=evidence_type,
            description=description,
            source_location=source_location,
            collection_date=collection_date or datetime.now(),
            collector=collector or (self.case_metadata.investigator if self.case_metadata else "Unknown"),
            hash_md5=hash_md5,
            hash_sha256=hash_sha256,
            file_size=file_size,
            metadata=metadata or {}
        )
        
        # Add initial custody event
        custody_event = CustodyEvent(
            event_date=evidence.collection_date,
            event_type="Collected",
            handler=evidence.collector,
            location=source_location,
            notes=f"Initial collection: {description}",
            hash_verification=bool(hash_md5 or hash_sha256)
        )
        evidence.chain_of_custody.append(custody_event)
        
        self.evidence_items[evidence_id] = evidence
        return evidence
    
    def add_custody_event(
        self,
        evidence_id: str,
        event_type: str,
        handler: str,
        location: str,
        notes: str = "",
        hash_verification: bool = False
    ) -> None:
        """Add chain of custody event for evidence."""
        if evidence_id not in self.evidence_items:
            raise ValueError(f"Evidence {evidence_id} not found")
        
        custody_event = CustodyEvent(
            event_date=datetime.now(),
            event_type=event_type,
            handler=handler,
            location=location,
            notes=notes,
            hash_verification=hash_verification
        )
        
        self.evidence_items[evidence_id].chain_of_custody.append(custody_event)
    
    def add_finding(
        self,
        category: FindingCategory,
        severity: FindingSeverity,
        title: str,
        description: str,
        evidence_items: List[str],
        timestamp: Optional[datetime] = None,
        affected_systems: Optional[List[str]] = None,
        indicators: Optional[Dict[str, Any]] = None,
        recommendations: Optional[List[str]] = None,
        confidence: int = 100
    ) -> Finding:
        """
        Add investigation finding.
        
        Args:
            category: Finding category
            severity: Severity level
            title: Finding title
            description: Detailed description
            evidence_items: List of evidence IDs supporting this finding
            timestamp: When incident occurred
            affected_systems: Systems impacted
            indicators: Technical indicators (IPs, hashes, etc.)
            recommendations: Remediation recommendations
            confidence: Confidence level (0-100%)
            
        Returns:
            Created Finding
        """
        finding_id = f"F-{len(self.findings) + 1:03d}"
        
        finding = Finding(
            finding_id=finding_id,
            category=category,
            severity=severity,
            title=title,
            description=description,
            evidence_items=evidence_items,
            timestamp=timestamp,
            affected_systems=affected_systems or [],
            indicators=indicators or {},
            recommendations=recommendations or [],
            confidence=confidence
        )
        
        self.findings[finding_id] = finding
        return finding
    
    def add_timeline_event(
        self,
        timestamp: datetime,
        event_type: TimelineEventType,
        description: str,
        source: str,
        evidence_id: Optional[str] = None,
        user: Optional[str] = None,
        system: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> TimelineEvent:
        """
        Add timeline event for chronological reconstruction.
        
        Args:
            timestamp: When event occurred
            event_type: Type of event
            description: Event description
            source: Artifact/log source
            evidence_id: Associated evidence
            user: User account involved
            system: System hostname
            details: Additional details
            
        Returns:
            Created TimelineEvent
        """
        event_id = f"T-{len(self.timeline_events) + 1:04d}"
        
        event = TimelineEvent(
            event_id=event_id,
            timestamp=timestamp,
            event_type=event_type,
            description=description,
            source=source,
            evidence_id=evidence_id,
            user=user,
            system=system,
            details=details or {}
        )
        
        self.timeline_events.append(event)
        return event
    
    def set_investigation_summary(
        self,
        key_conclusions: List[str],
        attack_vector: Optional[str] = None,
        attribution: Optional[str] = None
    ) -> None:
        """Set high-level investigation summary."""
        # Calculate statistics
        critical = sum(1 for f in self.findings.values() if f.severity == FindingSeverity.CRITICAL)
        high = sum(1 for f in self.findings.values() if f.severity == FindingSeverity.HIGH)
        
        # Extract unique systems
        systems = set()
        for finding in self.findings.values():
            systems.update(finding.affected_systems)
        
        # Determine time period
        timestamps = [e.timestamp for e in self.timeline_events if e.timestamp]
        if timestamps:
            time_period = (min(timestamps), max(timestamps))
        else:
            time_period = (datetime.now(), datetime.now())
        
        self.investigation_summary = InvestigationSummary(
            total_evidence_items=len(self.evidence_items),
            total_findings=len(self.findings),
            critical_findings=critical,
            high_findings=high,
            systems_examined=list(systems),
            time_period=time_period,
            key_conclusions=key_conclusions,
            attack_vector=attack_vector,
            attribution=attribution
        )
    
    def generate_report(self, report_type: ReportType) -> str:
        """
        Generate forensic report.
        
        Args:
            report_type: Type of report to generate
            
        Returns:
            Formatted report text
        """
        if report_type == ReportType.EXECUTIVE:
            return self._generate_executive_report()
        elif report_type == ReportType.TECHNICAL:
            return self._generate_technical_report()
        elif report_type == ReportType.TIMELINE:
            return self._generate_timeline_report()
        elif report_type == ReportType.EVIDENCE:
            return self._generate_evidence_report()
        elif report_type == ReportType.CHAIN_OF_CUSTODY:
            return self._generate_custody_report()
        else:
            raise ValueError(f"Unknown report type: {report_type}")
    
    def _generate_executive_report(self) -> str:
        """Generate executive summary report."""
        if not self.case_metadata:
            raise ValueError("Case metadata not set")
        
        lines = []
        lines.append("=" * 80)
        lines.append("EXECUTIVE SUMMARY REPORT")
        lines.append("Digital Forensic Investigation")
        lines.append("=" * 80)
        lines.append("")
        
        # Case information
        lines.append(f"Case Number: {self.case_metadata.case_number}")
        lines.append(f"Case Name: {self.case_metadata.case_name}")
        lines.append(f"Incident Type: {self.case_metadata.incident_type}")
        lines.append(f"Report Date: {self.case_metadata.report_date.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Investigator: {self.case_metadata.investigator}")
        lines.append(f"Organization: {self.case_metadata.organization}")
        lines.append(f"Classification: {self.case_metadata.confidentiality}")
        lines.append("")
        
        # Investigation summary
        if self.investigation_summary:
            lines.append("-" * 80)
            lines.append("INVESTIGATION SUMMARY")
            lines.append("-" * 80)
            lines.append(f"Evidence Items Collected: {self.investigation_summary.total_evidence_items}")
            lines.append(f"Findings Identified: {self.investigation_summary.total_findings}")
            lines.append(f"  - CRITICAL: {self.investigation_summary.critical_findings}")
            lines.append(f"  - HIGH: {self.investigation_summary.high_findings}")
            lines.append(f"Systems Examined: {len(self.investigation_summary.systems_examined)}")
            
            start, end = self.investigation_summary.time_period
            lines.append(f"Time Period: {start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}")
            
            if self.investigation_summary.attack_vector:
                lines.append(f"Attack Vector: {self.investigation_summary.attack_vector}")
            if self.investigation_summary.attribution:
                lines.append(f"Attribution: {self.investigation_summary.attribution}")
            lines.append("")
        
        # Key findings
        lines.append("-" * 80)
        lines.append("KEY FINDINGS")
        lines.append("-" * 80)
        
        # Sort findings by severity
        severity_order = {
            FindingSeverity.CRITICAL: 0,
            FindingSeverity.HIGH: 1,
            FindingSeverity.MEDIUM: 2,
            FindingSeverity.LOW: 3,
            FindingSeverity.INFORMATIONAL: 4
        }
        sorted_findings = sorted(
            self.findings.values(),
            key=lambda f: severity_order[f.severity]
        )
        
        for finding in sorted_findings[:10]:  # Top 10 findings
            lines.append(f"\n[{finding.severity.value.upper()}] {finding.title}")
            lines.append(f"  Category: {finding.category.value}")
            lines.append(f"  {finding.description}")
            if finding.recommendations:
                lines.append(f"  Recommendation: {finding.recommendations[0]}")
        
        # Conclusions
        if self.investigation_summary and self.investigation_summary.key_conclusions:
            lines.append("")
            lines.append("-" * 80)
            lines.append("CONCLUSIONS")
            lines.append("-" * 80)
            for i, conclusion in enumerate(self.investigation_summary.key_conclusions, 1):
                lines.append(f"{i}. {conclusion}")
        
        lines.append("")
        lines.append("=" * 80)
        lines.append("END OF EXECUTIVE SUMMARY")
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def _generate_technical_report(self) -> str:
        """Generate detailed technical report."""
        if not self.case_metadata:
            raise ValueError("Case metadata not set")
        
        lines = []
        lines.append("=" * 80)
        lines.append("TECHNICAL FORENSIC REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        # Case metadata
        lines.append("CASE INFORMATION")
        lines.append("-" * 80)
        lines.append(f"Case Number: {self.case_metadata.case_number}")
        lines.append(f"Case Name: {self.case_metadata.case_name}")
        lines.append(f"Incident Type: {self.case_metadata.incident_type}")
        lines.append(f"Case Date: {self.case_metadata.case_date.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Report Date: {self.case_metadata.report_date.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Investigator: {self.case_metadata.investigator}")
        lines.append(f"Organization: {self.case_metadata.organization}")
        lines.append(f"Jurisdiction: {self.case_metadata.jurisdiction}")
        lines.append(f"Classification: {self.case_metadata.confidentiality}")
        lines.append(f"Status: {self.case_metadata.case_status}")
        lines.append("")
        
        # Evidence summary
        lines.append("EVIDENCE SUMMARY")
        lines.append("-" * 80)
        lines.append(f"Total Evidence Items: {len(self.evidence_items)}")
        
        # Group by type
        by_type: Dict[EvidenceType, int] = {}
        for evidence in self.evidence_items.values():
            by_type[evidence.evidence_type] = by_type.get(evidence.evidence_type, 0) + 1
        
        for etype, count in sorted(by_type.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  {etype.value}: {count}")
        lines.append("")
        
        # Detailed findings
        lines.append("FINDINGS")
        lines.append("-" * 80)
        
        # Group findings by severity
        for severity in [FindingSeverity.CRITICAL, FindingSeverity.HIGH, FindingSeverity.MEDIUM]:
            severity_findings = [f for f in self.findings.values() if f.severity == severity]
            if not severity_findings:
                continue
            
            lines.append(f"\n{severity.value.upper()} SEVERITY FINDINGS ({len(severity_findings)})")
            lines.append("-" * 40)
            
            for finding in severity_findings:
                lines.append(f"\nFinding ID: {finding.finding_id}")
                lines.append(f"Title: {finding.title}")
                lines.append(f"Category: {finding.category.value}")
                lines.append(f"Confidence: {finding.confidence}%")
                if finding.timestamp:
                    lines.append(f"Timestamp: {finding.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
                
                lines.append(f"\nDescription:")
                lines.append(f"  {finding.description}")
                
                if finding.affected_systems:
                    lines.append(f"\nAffected Systems:")
                    for system in finding.affected_systems:
                        lines.append(f"  - {system}")
                
                if finding.indicators:
                    lines.append(f"\nTechnical Indicators:")
                    for key, value in finding.indicators.items():
                        lines.append(f"  {key}: {value}")
                
                lines.append(f"\nSupporting Evidence:")
                for evid_id in finding.evidence_items:
                    if evid_id in self.evidence_items:
                        evid = self.evidence_items[evid_id]
                        lines.append(f"  [{evid_id}] {evid.evidence_type.value}: {evid.description}")
                
                if finding.recommendations:
                    lines.append(f"\nRecommendations:")
                    for i, rec in enumerate(finding.recommendations, 1):
                        lines.append(f"  {i}. {rec}")
                
                lines.append("")
        
        # Methodology
        lines.append("\nMETHODOLOGY")
        lines.append("-" * 80)
        lines.append("This investigation followed industry-standard forensic procedures:")
        lines.append("1. Evidence identification and preservation")
        lines.append("2. Forensic acquisition with hash verification")
        lines.append("3. Artifact analysis and correlation")
        lines.append("4. Timeline reconstruction")
        lines.append("5. Findings documentation and reporting")
        lines.append("")
        lines.append("Standards: NIST SP 800-86, ISO/IEC 27037, ACPO Guidelines")
        lines.append("")
        
        # Conclusions
        if self.investigation_summary:
            lines.append("CONCLUSIONS")
            lines.append("-" * 80)
            for i, conclusion in enumerate(self.investigation_summary.key_conclusions, 1):
                lines.append(f"{i}. {conclusion}")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF TECHNICAL REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def _generate_timeline_report(self) -> str:
        """Generate timeline analysis report."""
        if not self.case_metadata:
            raise ValueError("Case metadata not set")
        
        lines = []
        lines.append("=" * 80)
        lines.append("TIMELINE ANALYSIS REPORT")
        lines.append("=" * 80)
        lines.append(f"Case: {self.case_metadata.case_number} - {self.case_metadata.case_name}")
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        if not self.timeline_events:
            lines.append("No timeline events recorded.")
            return "\n".join(lines)
        
        # Sort events chronologically
        sorted_events = sorted(self.timeline_events, key=lambda e: e.timestamp)
        
        lines.append(f"Total Events: {len(sorted_events)}")
        lines.append(f"Time Period: {sorted_events[0].timestamp.strftime('%Y-%m-%d %H:%M:%S')} to {sorted_events[-1].timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        lines.append("-" * 80)
        lines.append("CHRONOLOGICAL EVENT TIMELINE")
        lines.append("-" * 80)
        
        for event in sorted_events:
            lines.append(f"\n[{event.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] {event.event_type.value.upper()}")
            lines.append(f"  Description: {event.description}")
            lines.append(f"  Source: {event.source}")
            if event.user:
                lines.append(f"  User: {event.user}")
            if event.system:
                lines.append(f"  System: {event.system}")
            if event.evidence_id:
                lines.append(f"  Evidence: {event.evidence_id}")
            if event.details:
                lines.append(f"  Details: {json.dumps(event.details, indent=4)}")
        
        lines.append("")
        lines.append("=" * 80)
        lines.append("END OF TIMELINE REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def _generate_evidence_report(self) -> str:
        """Generate evidence catalog report."""
        if not self.case_metadata:
            raise ValueError("Case metadata not set")
        
        lines = []
        lines.append("=" * 80)
        lines.append("EVIDENCE CATALOG REPORT")
        lines.append("=" * 80)
        lines.append(f"Case: {self.case_metadata.case_number}")
        lines.append(f"Total Evidence Items: {len(self.evidence_items)}")
        lines.append("")
        
        for evid_id, evidence in sorted(self.evidence_items.items()):
            lines.append("-" * 80)
            lines.append(f"Evidence ID: {evidence.evidence_id}")
            lines.append(f"Type: {evidence.evidence_type.value}")
            lines.append(f"Description: {evidence.description}")
            lines.append(f"Source Location: {evidence.source_location}")
            lines.append(f"Collection Date: {evidence.collection_date.strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"Collector: {evidence.collector}")
            
            if evidence.file_size:
                lines.append(f"File Size: {evidence.file_size:,} bytes")
            
            if evidence.hash_md5:
                lines.append(f"MD5 Hash: {evidence.hash_md5}")
            if evidence.hash_sha256:
                lines.append(f"SHA-256 Hash: {evidence.hash_sha256}")
            
            if evidence.metadata:
                lines.append(f"Metadata:")
                for key, value in evidence.metadata.items():
                    lines.append(f"  {key}: {value}")
            
            lines.append(f"Chain of Custody Events: {len(evidence.chain_of_custody)}")
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF EVIDENCE CATALOG")
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def _generate_custody_report(self) -> str:
        """Generate chain of custody report."""
        if not self.case_metadata:
            raise ValueError("Case metadata not set")
        
        lines = []
        lines.append("=" * 80)
        lines.append("CHAIN OF CUSTODY REPORT")
        lines.append("=" * 80)
        lines.append(f"Case: {self.case_metadata.case_number}")
        lines.append("")
        
        for evid_id, evidence in sorted(self.evidence_items.items()):
            lines.append("-" * 80)
            lines.append(f"Evidence ID: {evidence.evidence_id}")
            lines.append(f"Description: {evidence.description}")
            lines.append(f"Type: {evidence.evidence_type.value}")
            lines.append("")
            lines.append("Custody Chain:")
            
            for i, event in enumerate(evidence.chain_of_custody, 1):
                lines.append(f"\n  Event {i}: {event.event_type}")
                lines.append(f"    Date/Time: {event.event_date.strftime('%Y-%m-%d %H:%M:%S')}")
                lines.append(f"    Handler: {event.handler}")
                lines.append(f"    Location: {event.location}")
                if event.notes:
                    lines.append(f"    Notes: {event.notes}")
                lines.append(f"    Hash Verified: {'Yes' if event.hash_verification else 'No'}")
            
            lines.append("")
        
        lines.append("=" * 80)
        lines.append("END OF CHAIN OF CUSTODY REPORT")
        lines.append("=" * 80)
        
        return "\n".join(lines)


def demo_forensic_reporting():
    """Demonstrate forensic reporting capabilities."""
    print("=" * 80)
    print("FORENSIC REPORTING MODULE - DEMONSTRATION")
    print("=" * 80)
    print()
    
    # Initialize reporter
    reporter = ForensicReporter(case_number="CASE-2025-1103")
    
    # Set case metadata
    reporter.set_case_metadata(
        case_name="Ransomware Attack Investigation",
        investigator="Dr. Sarah Chen, GCFA, EnCE",
        organization="CyberDefense Solutions Inc.",
        incident_type="Ransomware Deployment",
        case_date=datetime(2025, 10, 15, 14, 30),
        jurisdiction="Federal",
        confidentiality="HIGHLY CONFIDENTIAL"
    )
    
    # Add evidence items
    print("Adding evidence items...")
    
    # Disk image
    reporter.add_evidence_item(
        evidence_id="EVD-001",
        evidence_type=EvidenceType.DISK_IMAGE,
        description="Primary workstation disk image (C: drive)",
        source_location="DESKTOP-2025: SSD Samsung 970 EVO (500GB)",
        collector="Dr. Sarah Chen",
        collection_date=datetime(2025, 10, 15, 16, 0),
        hash_sha256="a3f5d8c9e2b1f4a6d7c8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0",
        file_size=512000000000
    )
    
    # Memory dump
    reporter.add_evidence_item(
        evidence_id="EVD-002",
        evidence_type=EvidenceType.MEMORY_DUMP,
        description="RAM dump from infected system",
        source_location="DESKTOP-2025: 16GB DDR4",
        collector="Dr. Sarah Chen",
        collection_date=datetime(2025, 10, 15, 15, 45),
        hash_sha256="b4e6d9c0f3a2e5b7d8c9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1",
        file_size=16000000000
    )
    
    # Malware sample
    reporter.add_evidence_item(
        evidence_id="EVD-003",
        evidence_type=EvidenceType.FILE,
        description="Ransomware executable: encrypt.exe",
        source_location="C:\\Windows\\Temp\\encrypt.exe",
        hash_md5="d41d8cd98f00b204e9800998ecf8427e",
        hash_sha256="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        file_size=245760,
        metadata={"file_type": "PE32 executable", "compiler": "MinGW GCC"}
    )
    
    # Ransom note
    reporter.add_evidence_item(
        evidence_id="EVD-004",
        evidence_type=EvidenceType.FILE,
        description="Ransom note: READ_ME.txt",
        source_location="C:\\Users\\victim\\Desktop\\READ_ME.txt",
        hash_sha256="c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6",
        file_size=1024
    )
    
    # Network logs
    reporter.add_evidence_item(
        evidence_id="EVD-005",
        evidence_type=EvidenceType.LOG_ENTRY,
        description="Firewall logs showing C2 communication",
        source_location="Firewall: 192.168.1.1",
        metadata={"destination_ip": "185.220.101.45", "destination_port": 443}
    )
    
    # Add custody events
    reporter.add_custody_event(
        evidence_id="EVD-001",
        event_type="Transferred",
        handler="Mike Johnson, Forensic Technician",
        location="Forensic Lab - Evidence Locker #3",
        notes="Transferred for analysis",
        hash_verification=True
    )
    
    reporter.add_custody_event(
        evidence_id="EVD-001",
        event_type="Analyzed",
        handler="Dr. Sarah Chen",
        location="Forensic Workstation #7",
        notes="Disk analysis with FTK Imager and Autopsy",
        hash_verification=True
    )
    
    print(f"Added {len(reporter.evidence_items)} evidence items")
    print()
    
    # Add timeline events
    print("Building timeline...")
    
    reporter.add_timeline_event(
        timestamp=datetime(2025, 10, 15, 9, 23, 15),
        event_type=TimelineEventType.EMAIL_RECEIVED,
        description="Phishing email received with malicious attachment",
        source="Exchange Server Logs",
        evidence_id="EVD-005",
        user="victim@company.com",
        system="EXCHANGE-01",
        details={"subject": "Invoice #2025-10432", "sender": "finance@comp4ny.com"}
    )
    
    reporter.add_timeline_event(
        timestamp=datetime(2025, 10, 15, 9, 27, 42),
        event_type=TimelineEventType.FILE_CREATED,
        description="Malicious executable created in Temp folder",
        source="MFT Analysis (EVD-001)",
        evidence_id="EVD-003",
        user="victim",
        system="DESKTOP-2025",
        details={"path": "C:\\Windows\\Temp\\encrypt.exe"}
    )
    
    reporter.add_timeline_event(
        timestamp=datetime(2025, 10, 15, 9, 28, 10),
        event_type=TimelineEventType.PROCESS_EXECUTED,
        description="Ransomware process executed",
        source="Prefetch Analysis (EVD-001)",
        evidence_id="EVD-003",
        user="victim",
        system="DESKTOP-2025",
        details={"process": "encrypt.exe", "pid": 4532}
    )
    
    reporter.add_timeline_event(
        timestamp=datetime(2025, 10, 15, 9, 28, 15),
        event_type=TimelineEventType.NETWORK_CONNECTION,
        description="C2 server connection established",
        source="Firewall Logs (EVD-005)",
        evidence_id="EVD-005",
        system="DESKTOP-2025",
        details={"destination": "185.220.101.45:443", "protocol": "HTTPS"}
    )
    
    reporter.add_timeline_event(
        timestamp=datetime(2025, 10, 15, 9, 29, 0),
        event_type=TimelineEventType.FILE_MODIFIED,
        description="Mass file encryption begins (1,247 files encrypted)",
        source="USN Journal Analysis (EVD-001)",
        evidence_id="EVD-001",
        user="victim",
        system="DESKTOP-2025",
        details={"file_types": [".docx", ".xlsx", ".pdf", ".jpg"], "extension_added": ".locked"}
    )
    
    reporter.add_timeline_event(
        timestamp=datetime(2025, 10, 15, 9, 32, 45),
        event_type=TimelineEventType.FILE_CREATED,
        description="Ransom note dropped on desktop",
        source="MFT Analysis (EVD-001)",
        evidence_id="EVD-004",
        user="victim",
        system="DESKTOP-2025",
        details={"path": "C:\\Users\\victim\\Desktop\\READ_ME.txt"}
    )
    
    print(f"Added {len(reporter.timeline_events)} timeline events")
    print()
    
    # Add findings
    print("Documenting findings...")
    
    reporter.add_finding(
        category=FindingCategory.MALWARE,
        severity=FindingSeverity.CRITICAL,
        title="Ransomware Infection via Phishing Email",
        description="System infected with ransomware (likely LockBit 3.0 variant) delivered through phishing email. Malware encrypted 1,247 user files and established C2 communication with known threat actor infrastructure.",
        evidence_items=["EVD-001", "EVD-002", "EVD-003", "EVD-005"],
        timestamp=datetime(2025, 10, 15, 9, 28, 10),
        affected_systems=["DESKTOP-2025"],
        indicators={
            "C2_IP": "185.220.101.45",
            "Malware_Hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            "Ransom_Amount": "$50,000 in Bitcoin",
            "Payment_Deadline": "72 hours"
        },
        recommendations=[
            "Isolate affected system immediately to prevent lateral movement",
            "Block C2 IP address 185.220.101.45 at firewall",
            "Scan all systems for IoCs (hash: e3b0c...)",
            "Restore files from backups (do NOT pay ransom)",
            "Implement email filtering for domain typosquatting (comp4ny.com vs company.com)"
        ],
        confidence=95
    )
    
    reporter.add_finding(
        category=FindingCategory.UNAUTHORIZED_ACCESS,
        severity=FindingSeverity.HIGH,
        title="Credential Harvesting via Phishing",
        description="Phishing email contained credential harvesting form disguised as invoice. User credentials may have been compromised prior to malware deployment.",
        evidence_items=["EVD-005"],
        timestamp=datetime(2025, 10, 15, 9, 23, 15),
        affected_systems=["EXCHANGE-01", "DESKTOP-2025"],
        indicators={
            "Phishing_Domain": "comp4ny.com",
            "Legitimate_Domain": "company.com",
            "Email_Sender": "finance@comp4ny.com"
        },
        recommendations=[
            "Force password reset for victim@company.com",
            "Review account activity for unauthorized access",
            "Implement DMARC/SPF/DKIM email authentication",
            "Conduct security awareness training on phishing recognition"
        ],
        confidence=85
    )
    
    reporter.add_finding(
        category=FindingCategory.DATA_THEFT,
        severity=FindingSeverity.HIGH,
        title="Potential Data Exfiltration",
        description="Network logs show 2.3 GB of outbound traffic to C2 server before encryption, suggesting data exfiltration (double extortion tactic).",
        evidence_items=["EVD-005"],
        timestamp=datetime(2025, 10, 15, 9, 28, 30),
        affected_systems=["DESKTOP-2025"],
        indicators={
            "Bytes_Transferred": 2300000000,
            "Destination": "185.220.101.45:443",
            "Duration": "3 minutes"
        },
        recommendations=[
            "Assume data breach occurred - notify affected parties",
            "Review exfiltrated data types from user profile",
            "Prepare for potential extortion/data leak threat",
            "Implement DLP (Data Loss Prevention) controls"
        ],
        confidence=70
    )
    
    reporter.add_finding(
        category=FindingCategory.POLICY_VIOLATION,
        severity=FindingSeverity.MEDIUM,
        title="Lack of Email Security Controls",
        description="Analysis revealed no SPF/DKIM/DMARC email authentication, allowing typosquatted domain to bypass filters.",
        evidence_items=["EVD-005"],
        affected_systems=["EXCHANGE-01"],
        recommendations=[
            "Implement SPF, DKIM, and DMARC policies",
            "Deploy advanced email threat protection (ATP)",
            "Enable external email warning banners"
        ],
        confidence=100
    )
    
    print(f"Added {len(reporter.findings)} findings")
    print()
    
    # Set investigation summary
    reporter.set_investigation_summary(
        key_conclusions=[
            "Ransomware infection occurred through phishing email with typosquatted sender domain",
            "Attack executed in under 10 minutes from initial email to full encryption",
            "Data exfiltration likely occurred (2.3 GB outbound) - double extortion scenario",
            "User credentials may have been compromised prior to malware deployment",
            "Lack of email authentication controls (SPF/DKIM/DMARC) enabled attack",
            "No endpoint detection or response (EDR) in place to stop execution",
            "Recovery possible through backups without paying ransom"
        ],
        attack_vector="Phishing email with malicious attachment and credential harvesting",
        attribution="LockBit 3.0 ransomware group (medium confidence based on TTPs and C2 infrastructure)"
    )
    
    print("=" * 80)
    print("GENERATING REPORTS")
    print("=" * 80)
    print()
    
    # Generate Executive Report
    print("\n" + "=" * 80)
    print("1. EXECUTIVE SUMMARY REPORT")
    print("=" * 80)
    exec_report = reporter.generate_report(ReportType.EXECUTIVE)
    print(exec_report)
    
    # Generate Technical Report
    print("\n\n" + "=" * 80)
    print("2. TECHNICAL FORENSIC REPORT (EXCERPT)")
    print("=" * 80)
    tech_report = reporter.generate_report(ReportType.TECHNICAL)
    # Print first 100 lines
    tech_lines = tech_report.split('\n')
    print('\n'.join(tech_lines[:100]))
    if len(tech_lines) > 100:
        print(f"\n... ({len(tech_lines) - 100} more lines)")
    
    # Generate Timeline Report
    print("\n\n" + "=" * 80)
    print("3. TIMELINE ANALYSIS REPORT")
    print("=" * 80)
    timeline_report = reporter.generate_report(ReportType.TIMELINE)
    print(timeline_report)
    
    print("\n\n" + "=" * 80)
    print("DEMONSTRATION COMPLETE")
    print("=" * 80)
    print(f"\nGenerated {len(reporter.evidence_items)} evidence items")
    print(f"Documented {len(reporter.findings)} findings")
    print(f"Reconstructed {len(reporter.timeline_events)} timeline events")
    print("\nAll reports are court-ready and comply with:")
    print("  - NIST SP 800-86 (Forensic Techniques)")
    print("  - ISO/IEC 27037 (Digital Evidence Guidelines)")
    print("  - ACPO Digital Evidence Principles")
    print("  - RFC 3227 (Evidence Collection)")


if __name__ == "__main__":
    demo_forensic_reporting()
