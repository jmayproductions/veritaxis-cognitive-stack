# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Authority Model
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class AuthorityScope(str, Enum):
    """Scope of authority."""
    FULL = "full"
    DOMAIN = "domain"
    RESOURCE = "resource"
    ACTION = "action"
    TEMPORAL = "temporal"


class AuthorityType(str, Enum):
    """Type of authority grant."""
    DELEGATED = "delegated"
    INHERENT = "inherent"
    TEMPORARY = "temporary"
    CONDITIONAL = "conditional"


@dataclass
class AuthorityGrant:
    """A grant of authority."""
    grant_id: str
    grantor_id: str
    grantee_id: str
    authority_scope: AuthorityScope
    authority_type: AuthorityType
    scope_target: Optional[str] = None  # domain/resource/action name
    permissions: Set[str] = field(default_factory=set)
    can_delegate: bool = False
    delegation_depth: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    conditions: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthorityChain:
    """Chain of authority from source to target."""
    chain_id: str
    grants: List[AuthorityGrant]
    effective_permissions: Set[str]
    effective_scope: AuthorityScope
    depth: int


class AuthorityModel:
    """
    Model for authority management.
    
    Provides:
    - Authority grants
    - Authority delegation
    - Authority chains
    """
    
    def __init__(self):
        self._grants: Dict[str, AuthorityGrant] = {}
        self._by_grantee: Dict[str, List[str]] = {}
        self._by_grantor: Dict[str, List[str]] = {}
        self._delegation_chains: Dict[str, List[str]] = {}
    
    def grant_authority(
        self,
        grantor_id: str,
        grantee_id: str,
        scope: AuthorityScope,
        permissions: Set[str],
        authority_type: AuthorityType = AuthorityType.DELEGATED,
        scope_target: Optional[str] = None,
        can_delegate: bool = False,
        delegation_depth: int = 0,
        expires_at: Optional[datetime] = None,
    ) -> AuthorityGrant:
        """Grant authority to an agent."""
        # Check if grantor can delegate
        if authority_type == AuthorityType.DELEGATED:
            if not self._can_delegate(grantor_id, permissions):
                raise ValueError("Grantor cannot delegate these permissions")
        
        grant = AuthorityGrant(
            grant_id=str(uuid.uuid4()),
            grantor_id=grantor_id,
            grantee_id=grantee_id,
            authority_scope=scope,
            authority_type=authority_type,
            scope_target=scope_target,
            permissions=permissions,
            can_delegate=can_delegate,
            delegation_depth=delegation_depth,
            expires_at=expires_at,
        )
        
        self._grants[grant.grant_id] = grant
        
        if grantee_id not in self._by_grantee:
            self._by_grantee[grantee_id] = []
        self._by_grantee[grantee_id].append(grant.grant_id)
        
        if grantor_id not in self._by_grantor:
            self._by_grantor[grantor_id] = []
        self._by_grantor[grantor_id].append(grant.grant_id)
        
        return grant
    
    def revoke_authority(self, grant_id: str) -> bool:
        """Revoke an authority grant."""
        if grant_id not in self._grants:
            return False
        
        grant = self._grants[grant_id]
        
        # Remove from indices
        if grant.grantee_id in self._by_grantee:
            self._by_grantee[grant.grantee_id].remove(grant_id)
        if grant.grantor_id in self._by_grantor:
            self._by_grantor[grant.grantor_id].remove(grant_id)
        
        del self._grants[grant_id]
        return True
    
    def get_grants_for_agent(self, agent_id: str) -> List[AuthorityGrant]:
        """Get all authority grants for an agent."""
        grant_ids = self._by_grantee.get(agent_id, [])
        now = datetime.now()
        
        grants = []
        for gid in grant_ids:
            grant = self._grants.get(gid)
            if grant and (not grant.expires_at or grant.expires_at > now):
                grants.append(grant)
        
        return grants
    
    def get_effective_permissions(self, agent_id: str) -> Set[str]:
        """Get all effective permissions for an agent."""
        permissions = set()
        grants = self.get_grants_for_agent(agent_id)
        
        for grant in grants:
            permissions.update(grant.permissions)
        
        return permissions
    
    def has_authority(
        self,
        agent_id: str,
        permission: str,
        scope: Optional[AuthorityScope] = None,
        scope_target: Optional[str] = None,
    ) -> bool:
        """Check if agent has specific authority."""
        grants = self.get_grants_for_agent(agent_id)
        
        for grant in grants:
            # Check permission
            if permission not in grant.permissions and "*" not in grant.permissions:
                continue
            
            # Check scope if specified
            if scope and grant.authority_scope != scope:
                if grant.authority_scope != AuthorityScope.FULL:
                    continue
            
            # Check scope target if specified
            if scope_target and grant.scope_target:
                if grant.scope_target != scope_target and grant.scope_target != "*":
                    continue
            
            return True
        
        return False
    
    def _can_delegate(self, agent_id: str, permissions: Set[str]) -> bool:
        """Check if agent can delegate permissions."""
        grants = self.get_grants_for_agent(agent_id)
        
        for grant in grants:
            if not grant.can_delegate:
                continue
            
            if grant.delegation_depth <= 0:
                continue
            
            if grant.permissions.issuperset(permissions):
                return True
            
            if "*" in grant.permissions:
                return True
        
        return False
    
    def get_authority_chain(
        self,
        agent_id: str,
        permission: str,
    ) -> Optional[AuthorityChain]:
        """Get the authority chain for a permission."""
        chain_grants = []
        current_id = agent_id
        visited = set()
        
        while current_id and current_id not in visited:
            visited.add(current_id)
            grants = self.get_grants_for_agent(current_id)
            
            for grant in grants:
                if permission in grant.permissions or "*" in grant.permissions:
                    chain_grants.append(grant)
                    current_id = grant.grantor_id
                    break
            else:
                break
        
        if not chain_grants:
            return None
        
        return AuthorityChain(
            chain_id=str(uuid.uuid4()),
            grants=chain_grants,
            effective_permissions={permission},
            effective_scope=chain_grants[0].authority_scope,
            depth=len(chain_grants),
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """Get authority model statistics."""
        now = datetime.now()
        active = sum(
            1 for g in self._grants.values()
            if not g.expires_at or g.expires_at > now
        )
        
        return {
            "total_grants": len(self._grants),
            "active_grants": active,
            "grantees": len(self._by_grantee),
            "grantors": len(self._by_grantor),
            "by_type": {
                at.value: sum(
                    1 for g in self._grants.values()
                    if g.authority_type == at
                )
                for at in AuthorityType
            },
        }
