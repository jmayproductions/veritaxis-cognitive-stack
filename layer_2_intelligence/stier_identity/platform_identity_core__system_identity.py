"""
SystemIdentity Engine v1.0.0

System-level identity management with cryptographic binding,
platform context, and trust hierarchy.
"""

import asyncio
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Any
from uuid import uuid4

from .schemas import (
    SystemIdentity,
    IdentityState,
    IdentityType,
    SignatureAlgorithm,
    TrustLevel,
)


class SystemIdentityEngine:
    """
    System-level identity management engine.
    
    Provides:
    - System identity creation
    - Cryptographic key generation
    - Fingerprint generation
    - Trust management
    - State lifecycle
    - Platform binding
    """
    
    def __init__(
        self,
        platform: str = "S_TIER_LLM_CORE",
        key_algorithm: SignatureAlgorithm = SignatureAlgorithm.ED25519,
    ):
        self.platform = platform
        self.key_algorithm = key_algorithm
        
        # Storage
        self._identities: Dict[str, SystemIdentity] = {}
        self._by_fingerprint: Dict[str, str] = {}  # fingerprint -> system_id
        self._by_environment: Dict[str, List[str]] = {}  # env -> [system_ids]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_system_identity(
        self,
        system_name: str,
        system_version: str,
        system_type: str,
        environment: str,
        region: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        tags: Optional[Set[str]] = None,
    ) -> SystemIdentity:
        """
        Create new system identity with cryptographic binding.
        
        Args:
            system_name: Name of the system
            system_version: System version
            system_type: Type of system (e.g., "production", "staging")
            environment: Environment name
            region: Deployment region
            metadata: Additional metadata
            tags: Identity tags
        
        Returns:
            SystemIdentity with cryptographic keys and fingerprint
        """
        async with self._lock:
            # Generate system ID
            system_id = f"sys_{uuid4().hex[:16]}"
            
            # Generate cryptographic key pair (simulated)
            public_key, private_key = self._generate_keypair()
            
            # Generate fingerprint
            fingerprint = self._generate_fingerprint(
                system_id=system_id,
                public_key=public_key,
                system_name=system_name,
                system_version=system_version,
            )
            
            # Create identity
            identity = SystemIdentity(
                system_id=system_id,
                system_name=system_name,
                system_version=system_version,
                system_type=system_type,
                created_at=datetime.utcnow(),
                state=IdentityState.ACTIVE,
                public_key=public_key,
                key_algorithm=self.key_algorithm,
                fingerprint=fingerprint,
                platform=self.platform,
                environment=environment,
                region=region,
                trust_level=TrustLevel.SYSTEM,
                trust_roots=[],
                metadata=metadata or {},
                tags=tags or set(),
            )
            
            # Store
            self._identities[system_id] = identity
            self._by_fingerprint[fingerprint] = system_id
            
            if environment not in self._by_environment:
                self._by_environment[environment] = []
            self._by_environment[environment].append(system_id)
            
            return identity
    
    async def get_system_identity(
        self,
        system_id: str,
    ) -> Optional[SystemIdentity]:
        """Get system identity by ID"""
        return self._identities.get(system_id)
    
    async def get_system_by_fingerprint(
        self,
        fingerprint: str,
    ) -> Optional[SystemIdentity]:
        """Get system identity by fingerprint"""
        system_id = self._by_fingerprint.get(fingerprint)
        if system_id:
            return self._identities.get(system_id)
        return None
    
    async def get_systems_by_environment(
        self,
        environment: str,
    ) -> List[SystemIdentity]:
        """Get all systems in environment"""
        system_ids = self._by_environment.get(environment, [])
        return [
            self._identities[sid]
            for sid in system_ids
            if sid in self._identities
        ]
    
    async def verify_system_fingerprint(
        self,
        system_id: str,
        fingerprint: str,
    ) -> bool:
        """
        Verify system fingerprint matches stored fingerprint.
        
        Args:
            system_id: System ID to verify
            fingerprint: Fingerprint to check
        
        Returns:
            True if fingerprint matches
        """
        identity = self._identities.get(system_id)
        if not identity:
            return False
        
        return identity.fingerprint == fingerprint
    
    async def add_trust_root(
        self,
        system_id: str,
        root_id: str,
    ) -> bool:
        """
        Add trust root to system identity.
        
        Args:
            system_id: System ID
            root_id: Trust root ID
        
        Returns:
            True if added
        """
        async with self._lock:
            identity = self._identities.get(system_id)
            if not identity:
                return False
            
            if root_id not in identity.trust_roots:
                identity.trust_roots.append(root_id)
            
            return True
    
    async def update_state(
        self,
        system_id: str,
        new_state: IdentityState,
    ) -> bool:
        """
        Update system identity state.
        
        Args:
            system_id: System ID
            new_state: New state
        
        Returns:
            True if updated
        """
        async with self._lock:
            identity = self._identities.get(system_id)
            if not identity:
                return False
            
            identity.state = new_state
            return True
    
    async def revoke_system(
        self,
        system_id: str,
    ) -> bool:
        """
        Revoke system identity (permanent).
        
        Args:
            system_id: System ID to revoke
        
        Returns:
            True if revoked
        """
        return await self.update_state(system_id, IdentityState.REVOKED)
    
    async def suspend_system(
        self,
        system_id: str,
    ) -> bool:
        """
        Suspend system identity (temporary).
        
        Args:
            system_id: System ID to suspend
        
        Returns:
            True if suspended
        """
        return await self.update_state(system_id, IdentityState.SUSPENDED)
    
    async def reactivate_system(
        self,
        system_id: str,
    ) -> bool:
        """
        Reactivate suspended system.
        
        Args:
            system_id: System ID to reactivate
        
        Returns:
            True if reactivated
        """
        async with self._lock:
            identity = self._identities.get(system_id)
            if not identity:
                return False
            
            # Only suspended systems can be reactivated
            if identity.state != IdentityState.SUSPENDED:
                return False
            
            identity.state = IdentityState.ACTIVE
            return True
    
    async def get_active_systems(self) -> List[SystemIdentity]:
        """Get all active system identities"""
        return [
            identity
            for identity in self._identities.values()
            if identity.state == IdentityState.ACTIVE
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get identity statistics"""
        total = len(self._identities)
        
        by_state = {}
        by_environment = {}
        by_type = {}
        
        for identity in self._identities.values():
            # By state
            state_key = identity.state.value
            by_state[state_key] = by_state.get(state_key, 0) + 1
            
            # By environment
            env_key = identity.environment
            by_environment[env_key] = by_environment.get(env_key, 0) + 1
            
            # By type
            type_key = identity.system_type
            by_type[type_key] = by_type.get(type_key, 0) + 1
        
        return {
            "total_systems": total,
            "active_systems": by_state.get("active", 0),
            "suspended_systems": by_state.get("suspended", 0),
            "revoked_systems": by_state.get("revoked", 0),
            "by_environment": by_environment,
            "by_type": by_type,
            "unique_fingerprints": len(self._by_fingerprint),
        }
    
    def _generate_keypair(self) -> tuple[str, str]:
        """
        Generate cryptographic key pair.
        
        Returns:
            (public_key, private_key) as hex strings
        """
        # Simulate Ed25519 key generation (32 bytes each)
        # In production, use real cryptographic library (e.g., cryptography, nacl)
        private_key_bytes = secrets.token_bytes(32)
        
        # Derive public key (simulated - hash of private key)
        public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        public_key = public_key_bytes.hex()
        private_key = private_key_bytes.hex()
        
        return public_key, private_key
    
    def _generate_fingerprint(
        self,
        system_id: str,
        public_key: str,
        system_name: str,
        system_version: str,
    ) -> str:
        """
        Generate system fingerprint from identity components.
        
        Args:
            system_id: System ID
            public_key: Public key
            system_name: System name
            system_version: System version
        
        Returns:
            Fingerprint as hex string
        """
        # Combine identity components
        components = f"{system_id}:{public_key}:{system_name}:{system_version}"
        
        # Generate SHA-256 fingerprint
        fingerprint_bytes = hashlib.sha256(components.encode()).digest()
        
        return fingerprint_bytes.hex()


__all__ = ["SystemIdentityEngine"]
