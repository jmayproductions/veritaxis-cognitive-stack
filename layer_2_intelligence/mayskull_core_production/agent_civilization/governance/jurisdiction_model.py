# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Jurisdiction Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class JurisdictionType(str, Enum):
    """Types of jurisdiction."""
    EXCLUSIVE = "exclusive"
    SHARED = "shared"
    DELEGATED = "delegated"
    ADVISORY = "advisory"
    FALLBACK = "fallback"


class JurisdictionStatus(str, Enum):
    """Status of a jurisdiction."""
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REVOKED = "revoked"
    CONTESTED = "contested"


@dataclass
class Jurisdiction:
    """A jurisdiction definition."""
    jurisdiction_id: str
    name: str
    jurisdiction_type: JurisdictionType
    holder_id: str
    domain: str
    resources: Set[str] = field(default_factory=set)
    actions: Set[str] = field(default_factory=set)
    status: JurisdictionStatus = JurisdictionStatus.ACTIVE
    priority: int = 50
    parent_jurisdiction: Optional[str] = None
    child_jurisdictions: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class JurisdictionClaim:
    """A claim on jurisdiction."""
    claim_id: str
    claimant_id: str
    jurisdiction_id: str
    claim_type: str
    reason: str
    evidence: Dict[str, Any]
    status: str = "pending"
    created_at: datetime = field(default_factory=datetime.now)


