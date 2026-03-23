# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Responsibility Map
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class ResponsibilityScope(str, Enum):
    """Scope of responsibility."""
    FULL = "full"
    PARTIAL = "partial"
    ADVISORY = "advisory"
    TEMPORARY = "temporary"
    DELEGATED = "delegated"


class ResponsibilityType(str, Enum):
    """Types of responsibility."""
    OPERATIONAL = "operational"
    FINANCIAL = "financial"
    TECHNICAL = "technical"
    ETHICAL = "ethical"
    SAFETY = "safety"
    COMPLIANCE = "compliance"


@dataclass
class ResponsibilityNode:
    """A node of responsibility."""
    node_id: str
    agent_id: str
    responsibility_type: ResponsibilityType
    scope: ResponsibilityScope
    description: str
    domain: str
    accountable_to: Optional[str] = None
    can_delegate: bool = True
    is_active: bool = True
    assigned_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResponsibilityTransfer:
    """A transfer of responsibility."""
    transfer_id: str
    from_agent: str
    to_agent: str
    node_id: str
    reason: str
    transferred_at: datetime
    is_permanent: bool = False
    expires_at: Optional[datetime] = None


class ResponsibilityMap:
    """
    Responsibility mapping and tracking.
    
    Provides:
    - Responsibility assignment
    - Accountability tracking
    - Transfer management
    """
    
    def __init__(self):
        self._nodes: Dict[str, ResponsibilityNode] = {}
        self._by_agent: Dict[str, List[str]] = {}  # agent_id -> node_ids
        self._by_domain: Dict[str, List[str]] = {}  # domain -> node_ids
        self._transfers: List[ResponsibilityTransfer] = []
        self._accountability_chain: Dict[str, str] = {}  # node_id -> accountable_agent
    
    def assign(
        self,
        agent_id: str,
        responsibility_type: ResponsibilityType,
        domain: str,
        description: str,
        scope: ResponsibilityScope = ResponsibilityScope.FULL,
        accountable_to: Optional[str] = None,
    ) -> ResponsibilityNode:
        """Assign responsibility to an agent."""
        node = ResponsibilityNode(
            node_id=str(uuid.uuid4()),
            agent_id=agent_id,
            responsibility_type=responsibility_type,
            scope=scope,
            description=description,
            domain=domain,
            accountable_to=accountable_to,
        )
        
        self._nodes[node.node_id] = node
        
        if agent_id not in self._by_agent:
            self._by_agent[agent_id] = []
        self._by_agent[agent_id].append(node.node_id)
        
        if domain not in self._by_domain:
            self._by_domain[domain] = []
        self._by_domain[domain].append(node.node_id)
        
        if accountable_to:
            self._accountability_chain[node.node_id] = accountable_to
        
        return node
    
    def transfer(
        self,
        node_id: str,
        to_agent: str,
        reason: str,
        is_permanent: bool = False,
        expires_at: Optional[datetime] = None,
    ) -> Optional[ResponsibilityTransfer]:
        """Transfer responsibility to another agent."""
        if node_id not in self._nodes:
            return None
        
        node = self._nodes[node_id]
        
        if not node.can_delegate and not is_permanent:
            return None
        
        from_agent = node.agent_id
        
        transfer = ResponsibilityTransfer(
            transfer_id=str(uuid.uuid4()),
            from_agent=from_agent,
            to_agent=to_agent,
            node_id=node_id,
            reason=reason,
            transferred_at=datetime.now(),
            is_permanent=is_permanent,
            expires_at=expires_at,
        )
        
        self._transfers.append(transfer)
        
        # Update node
        if from_agent in self._by_agent:
            self._by_agent[from_agent].remove(node_id)
        if to_agent not in self._by_agent:
            self._by_agent[to_agent] = []
        self._by_agent[to_agent].append(node_id)
        
        node.agent_id = to_agent
        if not is_permanent:
            node.scope = ResponsibilityScope.DELEGATED
        
        return transfer
    
    def revoke(self, node_id: str) -> bool:
        """Revoke a responsibility."""
        if node_id not in self._nodes:
            return False
        
        node = self._nodes[node_id]
        node.is_active = False
        
        return True
    
    def get_responsibilities(
        self,
        agent_id: str,
        active_only: bool = True,
    ) -> List[ResponsibilityNode]:
        """Get responsibilities for an agent."""
        node_ids = self._by_agent.get(agent_id, [])
        nodes = [self._nodes[nid] for nid in node_ids if nid in self._nodes]
        
        if active_only:
            nodes = [n for n in nodes if n.is_active]
        
        return nodes
    
    def get_responsible_agent(
        self,
        domain: str,
        responsibility_type: Optional[ResponsibilityType] = None,
    ) -> Optional[str]:
        """Get agent responsible for a domain."""
        node_ids = self._by_domain.get(domain, [])
        
        for nid in node_ids:
            node = self._nodes.get(nid)
            if not node or not node.is_active:
                continue
            
            if responsibility_type and node.responsibility_type != responsibility_type:
                continue
            
            return node.agent_id
        
        return None
    
    def get_accountability_chain(self, node_id: str) -> List[str]:
        """Get chain of accountability."""
        chain = []
        current = node_id
        
        while current:
            if current in self._nodes:
                chain.append(self._nodes[current].agent_id)
            
            current_agent = self._accountability_chain.get(current)
            if not current_agent:
                break
            
            # Find node for accountable agent
            current = None
            for nid, acc in self._accountability_chain.items():
                node = self._nodes.get(nid)
                if node and node.agent_id == current_agent:
                    current = nid
                    break
        
        return chain
    
    def is_responsible_for(
        self,
        agent_id: str,
        domain: str,
        responsibility_type: Optional[ResponsibilityType] = None,
    ) -> bool:
        """Check if agent is responsible for domain."""
        nodes = self.get_responsibilities(agent_id)
        
        for node in nodes:
            if node.domain == domain:
                if responsibility_type and node.responsibility_type != responsibility_type:
                    continue
                return True
        
        return False
    
    def get_transfer_history(
        self,
        agent_id: Optional[str] = None,
        node_id: Optional[str] = None,
    ) -> List[ResponsibilityTransfer]:
        """Get transfer history."""
        transfers = self._transfers
        
        if agent_id:
            transfers = [
                t for t in transfers
                if t.from_agent == agent_id or t.to_agent == agent_id
            ]
        
        if node_id:
            transfers = [t for t in transfers if t.node_id == node_id]
        
        return transfers
    
    def get_stats(self) -> Dict[str, Any]:
        """Get responsibility map statistics."""
        by_type = {}
        by_scope = {}
        
        for node in self._nodes.values():
            t = node.responsibility_type.value
            s = node.scope.value
            by_type[t] = by_type.get(t, 0) + 1
            by_scope[s] = by_scope.get(s, 0) + 1
        
        return {
            "total_responsibilities": len(self._nodes),
            "active": sum(1 for n in self._nodes.values() if n.is_active),
            "transfers": len(self._transfers),
            "by_type": by_type,
            "by_scope": by_scope,
            "domains": len(self._by_domain),
        }
