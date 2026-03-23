"""
KernelIdentity Engine v1.0.0

Kernel-level identity management with lineage tracking,
capability management, and system binding.
"""

import asyncio
import hashlib
import secrets
from datetime import datetime
from typing import Dict, List, Optional, Set, Any
from uuid import uuid4

from .schemas import (
    KernelIdentity,
    IdentityState,
    IdentityType,
    SignatureAlgorithm,
    TrustLevel,
    AuthorityLevel,
)


class KernelIdentityEngine:
    """
    Kernel-level identity management engine.
    
    Provides:
    - Kernel identity creation
    - Lineage tracking (parent-child relationships)
    - Capability management
    - System binding
    - Kernel fingerprinting
    - Authority management
    """
    
    def __init__(
        self,
        key_algorithm: SignatureAlgorithm = SignatureAlgorithm.ED25519,
    ):
        self.key_algorithm = key_algorithm
        
        # Storage
        self._identities: Dict[str, KernelIdentity] = {}
        self._by_fingerprint: Dict[str, str] = {}  # fingerprint -> kernel_id
        self._by_system: Dict[str, List[str]] = {}  # system_id -> [kernel_ids]
        self._lineage_tree: Dict[str, List[str]] = {}  # parent_id -> [child_ids]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_kernel_identity(
        self,
        kernel_version: str,
        kernel_build: str,
        system_id: str,
        parent_kernel: Optional[str] = None,
        capabilities: Optional[Set[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> KernelIdentity:
        """
        Create new kernel identity with lineage tracking.
        
        Args:
            kernel_version: Kernel version (e.g., "1.0.0")
            kernel_build: Build identifier
            system_id: Bound system ID
            parent_kernel: Parent kernel ID (for lineage)
            capabilities: Kernel capabilities
            metadata: Additional metadata
        
        Returns:
            KernelIdentity with cryptographic binding
        """
        async with self._lock:
            # Generate kernel ID
            kernel_id = f"kern_{uuid4().hex[:16]}"
            
            # Generate cryptographic key pair
            public_key, private_key = self._generate_keypair()
            
            # Generate kernel fingerprint
            kernel_fingerprint = self._generate_kernel_fingerprint(
                kernel_id=kernel_id,
                public_key=public_key,
                kernel_version=kernel_version,
                kernel_build=kernel_build,
            )
            
            # Calculate lineage depth
            lineage_depth = 0
            if parent_kernel and parent_kernel in self._identities:
                parent = self._identities[parent_kernel]
                lineage_depth = parent.lineage_depth + 1
            
            # Create identity
            identity = KernelIdentity(
                kernel_id=kernel_id,
                kernel_version=kernel_version,
                kernel_build=kernel_build,
                created_at=datetime.utcnow(),
                state=IdentityState.ACTIVE,
                public_key=public_key,
                key_algorithm=self.key_algorithm,
                kernel_fingerprint=kernel_fingerprint,
                parent_kernel=parent_kernel,
                lineage_depth=lineage_depth,
                system_id=system_id,
                capabilities=capabilities or set(),
                trust_level=TrustLevel.KERNEL,
                authority_level=AuthorityLevel.KERNEL,
                metadata=metadata or {},
            )
            
            # Store
            self._identities[kernel_id] = identity
            self._by_fingerprint[kernel_fingerprint] = kernel_id
            
            if system_id not in self._by_system:
                self._by_system[system_id] = []
            self._by_system[system_id].append(kernel_id)
            
            # Track lineage
            if parent_kernel:
                if parent_kernel not in self._lineage_tree:
                    self._lineage_tree[parent_kernel] = []
                self._lineage_tree[parent_kernel].append(kernel_id)
            
            return identity
    
    async def get_kernel_identity(
        self,
        kernel_id: str,
    ) -> Optional[KernelIdentity]:
        """Get kernel identity by ID"""
        return self._identities.get(kernel_id)
    
    async def get_kernel_by_fingerprint(
        self,
        fingerprint: str,
    ) -> Optional[KernelIdentity]:
        """Get kernel identity by fingerprint"""
        kernel_id = self._by_fingerprint.get(fingerprint)
        if kernel_id:
            return self._identities.get(kernel_id)
        return None
    
    async def get_kernels_by_system(
        self,
        system_id: str,
    ) -> List[KernelIdentity]:
        """Get all kernels bound to system"""
        kernel_ids = self._by_system.get(system_id, [])
        return [
            self._identities[kid]
            for kid in kernel_ids
            if kid in self._identities
        ]
    
    async def get_kernel_lineage(
        self,
        kernel_id: str,
    ) -> List[KernelIdentity]:
        """
        Get kernel lineage (ancestors).
        
        Args:
            kernel_id: Kernel ID
        
        Returns:
            List of kernel identities from parent to root
        """
        lineage = []
        
        current = self._identities.get(kernel_id)
        while current and current.parent_kernel:
            parent = self._identities.get(current.parent_kernel)
            if parent:
                lineage.append(parent)
                current = parent
            else:
                break
        
        return lineage
    
    async def get_kernel_children(
        self,
        kernel_id: str,
    ) -> List[KernelIdentity]:
        """
        Get direct children of kernel.
        
        Args:
            kernel_id: Kernel ID
        
        Returns:
            List of child kernel identities
        """
        child_ids = self._lineage_tree.get(kernel_id, [])
        return [
            self._identities[cid]
            for cid in child_ids
            if cid in self._identities
        ]
    
    async def get_kernel_descendants(
        self,
        kernel_id: str,
    ) -> List[KernelIdentity]:
        """
        Get all descendants of kernel (recursive).
        
        Args:
            kernel_id: Kernel ID
        
        Returns:
            List of all descendant kernel identities
        """
        descendants = []
        
        def collect_descendants(kid: str):
            children = self._lineage_tree.get(kid, [])
            for child_id in children:
                if child_id in self._identities:
                    descendants.append(self._identities[child_id])
                    collect_descendants(child_id)  # Recursive
        
        collect_descendants(kernel_id)
        return descendants
    
    async def add_capability(
        self,
        kernel_id: str,
        capability: str,
    ) -> bool:
        """
        Add capability to kernel.
        
        Args:
            kernel_id: Kernel ID
            capability: Capability name
        
        Returns:
            True if added
        """
        async with self._lock:
            identity = self._identities.get(kernel_id)
            if not identity:
                return False
            
            identity.capabilities.add(capability)
            return True
    
    async def remove_capability(
        self,
        kernel_id: str,
        capability: str,
    ) -> bool:
        """
        Remove capability from kernel.
        
        Args:
            kernel_id: Kernel ID
            capability: Capability name
        
        Returns:
            True if removed
        """
        async with self._lock:
            identity = self._identities.get(kernel_id)
            if not identity:
                return False
            
            if capability in identity.capabilities:
                identity.capabilities.remove(capability)
                return True
            
            return False
    
    async def has_capability(
        self,
        kernel_id: str,
        capability: str,
    ) -> bool:
        """
        Check if kernel has capability.
        
        Args:
            kernel_id: Kernel ID
            capability: Capability name
        
        Returns:
            True if kernel has capability
        """
        identity = self._identities.get(kernel_id)
        if not identity:
            return False
        
        return capability in identity.capabilities
    
    async def verify_kernel_fingerprint(
        self,
        kernel_id: str,
        fingerprint: str,
    ) -> bool:
        """
        Verify kernel fingerprint.
        
        Args:
            kernel_id: Kernel ID
            fingerprint: Fingerprint to verify
        
        Returns:
            True if fingerprint matches
        """
        identity = self._identities.get(kernel_id)
        if not identity:
            return False
        
        return identity.kernel_fingerprint == fingerprint
    
    async def update_state(
        self,
        kernel_id: str,
        new_state: IdentityState,
    ) -> bool:
        """
        Update kernel state.
        
        Args:
            kernel_id: Kernel ID
            new_state: New state
        
        Returns:
            True if updated
        """
        async with self._lock:
            identity = self._identities.get(kernel_id)
            if not identity:
                return False
            
            identity.state = new_state
            return True
    
    async def get_lineage_depth(
        self,
        kernel_id: str,
    ) -> int:
        """
        Get lineage depth of kernel.
        
        Args:
            kernel_id: Kernel ID
        
        Returns:
            Depth in lineage tree (0 = root)
        """
        identity = self._identities.get(kernel_id)
        if not identity:
            return -1
        
        return identity.lineage_depth
    
    async def get_root_kernels(self) -> List[KernelIdentity]:
        """
        Get all root kernels (no parent).
        
        Returns:
            List of root kernel identities
        """
        return [
            identity
            for identity in self._identities.values()
            if identity.parent_kernel is None
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get kernel statistics"""
        total = len(self._identities)
        
        by_state = {}
        by_system = {}
        lineage_depths = []
        total_capabilities = 0
        
        for identity in self._identities.values():
            # By state
            state_key = identity.state.value
            by_state[state_key] = by_state.get(state_key, 0) + 1
            
            # By system
            system_key = identity.system_id
            by_system[system_key] = by_system.get(system_key, 0) + 1
            
            # Lineage depth
            lineage_depths.append(identity.lineage_depth)
            
            # Capabilities
            total_capabilities += len(identity.capabilities)
        
        return {
            "total_kernels": total,
            "active_kernels": by_state.get("active", 0),
            "suspended_kernels": by_state.get("suspended", 0),
            "revoked_kernels": by_state.get("revoked", 0),
            "by_system": by_system,
            "root_kernels": len([k for k in self._identities.values() if k.parent_kernel is None]),
            "max_lineage_depth": max(lineage_depths) if lineage_depths else 0,
            "avg_lineage_depth": sum(lineage_depths) / len(lineage_depths) if lineage_depths else 0,
            "total_capabilities": total_capabilities,
            "unique_fingerprints": len(self._by_fingerprint),
        }
    
    def _generate_keypair(self) -> tuple[str, str]:
        """Generate cryptographic key pair"""
        # Simulate Ed25519 key generation
        private_key_bytes = secrets.token_bytes(32)
        public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        public_key = public_key_bytes.hex()
        private_key = private_key_bytes.hex()
        
        return public_key, private_key
    
    def _generate_kernel_fingerprint(
        self,
        kernel_id: str,
        public_key: str,
        kernel_version: str,
        kernel_build: str,
    ) -> str:
        """
        Generate kernel fingerprint.
        
        Args:
            kernel_id: Kernel ID
            public_key: Public key
            kernel_version: Kernel version
            kernel_build: Build ID
        
        Returns:
            Kernel fingerprint as hex string
        """
        # Combine kernel components
        components = f"{kernel_id}:{public_key}:{kernel_version}:{kernel_build}"
        
        # Generate SHA-256 fingerprint
        fingerprint_bytes = hashlib.sha256(components.encode()).digest()
        
        return fingerprint_bytes.hex()


__all__ = ["KernelIdentityEngine"]
