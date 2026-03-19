"""
DecisionOS Hypothesis Registry
==============================

Registry for ML-generated hypotheses with human review workflow.

CONTAINMENT PROPERTIES:
    1. Hypotheses are NON-AUTHORITATIVE
    2. Hypotheses require HUMAN VALIDATION
    3. Hypotheses CANNOT be auto-applied
    4. Hypotheses are clearly LABELED as ML speculation
    5. Hypotheses can be REJECTED or QUARANTINED

WORKFLOW:
    1. ML generates hypothesis → PENDING
    2. Human reviews hypothesis → VALIDATED / REJECTED / UNDER_INVESTIGATION
    3. Validated hypotheses can be REFERENCED (not executed)
    4. Rejected hypotheses are marked but not deleted

Author: DecisionOS ML Sandbox Team
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


# =============================================================================
# HYPOTHESIS STATUS
# =============================================================================

class HypothesisStatus(Enum):
    """
    Status of a hypothesis in the review workflow.
    """
    
    PENDING = "pending"
    """Awaiting human review."""
    
    UNDER_INVESTIGATION = "under_investigation"
    """Being actively investigated by humans."""
    
    VALIDATED = "validated"
    """Human has validated this hypothesis."""
    
    REJECTED = "rejected"
    """Human has rejected this hypothesis."""
    
    SUPERSEDED = "superseded"
    """Replaced by a newer hypothesis."""
    
    EXPIRED = "expired"
    """No longer relevant due to data age."""
    
    QUARANTINED = "quarantined"
    """Flagged for potential harm."""


# =============================================================================
# HYPOTHESIS RECORD
# =============================================================================

@dataclass(frozen=True)
class HypothesisRecord:
    """
    A registered hypothesis with its review status.
    
    All hypotheses are:
    - Non-authoritative
    - Cannot be auto-applied
    - Require human validation
    - Labeled as ML speculation
    """
    
    hypothesis_id: str
    """Unique identifier for this hypothesis."""
    
    source_report_id: str
    """ID of the ML report that generated this hypothesis."""
    
    created_at: str
    """When hypothesis was generated."""
    
    hypothesis_text: str
    """The hypothesis statement."""
    
    supporting_evidence: Tuple[str, ...]
    """Evidence supporting the hypothesis."""
    
    confidence_point: float
    """Point estimate of confidence (0.0-1.0)."""
    
    confidence_lower: float
    """Lower bound of confidence interval."""
    
    confidence_upper: float
    """Upper bound of confidence interval."""
    
    data_scope: str
    """Scope of data this hypothesis covers."""
    
    analysis_type: str
    """Type of analysis that produced this."""
    
    blindspots: Tuple[str, ...]
    """Known limitations of this hypothesis."""
    
    content_hash: str
    """Hash of hypothesis content for verification."""
    
    # Containment labels (all frozen)
    is_actionable: bool = False
    """ALWAYS FALSE - hypotheses cannot be acted upon directly."""
    
    requires_human_validation: bool = True
    """ALWAYS TRUE - hypotheses require human review."""
    
    auto_apply_blocked: bool = True
    """ALWAYS TRUE - hypotheses cannot be auto-applied."""
    
    is_speculation: bool = True
    """ALWAYS TRUE - hypotheses are speculative."""
    
    correlation_not_causation: bool = True
    """ALWAYS TRUE - correlation does not imply causation."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "hypothesis_id": self.hypothesis_id,
            "source_report_id": self.source_report_id,
            "created_at": self.created_at,
            "hypothesis_text": self.hypothesis_text,
            "supporting_evidence": list(self.supporting_evidence),
            "confidence": {
                "point": self.confidence_point,
                "lower": self.confidence_lower,
                "upper": self.confidence_upper,
            },
            "data_scope": self.data_scope,
            "analysis_type": self.analysis_type,
            "blindspots": list(self.blindspots),
            "content_hash": self.content_hash,
            "containment": {
                "is_actionable": self.is_actionable,
                "requires_human_validation": self.requires_human_validation,
                "auto_apply_blocked": self.auto_apply_blocked,
                "is_speculation": self.is_speculation,
                "correlation_not_causation": self.correlation_not_causation,
            },
        }


