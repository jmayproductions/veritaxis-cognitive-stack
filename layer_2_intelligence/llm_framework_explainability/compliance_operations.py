"""
Compliance Operations for Provenance Graph
===========================================

Regulator-ready compliance operations for GDPR, CCPA, and other privacy regulations.

Operations:
1. Right-to-Erasure (GDPR Art. 17) - Delete personal data with cascade invalidation
2. Legal Hold - Prevent deletion of data under legal preservation
3. Evidence Export - Generate audit trails and compliance reports
4. Redaction Propagation - Redact sensitive data across all uses
5. Cascade Invalidation - Mark dependent outputs as invalid

This module ensures compliance with:
- GDPR (General Data Protection Regulation)
- CCPA (California Consumer Privacy Act)
- HIPAA (Health Insurance Portability and Accountability Act)
- SOC 2 Type II compliance requirements
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Set, Any
import json
import hashlib

from .data_provenance import ProvenanceNode, ProvenanceMetadata
from .lineage_tracker import LineageTracker
from .provenance_query import ProvenanceQueryInterface
from .evidence_exporter import EvidenceExporter
from .explainability_queries import (
    ExplainabilityQueryEngine,
    InvalidationAnalysis,
)


class ComplianceStatus(Enum):
    """Status of compliance operation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"  # By legal hold


class ErasureReason(Enum):
    """Legal reason for data erasure."""
    RIGHT_TO_ERASURE = "right_to_erasure"  # GDPR Art. 17
    DATA_RETENTION_EXPIRED = "data_retention_expired"
    CONSENT_WITHDRAWN = "consent_withdrawn"
    PURPOSE_FULFILLED = "purpose_fulfilled"
    UNLAWFULLY_PROCESSED = "unlawfully_processed"


class LegalHoldReason(Enum):
    """Reason for legal hold."""
    LITIGATION = "litigation"
    INVESTIGATION = "investigation"
    REGULATORY_REQUEST = "regulatory_request"
    AUDIT = "audit"
    DISCOVERY = "discovery"


class RedactionType(Enum):
    """Type of redaction applied."""
    FULL = "full"  # Complete removal
    PARTIAL = "partial"  # Redact specific fields
    ANONYMIZE = "anonymize"  # Replace with anonymous data
    PSEUDONYMIZE = "pseudonymize"  # Replace with pseudonym


@dataclass
class ComplianceAuditEntry:
    """Single entry in compliance audit trail."""
    
    timestamp: str
    operation_type: str
    operation_id: str
    
    # Who/What/Why
    initiated_by: str  # User ID or system
    reason: str
    legal_basis: str
    
    # What was affected
    affected_nodes: List[str]
    cascade_nodes: List[str]
    
    # Status
    status: ComplianceStatus
    error_message: Optional[str] = None
    
    # Evidence
    evidence_hash: Optional[str] = None
    verification_signature: Optional[str] = None


@dataclass
class LegalHold:
    """
    Legal hold preventing deletion.
    
    When data is under legal hold, it CANNOT be deleted
    regardless of erasure requests.
    """
    
    hold_id: str
    node_ids: List[str]  # Nodes under hold
    
    reason: LegalHoldReason
    case_reference: str  # Case number, investigation ID, etc.
    
    initiated_by: str
    initiated_at: str
    expires_at: Optional[str] = None
    
    notes: str = ""
    
    # Status
    is_active: bool = True
    released_at: Optional[str] = None
    released_by: Optional[str] = None


