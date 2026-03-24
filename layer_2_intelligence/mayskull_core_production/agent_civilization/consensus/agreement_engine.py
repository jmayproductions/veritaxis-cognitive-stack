# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Agreement Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class AgreementStatus(str, Enum):
    """Status of an agreement."""
    DRAFT = "draft"
    PENDING = "pending"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"
    EXPIRED = "expired"
    BREACHED = "breached"


class AgreementType(str, Enum):
    """Types of agreements."""
    BILATERAL = "bilateral"
    MULTILATERAL = "multilateral"
    COALITION = "coalition"
    SERVICE = "service"
    COOPERATION = "cooperation"


@dataclass
class AgreementTerm:
    """A term of an agreement."""
    term_id: str
    description: str
    obligated_parties: List[str]
    enforcement: str
    penalty_on_breach: Optional[str] = None
    is_mandatory: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Agreement:
    """A formal agreement between agents."""
    agreement_id: str
    title: str
    agreement_type: AgreementType
    parties: Set[str]
    terms: List[AgreementTerm]
    status: AgreementStatus = AgreementStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.now)
    effective_from: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    signed_by: Set[str] = field(default_factory=set)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BreachRecord:
    """Record of agreement breach."""
    breach_id: str
    agreement_id: str
    term_id: str
    breaching_party: str
    description: str
    detected_at: datetime
    resolved: bool = False
    resolution: Optional[str] = None


