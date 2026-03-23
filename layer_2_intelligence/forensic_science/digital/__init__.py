"""
Digital Forensics Package
=========================

Complete digital forensics framework for computer investigations.

Based on: "Fundamentals of Digital Forensics: Theory, Methods, and Real-Life Applications"
          by Joakim Kävrestad (Springer, 2018)

Key Concepts:
- Evidence Collection: Live acquisition, imaging, chain of custody
- Artifact Analysis: Metadata, prefetch, shellbags, event logs, USB history
- File System Forensics: NTFS, MFT, deleted file recovery
- Forensic Reporting: Documentation, timeline analysis, findings

Modules:
- evidence_collection: Acquisition and preservation methods
- artifact_analysis: Windows artifacts and traces
- filesystem_forensics: File system analysis and recovery
- forensic_reporting: Report generation and documentation
"""

from __future__ import annotations

# Evidence Collection Module
try:
    from .evidence_collection import (
        EvidenceCollector,
        AcquisitionMethod,
        AcquisitionRecord,
        ChainOfCustodyEntry,
        HashAlgorithm,
        EvidenceType,
        CollectionStatus
    )
except ImportError as e:
    print(f"Warning: Could not import evidence_collection: {e}")

# Artifact Analysis Module
try:
    from .artifact_analysis import (
        ArtifactAnalyzer,
        ArtifactType,
        MetadataExtractor,
        PrefetchAnalyzer,
        ShellbagAnalyzer,
        LNKAnalyzer,
        MRUAnalyzer,
        ThumbcacheAnalyzer,
        EventLogAnalyzer,
        USBHistoryAnalyzer,
        ArtifactFindings
    )
except ImportError as e:
    print(f"Warning: Could not import artifact_analysis: {e}")

# File System Forensics Module
try:
    from .filesystem_forensics import (
        FileSystemAnalyzer,
        FileSystemType,
        NTFSAnalyzer,
        MFTRecord,
        MFTAttributeType,
        PartitionAnalyzer,
        PartitionInfo,
        DeletedFileRecovery,
        DataCarving,
        FileSignature,
        SlackSpaceAnalyzer
    )
except ImportError as e:
    print(f"Warning: Could not import filesystem_forensics: {e}")

# Forensic Reporting Module
try:
    from .forensic_reporting import (
        ForensicReporter,
        ReportType,
        FindingCategory,
        FindingSeverity,
        EvidenceType as ReportEvidenceType,
        TimelineEventType,
        CaseMetadata,
        EvidenceItem,
        CustodyEvent,
        Finding,
        TimelineEvent,
        InvestigationSummary
    )
except ImportError as e:
    print(f"Warning: Could not import forensic_reporting: {e}")

__all__ = [
    # Evidence Collection
    "EvidenceCollector",
    "AcquisitionMethod",
    "AcquisitionRecord",
    "ChainOfCustodyEntry",
    "HashAlgorithm",
    "EvidenceType",
    "CollectionStatus",
    
    # Artifact Analysis
    "ArtifactAnalyzer",
    "ArtifactType",
    "MetadataExtractor",
    "PrefetchAnalyzer",
    "ShellbagAnalyzer",
    "LNKAnalyzer",
    "MRUAnalyzer",
    "ThumbcacheAnalyzer",
    "EventLogAnalyzer",
    "USBHistoryAnalyzer",
    "ArtifactFindings",
    
    # File System Forensics
    "FileSystemAnalyzer",
    "FileSystemType",
    "NTFSAnalyzer",
    "MFTRecord",
    "MFTAttributeType",
    "PartitionAnalyzer",
    "PartitionInfo",
    "DeletedFileRecovery",
    "DataCarving",
    "FileSignature",
    "SlackSpaceAnalyzer",
    
    # Forensic Reporting
    "ForensicReporter",
    "ReportType",
    "FindingCategory",
    "FindingSeverity",
    "ReportEvidenceType",
    "TimelineEventType",
    "CaseMetadata",
    "EvidenceItem",
    "CustodyEvent",
    "Finding",
    "TimelineEvent",
    "InvestigationSummary",
]
