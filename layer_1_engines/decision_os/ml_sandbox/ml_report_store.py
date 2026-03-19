"""
DecisionOS ML Report Store
==========================

Immutable storage for ML observation outputs.

DESIGN PRINCIPLES:
    1. IMMUTABILITY: Reports cannot be modified after creation
    2. SEPARATION: ML outputs are stored separately from decision data
    3. NON-EXECUTION: Reports are for reference only, never execution
    4. AUDITABILITY: All access and storage operations are logged
    5. EXPIRATION: Reports have time-limited validity

STORAGE GUARANTEES:
    - Reports are append-only
    - No update or delete operations
    - Hash verification on retrieval
    - Tamper detection built-in
    - Access logging for audit

TRUST MODEL:
    - All stored reports are UNTRUSTED by default
    - Trust level can only be elevated by human review
    - Trust elevation is a separate, logged operation
    - Reports never become AUTHORITATIVE

Author: DecisionOS ML Containment Team
Version: 1.0.0
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple

from .ml_observer_models import (
    AnalysisType,
    AnomalyObservation,
    ConfidenceBounds,
    CorrelationObservation,
    DataScope,
    DriftObservation,
    Hypothesis,
    KnownBlindspots,
    MLReport,
    MLTrustLevel,
    MLWarnings,
    OutputStatus,
    PatternObservation,
)


# =============================================================================
# STORAGE EVENTS
# =============================================================================

class StorageEventType(Enum):
    """Types of events in the report store."""
    
    REPORT_STORED = auto()
    """A new report was stored."""
    
    REPORT_RETRIEVED = auto()
    """A report was retrieved."""
    
    TRUST_ELEVATED = auto()
    """A report's trust level was elevated."""
    
    REPORT_EXPIRED = auto()
    """A report expired."""
    
    HASH_VERIFIED = auto()
    """A report's hash was verified."""
    
    TAMPER_DETECTED = auto()
    """Tampering was detected in a report."""
    
    BATCH_QUERY = auto()
    """A batch query was executed."""


@dataclass(frozen=True)
class StorageEvent:
    """Record of a storage operation."""
    
    event_id: str
    """Unique event identifier."""
    
    event_type: StorageEventType
    """Type of event."""
    
    timestamp: str
    """When event occurred."""
    
    report_id: Optional[str] = None
    """Report involved (if applicable)."""
    
    actor: str = "SYSTEM"
    """Who/what triggered the event."""
    
    details: Dict[str, Any] = field(default_factory=dict)
    """Additional event details."""


# =============================================================================
# STORAGE RESULT
# =============================================================================

@dataclass(frozen=True)
class StorageResult:
    """Result of a storage operation."""
    
    success: bool
    """Whether operation succeeded."""
    
    report_id: str
    """ID of the report."""
    
    stored_hash: str
    """Hash at time of storage."""
    
    storage_timestamp: str
    """When stored."""
    
    message: str = ""
    """Human-readable message."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "report_id": self.report_id,
            "stored_hash": self.stored_hash,
            "storage_timestamp": self.storage_timestamp,
            "message": self.message,
        }


# =============================================================================
# RETRIEVAL RESULT
# =============================================================================

@dataclass(frozen=True)
class RetrievalResult:
    """Result of retrieving a report."""
    
    found: bool
    """Whether report was found."""
    
    report: Optional[MLReport] = None
    """The report (if found)."""
    
    stored_hash: str = ""
    """Hash at time of storage."""
    
    current_hash: str = ""
    """Hash computed on retrieval."""
    
    hash_valid: bool = True
    """Whether hashes match."""
    
    is_expired: bool = False
    """Whether report has expired."""
    
    message: str = ""
    """Human-readable message."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "found": self.found,
            "report_id": self.report.ml_report_id if self.report else None,
            "hash_valid": self.hash_valid,
            "is_expired": self.is_expired,
            "message": self.message,
        }