class AgreementEngine:
    """
    Agreement management engine.
    
    Provides:
    - Agreement creation
    - Signature management
    - Breach tracking
    """
    
    def __init__(self):
        self._agreements: Dict[str, Agreement] = {}
        self._breaches: Dict[str, BreachRecord] = {}
        self._by_party: Dict[str, List[str]] = {}  # party -> agreement_ids
    
    def create_agreement(
        self,
        title: str,
        parties: List[str],
        agreement_type: AgreementType = AgreementType.BILATERAL,
        expires_at: Optional[datetime] = None,
    ) -> Agreement:
        """Create a new agreement."""
        agreement = Agreement(
            agreement_id=str(uuid.uuid4()),
            title=title,
            agreement_type=agreement_type,
            parties=set(parties),
            terms=[],
            expires_at=expires_at,
        )
        
        self._agreements[agreement.agreement_id] = agreement
        
        for party in parties:
            if party not in self._by_party:
                self._by_party[party] = []
            self._by_party[party].append(agreement.agreement_id)
        
        return agreement
    
    def add_term(
        self,
        agreement_id: str,
        description: str,
        obligated_parties: List[str],
        enforcement: str,
        penalty_on_breach: Optional[str] = None,
        is_mandatory: bool = True,
    ) -> Optional[AgreementTerm]:
        """Add a term to an agreement."""
        if agreement_id not in self._agreements:
            return None
        
        agreement = self._agreements[agreement_id]
        
        if agreement.status != AgreementStatus.DRAFT:
            return None
        
        term = AgreementTerm(
            term_id=str(uuid.uuid4()),
            description=description,
            obligated_parties=obligated_parties,
            enforcement=enforcement,
            penalty_on_breach=penalty_on_breach,
            is_mandatory=is_mandatory,
        )
        
        agreement.terms.append(term)
        return term
    
    def sign(
        self,
        agreement_id: str,
        party: str,
    ) -> bool:
        """Sign an agreement."""
        if agreement_id not in self._agreements:
            return False
        
        agreement = self._agreements[agreement_id]
        
        if party not in agreement.parties:
            return False
        
        agreement.signed_by.add(party)
        
        # Check if all parties signed
        if agreement.signed_by == agreement.parties:
            agreement.status = AgreementStatus.ACTIVE
            agreement.effective_from = datetime.now()
        elif agreement.status == AgreementStatus.DRAFT:
            agreement.status = AgreementStatus.PENDING
        
        return True
    
    def suspend(
        self,
        agreement_id: str,
        reason: str,
    ) -> bool:
        """Suspend an agreement."""
        if agreement_id not in self._agreements:
            return False
        
        agreement = self._agreements[agreement_id]
        
        if agreement.status != AgreementStatus.ACTIVE:
            return False
        
        agreement.status = AgreementStatus.SUSPENDED
        agreement.metadata["suspension_reason"] = reason
        agreement.metadata["suspended_at"] = datetime.now().isoformat()
        
        return True
    
    def resume(self, agreement_id: str) -> bool:
        """Resume a suspended agreement."""
        if agreement_id not in self._agreements:
            return False
        
        agreement = self._agreements[agreement_id]
        
        if agreement.status != AgreementStatus.SUSPENDED:
            return False
        
        agreement.status = AgreementStatus.ACTIVE
        agreement.metadata["resumed_at"] = datetime.now().isoformat()
        
        return True
    
    def terminate(
        self,
        agreement_id: str,
        reason: str,
    ) -> bool:
        """Terminate an agreement."""
        if agreement_id not in self._agreements:
            return False
        
        agreement = self._agreements[agreement_id]
        agreement.status = AgreementStatus.TERMINATED
        agreement.metadata["termination_reason"] = reason
        agreement.metadata["terminated_at"] = datetime.now().isoformat()
        
        return True
    
    def report_breach(
        self,
        agreement_id: str,
        term_id: str,
        breaching_party: str,
        description: str,
    ) -> Optional[BreachRecord]:
        """Report a breach of agreement."""
        if agreement_id not in self._agreements:
            return None
        
        agreement = self._agreements[agreement_id]
        
        # Verify term exists
        term_found = False
        for term in agreement.terms:
            if term.term_id == term_id:
                term_found = True
                break
        
        if not term_found:
            return None
        
        breach = BreachRecord(
            breach_id=str(uuid.uuid4()),
            agreement_id=agreement_id,
            term_id=term_id,
            breaching_party=breaching_party,
            description=description,
            detected_at=datetime.now(),
        )
        
        self._breaches[breach.breach_id] = breach
        agreement.status = AgreementStatus.BREACHED
        
        return breach
    
    def resolve_breach(
        self,
        breach_id: str,
        resolution: str,
    ) -> bool:
        """Resolve a breach."""
        if breach_id not in self._breaches:
            return False
        
        breach = self._breaches[breach_id]
        breach.resolved = True
        breach.resolution = resolution
        
        # Check if all breaches resolved
        agreement_id = breach.agreement_id
        unresolved = [
            b for b in self._breaches.values()
            if b.agreement_id == agreement_id and not b.resolved
        ]
        
        if not unresolved and agreement_id in self._agreements:
            self._agreements[agreement_id].status = AgreementStatus.ACTIVE
        
        return True
    
    def get_agreements_for_party(
        self,
        party: str,
        active_only: bool = False,
    ) -> List[Agreement]:
        """Get agreements for a party."""
        agreement_ids = self._by_party.get(party, [])
        agreements = [
            self._agreements[aid] for aid in agreement_ids
            if aid in self._agreements
        ]
        
        if active_only:
            agreements = [a for a in agreements if a.status == AgreementStatus.ACTIVE]
        
        return agreements
    
    def check_compliance(
        self,
        agreement_id: str,
        party: str,
    ) -> Dict[str, bool]:
        """Check compliance of a party with agreement terms."""
        if agreement_id not in self._agreements:
            return {}
        
        agreement = self._agreements[agreement_id]
        compliance = {}
        
        for term in agreement.terms:
            if party in term.obligated_parties:
                # Check for breaches
                breaches = [
                    b for b in self._breaches.values()
                    if b.agreement_id == agreement_id
                    and b.term_id == term.term_id
                    and b.breaching_party == party
                    and not b.resolved
                ]
                compliance[term.term_id] = len(breaches) == 0
        
        return compliance
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agreement engine statistics."""
        by_status = {}
        by_type = {}
        
        for agreement in self._agreements.values():
            by_status[agreement.status.value] = by_status.get(agreement.status.value, 0) + 1
            by_type[agreement.agreement_type.value] = by_type.get(agreement.agreement_type.value, 0) + 1
        
        return {
            "total_agreements": len(self._agreements),
            "active": sum(1 for a in self._agreements.values() if a.status == AgreementStatus.ACTIVE),
            "breaches": len(self._breaches),
            "unresolved_breaches": sum(1 for b in self._breaches.values() if not b.resolved),
            "by_status": by_status,
            "by_type": by_type,
        }