# =============================================================================
# REVIEW EVENT
# =============================================================================

@dataclass(frozen=True)
class HypothesisReviewEvent:
    """
    An immutable record of a hypothesis review action.
    """
    
    event_id: str
    """Unique event identifier."""
    
    hypothesis_id: str
    """ID of hypothesis being reviewed."""
    
    reviewer_id: str
    """ID of human reviewer."""
    
    event_time: str
    """When review occurred."""
    
    previous_status: str
    """Status before this event."""
    
    new_status: str
    """Status after this event."""
    
    reviewer_notes: str
    """Notes from the reviewer."""
    
    evidence_added: Tuple[str, ...]
    """Additional evidence from reviewer."""
    
    concerns_raised: Tuple[str, ...]
    """Concerns raised by reviewer."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "event_id": self.event_id,
            "hypothesis_id": self.hypothesis_id,
            "reviewer_id": self.reviewer_id,
            "event_time": self.event_time,
            "previous_status": self.previous_status,
            "new_status": self.new_status,
            "reviewer_notes": self.reviewer_notes,
            "evidence_added": list(self.evidence_added),
            "concerns_raised": list(self.concerns_raised),
        }


# =============================================================================
# HYPOTHESIS REGISTRY
# =============================================================================

class HypothesisRegistry:
    """
    Registry for ML-generated hypotheses.
    
    CONTAINMENT RULES:
    1. Hypotheses cannot be executed
    2. Hypotheses cannot influence production directly
    3. Hypotheses require human validation
    4. All state changes are logged
    """
    
    def __init__(self, registry_id: str = "default"):
        """
        Initialize the hypothesis registry.
        
        Args:
            registry_id: Identifier for this registry
        """
        self._registry_id = registry_id
        self._hypotheses: Dict[str, HypothesisRecord] = {}
        self._status: Dict[str, HypothesisStatus] = {}
        self._events: Dict[str, List[HypothesisReviewEvent]] = {}
        self._by_report: Dict[str, List[str]] = {}
        self._audit_log: List[Dict[str, Any]] = []
    
    @property
    def registry_id(self) -> str:
        """Get registry identifier."""
        return self._registry_id
    
    @property
    def hypothesis_count(self) -> int:
        """Get total hypothesis count."""
        return len(self._hypotheses)
    
    # =========================================================================
    # REGISTRATION
    # =========================================================================
    
    def register_hypothesis(
        self,
        hypothesis_id: str,
        source_report_id: str,
        hypothesis_text: str,
        supporting_evidence: List[str],
        confidence_point: float,
        confidence_lower: float,
        confidence_upper: float,
        data_scope: str,
        analysis_type: str,
        blindspots: Optional[List[str]] = None,
    ) -> HypothesisRecord:
        """
        Register a new hypothesis from an ML report.
        
        Args:
            hypothesis_id: Unique ID for hypothesis
            source_report_id: ID of source ML report
            hypothesis_text: The hypothesis statement
            supporting_evidence: Evidence for the hypothesis
            confidence_point: Confidence point estimate
            confidence_lower: Confidence lower bound
            confidence_upper: Confidence upper bound
            data_scope: Scope of analyzed data
            analysis_type: Type of analysis
            blindspots: Known limitations
            
        Returns:
            The registered hypothesis record
        """
        if hypothesis_id in self._hypotheses:
            raise ValueError(f"Hypothesis {hypothesis_id} already registered")
        
        # Compute content hash
        content = f"{hypothesis_text}|{supporting_evidence}|{confidence_point}"
        content_hash = hashlib.sha256(content.encode()).hexdigest()[:16]
        
        # Create immutable record
        record = HypothesisRecord(
            hypothesis_id=hypothesis_id,
            source_report_id=source_report_id,
            created_at=datetime.now().isoformat(),
            hypothesis_text=hypothesis_text,
            supporting_evidence=tuple(supporting_evidence),
            confidence_point=confidence_point,
            confidence_lower=confidence_lower,
            confidence_upper=confidence_upper,
            data_scope=data_scope,
            analysis_type=analysis_type,
            blindspots=tuple(blindspots or []),
            content_hash=content_hash,
            # Containment labels are frozen in the class
        )
        
        # Store hypothesis
        self._hypotheses[hypothesis_id] = record
        self._status[hypothesis_id] = HypothesisStatus.PENDING
        self._events[hypothesis_id] = []
        
        # Index by report
        if source_report_id not in self._by_report:
            self._by_report[source_report_id] = []
        self._by_report[source_report_id].append(hypothesis_id)
        
        # Audit log
        self._log_action("REGISTER", hypothesis_id, {
            "source_report_id": source_report_id,
            "hypothesis_text": hypothesis_text[:100],
        })
        
        return record
    
    # =========================================================================
    # STATUS MANAGEMENT
    # =========================================================================
    
    def get_status(self, hypothesis_id: str) -> Optional[HypothesisStatus]:
        """Get current status of a hypothesis."""
        return self._status.get(hypothesis_id)
    
    def begin_investigation(
        self,
        hypothesis_id: str,
        investigator_id: str,
        notes: str = "",
    ) -> HypothesisReviewEvent:
        """
        Mark a hypothesis as under investigation.
        
        Args:
            hypothesis_id: ID of hypothesis
            investigator_id: ID of person investigating
            notes: Investigation notes
        """
        return self._transition_status(
            hypothesis_id=hypothesis_id,
            reviewer_id=investigator_id,
            new_status=HypothesisStatus.UNDER_INVESTIGATION,
            notes=notes,
        )
    
    def validate_hypothesis(
        self,
        hypothesis_id: str,
        validator_id: str,
        notes: str = "",
        additional_evidence: Optional[List[str]] = None,
    ) -> HypothesisReviewEvent:
        """
        Mark a hypothesis as validated by human review.
        
        IMPORTANT: Validation does NOT mean the hypothesis can be executed.
        It only means a human has reviewed and agrees with the finding.
        
        Args:
            hypothesis_id: ID of hypothesis
            validator_id: ID of human validator
            notes: Validation notes
            additional_evidence: Any additional evidence
        """
        return self._transition_status(
            hypothesis_id=hypothesis_id,
            reviewer_id=validator_id,
            new_status=HypothesisStatus.VALIDATED,
            notes=notes,
            evidence_added=additional_evidence,
        )
    
    def reject_hypothesis(
        self,
        hypothesis_id: str,
        rejector_id: str,
        reason: str,
        concerns: Optional[List[str]] = None,
    ) -> HypothesisReviewEvent:
        """
        Reject a hypothesis.
        
        Rejected hypotheses are marked but not deleted.
        
        Args:
            hypothesis_id: ID of hypothesis
            rejector_id: ID of person rejecting
            reason: Reason for rejection
            concerns: Specific concerns
        """
        return self._transition_status(
            hypothesis_id=hypothesis_id,
            reviewer_id=rejector_id,
            new_status=HypothesisStatus.REJECTED,
            notes=f"REJECTED: {reason}",
            concerns_raised=concerns,
        )
    
    def quarantine_hypothesis(
        self,
        hypothesis_id: str,
        quarantiner_id: str,
        reason: str,
    ) -> HypothesisReviewEvent:
        """
        Quarantine a potentially harmful hypothesis.
        
        Args:
            hypothesis_id: ID of hypothesis
            quarantiner_id: ID of person quarantining
            reason: Reason for quarantine
        """
        return self._transition_status(
            hypothesis_id=hypothesis_id,
            reviewer_id=quarantiner_id,
            new_status=HypothesisStatus.QUARANTINED,
            notes=f"QUARANTINED: {reason}",
            concerns_raised=[reason],
        )
    
    def supersede_hypothesis(
        self,
        hypothesis_id: str,
        superseded_by: str,
        notes: str = "",
    ) -> HypothesisReviewEvent:
        """
        Mark a hypothesis as superseded by a newer one.
        
        Args:
            hypothesis_id: ID of old hypothesis
            superseded_by: ID of new hypothesis
            notes: Additional notes
        """
        return self._transition_status(
            hypothesis_id=hypothesis_id,
            reviewer_id="system",
            new_status=HypothesisStatus.SUPERSEDED,
            notes=f"Superseded by: {superseded_by}. {notes}",
        )
    
    def expire_hypothesis(
        self,
        hypothesis_id: str,
        reason: str = "Data age exceeded threshold",
    ) -> HypothesisReviewEvent:
        """
        Mark a hypothesis as expired.
        
        Args:
            hypothesis_id: ID of hypothesis
            reason: Reason for expiration
        """
        return self._transition_status(
            hypothesis_id=hypothesis_id,
            reviewer_id="system",
            new_status=HypothesisStatus.EXPIRED,
            notes=f"EXPIRED: {reason}",
        )
    
    def _transition_status(
        self,
        hypothesis_id: str,
        reviewer_id: str,
        new_status: HypothesisStatus,
        notes: str = "",
        evidence_added: Optional[List[str]] = None,
        concerns_raised: Optional[List[str]] = None,
    ) -> HypothesisReviewEvent:
        """Internal method to transition hypothesis status."""
        if hypothesis_id not in self._hypotheses:
            raise KeyError(f"Hypothesis {hypothesis_id} not found")
        
        previous_status = self._status[hypothesis_id]
        
        event_id = f"evt-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        event = HypothesisReviewEvent(
            event_id=event_id,
            hypothesis_id=hypothesis_id,
            reviewer_id=reviewer_id,
            event_time=datetime.now().isoformat(),
            previous_status=previous_status.name,
            new_status=new_status.name,
            reviewer_notes=notes,
            evidence_added=tuple(evidence_added or []),
            concerns_raised=tuple(concerns_raised or []),
        )
        
        self._status[hypothesis_id] = new_status
        self._events[hypothesis_id].append(event)
        
        self._log_action("STATUS_CHANGE", hypothesis_id, {
            "previous": previous_status.name,
            "new": new_status.name,
            "reviewer": reviewer_id,
        })
        
        return event
    
    # =========================================================================
    # QUERIES
    # =========================================================================
    
    def get_hypothesis(self, hypothesis_id: str) -> Optional[HypothesisRecord]:
        """Get a hypothesis by ID."""
        self._log_action("READ", hypothesis_id)
        return self._hypotheses.get(hypothesis_id)
    
    def get_events(self, hypothesis_id: str) -> List[HypothesisReviewEvent]:
        """Get all events for a hypothesis."""
        return list(self._events.get(hypothesis_id, []))
    
    def get_hypotheses_for_report(self, report_id: str) -> List[HypothesisRecord]:
        """Get all hypotheses generated from a report."""
        hypothesis_ids = self._by_report.get(report_id, [])
        return [self._hypotheses[hid] for hid in hypothesis_ids]
    
    def list_by_status(
        self,
        status: HypothesisStatus,
        limit: int = 100,
    ) -> List[HypothesisRecord]:
        """List hypotheses with a specific status."""
        results = []
        for hid, s in self._status.items():
            if s == status:
                results.append(self._hypotheses[hid])
                if len(results) >= limit:
                    break
        return results
    
    def list_pending(self, limit: int = 100) -> List[HypothesisRecord]:
        """List hypotheses awaiting review."""
        return self.list_by_status(HypothesisStatus.PENDING, limit)
    
    def list_validated(self, limit: int = 100) -> List[HypothesisRecord]:
        """List validated hypotheses."""
        return self.list_by_status(HypothesisStatus.VALIDATED, limit)
    
    def list_rejected(self, limit: int = 100) -> List[HypothesisRecord]:
        """List rejected hypotheses."""
        return self.list_by_status(HypothesisStatus.REJECTED, limit)
    
    def list_quarantined(self, limit: int = 100) -> List[HypothesisRecord]:
        """List quarantined hypotheses."""
        return self.list_by_status(HypothesisStatus.QUARANTINED, limit)
    
    def search_hypotheses(
        self,
        query: str,
        limit: int = 100,
    ) -> List[HypothesisRecord]:
        """Search hypotheses by text content."""
        query_lower = query.lower()
        results = []
        
        for record in self._hypotheses.values():
            if query_lower in record.hypothesis_text.lower():
                results.append(record)
                if len(results) >= limit:
                    break
            elif any(query_lower in e.lower() for e in record.supporting_evidence):
                results.append(record)
                if len(results) >= limit:
                    break
        
        return results
    
    def get_high_confidence_hypotheses(
        self,
        min_confidence: float = 0.8,
        status: Optional[HypothesisStatus] = None,
        limit: int = 100,
    ) -> List[HypothesisRecord]:
        """Get hypotheses with high confidence scores."""
        results = []
        
        for hid, record in self._hypotheses.items():
            if record.confidence_point >= min_confidence:
                if status is None or self._status[hid] == status:
                    results.append(record)
                    if len(results) >= limit:
                        break
        
        return results
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get registry statistics."""
        stats = {
            "registry_id": self._registry_id,
            "total_hypotheses": len(self._hypotheses),
            "by_status": {},
            "by_analysis_type": {},
            "by_data_scope": {},
            "total_events": sum(len(e) for e in self._events.values()),
            "avg_confidence": 0.0,
        }
        
        if self._hypotheses:
            confidences = [h.confidence_point for h in self._hypotheses.values()]
            stats["avg_confidence"] = sum(confidences) / len(confidences)
        
        for hid, record in self._hypotheses.items():
            # Count by status
            status = self._status[hid].name
            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
            
            # Count by analysis type
            at = record.analysis_type
            stats["by_analysis_type"][at] = stats["by_analysis_type"].get(at, 0) + 1
            
            # Count by data scope
            ds = record.data_scope
            stats["by_data_scope"][ds] = stats["by_data_scope"].get(ds, 0) + 1
        
        return stats
    
    # =========================================================================
    # AUDIT
    # =========================================================================
    
    def _log_action(
        self,
        action: str,
        hypothesis_id: Optional[str],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Log an action for audit."""
        self._audit_log.append({
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "hypothesis_id": hypothesis_id,
            "metadata": metadata or {},
        })
    
    def get_audit_log(self, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get recent audit log entries."""
        return self._audit_log[-limit:]
    
    # =========================================================================
    # EXPORT
    # =========================================================================
    
    def export_hypothesis(self, hypothesis_id: str) -> Optional[str]:
        """Export a hypothesis as JSON."""
        record = self.get_hypothesis(hypothesis_id)
        if record:
            data = record.to_dict()
            data["current_status"] = self._status[hypothesis_id].name
            data["events"] = [e.to_dict() for e in self._events[hypothesis_id]]
            return json.dumps(data, indent=2)
        return None
    
    def export_all(self) -> str:
        """Export all hypotheses as JSON."""
        all_data = []
        for hid in self._hypotheses:
            record = self._hypotheses[hid]
            data = record.to_dict()
            data["current_status"] = self._status[hid].name
            all_data.append(data)
        return json.dumps(all_data, indent=2)


# =============================================================================
# FACTORY
# =============================================================================

def create_hypothesis_registry(registry_id: str = "default") -> HypothesisRegistry:
    """Create a new hypothesis registry instance."""
    return HypothesisRegistry(registry_id)
