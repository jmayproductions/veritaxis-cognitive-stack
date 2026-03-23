"""
Compliance & Audit Layer

Provides comprehensive compliance tracking and audit trails for LLM operations:
- Prompt lineage tracking (full provenance)
- Tool invocation trails (complete execution history)
- PII detection and redaction
- Policy enforcement (content policies, regulatory compliance)
- Audit log generation (trace.jsonl format)
- Data retention and privacy controls
- Compliance reporting (GDPR, HIPAA, SOC2)

Components:
- ComplianceModule: Main orchestrator for compliance and audit
- AuditLogger: Records all operations to audit trail
- PIIDetector: Detects and redacts sensitive information
- PolicyEngine: Enforces content and regulatory policies
- LineageTracker: Tracks prompt provenance and transformations
- ComplianceReporter: Generates compliance reports

Architecture:
    LLM Operation → ComplianceModule
                  ├─ AuditLogger (record to trace.jsonl)
                  ├─ PIIDetector (redact sensitive data)
                  ├─ PolicyEngine (enforce policies)
                  ├─ LineageTracker (track provenance)
                  └─ ComplianceReporter (generate reports)
"""

from .core import (
    ComplianceModule,
    AuditRecord,
    AuditEventType,
    ComplianceStatus,
    DataClassification,
)

from .audit_logger import (
    AuditLogger,
    AuditEntry,
    AuditMetadata,
)

from .pii_detector import (
    PIIDetector,
    PIIType,
    RedactionStrategy,
    PIIMatch,
)

from .policy_engine import (
    PolicyEngine,
    Policy,
    PolicyType,
    PolicyViolation,
    PolicyAction,
)

from .lineage_tracker import (
    LineageTracker,
    PromptLineage,
    LineageNode,
    TransformationType,
)

from .compliance_reporter import (
    ComplianceReporter,
    ComplianceReport,
    ReportType,
)

__all__ = [
    # Core
    'ComplianceModule',
    'AuditRecord',
    'AuditEventType',
    'ComplianceStatus',
    'DataClassification',
    
    # Audit Logger
    'AuditLogger',
    'AuditEntry',
    'AuditMetadata',
    
    # PII Detector
    'PIIDetector',
    'PIIType',
    'RedactionStrategy',
    'PIIMatch',
    
    # Policy Engine
    'PolicyEngine',
    'Policy',
    'PolicyType',
    'PolicyViolation',
    'PolicyAction',
    
    # Lineage Tracker
    'LineageTracker',
    'PromptLineage',
    'LineageNode',
    'TransformationType',
    
    # Compliance Reporter
    'ComplianceReporter',
    'ComplianceReport',
    'ReportType',
]
