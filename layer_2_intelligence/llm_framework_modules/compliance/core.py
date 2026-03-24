"""
Core Compliance Module

Main orchestrator for compliance and audit operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
import json
import logging

# Note: Using logging instead of BaseModule for minimal dependencies
# from core.base_module import BaseModule


class AuditEventType(Enum):
    """Types of audit events"""
    PROMPT_SUBMITTED = "prompt_submitted"
    RESPONSE_GENERATED = "response_generated"
    TOOL_INVOKED = "tool_invoked"
    PII_DETECTED = "pii_detected"
    PII_REDACTED = "pii_redacted"
    POLICY_VIOLATION = "policy_violation"
    POLICY_ENFORCED = "policy_enforced"
    DATA_ACCESS = "data_access"
    DATA_MODIFIED = "data_modified"
    USER_ACTION = "user_action"
    SYSTEM_EVENT = "system_event"


class ComplianceStatus(Enum):
    """Compliance status"""
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PENDING_REVIEW = "pending_review"
    EXEMPT = "exempt"


class DataClassification(Enum):
    """Data classification levels"""
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    PII = "pii"
    PHI = "phi"  # Protected Health Information


@dataclass
class AuditRecord:
    """Complete audit record for an operation"""
    record_id: str
    timestamp: datetime
    event_type: AuditEventType
    user_id: Optional[str]
    session_id: Optional[str]
    
    # Operation details
    operation_type: str
    operation_id: str
    
    # Data
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    
    # Compliance
    data_classification: DataClassification
    compliance_status: ComplianceStatus
    pii_detected: bool = False
    pii_redacted: bool = False
    policy_violations: List[str] = field(default_factory=list)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            'record_id': self.record_id,
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type.value,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'operation_type': self.operation_type,
            'operation_id': self.operation_id,
            'input_data': self.input_data,
            'output_data': self.output_data,
            'data_classification': self.data_classification.value,
            'compliance_status': self.compliance_status.value,
            'pii_detected': self.pii_detected,
            'pii_redacted': self.pii_redacted,
            'policy_violations': self.policy_violations,
            'metadata': self.metadata,
        }


class ComplianceModule:
    """
    Main compliance and audit orchestrator.
    
    Coordinates all compliance-related activities including:
    - Audit logging to trace.jsonl
    - PII detection and redaction
    - Policy enforcement
    - Prompt lineage tracking
    - Compliance reporting
    """
    
    def __init__(
        self,
        storage_path: str = "./compliance_data",
        enable_audit_logging: bool = True,
        enable_pii_detection: bool = True,
        enable_policy_enforcement: bool = True,
        enable_lineage_tracking: bool = True,
        retention_days: int = 365,
        auto_redact_pii: bool = True,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Configuration
        self.enable_audit_logging = enable_audit_logging
        self.enable_pii_detection = enable_pii_detection
        self.enable_policy_enforcement = enable_policy_enforcement
        self.enable_lineage_tracking = enable_lineage_tracking
        self.retention_days = retention_days
        self.auto_redact_pii = auto_redact_pii
        
        # Initialize submodules (lazy loading)
        self._audit_logger = None
        self._pii_detector = None
        self._policy_engine = None
        self._lineage_tracker = None
        
        # Statistics
        self.total_records = 0
        self.pii_detections = 0
        self.pii_redactions = 0
        self.policy_violations = 0
        self.policy_enforcements = 0
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(
            f"Compliance module initialized: "
            f"audit={enable_audit_logging}, pii={enable_pii_detection}, "
            f"policy={enable_policy_enforcement}, lineage={enable_lineage_tracking}"
        )
    
    @property
    def audit_logger(self):
        """Lazy-load audit logger"""
        if self._audit_logger is None and self.enable_audit_logging:
            from .audit_logger import AuditLogger
            self._audit_logger = AuditLogger(
                storage_path=str(self.storage_path / "audit_logs")
            )
        return self._audit_logger
    
    @property
    def pii_detector(self):
        """Lazy-load PII detector"""
        if self._pii_detector is None and self.enable_pii_detection:
            from .pii_detector import PIIDetector
            self._pii_detector = PIIDetector(
                auto_redact=self.auto_redact_pii
            )
        return self._pii_detector
    
    @property
    def policy_engine(self):
        """Lazy-load policy engine"""
        if self._policy_engine is None and self.enable_policy_enforcement:
            from .policy_engine import PolicyEngine
            self._policy_engine = PolicyEngine(
                storage_path=str(self.storage_path / "policies")
            )
        return self._policy_engine
    
    @property
    def lineage_tracker(self):
        """Lazy-load lineage tracker"""
        if self._lineage_tracker is None and self.enable_lineage_tracking:
            from .lineage_tracker import LineageTracker
            self._lineage_tracker = LineageTracker(
                storage_path=str(self.storage_path / "lineage")
            )
        return self._lineage_tracker
    
    def record_operation(
        self,
        operation_type: str,
        operation_id: str,
        input_data: Dict[str, Any],
        output_data: Dict[str, Any],
        user_id: Optional[str] = None,
        session_id: Optional[str] = None,
        event_type: AuditEventType = AuditEventType.SYSTEM_EVENT,
        data_classification: DataClassification = DataClassification.INTERNAL,
        metadata: Optional[Dict] = None,
    ) -> AuditRecord:
        """
        Record a complete operation with compliance checks.
        
        Args:
            operation_type: Type of operation (e.g., "llm_call", "tool_use")
            operation_id: Unique operation identifier
            input_data: Input data
            output_data: Output data
            user_id: User performing the operation
            session_id: Session identifier
            event_type: Type of audit event
            data_classification: Data classification level
            metadata: Additional metadata
            
        Returns:
            record: Complete audit record
        """
        from uuid import uuid4
        
        # Initialize record
        record = AuditRecord(
            record_id=str(uuid4()),
            timestamp=datetime.now(),
            event_type=event_type,
            user_id=user_id,
            session_id=session_id,
            operation_type=operation_type,
            operation_id=operation_id,
            input_data=input_data.copy(),
            output_data=output_data.copy(),
            data_classification=data_classification,
            compliance_status=ComplianceStatus.COMPLIANT,
            metadata=metadata or {},
        )
        
        # PII detection
        if self.enable_pii_detection and self.pii_detector:
            record = self._check_pii(record)
        
        # Policy enforcement
        if self.enable_policy_enforcement and self.policy_engine:
            record = self._enforce_policies(record)
        
        # Audit logging
        if self.enable_audit_logging and self.audit_logger:
            self.audit_logger.log_record(record)
        
        # Update statistics
        self.total_records += 1
        
        self.logger.debug(
            f"Recorded operation: {operation_id} ({operation_type}) - "
            f"status={record.compliance_status.value}"
        )
        
        return record
    
    def _check_pii(self, record: AuditRecord) -> AuditRecord:
        """Check for PII in record data"""
        # Check input data
        input_text = json.dumps(record.input_data)
        input_matches = self.pii_detector.detect(input_text)
        
        # Check output data
        output_text = json.dumps(record.output_data)
        output_matches = self.pii_detector.detect(output_text)
        
        # Update record
        if input_matches or output_matches:
            record.pii_detected = True
            self.pii_detections += 1
            
            # Auto-redact if enabled
            if self.auto_redact_pii:
                if input_matches:
                    redacted_input = self.pii_detector.redact(input_text)
                    record.input_data = {'redacted': redacted_input}
                if output_matches:
                    redacted_output = self.pii_detector.redact(output_text)
                    record.output_data = {'redacted': redacted_output}
                
                record.pii_redacted = True
                self.pii_redactions += 1
            
            # Update classification if PII detected
            if record.data_classification == DataClassification.INTERNAL:
                record.data_classification = DataClassification.PII
        
        return record
    
    def _enforce_policies(self, record: AuditRecord) -> AuditRecord:
        """Enforce policies on record"""
        # Check input against policies
        violations = self.policy_engine.check_violations(
            content=json.dumps(record.input_data),
            metadata=record.metadata,
        )
        
        # Check output against policies
        violations.extend(
            self.policy_engine.check_violations(
                content=json.dumps(record.output_data),
                metadata=record.metadata,
            )
        )
        
        # Update record if violations found
        if violations:
            record.policy_violations = [v.policy_id for v in violations]
            record.compliance_status = ComplianceStatus.NON_COMPLIANT
            self.policy_violations += len(violations)
            
            self.logger.warning(
                f"Policy violations detected in {record.operation_id}: "
                f"{len(violations)} violations"
            )
        
        return record
    
    def track_prompt_lineage(
        self,
        prompt_id: str,
        prompt_text: str,
        parent_id: Optional[str] = None,
        transformation: Optional[str] = None,
        metadata: Optional[Dict] = None,
    ) -> str:
        """
        Track prompt lineage (provenance).
        
        Args:
            prompt_id: Unique prompt identifier
            prompt_text: Prompt text
            parent_id: Parent prompt ID if derived
            transformation: Type of transformation applied
            metadata: Additional metadata
            
        Returns:
            lineage_id: Lineage identifier
        """
        if not self.enable_lineage_tracking or not self.lineage_tracker:
            return ""
        
        return self.lineage_tracker.track_prompt(
            prompt_id=prompt_id,
            prompt_text=prompt_text,
            parent_id=parent_id,
            transformation=transformation,
            metadata=metadata,
        )
    
    def get_prompt_lineage(self, prompt_id: str) -> Optional[Dict]:
        """
        Get complete lineage for a prompt.
        
        Args:
            prompt_id: Prompt identifier
            
        Returns:
            lineage: Complete lineage tree or None
        """
        if not self.enable_lineage_tracking or not self.lineage_tracker:
            return None
        
        return self.lineage_tracker.get_lineage(prompt_id)
    
    def generate_compliance_report(
        self,
        report_type: str = "summary",
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Generate compliance report.
        
        Args:
            report_type: Type of report ("summary", "detailed", "gdpr", "hipaa")
            start_date: Report start date
            end_date: Report end date
            
        Returns:
            report: Compliance report data
        """
        from .compliance_reporter import ComplianceReporter
        
        reporter = ComplianceReporter(
            storage_path=str(self.storage_path / "reports")
        )
        
        return reporter.generate_report(
            report_type=report_type,
            start_date=start_date,
            end_date=end_date,
            statistics=self.get_statistics(),
        )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get compliance statistics"""
        return {
            'total_records': self.total_records,
            'pii_detections': self.pii_detections,
            'pii_redactions': self.pii_redactions,
            'policy_violations': self.policy_violations,
            'policy_enforcements': self.policy_enforcements,
            'retention_days': self.retention_days,
        }
