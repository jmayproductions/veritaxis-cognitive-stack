"""
AuthorityAnchors Engine v1.0.0

Authority control management with delegation,
permissions, and cryptographic proofs.
"""

import asyncio
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
from uuid import uuid4

from .schemas import (
    AuthorityAnchor,
    AuthorityLevel,
    IdentityType,
    IdentityState,
    NamespaceScope,
)


class AuthorityAnchorsEngine:
    """
    Authority control management engine.
    
    Provides:
    - Authority anchor creation
    - Authority delegation
    - Permission management
    - Scope control
    - Authority proofs
    - Authority chains
    """
    
    def __init__(self):
        # Storage
        self._anchors: Dict[str, AuthorityAnchor] = {}
        self._by_identity: Dict[str, List[str]] = {}  # identity_id -> [anchor_ids]
        self._by_authority_level: Dict[str, List[str]] = {}  # level -> [anchor_ids]
        self._delegation_chains: Dict[str, List[str]] = {}  # parent -> [children]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_authority_anchor(
        self,
        anchor_name: str,
        identity_id: str,
        identity_type: IdentityType,
        authority_level: AuthorityLevel,
        scope: NamespaceScope,
        namespaces: Optional[List[str]] = None,
        delegated_from: Optional[str] = None,
        can_delegate: bool = False,
        permissions: Optional[Set[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuthorityAnchor:
        """
        Create authority anchor.
        
        Args:
            anchor_name: Name of authority anchor
            identity_id: Bound identity ID
            identity_type: Type of identity
            authority_level: Level of authority
            scope: Authority scope
            namespaces: Controlled namespaces
            delegated_from: Parent authority anchor
            can_delegate: Can delegate authority
            permissions: Authority permissions
            metadata: Additional metadata
        
        Returns:
            AuthorityAnchor
        """
        async with self._lock:
            # Generate anchor ID
            anchor_id = f"anchor_{uuid4().hex[:16]}"
            
            # Generate authority proof
            authority_proof = self._generate_authority_proof(
                anchor_id=anchor_id,
                identity_id=identity_id,
                authority_level=authority_level,
                scope=scope,
            )
            
            # Generate proof signature
            proof_signature = self._sign_proof(authority_proof)
            
            # Create anchor
            anchor = AuthorityAnchor(
                anchor_id=anchor_id,
                anchor_name=anchor_name,
                authority_level=authority_level,
                created_at=datetime.utcnow(),
                identity_id=identity_id,
                identity_type=identity_type,
                scope=scope,
                namespaces=namespaces or [],
                delegated_from=delegated_from,
                can_delegate=can_delegate,
                permissions=permissions or set(),
                authority_proof=authority_proof,
                proof_signature=proof_signature,
                state=IdentityState.ACTIVE,
                metadata=metadata or {},
            )
            
            # Store
            self._anchors[anchor_id] = anchor
            
            # Index by identity
            if identity_id not in self._by_identity:
                self._by_identity[identity_id] = []
            self._by_identity[identity_id].append(anchor_id)
            
            # Index by authority level
            level_key = authority_level.value
            if level_key not in self._by_authority_level:
                self._by_authority_level[level_key] = []
            self._by_authority_level[level_key].append(anchor_id)
            
            # Track delegation chain
            if delegated_from:
                if delegated_from not in self._delegation_chains:
                    self._delegation_chains[delegated_from] = []
                self._delegation_chains[delegated_from].append(anchor_id)
            
            return anchor
    
    async def get_authority_anchor(
        self,
        anchor_id: str,
    ) -> Optional[AuthorityAnchor]:
        """Get authority anchor by ID"""
        return self._anchors.get(anchor_id)
    
    async def get_anchors_by_identity(
        self,
        identity_id: str,
    ) -> List[AuthorityAnchor]:
        """Get all authority anchors for identity"""
        anchor_ids = self._by_identity.get(identity_id, [])
        
        return [
            self._anchors[aid]
            for aid in anchor_ids
            if aid in self._anchors
        ]
    
    async def get_anchors_by_level(
        self,
        authority_level: AuthorityLevel,
    ) -> List[AuthorityAnchor]:
        """Get all anchors at authority level"""
        anchor_ids = self._by_authority_level.get(authority_level.value, [])
        
        return [
            self._anchors[aid]
            for aid in anchor_ids
            if aid in self._anchors
        ]
    
    async def delegate_authority(
        self,
        parent_anchor_id: str,
        child_identity_id: str,
        child_identity_type: IdentityType,
        child_anchor_name: str,
        child_authority_level: AuthorityLevel,
        child_permissions: Optional[Set[str]] = None,
    ) -> Optional[AuthorityAnchor]:
        """
        Delegate authority to child identity.
        
        Args:
            parent_anchor_id: Parent authority anchor
            child_identity_id: Child identity ID
            child_identity_type: Child identity type
            child_anchor_name: Child anchor name
            child_authority_level: Child authority level
            child_permissions: Child permissions
        
        Returns:
            New child authority anchor, or None if parent cannot delegate
        """
        parent = self._anchors.get(parent_anchor_id)
        if not parent:
            return None
        
        # Check if parent can delegate
        if not parent.can_delegate:
            return None
        
        # Check if parent is active
        if parent.state != IdentityState.ACTIVE:
            return None
        
        # Create child anchor with delegation
        child_anchor = await self.create_authority_anchor(
            anchor_name=child_anchor_name,
            identity_id=child_identity_id,
            identity_type=child_identity_type,
            authority_level=child_authority_level,
            scope=parent.scope,  # Inherit scope
            namespaces=parent.namespaces,  # Inherit namespaces
            delegated_from=parent_anchor_id,
            can_delegate=False,  # Typically don't allow further delegation
            permissions=child_permissions or parent.permissions,
        )
        
        return child_anchor
    
    async def verify_authority_proof(
        self,
        anchor_id: str,
    ) -> bool:
        """
        Verify authority proof signature.
        
        Args:
            anchor_id: Anchor ID
        
        Returns:
            True if proof is valid
        """
        anchor = self._anchors.get(anchor_id)
        if not anchor:
            return False
        
        # Verify proof signature
        expected_signature = self._sign_proof(anchor.authority_proof)
        
        return anchor.proof_signature == expected_signature
    
    async def get_delegation_chain(
        self,
        anchor_id: str,
    ) -> List[AuthorityAnchor]:
        """
        Get delegation chain (ancestors).
        
        Args:
            anchor_id: Anchor ID
        
        Returns:
            List of anchors from parent to root
        """
        chain = []
        
        current = self._anchors.get(anchor_id)
        while current and current.delegated_from:
            parent = self._anchors.get(current.delegated_from)
            if parent:
                chain.append(parent)
                current = parent
            else:
                break
        
        return chain
    
    async def get_delegated_anchors(
        self,
        anchor_id: str,
    ) -> List[AuthorityAnchor]:
        """Get anchors delegated from this anchor"""
        child_ids = self._delegation_chains.get(anchor_id, [])
        
        return [
            self._anchors[cid]
            for cid in child_ids
            if cid in self._anchors
        ]
    
    async def add_permission(
        self,
        anchor_id: str,
        permission: str,
    ) -> bool:
        """
        Add permission to authority anchor.
        
        Args:
            anchor_id: Anchor ID
            permission: Permission to add
        
        Returns:
            True if added
        """
        async with self._lock:
            anchor = self._anchors.get(anchor_id)
            if not anchor:
                return False
            
            anchor.permissions.add(permission)
            return True
    
    async def remove_permission(
        self,
        anchor_id: str,
        permission: str,
    ) -> bool:
        """
        Remove permission from authority anchor.
        
        Args:
            anchor_id: Anchor ID
            permission: Permission to remove
        
        Returns:
            True if removed
        """
        async with self._lock:
            anchor = self._anchors.get(anchor_id)
            if not anchor:
                return False
            
            if permission in anchor.permissions:
                anchor.permissions.remove(permission)
                return True
            
            return False
    
    async def has_permission(
        self,
        anchor_id: str,
        permission: str,
    ) -> bool:
        """
        Check if anchor has permission.
        
        Args:
            anchor_id: Anchor ID
            permission: Permission to check
        
        Returns:
            True if anchor has permission
        """
        anchor = self._anchors.get(anchor_id)
        if not anchor:
            return False
        
        return permission in anchor.permissions
    
    async def revoke_authority(
        self,
        anchor_id: str,
    ) -> bool:
        """
        Revoke authority anchor.
        
        Args:
            anchor_id: Anchor ID
        
        Returns:
            True if revoked
        """
        async with self._lock:
            anchor = self._anchors.get(anchor_id)
            if not anchor:
                return False
            
            anchor.state = IdentityState.REVOKED
            return True
    
    async def get_sovereign_anchors(self) -> List[AuthorityAnchor]:
        """Get all sovereign authority anchors"""
        return [
            anchor
            for anchor in self._anchors.values()
            if anchor.authority_level == AuthorityLevel.SOVEREIGN
            and anchor.state == IdentityState.ACTIVE
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get authority anchor statistics"""
        total = len(self._anchors)
        
        by_state = {}
        by_authority = {}
        by_scope = {}
        delegatable_count = 0
        delegated_count = 0
        total_permissions = 0
        
        for anchor in self._anchors.values():
            # By state
            state_key = anchor.state.value
            by_state[state_key] = by_state.get(state_key, 0) + 1
            
            # By authority level
            auth_key = anchor.authority_level.value
            by_authority[auth_key] = by_authority.get(auth_key, 0) + 1
            
            # By scope
            scope_key = anchor.scope.value
            by_scope[scope_key] = by_scope.get(scope_key, 0) + 1
            
            # Delegatable
            if anchor.can_delegate:
                delegatable_count += 1
            
            # Delegated
            if anchor.delegated_from:
                delegated_count += 1
            
            # Permissions
            total_permissions += len(anchor.permissions)
        
        return {
            "total_anchors": total,
            "active_anchors": by_state.get("active", 0),
            "revoked_anchors": by_state.get("revoked", 0),
            "by_authority": by_authority,
            "by_scope": by_scope,
            "delegatable_anchors": delegatable_count,
            "delegated_anchors": delegated_count,
            "total_permissions": total_permissions,
            "avg_permissions_per_anchor": total_permissions / total if total > 0 else 0,
        }
    
    def _generate_authority_proof(
        self,
        anchor_id: str,
        identity_id: str,
        authority_level: AuthorityLevel,
        scope: NamespaceScope,
    ) -> str:
        """
        Generate cryptographic authority proof.
        
        Args:
            anchor_id: Anchor ID
            identity_id: Identity ID
            authority_level: Authority level
            scope: Namespace scope
        
        Returns:
            Authority proof
        """
        # Combine components
        proof_data = f"{anchor_id}:{identity_id}:{authority_level.value}:{scope.value}:{datetime.utcnow().isoformat()}"
        
        # Generate proof hash
        proof_hash = hashlib.sha256(proof_data.encode()).hexdigest()
        
        return f"AUTH_PROOF_{proof_hash}"
    
    def _sign_proof(self, proof: str) -> str:
        """
        Sign authority proof.
        
        Args:
            proof: Authority proof
        
        Returns:
            Proof signature
        """
        # Simulate cryptographic signature
        signature_hash = hashlib.sha256(proof.encode()).hexdigest()
        
        return f"SIG_{signature_hash}"


__all__ = ["AuthorityAnchorsEngine"]
