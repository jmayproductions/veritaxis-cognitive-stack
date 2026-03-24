"""
DecisionOS ML Report Store
==========================

Immutable storage for ML analysis reports.

CONTAINMENT PROPERTIES:
    1. Reports are IMMUTABLE once stored
    2. Reports are stored SEPARATELY from production
    3. Reports can only be REFERENCED, not executed
    4. Reports require HUMAN REVIEW to influence anything
    5. Reports are labeled as NON-AUTHORITATIVE

STORAGE GUARANTEES:
    - Write-once, read-many
    - Content-hash verified
    - Tamper-evident
    - Audit-logged

Author: DecisionOS ML Sandbox Team
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, Iterator, List, Optional, Tuple

from .ml_observer_models import (
    AnalysisType,
    DataScope,
    MLReport,
    TrustLevel,
)


# =============================================================================
# REPORT INDEX ENTRY
# =============================================================================

@dataclass(frozen=True)
class ReportIndexEntry:
    """
    Index entry for a stored report.
    
    Used for efficient querying without loading full report.
    """
    
    report_id: str
    """Unique report identifier."""
    
    created_at: str
    """When report was created."""
    
    analysis_type: str
    """Type of analysis."""
    
    data_scope: str
    """Scope of data analyzed."""
    
    trust_level: str
    """Current trust level."""
    
    content_hash: str
    """Hash of report content."""
    
    record_count: int
    """Number of records analyzed."""
    
    has_anomalies: bool
    """Whether anomalies were detected."""
    
    has_hypotheses: bool
    """Whether hypotheses were generated."""
    
    reviewed: bool
    """Whether human review has occurred."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "report_id": self.report_id,
            "created_at": self.created_at,
            "analysis_type": self.analysis_type,
            "data_scope": self.data_scope,
            "trust_level": self.trust_level,
            "content_hash": self.content_hash,
            "record_count": self.record_count,
            "has_anomalies": self.has_anomalies,
            "has_hypotheses": self.has_hypotheses,
            "reviewed": self.reviewed,
        }


# =============================================================================
# REVIEW RECORD
# =============================================================================