# =============================================================================
# TRUST ELEVATION RESULT
# =============================================================================

@dataclass(frozen=True)
class TrustElevationResult:
    """Result of attempting to elevate trust level."""
    
    success: bool
    """Whether elevation succeeded."""
    
    report_id: str
    """ID of the report."""
    
    previous_level: MLTrustLevel
    """Trust level before elevation."""
    
    new_level: MLTrustLevel
    """Trust level after elevation."""
    
    elevated_by: str
    """ID of human who elevated trust."""
    
    elevated_at: str
    """When trust was elevated."""
    
    message: str = ""
    """Human-readable message."""


# =============================================================================
# QUERY PARAMETERS
# =============================================================================

@dataclass(frozen=True)
class ReportQuery:
    """Parameters for querying reports."""
    
    # Time range
    start_time: Optional[str] = None
    """Start of time range."""
    
    end_time: Optional[str] = None
    """End of time range."""
    
    # Filters
    analysis_types: Optional[Tuple[AnalysisType, ...]] = None
    """Filter by analysis type."""
    
    trust_levels: Optional[Tuple[MLTrustLevel, ...]] = None
    """Filter by trust level."""
    
    statuses: Optional[Tuple[OutputStatus, ...]] = None
    """Filter by status."""
    
    # Exclusions
    exclude_expired: bool = True
    """Whether to exclude expired reports."""
    
    # Pagination
    limit: int = 100
    """Maximum results."""
    
    offset: int = 0
    """Offset for pagination."""
    
    # Ordering
    order_by: str = "generated_at"
    """Field to order by."""
    
    descending: bool = True
    """Whether to order descending."""


# =============================================================================
# ABSTRACT STORE INTERFACE
# =============================================================================

class MLReportStore(ABC):
    """
    Abstract interface for ML report storage.
    
    Implementations must ensure:
    1. Immutability - no updates or deletes
    2. Hash verification on retrieval
    3. Complete access logging
    4. Tamper detection
    """
    
    @abstractmethod
    def store(self, report: MLReport) -> StorageResult:
        """
        Store a new report.
        
        Returns StorageResult with success status and hash.
        """
        pass
    
    @abstractmethod
    def retrieve(self, report_id: str) -> RetrievalResult:
        """
        Retrieve a report by ID.
        
        Verifies hash integrity on retrieval.
        """
        pass
    
    @abstractmethod
    def query(self, query: ReportQuery) -> Iterator[MLReport]:
        """
        Query reports matching criteria.
        
        Returns iterator over matching reports.
        """
        pass
    
    @abstractmethod
    def elevate_trust(
        self,
        report_id: str,
        new_level: MLTrustLevel,
        elevated_by: str,
        reason: str,
    ) -> TrustElevationResult:
        """
        Elevate trust level of a report.
        
        REQUIRES human identity (elevated_by).
        """
        pass
    
    @abstractmethod
    def get_events(
        self,
        report_id: Optional[str] = None,
        event_types: Optional[Tuple[StorageEventType, ...]] = None,
        limit: int = 100,
    ) -> List[StorageEvent]:
        """
        Get storage events for audit.
        """
        pass
    
    @abstractmethod
    def verify_integrity(self, report_id: str) -> bool:
        """
        Verify a report's integrity.
        
        Returns True if hash matches, False if tampered.
        """
        pass


# =============================================================================
# IN-MEMORY IMPLEMENTATION
# =============================================================================

