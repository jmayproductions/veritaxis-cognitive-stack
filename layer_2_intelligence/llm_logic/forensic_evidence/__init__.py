"""
Forensic Evidence Chain Module

Evidence tracking, audit trails, and provenance for forensic research.
"""

from .core import (
    ForensicEvidenceModule,
    EvidenceItem,
    EvidenceType,
    ChainOfCustody,
    ProvenanceRecord
)
from .audit_trail import (
    AuditTrailEngine,
    AuditEvent,
    EventSeverity,
    AuditLogger,
    ComplianceTracker
)
from .provenance import (
    ProvenanceTracker,
    DataLineage,
    TransformationLog,
    SourceAttribution,
    VerificationStatus
)
from .evidence_chain import (
    EvidenceChainManager,
    CustodyTransfer,
    IntegrityVerifier,
    TamperDetection,
    DigitalSignature
)

__all__ = [
    # Core
    'ForensicEvidenceModule',
    'EvidenceItem',
    'EvidenceType',
    'ChainOfCustody',
    'ProvenanceRecord',
    # Audit Trail
    'AuditTrailEngine',
    'AuditEvent',
    'EventSeverity',
    'AuditLogger',
    'ComplianceTracker',
    # Provenance
    'ProvenanceTracker',
    'DataLineage',
    'TransformationLog',
    'SourceAttribution',
    'VerificationStatus',
    # Evidence Chain
    'EvidenceChainManager',
    'CustodyTransfer',
    'IntegrityVerifier',
    'TamperDetection',
    'DigitalSignature'
]