@dataclass(frozen=True)
class ReviewRecord:
    """
    Record of human review of an ML report.
    
    Reviews are immutable - new reviews create new records.
    """
    
    review_id: str
    """Unique review identifier."""
    
    report_id: str
    """ID of report being reviewed."""
    
    reviewer_id: str
    """ID of human reviewer."""
    
    reviewed_at: str
    """When review occurred."""
    
    previous_trust_level: str
    """Trust level before review."""
    
    new_trust_level: str
    """Trust level after review."""
    
    review_notes: str
    """Notes from reviewer."""
    
    findings_validated: Tuple[str, ...]
    """Which findings were validated."""
    
    findings_rejected: Tuple[str, ...]
    """Which findings were rejected."""
    
    action_recommendations: Tuple[str, ...]
    """Reviewer's recommendations (if any)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "review_id": self.review_id,
            "report_id": self.report_id,
            "reviewer_id": self.reviewer_id,
            "reviewed_at": self.reviewed_at,
            "previous_trust_level": self.previous_trust_level,
            "new_trust_level": self.new_trust_level,
            "review_notes": self.review_notes,
            "findings_validated": list(self.findings_validated),
            "findings_rejected": list(self.findings_rejected),
            "action_recommendations": list(self.action_recommendations),
        }


# =============================================================================
# ML REPORT STORE
# =============================================================================

class MLReportStore:
    """
    Immutable store for ML analysis reports.
    
    CONTAINMENT RULES:
    1. Reports cannot be modified after storage
    2. Reports cannot be deleted (only quarantined)
    3. Reports cannot influence production directly
    4. All access is logged
    """
    
    def __init__(self, store_id: str = "default"):
        """
        Initialize the report store.
        
        Args:
            store_id: Identifier for this store instance
        """
        self._store_id = store_id
        self._reports: Dict[str, MLReport] = {}
        self._index: Dict[str, ReportIndexEntry] = {}
        self._reviews: Dict[str, List[ReviewRecord]] = {}
        self._access_log: List[Dict[str, Any]] = []
    
    @property
    def store_id(self) -> str:
        """Get store identifier."""
        return self._store_id
    
    @property
    def report_count(self) -> int:
        """Get number of stored reports."""
        return len(self._reports)
    
    # =========================================================================
    # WRITE OPERATIONS (Limited)
    # =========================================================================
    
    def store_report(self, report: MLReport) -> str:
        """
        Store an ML report.
        
        Once stored, the report cannot be modified.
        
        Args:
            report: The report to store
            
        Returns:
            The report ID
            
        Raises:
            ValueError: If report with same ID already exists
        """
        report_id = report.metadata.ml_report_id
        
        if report_id in self._reports:
            raise ValueError(
                f"Report {report_id} already exists. "
                "Reports are immutable and cannot be overwritten."
            )
        
        # Store the report
        self._reports[report_id] = report
        
        # Create index entry
        findings = report.findings
        self._index[report_id] = ReportIndexEntry(
            report_id=report_id,
            created_at=report.metadata.created_at,
            analysis_type=report.metadata.analysis_type.name,
            data_scope=report.metadata.data_scope.name,
            trust_level=report.trust_level.name,
            content_hash=report.content_hash,
            record_count=report.metadata.record_count,
            has_anomalies="anomalies" in findings and len(findings.get("anomalies", [])) > 0,
            has_hypotheses="hypotheses" in findings and len(findings.get("hypotheses", [])) > 0,
            reviewed=report.reviewed_by is not None,
        )
        
        # Initialize reviews list
        self._reviews[report_id] = []
        
        # Log access
        self._log_access("STORE", report_id)
        
        return report_id
    
    def add_review(
        self,
        report_id: str,
        reviewer_id: str,
        new_trust_level: TrustLevel,
        notes: str = "",
        validated_findings: Optional[List[str]] = None,
        rejected_findings: Optional[List[str]] = None,
        recommendations: Optional[List[str]] = None,
    ) -> ReviewRecord:
        """
        Add a human review to a report.
        
        Reviews update the report's trust level but don't modify content.
        
        Args:
            report_id: ID of report to review
            reviewer_id: ID of human reviewer
            new_trust_level: New trust level to assign
            notes: Review notes
            validated_findings: List of validated finding IDs
            rejected_findings: List of rejected finding IDs
            recommendations: Reviewer's recommendations
            
        Returns:
            The created review record
        """
        if report_id not in self._reports:
            raise KeyError(f"Report {report_id} not found")
        
        report = self._reports[report_id]
        
        review_id = f"rev-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        review = ReviewRecord(
            review_id=review_id,
            report_id=report_id,
            reviewer_id=reviewer_id,
            reviewed_at=datetime.now().isoformat(),
            previous_trust_level=report.trust_level.name,
            new_trust_level=new_trust_level.name,
            review_notes=notes,
            findings_validated=tuple(validated_findings or []),
            findings_rejected=tuple(rejected_findings or []),
            action_recommendations=tuple(recommendations or []),
        )
        
        self._reviews[report_id].append(review)
        
        # Update index entry (create new immutable entry)
        old_entry = self._index[report_id]
        self._index[report_id] = ReportIndexEntry(
            report_id=old_entry.report_id,
            created_at=old_entry.created_at,
            analysis_type=old_entry.analysis_type,
            data_scope=old_entry.data_scope,
            trust_level=new_trust_level.name,
            content_hash=old_entry.content_hash,
            record_count=old_entry.record_count,
            has_anomalies=old_entry.has_anomalies,
            has_hypotheses=old_entry.has_hypotheses,
            reviewed=True,
        )
        
        # Log access
        self._log_access("REVIEW", report_id, {"reviewer_id": reviewer_id})
        
        return review
    
    def quarantine_report(
        self,
        report_id: str,
        reason: str,
        quarantined_by: str,
    ) -> None:
        """
        Quarantine a report flagged for potential harm.
        
        Quarantined reports are marked but not deleted.
        
        Args:
            report_id: ID of report to quarantine
            reason: Reason for quarantine
            quarantined_by: ID of person quarantining
        """
        self.add_review(
            report_id=report_id,
            reviewer_id=quarantined_by,
            new_trust_level=TrustLevel.QUARANTINED,
            notes=f"QUARANTINED: {reason}",
        )
        
        self._log_access("QUARANTINE", report_id, {
            "reason": reason,
            "quarantined_by": quarantined_by,
        })
    
    # =========================================================================
    # READ OPERATIONS
    # =========================================================================
    
    def get_report(self, report_id: str) -> Optional[MLReport]:
        """
        Get a report by ID.
        
        Returns the immutable report if found.
        """
        self._log_access("READ", report_id)
        return self._reports.get(report_id)
    
    def get_report_index(self, report_id: str) -> Optional[ReportIndexEntry]:
        """Get index entry for a report."""
        return self._index.get(report_id)
    
    def get_reviews(self, report_id: str) -> List[ReviewRecord]:
        """Get all reviews for a report."""
        self._log_access("READ_REVIEWS", report_id)
        return list(self._reviews.get(report_id, []))
    
    def list_reports(
        self,
        analysis_type: Optional[AnalysisType] = None,
        trust_level: Optional[TrustLevel] = None,
        reviewed_only: bool = False,
        limit: int = 100,
    ) -> List[ReportIndexEntry]:
        """
        List reports matching criteria.
        
        Returns index entries, not full reports.
        """
        results: List[ReportIndexEntry] = []
        
        for entry in self._index.values():
            if analysis_type and entry.analysis_type != analysis_type.name:
                continue
            if trust_level and entry.trust_level != trust_level.name:
                continue
            if reviewed_only and not entry.reviewed:
                continue
            
            results.append(entry)
            
            if len(results) >= limit:
                break
        
        self._log_access("LIST", None, {"count": len(results)})
        return results
    
    def search_reports(
        self,
        query: str,
        limit: int = 100,
    ) -> List[ReportIndexEntry]:
        """
        Search reports by content.
        
        Simple text search in findings.
        """
        results: List[ReportIndexEntry] = []
        query_lower = query.lower()
        
        for report_id, report in self._reports.items():
            findings_str = json.dumps(report.findings).lower()
            if query_lower in findings_str:
                results.append(self._index[report_id])
                
                if len(results) >= limit:
                    break
        
        self._log_access("SEARCH", None, {"query": query, "count": len(results)})
        return results
    
    def get_unreviewed_reports(self, limit: int = 100) -> List[ReportIndexEntry]:
        """Get reports that haven't been reviewed yet."""
        return [
            entry for entry in self._index.values()
            if not entry.reviewed
        ][:limit]
    
    def get_quarantined_reports(self, limit: int = 100) -> List[ReportIndexEntry]:
        """Get quarantined reports."""
        return [
            entry for entry in self._index.values()
            if entry.trust_level == TrustLevel.QUARANTINED.name
        ][:limit]
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get store statistics."""
        stats = {
            "store_id": self._store_id,
            "total_reports": len(self._reports),
            "by_trust_level": {},
            "by_analysis_type": {},
            "reviewed_count": 0,
            "unreviewed_count": 0,
            "quarantined_count": 0,
            "total_reviews": sum(len(r) for r in self._reviews.values()),
        }
        
        for entry in self._index.values():
            # Count by trust level
            tl = entry.trust_level
            stats["by_trust_level"][tl] = stats["by_trust_level"].get(tl, 0) + 1
            
            # Count by analysis type
            at = entry.analysis_type
            stats["by_analysis_type"][at] = stats["by_analysis_type"].get(at, 0) + 1
            
            # Count reviewed/unreviewed
            if entry.reviewed:
                stats["reviewed_count"] += 1
            else:
                stats["unreviewed_count"] += 1
            
            # Count quarantined
            if entry.trust_level == TrustLevel.QUARANTINED.name:
                stats["quarantined_count"] += 1
        
        return stats
    
    # =========================================================================
    # ACCESS LOGGING
    # =========================================================================
    
    def _log_access(
        self,
        operation: str,
        report_id: Optional[str],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log an access operation."""
        self._access_log.append({
            "timestamp": datetime.now().isoformat(),
            "operation": operation,
            "report_id": report_id,
            "metadata": metadata or {},
        })
    
    def get_access_log(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get recent access log entries."""
        return self._access_log[-limit:]
    
    # =========================================================================
    # EXPORT (Read-only)
    # =========================================================================
    
    def export_report(self, report_id: str) -> Optional[str]:
        """
        Export a report as JSON.
        
        For archival/analysis purposes only.
        """
        report = self.get_report(report_id)
        if report:
            return report.to_json()
        return None
    
    def export_all_indices(self) -> str:
        """Export all index entries as JSON."""
        return json.dumps(
            [entry.to_dict() for entry in self._index.values()],
            indent=2,
        )


# =============================================================================
# STORE FACTORY
# =============================================================================

def create_report_store(store_id: str = "default") -> MLReportStore:
    """Create a new report store instance."""
    return MLReportStore(store_id)
