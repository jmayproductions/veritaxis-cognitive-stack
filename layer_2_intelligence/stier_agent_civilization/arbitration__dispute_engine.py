# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Dispute Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class DisputeStatus(str, Enum):
    """Status of a dispute."""
    FILED = "filed"
    UNDER_REVIEW = "under_review"
    EVIDENCE_GATHERING = "evidence_gathering"
    DELIBERATION = "deliberation"
    DECIDED = "decided"
    APPEALED = "appealed"
    CLOSED = "closed"


class DisputeCategory(str, Enum):
    """Category of dispute."""
    RESOURCE_ACCESS = "resource_access"
    AUTHORITY_CLAIM = "authority_claim"
    DECISION_OVERRIDE = "decision_override"
    POLICY_VIOLATION = "policy_violation"
    PERFORMANCE_COMPLAINT = "performance_complaint"
    COLLABORATION_FAILURE = "collaboration_failure"


@dataclass
class Evidence:
    """Evidence for a dispute."""
    evidence_id: str
    submitted_by: str
    content: str
    evidence_type: str
    submitted_at: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Dispute:
    """A formal dispute."""
    dispute_id: str
    complainant: str
    respondent: str
    category: DisputeCategory
    description: str
    status: DisputeStatus = DisputeStatus.FILED
    filed_at: datetime = field(default_factory=datetime.now)
    evidence: List[Evidence] = field(default_factory=list)
    decision: Optional[str] = None
    decided_by: Optional[str] = None
    decided_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class DisputeEngine:
    """
    Manages formal disputes between agents.
    
    Provides:
    - Dispute filing
    - Evidence management
    - Decision tracking
    """
    
    def __init__(self):
        self._disputes: Dict[str, Dispute] = {}
        self._by_complainant: Dict[str, List[str]] = {}
        self._by_respondent: Dict[str, List[str]] = {}
        self._arbitrators: List[str] = []
    
    def register_arbitrator(self, arbitrator_id: str) -> None:
        """Register an arbitrator."""
        if arbitrator_id not in self._arbitrators:
            self._arbitrators.append(arbitrator_id)
    
    def file_dispute(
        self,
        complainant: str,
        respondent: str,
        category: DisputeCategory,
        description: str,
    ) -> Dispute:
        """File a new dispute."""
        dispute = Dispute(
            dispute_id=str(uuid.uuid4()),
            complainant=complainant,
            respondent=respondent,
            category=category,
            description=description,
        )
        
        self._disputes[dispute.dispute_id] = dispute
        
        if complainant not in self._by_complainant:
            self._by_complainant[complainant] = []
        self._by_complainant[complainant].append(dispute.dispute_id)
        
        if respondent not in self._by_respondent:
            self._by_respondent[respondent] = []
        self._by_respondent[respondent].append(dispute.dispute_id)
        
        return dispute
    
    def submit_evidence(
        self,
        dispute_id: str,
        submitted_by: str,
        content: str,
        evidence_type: str = "document",
    ) -> Optional[Evidence]:
        """Submit evidence for a dispute."""
        if dispute_id not in self._disputes:
            return None
        
        dispute = self._disputes[dispute_id]
        
        # Verify submitter is a party
        if submitted_by not in (dispute.complainant, dispute.respondent):
            return None
        
        evidence = Evidence(
            evidence_id=str(uuid.uuid4()),
            submitted_by=submitted_by,
            content=content,
            evidence_type=evidence_type,
            submitted_at=datetime.now(),
        )
        
        dispute.evidence.append(evidence)
        
        if dispute.status == DisputeStatus.FILED:
            dispute.status = DisputeStatus.EVIDENCE_GATHERING
        
        return evidence
    
    def start_review(self, dispute_id: str) -> bool:
        """Start formal review of dispute."""
        if dispute_id not in self._disputes:
            return False
        
        self._disputes[dispute_id].status = DisputeStatus.UNDER_REVIEW
        return True
    
    def begin_deliberation(self, dispute_id: str) -> bool:
        """Begin deliberation on dispute."""
        if dispute_id not in self._disputes:
            return False
        
        self._disputes[dispute_id].status = DisputeStatus.DELIBERATION
        return True
    
    def decide(
        self,
        dispute_id: str,
        decision: str,
        decided_by: str,
    ) -> bool:
        """Render decision on dispute."""
        if dispute_id not in self._disputes:
            return False
        
        dispute = self._disputes[dispute_id]
        dispute.status = DisputeStatus.DECIDED
        dispute.decision = decision
        dispute.decided_by = decided_by
        dispute.decided_at = datetime.now()
        
        return True
    
    def appeal(
        self,
        dispute_id: str,
        reason: str,
    ) -> bool:
        """Appeal a decision."""
        if dispute_id not in self._disputes:
            return False
        
        dispute = self._disputes[dispute_id]
        if dispute.status != DisputeStatus.DECIDED:
            return False
        
        dispute.status = DisputeStatus.APPEALED
        dispute.metadata["appeal_reason"] = reason
        dispute.metadata["appealed_at"] = datetime.now().isoformat()
        
        return True
    
    def close(self, dispute_id: str) -> bool:
        """Close a dispute."""
        if dispute_id not in self._disputes:
            return False
        
        self._disputes[dispute_id].status = DisputeStatus.CLOSED
        return True
    
    def get_dispute(self, dispute_id: str) -> Optional[Dispute]:
        """Get a dispute by ID."""
        return self._disputes.get(dispute_id)
    
    def get_disputes_for_agent(
        self,
        agent_id: str,
        as_complainant: bool = True,
        as_respondent: bool = True,
    ) -> List[Dispute]:
        """Get disputes involving an agent."""
        dispute_ids = set()
        
        if as_complainant:
            dispute_ids.update(self._by_complainant.get(agent_id, []))
        if as_respondent:
            dispute_ids.update(self._by_respondent.get(agent_id, []))
        
        return [self._disputes[did] for did in dispute_ids if did in self._disputes]
    
    def get_pending_disputes(self) -> List[Dispute]:
        """Get all pending disputes."""
        pending_statuses = {
            DisputeStatus.FILED,
            DisputeStatus.UNDER_REVIEW,
            DisputeStatus.EVIDENCE_GATHERING,
            DisputeStatus.DELIBERATION,
            DisputeStatus.APPEALED,
        }
        return [d for d in self._disputes.values() if d.status in pending_statuses]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get dispute engine statistics."""
        by_status = {}
        by_category = {}
        
        for d in self._disputes.values():
            by_status[d.status.value] = by_status.get(d.status.value, 0) + 1
            by_category[d.category.value] = by_category.get(d.category.value, 0) + 1
        
        return {
            "total_disputes": len(self._disputes),
            "by_status": by_status,
            "by_category": by_category,
            "arbitrators": len(self._arbitrators),
            "pending": len(self.get_pending_disputes()),
        }