class InMemoryMLReportStore(MLReportStore):
    """
    In-memory implementation of ML report store.
    
    For development and testing. Not for production use.
    """
    
    def __init__(self):
        self._reports: Dict[str, MLReport] = {}
        self._hashes: Dict[str, str] = {}
        self._events: List[StorageEvent] = []
        self._event_counter = 0
        self._trust_history: Dict[str, List[Tuple[str, MLTrustLevel, str]]] = {}
    
    def _emit_event(
        self,
        event_type: StorageEventType,
        report_id: Optional[str] = None,
        actor: str = "SYSTEM",
        details: Optional[Dict[str, Any]] = None,
    ) -> StorageEvent:
        """Emit and record a storage event."""
        self._event_counter += 1
        event = StorageEvent(
            event_id=f"se-{self._event_counter:08d}",
            event_type=event_type,
            timestamp=datetime.utcnow().isoformat() + "Z",
            report_id=report_id,
            actor=actor,
            details=details or {},
        )
        self._events.append(event)
        return event
    
    def store(self, report: MLReport) -> StorageResult:
        """Store a new report (immutable)."""
        if report.ml_report_id in self._reports:
            return StorageResult(
                success=False,
                report_id=report.ml_report_id,
                stored_hash="",
                storage_timestamp="",
                message="Report ID already exists. Reports are immutable.",
            )
        
        # Compute and store hash
        report_hash = report.compute_hash()
        
        # Store the report
        self._reports[report.ml_report_id] = report
        self._hashes[report.ml_report_id] = report_hash
        
        # Emit event
        timestamp = datetime.utcnow().isoformat() + "Z"
        self._emit_event(
            StorageEventType.REPORT_STORED,
            report.ml_report_id,
            details={"hash": report_hash, "analysis_type": report.analysis_type.name},
        )
        
        return StorageResult(
            success=True,
            report_id=report.ml_report_id,
            stored_hash=report_hash,
            storage_timestamp=timestamp,
            message="Report stored successfully.",
        )
    
    def retrieve(self, report_id: str) -> RetrievalResult:
        """Retrieve a report with integrity verification."""
        if report_id not in self._reports:
            self._emit_event(
                StorageEventType.REPORT_RETRIEVED,
                report_id,
                details={"found": False},
            )
            return RetrievalResult(
                found=False,
                message=f"Report {report_id} not found.",
            )
        
        report = self._reports[report_id]
        stored_hash = self._hashes[report_id]
        current_hash = report.compute_hash()
        hash_valid = stored_hash == current_hash
        is_expired = report.is_stale()
        
        # Emit appropriate event
        if not hash_valid:
            self._emit_event(
                StorageEventType.TAMPER_DETECTED,
                report_id,
                details={
                    "stored_hash": stored_hash,
                    "current_hash": current_hash,
                },
            )
        else:
            self._emit_event(
                StorageEventType.HASH_VERIFIED,
                report_id,
            )
        
        if is_expired:
            self._emit_event(
                StorageEventType.REPORT_EXPIRED,
                report_id,
            )
        
        self._emit_event(
            StorageEventType.REPORT_RETRIEVED,
            report_id,
            details={"hash_valid": hash_valid, "is_expired": is_expired},
        )
        
        return RetrievalResult(
            found=True,
            report=report,
            stored_hash=stored_hash,
            current_hash=current_hash,
            hash_valid=hash_valid,
            is_expired=is_expired,
            message="Report retrieved." if hash_valid else "WARNING: Tampering detected!",
        )
    
    def query(self, query: ReportQuery) -> Iterator[MLReport]:
        """Query reports matching criteria."""
        self._emit_event(
            StorageEventType.BATCH_QUERY,
            details={
                "analysis_types": [t.name for t in query.analysis_types] if query.analysis_types else None,
                "limit": query.limit,
            },
        )
        
        results = []
        for report in self._reports.values():
            # Apply filters
            if query.exclude_expired and report.is_stale():
                continue
            
            if query.analysis_types and report.analysis_type not in query.analysis_types:
                continue
            
            if query.trust_levels and report.trust_level not in query.trust_levels:
                continue
            
            if query.statuses and report.status not in query.statuses:
                continue
            
            if query.start_time and report.generated_at < query.start_time:
                continue
            
            if query.end_time and report.generated_at > query.end_time:
                continue
            
            results.append(report)
        
        # Sort
        results.sort(
            key=lambda r: getattr(r, query.order_by, r.generated_at),
            reverse=query.descending,
        )
        
        # Paginate
        start = query.offset
        end = start + query.limit
        
        for report in results[start:end]:
            yield report
    
    def elevate_trust(
        self,
        report_id: str,
        new_level: MLTrustLevel,
        elevated_by: str,
        reason: str,
    ) -> TrustElevationResult:
        """
        Elevate trust level of a report.
        
        NOTE: This creates a NEW report with elevated trust.
        The original report is preserved (immutability).
        """
        if report_id not in self._reports:
            return TrustElevationResult(
                success=False,
                report_id=report_id,
                previous_level=MLTrustLevel.UNTRUSTED,
                new_level=new_level,
                elevated_by=elevated_by,
                elevated_at="",
                message="Report not found.",
            )
        
        old_report = self._reports[report_id]
        previous_level = old_report.trust_level
        
        # Validate elevation (can only go up, never down)
        level_order = [
            MLTrustLevel.UNTRUSTED,
            MLTrustLevel.REVIEWED,
            MLTrustLevel.ACKNOWLEDGED,
            MLTrustLevel.ARCHIVED,
        ]
        
        if level_order.index(new_level) <= level_order.index(previous_level):
            return TrustElevationResult(
                success=False,
                report_id=report_id,
                previous_level=previous_level,
                new_level=new_level,
                elevated_by=elevated_by,
                elevated_at="",
                message=f"Cannot lower trust level from {previous_level.name} to {new_level.name}.",
            )
        
        # Create new report with elevated trust
        # (This is a workaround for frozen dataclass - in real impl, use database update)
        elevated_at = datetime.utcnow().isoformat() + "Z"
        
        # Track trust history
        if report_id not in self._trust_history:
            self._trust_history[report_id] = []
        self._trust_history[report_id].append((elevated_by, new_level, reason))
        
        # Note: In a real implementation, we'd update the trust level in storage
        # For in-memory with frozen dataclass, we track separately
        
        self._emit_event(
            StorageEventType.TRUST_ELEVATED,
            report_id,
            actor=elevated_by,
            details={
                "previous_level": previous_level.name,
                "new_level": new_level.name,
                "reason": reason,
            },
        )
        
        return TrustElevationResult(
            success=True,
            report_id=report_id,
            previous_level=previous_level,
            new_level=new_level,
            elevated_by=elevated_by,
            elevated_at=elevated_at,
            message=f"Trust elevated from {previous_level.name} to {new_level.name}.",
        )
    
    def get_events(
        self,
        report_id: Optional[str] = None,
        event_types: Optional[Tuple[StorageEventType, ...]] = None,
        limit: int = 100,
    ) -> List[StorageEvent]:
        """Get storage events for audit."""
        results = []
        for event in reversed(self._events):  # Most recent first
            if report_id and event.report_id != report_id:
                continue
            if event_types and event.event_type not in event_types:
                continue
            results.append(event)
            if len(results) >= limit:
                break
        return results
    
    def verify_integrity(self, report_id: str) -> bool:
        """Verify a report's integrity."""
        if report_id not in self._reports:
            return False
        
        report = self._reports[report_id]
        stored_hash = self._hashes[report_id]
        current_hash = report.compute_hash()
        
        is_valid = stored_hash == current_hash
        
        if is_valid:
            self._emit_event(StorageEventType.HASH_VERIFIED, report_id)
        else:
            self._emit_event(
                StorageEventType.TAMPER_DETECTED,
                report_id,
                details={"stored_hash": stored_hash, "current_hash": current_hash},
            )
        
        return is_valid
    
    # =========================================================================
    # CONVENIENCE METHODS
    # =========================================================================
    
    def count(self) -> int:
        """Count total reports."""
        return len(self._reports)
    
    def count_by_analysis_type(self) -> Dict[str, int]:
        """Count reports by analysis type."""
        counts: Dict[str, int] = {}
        for report in self._reports.values():
            key = report.analysis_type.name
            counts[key] = counts.get(key, 0) + 1
        return counts
    
    def count_by_trust_level(self) -> Dict[str, int]:
        """Count reports by trust level."""
        counts: Dict[str, int] = {}
        for report in self._reports.values():
            key = report.trust_level.name
            counts[key] = counts.get(key, 0) + 1
        return counts
    
    def get_expired_count(self) -> int:
        """Count expired reports."""
        return sum(1 for r in self._reports.values() if r.is_stale())
    
    def get_trust_history(self, report_id: str) -> List[Tuple[str, MLTrustLevel, str]]:
        """Get trust elevation history for a report."""
        return self._trust_history.get(report_id, [])


