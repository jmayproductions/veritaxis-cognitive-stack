"""
MaySkull Identity Fusion v1.0.0

Unified identity model with shared trust roots,
namespace registry, and authority anchors.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
import hashlib
import base64
from collections import defaultdict

from .schemas import (
    IdentityBinding, TrustRoot, FusionState, FusionResult
)


@dataclass
class Namespace:
    """Namespace in the unified registry"""
    namespace_id: UUID
    name: str
    parent: Optional[UUID] = None
    owner_identity: Optional[UUID] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Authority:
    """Authority anchor in the identity system"""
    authority_id: UUID
    name: str
    authority_type: str
    trust_root_id: UUID
    delegated_permissions: List[str] = field(default_factory=list)
    delegation_depth: int = 0
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IdentityToken:
    """Token representing an authenticated identity"""
    token_id: UUID
    identity_id: UUID
    namespace: str
    permissions: List[str]
    issued_at: datetime
    expires_at: datetime
    signature: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_valid(self) -> bool:
        return datetime.utcnow() < self.expires_at


class IdentityFusionEngine:
    """
    MaySkull Identity Fusion Engine
    
    Provides:
    - Unified identity model
    - Shared trust roots
    - Shared namespace registry
    - Shared authority anchors
    - Identity binding and delegation
    """
    
    def __init__(self, root_namespace: str = "mayskull"):
        self._bindings: Dict[UUID, IdentityBinding] = {}
        self._trust_roots: Dict[UUID, TrustRoot] = {}
        self._namespaces: Dict[UUID, Namespace] = {}
        self._authorities: Dict[UUID, Authority] = {}
        self._tokens: Dict[UUID, IdentityToken] = {}
        
        self._namespace_index: Dict[str, UUID] = {}
        self._identity_index: Dict[UUID, Set[UUID]] = {}  # identity -> bindings
        self._lock = threading.RLock()
        
        # Create root namespace
        self._root_namespace = self._create_root_namespace(root_namespace)
    
    def _create_root_namespace(self, name: str) -> Namespace:
        """Create the root namespace"""
        ns = Namespace(
            namespace_id=uuid4(),
            name=name,
            metadata={"is_root": True}
        )
        self._namespaces[ns.namespace_id] = ns
        self._namespace_index[name] = ns.namespace_id
        return ns
    
    # =========================================================================
    # TRUST ROOTS
    # =========================================================================
    
    def create_trust_root(
        self,
        name: str,
        algorithm: str = "RSA-SHA256",
        metadata: Optional[Dict[str, Any]] = None
    ) -> TrustRoot:
        """Create a new trust root"""
        with self._lock:
            # Generate simulated key pair
            key_id = uuid4()
            public_key_data = f"MAYSKULL_TRUST_ROOT_{key_id}_{algorithm}"
            public_key = base64.b64encode(public_key_data.encode()).decode()
            
            root = TrustRoot(
                root_id=key_id,
                name=name,
                public_key=public_key,
                algorithm=algorithm,
                metadata=metadata or {}
            )
            
            self._trust_roots[root.root_id] = root
            return root
    
    def get_trust_root(self, root_id: UUID) -> Optional[TrustRoot]:
        """Get trust root by ID"""
        return self._trust_roots.get(root_id)
    
    def list_trust_roots(self) -> List[TrustRoot]:
        """List all trust roots"""
        return list(self._trust_roots.values())
    
    def delegate_from_root(
        self,
        root_id: UUID,
        child_id: UUID,
        permissions: List[str]
    ) -> bool:
        """Delegate permissions from trust root to child"""
        with self._lock:
            root = self._trust_roots.get(root_id)
            if not root:
                return False
            
            root.children.append(child_id)
            root.delegations[child_id] = permissions
            return True
    
    # =========================================================================
    # NAMESPACES
    # =========================================================================
    
    def create_namespace(
        self,
        name: str,
        parent: Optional[str] = None,
        owner_identity: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Namespace:
        """Create a namespace"""
        with self._lock:
            parent_id = None
            full_name = name
            
            if parent:
                parent_id = self._namespace_index.get(parent)
                if parent_id:
                    full_name = f"{parent}.{name}"
            
            ns = Namespace(
                namespace_id=uuid4(),
                name=full_name,
                parent=parent_id,
                owner_identity=owner_identity,
                metadata=metadata or {}
            )
            
            self._namespaces[ns.namespace_id] = ns
            self._namespace_index[full_name] = ns.namespace_id
            return ns
    
    def get_namespace(self, name: str) -> Optional[Namespace]:
        """Get namespace by name"""
        ns_id = self._namespace_index.get(name)
        if ns_id:
            return self._namespaces.get(ns_id)
        return None
    
    def list_namespaces(self, prefix: Optional[str] = None) -> List[Namespace]:
        """List namespaces, optionally filtered by prefix"""
        if prefix:
            return [
                ns for ns in self._namespaces.values()
                if ns.name.startswith(prefix)
            ]
        return list(self._namespaces.values())
    
    def get_namespace_hierarchy(self, name: str) -> List[Namespace]:
        """Get namespace and all ancestors"""
        hierarchy = []
        current = self.get_namespace(name)
        
        while current:
            hierarchy.append(current)
            if current.parent:
                current = self._namespaces.get(current.parent)
            else:
                break
        
        return list(reversed(hierarchy))
    
    # =========================================================================
    # AUTHORITIES
    # =========================================================================
    
    def create_authority(
        self,
        name: str,
        authority_type: str,
        trust_root_id: UUID,
        permissions: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[Authority]:
        """Create an authority anchor"""
        with self._lock:
            root = self._trust_roots.get(trust_root_id)
            if not root:
                return None
            
            authority = Authority(
                authority_id=uuid4(),
                name=name,
                authority_type=authority_type,
                trust_root_id=trust_root_id,
                delegated_permissions=permissions or [],
                metadata=metadata or {}
            )
            
            self._authorities[authority.authority_id] = authority
            
            # Add to trust root children
            root.children.append(authority.authority_id)
            
            return authority
    
    def get_authority(self, authority_id: UUID) -> Optional[Authority]:
        """Get authority by ID"""
        return self._authorities.get(authority_id)
    
    def delegate_authority(
        self,
        parent_authority_id: UUID,
        name: str,
        permissions: List[str],
        max_depth: int = 3
    ) -> Optional[Authority]:
        """Delegate authority to a child"""
        with self._lock:
            parent = self._authorities.get(parent_authority_id)
            if not parent:
                return None
            
            if parent.delegation_depth >= max_depth:
                return None
            
            # Filter permissions to only those the parent has
            valid_permissions = [
                p for p in permissions
                if p in parent.delegated_permissions or "*" in parent.delegated_permissions
            ]
            
            child = Authority(
                authority_id=uuid4(),
                name=name,
                authority_type="delegated",
                trust_root_id=parent.trust_root_id,
                delegated_permissions=valid_permissions,
                delegation_depth=parent.delegation_depth + 1,
                metadata={"parent_authority": str(parent_authority_id)}
            )
            
            self._authorities[child.authority_id] = child
            return child
    
    # =========================================================================
    # IDENTITY BINDINGS
    # =========================================================================
    
    def bind_identity(
        self,
        identity_id: UUID,
        namespace: str,
        authority_id: UUID,
        trust_level: float = 1.0,
        permissions: Optional[List[str]] = None,
        attributes: Optional[Dict[str, Any]] = None,
        valid_days: int = 365
    ) -> Optional[IdentityBinding]:
        """Bind an identity to a namespace with authority"""
        with self._lock:
            authority = self._authorities.get(authority_id)
            if not authority or not authority.active:
                return None
            
            ns = self.get_namespace(namespace)
            if not ns:
                return None
            
            binding = IdentityBinding(
                binding_id=uuid4(),
                identity_id=identity_id,
                namespace=namespace,
                authority=authority_id,
                trust_level=trust_level,
                permissions=permissions or [],
                attributes=attributes or {},
                valid_from=datetime.utcnow(),
                valid_until=datetime.utcnow() + timedelta(days=valid_days)
            )
            
            self._bindings[binding.binding_id] = binding
            
            if identity_id not in self._identity_index:
                self._identity_index[identity_id] = set()
            self._identity_index[identity_id].add(binding.binding_id)
            
            return binding
    
    def get_binding(self, binding_id: UUID) -> Optional[IdentityBinding]:
        """Get binding by ID"""
        return self._bindings.get(binding_id)
    
    def get_bindings_for_identity(self, identity_id: UUID) -> List[IdentityBinding]:
        """Get all bindings for an identity"""
        binding_ids = self._identity_index.get(identity_id, set())
        return [
            self._bindings[bid]
            for bid in binding_ids
            if bid in self._bindings and not self._bindings[bid].revoked
        ]
    
    def revoke_binding(self, binding_id: UUID) -> bool:
        """Revoke an identity binding"""
        with self._lock:
            binding = self._bindings.get(binding_id)
            if not binding:
                return False
            
            binding.revoked = True
            return True
    
    def check_permission(
        self,
        identity_id: UUID,
        namespace: str,
        permission: str
    ) -> bool:
        """Check if identity has permission in namespace"""
        bindings = self.get_bindings_for_identity(identity_id)
        
        for binding in bindings:
            if binding.revoked:
                continue
            if binding.valid_until and datetime.utcnow() > binding.valid_until:
                continue
            
            # Check namespace match
            if not self._namespace_matches(binding.namespace, namespace):
                continue
            
            # Check permission
            if permission in binding.permissions or "*" in binding.permissions:
                return True
        
        return False
    
    def _namespace_matches(self, binding_ns: str, target_ns: str) -> bool:
        """Check if binding namespace covers target namespace"""
        return target_ns == binding_ns or target_ns.startswith(f"{binding_ns}.")
    
    # =========================================================================
    # TOKENS
    # =========================================================================
    
    def issue_token(
        self,
        identity_id: UUID,
        namespace: str,
        permissions: List[str],
        validity_hours: int = 24
    ) -> Optional[IdentityToken]:
        """Issue an identity token"""
        with self._lock:
            # Verify identity has bindings for namespace
            bindings = self.get_bindings_for_identity(identity_id)
            valid_bindings = [
                b for b in bindings
                if self._namespace_matches(b.namespace, namespace)
            ]
            
            if not valid_bindings:
                return None
            
            # Filter permissions to those available
            available_permissions = set()
            for b in valid_bindings:
                available_permissions.update(b.permissions)
            
            granted_permissions = [
                p for p in permissions
                if p in available_permissions or "*" in available_permissions
            ]
            
            token = IdentityToken(
                token_id=uuid4(),
                identity_id=identity_id,
                namespace=namespace,
                permissions=granted_permissions,
                issued_at=datetime.utcnow(),
                expires_at=datetime.utcnow() + timedelta(hours=validity_hours),
                signature=self._sign_token(identity_id, namespace, granted_permissions)
            )
            
            self._tokens[token.token_id] = token
            return token
    
    def verify_token(self, token_id: UUID) -> Tuple[bool, str]:
        """Verify a token"""
        token = self._tokens.get(token_id)
        if not token:
            return False, "Token not found"
        
        if not token.is_valid:
            return False, "Token expired"
        
        expected_signature = self._sign_token(
            token.identity_id,
            token.namespace,
            token.permissions
        )
        
        if token.signature != expected_signature:
            return False, "Invalid signature"
        
        return True, "Valid"
    
    def revoke_token(self, token_id: UUID) -> bool:
        """Revoke a token"""
        with self._lock:
            if token_id in self._tokens:
                del self._tokens[token_id]
                return True
            return False
    
    def _sign_token(
        self,
        identity_id: UUID,
        namespace: str,
        permissions: List[str]
    ) -> str:
        """Sign token data"""
        data = f"{identity_id}:{namespace}:{','.join(sorted(permissions))}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]
    
    # =========================================================================
    # IDENTITY FUSION
    # =========================================================================
    
    def fuse_identities(
        self,
        identity_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple identity systems"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="identity",
            state=FusionState.FUSING,
            source_systems=[c.get("system", "unknown") for c in identity_configs],
            target_system="mayskull.identity"
        )
        
        try:
            with self._lock:
                for config in identity_configs:
                    # Import trust roots
                    for root_config in config.get("trust_roots", []):
                        self.create_trust_root(
                            name=root_config.get("name", "imported"),
                            algorithm=root_config.get("algorithm", "RSA-SHA256"),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    # Import namespaces
                    for ns_config in config.get("namespaces", []):
                        self.create_namespace(
                            name=ns_config.get("name"),
                            parent=ns_config.get("parent"),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    result.mappings_created += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get identity system statistics"""
        active_bindings = sum(
            1 for b in self._bindings.values()
            if not b.revoked and (not b.valid_until or datetime.utcnow() < b.valid_until)
        )
        
        valid_tokens = sum(1 for t in self._tokens.values() if t.is_valid)
        
        return {
            "trust_roots": len(self._trust_roots),
            "namespaces": len(self._namespaces),
            "authorities": len(self._authorities),
            "total_bindings": len(self._bindings),
            "active_bindings": active_bindings,
            "total_tokens": len(self._tokens),
            "valid_tokens": valid_tokens,
            "unique_identities": len(self._identity_index)
        }