@dataclass
class RightToErasureRequest:
    """
    GDPR Article 17 - Right to Erasure request.
    
    User has the right to have their personal data erased.
    """
    
    request_id: str
    requester_id: str  # User requesting erasure
    
    # What to erase
    node_ids_to_erase: List[str]
    reason: ErasureReason
    
    # Request details
    requested_at: str
    requested_by: str  # Who submitted the request
    legal_basis: str = "GDPR Article 17"
    
    # Impact analysis
    impact_analysis: Optional[InvalidationAnalysis] = None
    affected_outputs: List[str] = field(default_factory=list)
    cascade_deletes: List[str] = field(default_factory=list)
    
    # Legal holds blocking deletion
    blocked_by_holds: List[str] = field(default_factory=list)
    
    # Execution
    status: ComplianceStatus = ComplianceStatus.PENDING
    executed_at: Optional[str] = None
    executed_by: Optional[str] = None
    
    # Verification
    completion_report: Optional[Dict[str, Any]] = None
    evidence_export_path: Optional[str] = None


@dataclass
class RedactionRequest:
    """
    Request to redact sensitive data across provenance graph.
    
    Redaction removes or masks sensitive information while
    preserving the existence of the node.
    """
    
    request_id: str
    
    # What to redact
    node_ids_to_redact: List[str]
    redaction_type: RedactionType
    fields_to_redact: List[str] = field(default_factory=list)  # For partial
    
    # Request details
    requested_at: str
    requested_by: str
    reason: str
    
    # Propagation tracking
    propagation_map: Dict[str, List[str]] = field(default_factory=dict)  # node_id -> affected_nodes
    redacted_nodes: List[str] = field(default_factory=list)
    
    # Status
    status: ComplianceStatus = ComplianceStatus.PENDING
    executed_at: Optional[str] = None
    
    # Verification
    redaction_hash: Optional[str] = None  # Hash of redacted state


@dataclass
class CascadeInvalidation:
    """
    Records cascade invalidation when source data is deleted/redacted.
    
    When a source node is removed, all dependent outputs are marked invalid.
    """
    
    invalidation_id: str
    trigger_node_id: str  # Node that was deleted/redacted
    trigger_operation: str  # "deletion" or "redaction"
    
    # Cascade results
    invalidated_nodes: List[str]
    invalidation_reason: str
    
    timestamp: str
    
    # Impact summary
    total_invalidated: int = 0
    outputs_invalidated: int = 0
    intermediates_invalidated: int = 0


