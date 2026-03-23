"""
NamespaceRegistry Engine v1.0.0

Namespace sovereignty management with hierarchical control,
authority delegation, and namespace isolation.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Set, Any

from .schemas import (
    NamespaceRegistration,
    NamespaceScope,
    IdentityType,
    IdentityState,
    AuthorityLevel,
)


class NamespaceRegistryEngine:
    """
    Namespace sovereignty management engine.
    
    Provides:
    - Namespace registration
    - Sovereignty control
    - Hierarchical namespaces
    - Authority delegation
    - Namespace isolation
    - Access control
    """
    
    def __init__(self):
        # Storage
        self._namespaces: Dict[str, NamespaceRegistration] = {}
        self._by_namespace: Dict[str, str] = {}  # namespace_string -> namespace_id
        self._by_owner: Dict[str, List[str]] = {}  # owner_id -> [namespace_ids]
        self._by_scope: Dict[str, List[str]] = {}  # scope -> [namespace_ids]
        self._hierarchy: Dict[str, List[str]] = {}  # parent_id -> [child_ids]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def register_namespace(
        self,
        namespace: str,
        scope: NamespaceScope,
        owner_id: str,
        owner_type: IdentityType,
        authority_level: AuthorityLevel,
        parent_namespace: Optional[str] = None,
        sovereign: bool = True,
        delegatable: bool = False,
        read_only: bool = False,
        sealed: bool = False,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> NamespaceRegistration:
        """
        Register new namespace with sovereignty control.
        
        Args:
            namespace: Namespace string (e.g., "core.system")
            scope: Namespace scope
            owner_id: Owner identity ID
            owner_type: Type of owner
            authority_level: Authority level
            parent_namespace: Parent namespace ID
            sovereign: Is sovereign namespace
            delegatable: Can delegate authority
            read_only: Read-only namespace
            sealed: Sealed from modification
            metadata: Additional metadata
        
        Returns:
            NamespaceRegistration
        """
        async with self._lock:
            # Check if namespace already exists
            if namespace in self._by_namespace:
                raise ValueError(f"Namespace '{namespace}' already registered")
            
            # Generate namespace ID
            namespace_id = f"ns_{namespace.replace('.', '_')}_{owner_id[:8]}"
            
            # Generate authority proof
            authority_proof = self._generate_authority_proof(
                namespace=namespace,
                owner_id=owner_id,
                authority_level=authority_level,
            )
            
            # Create registration
            registration = NamespaceRegistration(
                namespace_id=namespace_id,
                namespace=namespace,
                scope=scope,
                created_at=datetime.utcnow(),
                state=IdentityState.ACTIVE,
                owner_id=owner_id,
                owner_type=owner_type,
                authority_level=authority_level,
                authority_proof=authority_proof,
                sovereign=sovereign,
                delegatable=delegatable,
                parent_namespace=parent_namespace,
                child_namespaces=[],
                read_only=read_only,
                sealed=sealed,
                metadata=metadata or {},
            )
            
            # Store
            self._namespaces[namespace_id] = registration
            self._by_namespace[namespace] = namespace_id
            
            # Index by owner
            if owner_id not in self._by_owner:
                self._by_owner[owner_id] = []
            self._by_owner[owner_id].append(namespace_id)
            
            # Index by scope
            scope_key = scope.value
            if scope_key not in self._by_scope:
                self._by_scope[scope_key] = []
            self._by_scope[scope_key].append(namespace_id)
            
            # Track hierarchy
            if parent_namespace:
                parent_ns = self._namespaces.get(parent_namespace)
                if parent_ns:
                    parent_ns.child_namespaces.append(namespace_id)
                
                if parent_namespace not in self._hierarchy:
                    self._hierarchy[parent_namespace] = []
                self._hierarchy[parent_namespace].append(namespace_id)
            
            return registration
    
    async def get_namespace(
        self,
        namespace_id: str,
    ) -> Optional[NamespaceRegistration]:
        """Get namespace by ID"""
        return self._namespaces.get(namespace_id)
    
    async def get_namespace_by_name(
        self,
        namespace: str,
    ) -> Optional[NamespaceRegistration]:
        """Get namespace by namespace string"""
        namespace_id = self._by_namespace.get(namespace)
        if namespace_id:
            return self._namespaces.get(namespace_id)
        return None
    
    async def get_namespaces_by_owner(
        self,
        owner_id: str,
    ) -> List[NamespaceRegistration]:
        """Get all namespaces owned by identity"""
        namespace_ids = self._by_owner.get(owner_id, [])
        
        return [
            self._namespaces[nid]
            for nid in namespace_ids
            if nid in self._namespaces
        ]
    
    async def get_namespaces_by_scope(
        self,
        scope: NamespaceScope,
    ) -> List[NamespaceRegistration]:
        """Get all namespaces in scope"""
        namespace_ids = self._by_scope.get(scope.value, [])
        
        return [
            self._namespaces[nid]
            for nid in namespace_ids
            if nid in self._namespaces
        ]
    
    async def get_child_namespaces(
        self,
        namespace_id: str,
    ) -> List[NamespaceRegistration]:
        """Get direct children of namespace"""
        child_ids = self._hierarchy.get(namespace_id, [])
        
        return [
            self._namespaces[cid]
            for cid in child_ids
            if cid in self._namespaces
        ]
    
    async def get_namespace_hierarchy(
        self,
        namespace_id: str,
    ) -> List[NamespaceRegistration]:
        """
        Get full namespace hierarchy (ancestors).
        
        Args:
            namespace_id: Namespace ID
        
        Returns:
            List of namespaces from parent to root
        """
        hierarchy = []
        
        current = self._namespaces.get(namespace_id)
        while current and current.parent_namespace:
            parent = self._namespaces.get(current.parent_namespace)
            if parent:
                hierarchy.append(parent)
                current = parent
            else:
                break
        
        return hierarchy
    
    async def verify_authority(
        self,
        namespace_id: str,
        identity_id: str,
    ) -> bool:
        """
        Verify identity has authority over namespace.
        
        Args:
            namespace_id: Namespace ID
            identity_id: Identity to verify
        
        Returns:
            True if identity owns namespace or has delegated authority
        """
        namespace = self._namespaces.get(namespace_id)
        if not namespace:
            return False
        
        # Check ownership
        if namespace.owner_id == identity_id:
            return True
        
        # Check parent hierarchy (if delegatable)
        if namespace.parent_namespace:
            parent = self._namespaces.get(namespace.parent_namespace)
            if parent and parent.delegatable:
                return await self.verify_authority(namespace.parent_namespace, identity_id)
        
        return False
    
    async def seal_namespace(
        self,
        namespace_id: str,
    ) -> bool:
        """
        Seal namespace (prevent modifications).
        
        Args:
            namespace_id: Namespace ID
        
        Returns:
            True if sealed
        """
        async with self._lock:
            namespace = self._namespaces.get(namespace_id)
            if not namespace:
                return False
            
            namespace.sealed = True
            return True
    
    async def unseal_namespace(
        self,
        namespace_id: str,
    ) -> bool:
        """
        Unseal namespace (allow modifications).
        
        Args:
            namespace_id: Namespace ID
        
        Returns:
            True if unsealed
        """
        async with self._lock:
            namespace = self._namespaces.get(namespace_id)
            if not namespace:
                return False
            
            namespace.sealed = False
            return True
    
    async def update_state(
        self,
        namespace_id: str,
        new_state: IdentityState,
    ) -> bool:
        """
        Update namespace state.
        
        Args:
            namespace_id: Namespace ID
            new_state: New state
        
        Returns:
            True if updated
        """
        async with self._lock:
            namespace = self._namespaces.get(namespace_id)
            if not namespace:
                return False
            
            namespace.state = new_state
            return True
    
    async def revoke_namespace(
        self,
        namespace_id: str,
    ) -> bool:
        """Revoke namespace"""
        return await self.update_state(namespace_id, IdentityState.REVOKED)
    
    async def get_sovereign_namespaces(self) -> List[NamespaceRegistration]:
        """Get all sovereign namespaces"""
        return [
            ns
            for ns in self._namespaces.values()
            if ns.sovereign and ns.state == IdentityState.ACTIVE
        ]
    
    async def get_root_namespaces(self) -> List[NamespaceRegistration]:
        """Get all root namespaces (no parent)"""
        return [
            ns
            for ns in self._namespaces.values()
            if ns.parent_namespace is None
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get namespace statistics"""
        total = len(self._namespaces)
        
        by_state = {}
        by_scope = {}
        by_authority = {}
        sovereign_count = 0
        sealed_count = 0
        delegatable_count = 0
        root_count = 0
        
        for ns in self._namespaces.values():
            # By state
            state_key = ns.state.value
            by_state[state_key] = by_state.get(state_key, 0) + 1
            
            # By scope
            scope_key = ns.scope.value
            by_scope[scope_key] = by_scope.get(scope_key, 0) + 1
            
            # By authority
            auth_key = ns.authority_level.value
            by_authority[auth_key] = by_authority.get(auth_key, 0) + 1
            
            # Sovereign
            if ns.sovereign:
                sovereign_count += 1
            
            # Sealed
            if ns.sealed:
                sealed_count += 1
            
            # Delegatable
            if ns.delegatable:
                delegatable_count += 1
            
            # Root
            if ns.parent_namespace is None:
                root_count += 1
        
        return {
            "total_namespaces": total,
            "active_namespaces": by_state.get("active", 0),
            "revoked_namespaces": by_state.get("revoked", 0),
            "by_scope": by_scope,
            "by_authority": by_authority,
            "sovereign_namespaces": sovereign_count,
            "sealed_namespaces": sealed_count,
            "delegatable_namespaces": delegatable_count,
            "root_namespaces": root_count,
        }
    
    def _generate_authority_proof(
        self,
        namespace: str,
        owner_id: str,
        authority_level: AuthorityLevel,
    ) -> str:
        """
        Generate cryptographic authority proof.
        
        Args:
            namespace: Namespace string
            owner_id: Owner ID
            authority_level: Authority level
        
        Returns:
            Authority proof
        """
        import hashlib
        
        # Combine components
        proof_data = f"{namespace}:{owner_id}:{authority_level.value}:{datetime.utcnow().isoformat()}"
        
        # Generate proof hash
        proof_hash = hashlib.sha256(proof_data.encode()).hexdigest()
        
        return f"PROOF_{proof_hash}"


__all__ = ["NamespaceRegistryEngine"]