class JurisdictionModel:
    """
    Model for jurisdiction management.
    
    Provides:
    - Jurisdiction definitions
    - Conflict resolution
    - Hierarchy management
    """
    
    def __init__(self):
        self._jurisdictions: Dict[str, Jurisdiction] = {}
        self._by_holder: Dict[str, List[str]] = {}
        self._by_domain: Dict[str, List[str]] = {}
        self._claims: Dict[str, JurisdictionClaim] = {}
        self._conflicts: List[Dict[str, Any]] = []
    
    def create_jurisdiction(
        self,
        name: str,
        holder_id: str,
        domain: str,
        jurisdiction_type: JurisdictionType = JurisdictionType.EXCLUSIVE,
        resources: Optional[Set[str]] = None,
        actions: Optional[Set[str]] = None,
        priority: int = 50,
        parent_jurisdiction: Optional[str] = None,
    ) -> Jurisdiction:
        """Create a new jurisdiction."""
        jurisdiction = Jurisdiction(
            jurisdiction_id=str(uuid.uuid4()),
            name=name,
            jurisdiction_type=jurisdiction_type,
            holder_id=holder_id,
            domain=domain,
            resources=resources or set(),
            actions=actions or set(),
            priority=priority,
            parent_jurisdiction=parent_jurisdiction,
        )
        
        # Check for conflicts with exclusive jurisdictions
        conflicts = self._check_conflicts(jurisdiction)
        if conflicts:
            self._conflicts.extend(conflicts)
        
        self._jurisdictions[jurisdiction.jurisdiction_id] = jurisdiction
        
        if holder_id not in self._by_holder:
            self._by_holder[holder_id] = []
        self._by_holder[holder_id].append(jurisdiction.jurisdiction_id)
        
        if domain not in self._by_domain:
            self._by_domain[domain] = []
        self._by_domain[domain].append(jurisdiction.jurisdiction_id)
        
        # Update parent if specified
        if parent_jurisdiction and parent_jurisdiction in self._jurisdictions:
            self._jurisdictions[parent_jurisdiction].child_jurisdictions.append(
                jurisdiction.jurisdiction_id
            )
        
        return jurisdiction
    
    def get_jurisdiction(self, jurisdiction_id: str) -> Optional[Jurisdiction]:
        """Get a jurisdiction by ID."""
        return self._jurisdictions.get(jurisdiction_id)
    
    def get_jurisdictions_for_holder(
        self,
        holder_id: str,
    ) -> List[Jurisdiction]:
        """Get all jurisdictions for a holder."""
        jur_ids = self._by_holder.get(holder_id, [])
        return [
            self._jurisdictions[jid] for jid in jur_ids
            if jid in self._jurisdictions
        ]
    
    def get_jurisdictions_for_domain(
        self,
        domain: str,
    ) -> List[Jurisdiction]:
        """Get all jurisdictions for a domain."""
        jur_ids = self._by_domain.get(domain, [])
        return [
            self._jurisdictions[jid] for jid in jur_ids
            if jid in self._jurisdictions
        ]
    
    def has_jurisdiction(
        self,
        agent_id: str,
        domain: str,
        resource: Optional[str] = None,
        action: Optional[str] = None,
    ) -> bool:
        """Check if agent has jurisdiction."""
        jurisdictions = self.get_jurisdictions_for_holder(agent_id)
        
        for jur in jurisdictions:
            if jur.status != JurisdictionStatus.ACTIVE:
                continue
            
            if jur.domain != domain and jur.domain != "*":
                continue
            
            if resource and jur.resources:
                if resource not in jur.resources and "*" not in jur.resources:
                    continue
            
            if action and jur.actions:
                if action not in jur.actions and "*" not in jur.actions:
                    continue
            
            return True
        
        return False
    
    def resolve_jurisdiction(
        self,
        domain: str,
        resource: Optional[str] = None,
        action: Optional[str] = None,
    ) -> Optional[str]:
        """Resolve which holder has jurisdiction."""
        jurisdictions = self.get_jurisdictions_for_domain(domain)
        
        # Filter by status
        active = [
            j for j in jurisdictions
            if j.status == JurisdictionStatus.ACTIVE
        ]
        
        if not active:
            return None
        
        # Filter by resource and action
        matching = []
        for jur in active:
            if resource and jur.resources:
                if resource not in jur.resources and "*" not in jur.resources:
                    continue
            if action and jur.actions:
                if action not in jur.actions and "*" not in jur.actions:
                    continue
            matching.append(jur)
        
        if not matching:
            return None
        
        # Sort by priority and type
        matching.sort(
            key=lambda j: (
                j.priority,
                j.jurisdiction_type == JurisdictionType.EXCLUSIVE,
            ),
            reverse=True,
        )
        
        return matching[0].holder_id
    
    def _check_conflicts(self, jurisdiction: Jurisdiction) -> List[Dict[str, Any]]:
        """Check for jurisdiction conflicts."""
        conflicts = []
        
        existing = self.get_jurisdictions_for_domain(jurisdiction.domain)
        
        for existing_jur in existing:
            if existing_jur.status != JurisdictionStatus.ACTIVE:
                continue
            
            # Check for exclusive conflicts
            if (existing_jur.jurisdiction_type == JurisdictionType.EXCLUSIVE or
                jurisdiction.jurisdiction_type == JurisdictionType.EXCLUSIVE):
                
                # Check resource overlap
                if jurisdiction.resources and existing_jur.resources:
                    overlap = jurisdiction.resources & existing_jur.resources
                    if overlap:
                        conflicts.append({
                            "type": "resource_overlap",
                            "jurisdiction_1": existing_jur.jurisdiction_id,
                            "jurisdiction_2": jurisdiction.jurisdiction_id,
                            "overlap": list(overlap),
                        })
                
                # Check action overlap
                if jurisdiction.actions and existing_jur.actions:
                    overlap = jurisdiction.actions & existing_jur.actions
                    if overlap:
                        conflicts.append({
                            "type": "action_overlap",
                            "jurisdiction_1": existing_jur.jurisdiction_id,
                            "jurisdiction_2": jurisdiction.jurisdiction_id,
                            "overlap": list(overlap),
                        })
        
        return conflicts
    
    def file_claim(
        self,
        claimant_id: str,
        jurisdiction_id: str,
        claim_type: str,
        reason: str,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> JurisdictionClaim:
        """File a claim on jurisdiction."""
        claim = JurisdictionClaim(
            claim_id=str(uuid.uuid4()),
            claimant_id=claimant_id,
            jurisdiction_id=jurisdiction_id,
            claim_type=claim_type,
            reason=reason,
            evidence=evidence or {},
        )
        
        self._claims[claim.claim_id] = claim
        
        # Mark jurisdiction as contested
        if jurisdiction_id in self._jurisdictions:
            self._jurisdictions[jurisdiction_id].status = JurisdictionStatus.CONTESTED
        
        return claim
    
    def get_stats(self) -> Dict[str, Any]:
        """Get jurisdiction model statistics."""
        active = sum(
            1 for j in self._jurisdictions.values()
            if j.status == JurisdictionStatus.ACTIVE
        )
        
        return {
            "total_jurisdictions": len(self._jurisdictions),
            "active_jurisdictions": active,
            "holders": len(self._by_holder),
            "domains": len(self._by_domain),
            "pending_claims": sum(
                1 for c in self._claims.values()
                if c.status == "pending"
            ),
            "conflicts": len(self._conflicts),
        }
