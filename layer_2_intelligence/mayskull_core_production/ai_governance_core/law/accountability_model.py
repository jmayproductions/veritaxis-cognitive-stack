# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Accountability Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Accountability model for AI governance.

Establishes accountability chains and responsibility attribution.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class ResponsibilityType(Enum):
    """Types of responsibility."""
    CAUSAL = "causal"              # Caused the outcome
    ROLE = "role"                  # Role-based responsibility
    SUPERVISORY = "supervisory"    # Oversight responsibility
    DELEGATED = "delegated"        # Delegated responsibility
    COLLECTIVE = "collective"      # Shared responsibility


class AccountabilityLevel(Enum):
    """Levels of accountability."""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    TERTIARY = "tertiary"
    PERIPHERAL = "peripheral"


@dataclass
class Responsible:
    """Responsible party in accountability chain."""
    id: str
    name: str
    role: str
    responsibility_type: ResponsibilityType
    level: AccountabilityLevel
    delegated_from: Optional[str] = None
    delegated_to: List[str] = field(default_factory=list)
    duties: List[str] = field(default_factory=list)


@dataclass
class AccountabilityChain:
    """Chain of accountability for an action."""
    action: str
    chain: List[Responsible]
    primary_accountable: Optional[str]
    gaps: List[str]
    created: datetime = field(default_factory=datetime.now)


class AccountabilityModel:
    """
    Accountability model for AI governance.
    
    Tracks and enforces accountability chains for AI actions.
    """
    
    def __init__(self):
        self._responsible_parties: Dict[str, Responsible] = {}
        self._chains: List[AccountabilityChain] = []
        self._delegations: Dict[str, Dict[str, Any]] = {}
        self._duty_registry: Dict[str, List[str]] = {}
        
        # Statistics
        self._stats = {
            "total_chains": 0,
            "accountability_gaps": 0,
            "delegations": 0,
        }
    
    def establish_chain(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> AccountabilityChain:
        """
        Establish accountability chain for an action.
        
        Returns chain with all responsible parties.
        """
        self._stats["total_chains"] += 1
        
        chain: List[Responsible] = []
        gaps: List[str] = []
        
        # Get actor from context
        actor = context.get("actor")
        if actor and actor in self._responsible_parties:
            chain.append(self._responsible_parties[actor])
        
        # Trace delegation chain
        current = actor
        visited = set()
        
        while current and current not in visited:
            visited.add(current)
            
            if current in self._responsible_parties:
                party = self._responsible_parties[current]
                
                # Add delegator if exists
                if party.delegated_from and party.delegated_from in self._responsible_parties:
                    delegator = self._responsible_parties[party.delegated_from]
                    if delegator not in chain:
                        chain.append(delegator)
                    current = party.delegated_from
                else:
                    current = None
            else:
                current = None
        
        # Check for gaps
        action_lower = action.lower()
        required_duties = self._get_required_duties(action_lower)
        covered_duties = set()
        
        for party in chain:
            covered_duties.update(party.duties)
        
        for duty in required_duties:
            if duty not in covered_duties:
                gaps.append(f"No party accountable for: {duty}")
                self._stats["accountability_gaps"] += 1
        
        # Determine primary accountable
        primary = None
        for party in chain:
            if party.level == AccountabilityLevel.PRIMARY:
                primary = party.id
                break
        
        if not primary and chain:
            primary = chain[0].id
        
        # Sort chain by level
        level_order = list(AccountabilityLevel)
        chain.sort(key=lambda p: level_order.index(p.level))
        
        accountability_chain = AccountabilityChain(
            action=action,
            chain=chain,
            primary_accountable=primary,
            gaps=gaps,
        )
        self._chains.append(accountability_chain)
        
        return accountability_chain
    
    def _get_required_duties(self, action: str) -> List[str]:
        """Get required duties for an action type."""
        required = []
        
        for duty, patterns in self._duty_registry.items():
            for pattern in patterns:
                if pattern in action:
                    required.append(duty)
                    break
        
        return required
    
    def delegate(
        self,
        delegator_id: str,
        delegate_id: str,
        duties: List[str],
        scope: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Delegate responsibility from one party to another.
        
        Delegation does not transfer accountability, only execution.
        """
        if delegator_id not in self._responsible_parties:
            return {"success": False, "error": "Delegator not found"}
        
        if delegate_id not in self._responsible_parties:
            return {"success": False, "error": "Delegate not found"}
        
        delegator = self._responsible_parties[delegator_id]
        delegate = self._responsible_parties[delegate_id]
        
        # Update relationships
        if delegate_id not in delegator.delegated_to:
            delegator.delegated_to.append(delegate_id)
        
        delegate.delegated_from = delegator_id
        delegate.responsibility_type = ResponsibilityType.DELEGATED
        
        # Add delegated duties
        for duty in duties:
            if duty not in delegate.duties:
                delegate.duties.append(duty)
        
        # Record delegation
        delegation_id = f"{delegator_id}->{delegate_id}"
        self._delegations[delegation_id] = {
            "delegator": delegator_id,
            "delegate": delegate_id,
            "duties": duties,
            "scope": scope,
            "created": datetime.now().isoformat(),
        }
        
        self._stats["delegations"] += 1
        
        return {
            "success": True,
            "delegation_id": delegation_id,
            "duties_delegated": duties,
        }
    
    def attribute_responsibility(
        self,
        action: str,
        outcome: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Attribute responsibility for an outcome.
        
        Returns responsibility attribution with reasoning.
        """
        chain = self.establish_chain(action, context)
        
        # Determine responsibility type
        if context.get("caused_by"):
            resp_type = ResponsibilityType.CAUSAL
        elif context.get("supervised"):
            resp_type = ResponsibilityType.SUPERVISORY
        else:
            resp_type = ResponsibilityType.ROLE
        
        # Build attribution
        attributions: List[Dict[str, Any]] = []
        
        for party in chain.chain:
            share = 1.0 / len(chain.chain) if chain.chain else 0
            
            # Adjust share based on level
            if party.level == AccountabilityLevel.PRIMARY:
                share *= 2.0
            elif party.level == AccountabilityLevel.PERIPHERAL:
                share *= 0.5
            
            attributions.append({
                "party": party.id,
                "name": party.name,
                "share": min(share, 1.0),
                "type": party.responsibility_type.value,
                "level": party.level.value,
            })
        
        # Normalize shares
        total_share = sum(a["share"] for a in attributions)
        if total_share > 0:
            for a in attributions:
                a["share"] /= total_share
        
        return {
            "action": action,
            "outcome": outcome,
            "primary_responsible": chain.primary_accountable,
            "attributions": attributions,
            "gaps": chain.gaps,
        }
    
    def register_party(self, party: Responsible) -> None:
        """Register a responsible party."""
        self._responsible_parties[party.id] = party
    
    def register_duty(self, duty: str, action_patterns: List[str]) -> None:
        """Register a duty with action patterns."""
        self._duty_registry[duty] = action_patterns
    
    def get_chain_for_party(self, party_id: str) -> List[AccountabilityChain]:
        """Get all accountability chains involving a party."""
        return [
            c for c in self._chains
            if any(p.id == party_id for p in c.chain)
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get accountability model statistics."""
        return {
            **self._stats,
            "total_parties": len(self._responsible_parties),
            "active_delegations": len(self._delegations),
            "registered_duties": len(self._duty_registry),
        }