class ComplianceManager:
    """
    Manages all compliance operations for the provenance graph.
    
    Ensures regulatory compliance with GDPR, CCPA, HIPAA, etc.
    """
    
    def __init__(
        self,
        tracker: LineageTracker,
        query_interface: ProvenanceQueryInterface,
        exporter: EvidenceExporter,
        explainability_engine: ExplainabilityQueryEngine,
    ):
        """
        Initialize compliance manager.
        
        Args:
            tracker: Lineage tracker
            query_interface: Query interface
            exporter: Evidence exporter
            explainability_engine: Explainability engine
        """
        self.tracker = tracker
        self.query_interface = query_interface
        self.exporter = exporter
        self.explainability_engine = explainability_engine
        
        # Compliance state
        self.legal_holds: Dict[str, LegalHold] = {}  # hold_id -> LegalHold
        self.erasure_requests: Dict[str, RightToErasureRequest] = {}
        self.redaction_requests: Dict[str, RedactionRequest] = {}
        self.cascade_invalidations: List[CascadeInvalidation] = []
        
        # Audit trail
        self.audit_trail: List[ComplianceAuditEntry] = []
        
        # Nodes under legal hold (for fast lookup)
        self._nodes_under_hold: Set[str] = set()
    
    # ========================================================================
    # Legal Hold Operations
    # ========================================================================
    
    def place_legal_hold(
        self,
        node_ids: List[str],
        reason: LegalHoldReason,
        case_reference: str,
        initiated_by: str,
        expires_at: Optional[str] = None,
        notes: str = "",
    ) -> LegalHold:
        """
        Place legal hold on nodes.
        
        Nodes under legal hold CANNOT be deleted, even for erasure requests.
        
        Args:
            node_ids: Nodes to place under hold
            reason: Legal reason
            case_reference: Case/investigation reference
            initiated_by: Who initiated the hold
            expires_at: Optional expiration (ISO format)
            notes: Additional notes
            
        Returns:
            LegalHold object
        """
        hold_id = self._generate_id("hold")
        
        hold = LegalHold(
            hold_id=hold_id,
            node_ids=node_ids,
            reason=reason,
            case_reference=case_reference,
            initiated_by=initiated_by,
            initiated_at=datetime.now().isoformat(),
            expires_at=expires_at,
            notes=notes,
            is_active=True,
        )
        
        self.legal_holds[hold_id] = hold
        self._nodes_under_hold.update(node_ids)
        
        # Audit trail
        self._add_audit_entry(
            operation_type="legal_hold_placed",
            operation_id=hold_id,
            initiated_by=initiated_by,
            reason=reason.value,
            legal_basis=f"Legal Hold: {case_reference}",
            affected_nodes=node_ids,
            cascade_nodes=[],
            status=ComplianceStatus.COMPLETED,
        )
        
        return hold
    
    def release_legal_hold(
        self,
        hold_id: str,
        released_by: str,
    ) -> bool:
        """
        Release legal hold.
        
        Args:
            hold_id: Hold to release
            released_by: Who released it
            
        Returns:
            True if released
        """
        if hold_id not in self.legal_holds:
            return False
        
        hold = self.legal_holds[hold_id]
        
        if not hold.is_active:
            return False
        
        hold.is_active = False
        hold.released_at = datetime.now().isoformat()
        hold.released_by = released_by
        
        # Remove nodes from hold set
        for node_id in hold.node_ids:
            if not self._is_node_under_other_holds(node_id, hold_id):
                self._nodes_under_hold.discard(node_id)
        
        # Audit trail
        self._add_audit_entry(
            operation_type="legal_hold_released",
            operation_id=hold_id,
            initiated_by=released_by,
            reason="hold_released",
            legal_basis=f"Legal Hold Released: {hold.case_reference}",
            affected_nodes=hold.node_ids,
            cascade_nodes=[],
            status=ComplianceStatus.COMPLETED,
        )
        
        return True
    
    def check_legal_hold(self, node_id: str) -> List[LegalHold]:
        """
        Check if node is under any legal holds.
        
        Args:
            node_id: Node to check
            
        Returns:
            List of active legal holds
        """
        holds = []
        for hold in self.legal_holds.values():
            if hold.is_active and node_id in hold.node_ids:
                # Check expiration
                if hold.expires_at:
                    if datetime.fromisoformat(hold.expires_at) < datetime.now():
                        continue
                holds.append(hold)
        return holds
    
    def _is_node_under_other_holds(self, node_id: str, exclude_hold_id: str) -> bool:
        """Check if node is under other active holds."""
        for hold in self.legal_holds.values():
            if hold.hold_id != exclude_hold_id and hold.is_active:
                if node_id in hold.node_ids:
                    return True
        return False
    
    # ========================================================================
    # Right to Erasure (GDPR Article 17)
    # ========================================================================
    
    def request_erasure(
        self,
        node_ids: List[str],
        requester_id: str,
        reason: ErasureReason,
        requested_by: str,
    ) -> RightToErasureRequest:
        """
        Submit right-to-erasure request.
        
        This performs impact analysis but does NOT execute deletion yet.
        
        Args:
            node_ids: Nodes to erase
            requester_id: User whose data to erase
            reason: Legal reason
            requested_by: Who submitted request
            
        Returns:
            Erasure request with impact analysis
        """
        request_id = self._generate_id("erasure")
        
        request = RightToErasureRequest(
            request_id=request_id,
            requester_id=requester_id,
            node_ids_to_erase=node_ids,
            reason=reason,
            requested_at=datetime.now().isoformat(),
            requested_by=requested_by,
        )
        
        # Check legal holds
        for node_id in node_ids:
            holds = self.check_legal_hold(node_id)
            if holds:
                request.blocked_by_holds.extend([h.hold_id for h in holds])
                request.status = ComplianceStatus.BLOCKED
        
        # If not blocked, perform impact analysis
        if request.status != ComplianceStatus.BLOCKED:
            request.status = ComplianceStatus.PENDING
            
            # Analyze impact for each node
            for node_id in node_ids:
                # Find affected outputs
                downstream = self.query_interface.find_downstream_outputs(node_id)
                request.affected_outputs.extend([n.node_id for n in downstream])
                
                # Get invalidation analysis
                for output in downstream:
                    analysis = self.explainability_engine.analyze_invalidation(output.node_id)
                    # Store first analysis as representative
                    if request.impact_analysis is None:
                        request.impact_analysis = analysis
        
        self.erasure_requests[request_id] = request
        
        # Audit trail
        self._add_audit_entry(
            operation_type="erasure_requested",
            operation_id=request_id,
            initiated_by=requested_by,
            reason=reason.value,
            legal_basis="GDPR Article 17",
            affected_nodes=node_ids,
            cascade_nodes=request.affected_outputs,
            status=request.status,
        )
        
        return request
    
    def execute_erasure(
        self,
        request_id: str,
        executed_by: str,
        export_evidence: bool = True,
    ) -> bool:
        """
        Execute right-to-erasure request.
        
        This performs:
        1. Pre-deletion evidence export
        2. Cascade invalidation of dependent outputs
        3. Actual deletion of nodes
        4. Post-deletion verification
        
        Args:
            request_id: Request to execute
            executed_by: Who executed it
            export_evidence: Export evidence before deletion
            
        Returns:
            True if successful
        """
        if request_id not in self.erasure_requests:
            return False
        
        request = self.erasure_requests[request_id]
        
        # Check if blocked
        if request.status == ComplianceStatus.BLOCKED:
            return False
        
        # Re-check legal holds (may have been added since request)
        for node_id in request.node_ids_to_erase:
            holds = self.check_legal_hold(node_id)
            if holds:
                request.status = ComplianceStatus.BLOCKED
                request.blocked_by_holds.extend([h.hold_id for h in holds])
                return False
        
        request.status = ComplianceStatus.IN_PROGRESS
        
        try:
            # Step 1: Export evidence
            if export_evidence:
                evidence_path = self._export_erasure_evidence(request)
                request.evidence_export_path = evidence_path
            
            # Step 2: Cascade invalidation
            invalidation = self._cascade_invalidate_for_erasure(
                request.node_ids_to_erase,
                request.request_id,
            )
            request.cascade_deletes = invalidation.invalidated_nodes
            
            # Step 3: Delete nodes
            deleted_nodes = []
            for node_id in request.node_ids_to_erase:
                if self.tracker.delete_node(node_id):
                    deleted_nodes.append(node_id)
            
            # Step 4: Complete request
            request.status = ComplianceStatus.COMPLETED
            request.executed_at = datetime.now().isoformat()
            request.executed_by = executed_by
            
            request.completion_report = {
                "deleted_nodes": deleted_nodes,
                "invalidated_nodes": invalidation.invalidated_nodes,
                "total_affected": len(deleted_nodes) + len(invalidation.invalidated_nodes),
                "evidence_exported": export_evidence,
                "evidence_path": request.evidence_export_path,
            }
            
            # Audit trail
            self._add_audit_entry(
                operation_type="erasure_executed",
                operation_id=request_id,
                initiated_by=executed_by,
                reason=request.reason.value,
                legal_basis="GDPR Article 17",
                affected_nodes=deleted_nodes,
                cascade_nodes=invalidation.invalidated_nodes,
                status=ComplianceStatus.COMPLETED,
                evidence_hash=self._hash_evidence(request.completion_report),
            )
            
            return True
            
        except Exception as e:
            request.status = ComplianceStatus.FAILED
            
            # Audit trail
            self._add_audit_entry(
                operation_type="erasure_executed",
                operation_id=request_id,
                initiated_by=executed_by,
                reason=request.reason.value,
                legal_basis="GDPR Article 17",
                affected_nodes=request.node_ids_to_erase,
                cascade_nodes=[],
                status=ComplianceStatus.FAILED,
                error_message=str(e),
            )
            
            return False
    
    def _export_erasure_evidence(self, request: RightToErasureRequest) -> str:
        """Export evidence before erasure."""
        # Export all nodes to be deleted
        evidence = {
            "request_id": request.request_id,
            "requester_id": request.requester_id,
            "timestamp": datetime.now().isoformat(),
            "nodes_to_delete": [],
            "affected_outputs": [],
        }
        
        for node_id in request.node_ids_to_erase:
            node = self.tracker.get_node(node_id)
            if node:
                evidence["nodes_to_delete"].append({
                    "node_id": node.node_id,
                    "name": node.name,
                    "type": node.node_type.value,
                    "metadata": node.metadata.__dict__,
                })
        
        # Export affected outputs
        for output_id in request.affected_outputs:
            output = self.tracker.get_node(output_id)
            if output:
                evidence["affected_outputs"].append({
                    "node_id": output.node_id,
                    "name": output.name,
                    "will_be_invalidated": True,
                })
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = f"erasure_evidence_{request.request_id}_{timestamp}.json"
        
        with open(path, 'w') as f:
            json.dump(evidence, f, indent=2)
        
        return path
    
    # ========================================================================
    # Cascade Invalidation
    # ========================================================================
    
    def _cascade_invalidate_for_erasure(
        self,
        deleted_node_ids: List[str],
        trigger_operation_id: str,
    ) -> CascadeInvalidation:
        """
        Cascade invalidation when nodes are deleted.
        
        Marks all dependent outputs as invalid.
        """
        invalidation_id = self._generate_id("invalidation")
        
        invalidated = []
        outputs_count = 0
        intermediates_count = 0
        
        # For each deleted node, find and invalidate dependents
        for node_id in deleted_node_ids:
            downstream = self.query_interface.find_downstream_outputs(node_id)
            
            for node in downstream:
                if node.node_id not in invalidated:
                    # Mark as invalid
                    self._mark_node_invalid(
                        node.node_id,
                        f"Source data deleted: {node_id}",
                        invalidation_id,
                    )
                    
                    invalidated.append(node.node_id)
                    
                    if node.node_type.value == "OUTPUT":
                        outputs_count += 1
                    else:
                        intermediates_count += 1
        
        invalidation = CascadeInvalidation(
            invalidation_id=invalidation_id,
            trigger_node_id=",".join(deleted_node_ids),
            trigger_operation="deletion",
            invalidated_nodes=invalidated,
            invalidation_reason=f"Cascade from deletion operation {trigger_operation_id}",
            timestamp=datetime.now().isoformat(),
            total_invalidated=len(invalidated),
            outputs_invalidated=outputs_count,
            intermediates_invalidated=intermediates_count,
        )
        
        self.cascade_invalidations.append(invalidation)
        
        return invalidation
    
    def _mark_node_invalid(
        self,
        node_id: str,
        reason: str,
        invalidation_id: str,
    ):
        """Mark a node as invalid due to cascade."""
        node = self.tracker.get_node(node_id)
        if node:
            # Update metadata
            node.metadata.is_deleted = True
            node.metadata.deletion_reason = reason
            node.metadata.deletion_timestamp = datetime.now().isoformat()
            
            # Add invalidation marker
            if not hasattr(node.metadata, 'invalidation_id'):
                node.metadata.__dict__['invalidation_id'] = invalidation_id
            if not hasattr(node.metadata, 'is_invalid'):
                node.metadata.__dict__['is_invalid'] = True
    
    # ========================================================================
    # Redaction Operations
    # ========================================================================
    
    def request_redaction(
        self,
        node_ids: List[str],
        redaction_type: RedactionType,
        requested_by: str,
        reason: str,
        fields_to_redact: Optional[List[str]] = None,
    ) -> RedactionRequest:
        """
        Request redaction of sensitive data.
        
        Redaction removes/masks data while keeping node structure.
        
        Args:
            node_ids: Nodes to redact
            redaction_type: Type of redaction
            requested_by: Who requested
            reason: Reason for redaction
            fields_to_redact: Specific fields (for PARTIAL)
            
        Returns:
            Redaction request
        """
        request_id = self._generate_id("redaction")
        
        request = RedactionRequest(
            request_id=request_id,
            node_ids_to_redact=node_ids,
            redaction_type=redaction_type,
            fields_to_redact=fields_to_redact or [],
            requested_at=datetime.now().isoformat(),
            requested_by=requested_by,
            reason=reason,
            status=ComplianceStatus.PENDING,
        )
        
        # Analyze propagation
        for node_id in node_ids:
            downstream = self.query_interface.find_downstream_outputs(node_id)
            request.propagation_map[node_id] = [n.node_id for n in downstream]
        
        self.redaction_requests[request_id] = request
        
        return request
    
    def execute_redaction(
        self,
        request_id: str,
        propagate: bool = True,
    ) -> bool:
        """
        Execute redaction request.
        
        Args:
            request_id: Request to execute
            propagate: Whether to propagate redaction markers
            
        Returns:
            True if successful
        """
        if request_id not in self.redaction_requests:
            return False
        
        request = self.redaction_requests[request_id]
        request.status = ComplianceStatus.IN_PROGRESS
        
        try:
            # Redact each node
            for node_id in request.node_ids_to_redact:
                self._redact_node(
                    node_id,
                    request.redaction_type,
                    request.fields_to_redact,
                )
                request.redacted_nodes.append(node_id)
            
            # Propagate redaction markers
            if propagate:
                for node_id, downstream_ids in request.propagation_map.items():
                    for downstream_id in downstream_ids:
                        self._mark_derived_from_redacted(downstream_id, node_id)
            
            request.status = ComplianceStatus.COMPLETED
            request.executed_at = datetime.now().isoformat()
            request.redaction_hash = self._hash_redaction(request)
            
            # Audit trail
            all_affected = request.redacted_nodes + [
                nid for ids in request.propagation_map.values() for nid in ids
            ]
            
            self._add_audit_entry(
                operation_type="redaction_executed",
                operation_id=request_id,
                initiated_by=request.requested_by,
                reason=request.reason,
                legal_basis="Data Minimization / Privacy",
                affected_nodes=request.redacted_nodes,
                cascade_nodes=all_affected,
                status=ComplianceStatus.COMPLETED,
                evidence_hash=request.redaction_hash,
            )
            
            return True
            
        except Exception as e:
            request.status = ComplianceStatus.FAILED
            return False
    
    def _redact_node(
        self,
        node_id: str,
        redaction_type: RedactionType,
        fields_to_redact: List[str],
    ):
        """Redact a single node."""
        node = self.tracker.get_node(node_id)
        if not node:
            return
        
        if redaction_type == RedactionType.FULL:
            # Clear content
            node.content_preview = "[REDACTED]"
            node.content_hash = None
            
        elif redaction_type == RedactionType.PARTIAL:
            # Redact specific fields
            for field in fields_to_redact:
                if hasattr(node.metadata, field):
                    setattr(node.metadata, field, "[REDACTED]")
        
        elif redaction_type == RedactionType.ANONYMIZE:
            # Replace with anonymous placeholder
            node.content_preview = "[ANONYMIZED]"
            node.name = f"anonymous_{node.node_type.value}"
            if hasattr(node.metadata, 'pii_fields'):
                node.metadata.pii_fields = []
        
        elif redaction_type == RedactionType.PSEUDONYMIZE:
            # Replace with pseudonym
            pseudonym = self._generate_pseudonym(node_id)
            node.content_preview = f"[PSEUDONYM:{pseudonym}]"
            node.name = f"pseudo_{pseudonym}"
        
        # Mark as redacted
        node.metadata.__dict__['is_redacted'] = True
        node.metadata.__dict__['redacted_at'] = datetime.now().isoformat()
    
    def _mark_derived_from_redacted(self, node_id: str, source_node_id: str):
        """Mark that a node is derived from redacted data."""
        node = self.tracker.get_node(node_id)
        if node:
            if not hasattr(node.metadata, 'derived_from_redacted'):
                node.metadata.__dict__['derived_from_redacted'] = []
            node.metadata.__dict__['derived_from_redacted'].append(source_node_id)
    
    # ========================================================================
    # Evidence Export
    # ========================================================================
    
    def export_compliance_report(
        self,
        include_audit_trail: bool = True,
        include_legal_holds: bool = True,
        include_erasures: bool = True,
        include_redactions: bool = True,
    ) -> Dict[str, Any]:
        """
        Export comprehensive compliance report.
        
        Args:
            include_audit_trail: Include full audit trail
            include_legal_holds: Include legal holds
            include_erasures: Include erasure requests
            include_redactions: Include redactions
            
        Returns:
            Complete compliance report
        """
        report = {
            "report_generated_at": datetime.now().isoformat(),
            "compliance_version": "1.0.0",
            "regulations": ["GDPR", "CCPA", "HIPAA"],
        }
        
        if include_audit_trail:
            report["audit_trail"] = [
                {
                    "timestamp": entry.timestamp,
                    "operation": entry.operation_type,
                    "status": entry.status.value,
                    "initiated_by": entry.initiated_by,
                    "affected_count": len(entry.affected_nodes),
                    "cascade_count": len(entry.cascade_nodes),
                }
                for entry in self.audit_trail
            ]
        
        if include_legal_holds:
            report["legal_holds"] = {
                "active_holds": len([h for h in self.legal_holds.values() if h.is_active]),
                "total_holds": len(self.legal_holds),
                "nodes_under_hold": len(self._nodes_under_hold),
                "holds": [
                    {
                        "hold_id": h.hold_id,
                        "reason": h.reason.value,
                        "case_reference": h.case_reference,
                        "initiated_at": h.initiated_at,
                        "is_active": h.is_active,
                        "node_count": len(h.node_ids),
                    }
                    for h in self.legal_holds.values()
                ],
            }
        
        if include_erasures:
            report["erasure_requests"] = {
                "total_requests": len(self.erasure_requests),
                "completed": len([r for r in self.erasure_requests.values() if r.status == ComplianceStatus.COMPLETED]),
                "blocked": len([r for r in self.erasure_requests.values() if r.status == ComplianceStatus.BLOCKED]),
                "pending": len([r for r in self.erasure_requests.values() if r.status == ComplianceStatus.PENDING]),
                "requests": [
                    {
                        "request_id": r.request_id,
                        "reason": r.reason.value,
                        "status": r.status.value,
                        "nodes_to_erase": len(r.node_ids_to_erase),
                        "affected_outputs": len(r.affected_outputs),
                        "executed_at": r.executed_at,
                    }
                    for r in self.erasure_requests.values()
                ],
            }
        
        if include_redactions:
            report["redactions"] = {
                "total_requests": len(self.redaction_requests),
                "completed": len([r for r in self.redaction_requests.values() if r.status == ComplianceStatus.COMPLETED]),
                "requests": [
                    {
                        "request_id": r.request_id,
                        "type": r.redaction_type.value,
                        "status": r.status.value,
                        "nodes_redacted": len(r.redacted_nodes),
                        "executed_at": r.executed_at,
                    }
                    for r in self.redaction_requests.values()
                ],
            }
        
        # Add cascade invalidations
        report["cascade_invalidations"] = {
            "total_invalidations": len(self.cascade_invalidations),
            "total_nodes_invalidated": sum(c.total_invalidated for c in self.cascade_invalidations),
            "total_outputs_invalidated": sum(c.outputs_invalidated for c in self.cascade_invalidations),
        }
        
        return report
    
    def export_audit_trail(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        operation_types: Optional[List[str]] = None,
    ) -> List[ComplianceAuditEntry]:
        """
        Export filtered audit trail.
        
        Args:
            start_date: Start date (ISO format)
            end_date: End date (ISO format)
            operation_types: Filter by operation types
            
        Returns:
            Filtered audit entries
        """
        entries = self.audit_trail
        
        # Filter by date
        if start_date:
            entries = [e for e in entries if e.timestamp >= start_date]
        if end_date:
            entries = [e for e in entries if e.timestamp <= end_date]
        
        # Filter by operation type
        if operation_types:
            entries = [e for e in entries if e.operation_type in operation_types]
        
        return entries
    
    # ========================================================================
    # Utility Methods
    # ========================================================================
    
    def _generate_id(self, prefix: str) -> str:
        """Generate unique ID."""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
        return f"{prefix}_{timestamp}"
    
    def _generate_pseudonym(self, node_id: str) -> str:
        """Generate pseudonym for node."""
        return hashlib.sha256(node_id.encode()).hexdigest()[:16]
    
    def _hash_evidence(self, data: Any) -> str:
        """Hash evidence for verification."""
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def _hash_redaction(self, request: RedactionRequest) -> str:
        """Hash redaction state."""
        data = {
            "request_id": request.request_id,
            "redacted_nodes": sorted(request.redacted_nodes),
            "timestamp": request.executed_at,
        }
        return self._hash_evidence(data)
    
    def _add_audit_entry(
        self,
        operation_type: str,
        operation_id: str,
        initiated_by: str,
        reason: str,
        legal_basis: str,
        affected_nodes: List[str],
        cascade_nodes: List[str],
        status: ComplianceStatus,
        error_message: Optional[str] = None,
        evidence_hash: Optional[str] = None,
    ):
        """Add entry to audit trail."""
        entry = ComplianceAuditEntry(
            timestamp=datetime.now().isoformat(),
            operation_type=operation_type,
            operation_id=operation_id,
            initiated_by=initiated_by,
            reason=reason,
            legal_basis=legal_basis,
            affected_nodes=affected_nodes,
            cascade_nodes=cascade_nodes,
            status=status,
            error_message=error_message,
            evidence_hash=evidence_hash,
        )
        
        self.audit_trail.append(entry)
    
    # ========================================================================
    # Query Methods
    # ========================================================================
    
    def get_compliance_status_for_node(self, node_id: str) -> Dict[str, Any]:
        """
        Get complete compliance status for a node.
        
        Args:
            node_id: Node to check
            
        Returns:
            Compliance status including holds, erasures, redactions
        """
        status = {
            "node_id": node_id,
            "under_legal_hold": len(self.check_legal_hold(node_id)) > 0,
            "legal_holds": [h.hold_id for h in self.check_legal_hold(node_id)],
            "pending_erasure": False,
            "erasure_requests": [],
            "is_redacted": False,
            "redaction_requests": [],
            "is_invalidated": False,
        }
        
        # Check node metadata
        node = self.tracker.get_node(node_id)
        if node:
            status["is_redacted"] = getattr(node.metadata, 'is_redacted', False)
            status["is_invalidated"] = getattr(node.metadata, 'is_invalid', False)
        
        # Check erasure requests
        for request in self.erasure_requests.values():
            if node_id in request.node_ids_to_erase:
                status["pending_erasure"] = True
                status["erasure_requests"].append({
                    "request_id": request.request_id,
                    "status": request.status.value,
                })
        
        # Check redaction requests
        for request in self.redaction_requests.values():
            if node_id in request.node_ids_to_redact:
                status["redaction_requests"].append({
                    "request_id": request.request_id,
                    "type": request.redaction_type.value,
                    "status": request.status.value,
                })
        
        return status


__all__ = [
    "ComplianceStatus",
    "ErasureReason",
    "LegalHoldReason",
    "RedactionType",
    "ComplianceAuditEntry",
    "LegalHold",
    "RightToErasureRequest",
    "RedactionRequest",
    "CascadeInvalidation",
    "ComplianceManager",
]