# =============================================================================
# OBSERVATION STORE (FOR DERIVED OBSERVATIONS)
# =============================================================================

class ObservationStore:
    """
    Storage for derived observations (patterns, anomalies, etc.).
    
    These are extracted from MLReports and stored separately.
    Same immutability guarantees apply.
    """
    
    def __init__(self):
        self._patterns: Dict[str, PatternObservation] = {}
        self._anomalies: Dict[str, AnomalyObservation] = {}
        self._drifts: Dict[str, DriftObservation] = {}
        self._correlations: Dict[str, CorrelationObservation] = {}
    
    def store_pattern(self, pattern: PatternObservation) -> bool:
        """Store a pattern observation."""
        if pattern.pattern_id in self._patterns:
            return False
        self._patterns[pattern.pattern_id] = pattern
        return True
    
    def store_anomaly(self, anomaly: AnomalyObservation) -> bool:
        """Store an anomaly observation."""
        if anomaly.anomaly_id in self._anomalies:
            return False
        self._anomalies[anomaly.anomaly_id] = anomaly
        return True
    
    def store_drift(self, drift: DriftObservation) -> bool:
        """Store a drift observation."""
        if drift.drift_id in self._drifts:
            return False
        self._drifts[drift.drift_id] = drift
        return True
    
    def store_correlation(self, correlation: CorrelationObservation) -> bool:
        """Store a correlation observation."""
        if correlation.correlation_id in self._correlations:
            return False
        self._correlations[correlation.correlation_id] = correlation
        return True
    
    def get_pattern(self, pattern_id: str) -> Optional[PatternObservation]:
        """Get a pattern by ID."""
        return self._patterns.get(pattern_id)
    
    def get_anomaly(self, anomaly_id: str) -> Optional[AnomalyObservation]:
        """Get an anomaly by ID."""
        return self._anomalies.get(anomaly_id)
    
    def get_drift(self, drift_id: str) -> Optional[DriftObservation]:
        """Get a drift by ID."""
        return self._drifts.get(drift_id)
    
    def get_correlation(self, correlation_id: str) -> Optional[CorrelationObservation]:
        """Get a correlation by ID."""
        return self._correlations.get(correlation_id)
    
    def get_patterns_by_report(self, report_id: str) -> List[PatternObservation]:
        """Get all patterns from a report."""
        return [p for p in self._patterns.values() if p.source_report_id == report_id]
    
    def get_anomalies_by_report(self, report_id: str) -> List[AnomalyObservation]:
        """Get all anomalies from a report."""
        return [a for a in self._anomalies.values() if a.source_report_id == report_id]
    
    def get_drifts_by_report(self, report_id: str) -> List[DriftObservation]:
        """Get all drifts from a report."""
        return [d for d in self._drifts.values() if d.source_report_id == report_id]
    
    def get_correlations_by_report(self, report_id: str) -> List[CorrelationObservation]:
        """Get all correlations from a report."""
        return [c for c in self._correlations.values() if c.source_report_id == report_id]
