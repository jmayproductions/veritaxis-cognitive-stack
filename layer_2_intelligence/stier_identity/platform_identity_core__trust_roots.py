"""
TrustRoots Engine v1.0.0

Root trust anchor management with sovereign authority,
certificate chains, and trust delegation.
"""

import asyncio
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from uuid import uuid4

from .schemas import (
    TrustRoot,
    IdentityState,
    SignatureAlgorithm,
    AuthorityLevel,
)


class TrustRootsEngine:
    """
    Root trust anchor management engine.
    
    Provides:
    - Trust root creation
    - Root certificate management
    - Trust chain validation
    - Identity trust delegation
    - Root key management
    - Trust revocation
    """
    
    def __init__(
        self,
        key_algorithm: SignatureAlgorithm = SignatureAlgorithm.ED25519,
        default_validity_years: int = 10,
    ):
        self.key_algorithm = key_algorithm
        self.default_validity_years = default_validity_years
        
        # Storage
        self._roots: Dict[str, TrustRoot] = {}
        self._by_fingerprint: Dict[str, str] = {}  # fingerprint -> root_id
        self._trust_chains: Dict[str, List[str]] = {}  # identity_id -> [root_ids]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_trust_root(
        self,
        root_name: str,
        validity_years: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> TrustRoot:
        """
        Create new root trust anchor.
        
        Args:
            root_name: Name of trust root
            validity_years: Validity period in years
            metadata: Additional metadata
        
        Returns:
            TrustRoot with sovereign authority
        """
        async with self._lock:
            # Generate root ID
            root_id = f"root_{uuid4().hex[:16]}"
            
            # Generate root key pair
            public_key, private_key = self._generate_root_keypair()
            
            # Generate root fingerprint
            fingerprint = self._generate_root_fingerprint(
                root_id=root_id,
                public_key=public_key,
                root_name=root_name,
            )
            
            # Generate root certificate (self-signed)
            root_certificate = self._generate_root_certificate(
                root_id=root_id,
                public_key=public_key,
                root_name=root_name,
            )
            
            # Calculate validity
            validity = validity_years or self.default_validity_years
            valid_from = datetime.utcnow()
            valid_until = valid_from + timedelta(days=validity * 365)
            
            # Create trust root
            trust_root = TrustRoot(
                root_id=root_id,
                root_name=root_name,
                created_at=valid_from,
                public_key=public_key,
                key_algorithm=self.key_algorithm,
                fingerprint=fingerprint,
                authority_level=AuthorityLevel.SOVEREIGN,
                sovereign=True,
                trusted_identities=[],
                root_certificate=root_certificate,
                valid_from=valid_from,
                valid_until=valid_until,
                state=IdentityState.ACTIVE,
                revoked=False,
                metadata=metadata or {},
            )
            
            # Store
            self._roots[root_id] = trust_root
            self._by_fingerprint[fingerprint] = root_id
            
            return trust_root
    
    async def get_trust_root(
        self,
        root_id: str,
    ) -> Optional[TrustRoot]:
        """Get trust root by ID"""
        return self._roots.get(root_id)
    
    async def get_root_by_fingerprint(
        self,
        fingerprint: str,
    ) -> Optional[TrustRoot]:
        """Get trust root by fingerprint"""
        root_id = self._by_fingerprint.get(fingerprint)
        if root_id:
            return self._roots.get(root_id)
        return None
    
    async def add_trusted_identity(
        self,
        root_id: str,
        identity_id: str,
    ) -> bool:
        """
        Add identity to root's trust chain.
        
        Args:
            root_id: Trust root ID
            identity_id: Identity to trust
        
        Returns:
            True if added
        """
        async with self._lock:
            root = self._roots.get(root_id)
            if not root:
                return False
            
            # Add to root's trusted identities
            if identity_id not in root.trusted_identities:
                root.trusted_identities.append(identity_id)
            
            # Add to trust chain index
            if identity_id not in self._trust_chains:
                self._trust_chains[identity_id] = []
            
            if root_id not in self._trust_chains[identity_id]:
                self._trust_chains[identity_id].append(root_id)
            
            return True
    
    async def remove_trusted_identity(
        self,
        root_id: str,
        identity_id: str,
    ) -> bool:
        """
        Remove identity from root's trust chain.
        
        Args:
            root_id: Trust root ID
            identity_id: Identity to untrust
        
        Returns:
            True if removed
        """
        async with self._lock:
            root = self._roots.get(root_id)
            if not root:
                return False
            
            # Remove from root's trusted identities
            if identity_id in root.trusted_identities:
                root.trusted_identities.remove(identity_id)
            
            # Remove from trust chain index
            if identity_id in self._trust_chains:
                if root_id in self._trust_chains[identity_id]:
                    self._trust_chains[identity_id].remove(root_id)
            
            return True
    
    async def verify_trust_chain(
        self,
        identity_id: str,
        root_id: str,
    ) -> bool:
        """
        Verify identity is trusted by root.
        
        Args:
            identity_id: Identity to verify
            root_id: Trust root ID
        
        Returns:
            True if identity is in trust chain
        """
        root = self._roots.get(root_id)
        if not root:
            return False
        
        # Check if root is valid
        if root.revoked or root.state != IdentityState.ACTIVE:
            return False
        
        # Check if root is expired
        now = datetime.utcnow()
        if root.valid_until and now > root.valid_until:
            return False
        
        # Check trust chain
        return identity_id in root.trusted_identities
    
    async def get_trust_roots_for_identity(
        self,
        identity_id: str,
    ) -> List[TrustRoot]:
        """
        Get all trust roots that trust an identity.
        
        Args:
            identity_id: Identity ID
        
        Returns:
            List of trust roots
        """
        root_ids = self._trust_chains.get(identity_id, [])
        
        return [
            self._roots[rid]
            for rid in root_ids
            if rid in self._roots
        ]
    
    async def revoke_root(
        self,
        root_id: str,
    ) -> bool:
        """
        Revoke trust root (permanent).
        
        Args:
            root_id: Root ID to revoke
        
        Returns:
            True if revoked
        """
        async with self._lock:
            root = self._roots.get(root_id)
            if not root:
                return False
            
            root.state = IdentityState.REVOKED
            root.revoked = True
            
            return True
    
    async def verify_root_certificate(
        self,
        root_id: str,
        certificate: str,
    ) -> bool:
        """
        Verify root certificate matches.
        
        Args:
            root_id: Root ID
            certificate: Certificate to verify
        
        Returns:
            True if certificate matches
        """
        root = self._roots.get(root_id)
        if not root:
            return False
        
        return root.root_certificate == certificate
    
    async def get_active_roots(self) -> List[TrustRoot]:
        """Get all active trust roots"""
        now = datetime.utcnow()
        
        return [
            root
            for root in self._roots.values()
            if root.state == IdentityState.ACTIVE
            and not root.revoked
            and (not root.valid_until or now <= root.valid_until)
        ]
    
    async def get_expired_roots(self) -> List[TrustRoot]:
        """Get all expired trust roots"""
        now = datetime.utcnow()
        
        return [
            root
            for root in self._roots.values()
            if root.valid_until and now > root.valid_until
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get trust root statistics"""
        total = len(self._roots)
        now = datetime.utcnow()
        
        active_count = 0
        revoked_count = 0
        expired_count = 0
        total_trusted = 0
        
        for root in self._roots.values():
            # Active
            if root.state == IdentityState.ACTIVE and not root.revoked:
                if not root.valid_until or now <= root.valid_until:
                    active_count += 1
            
            # Revoked
            if root.revoked:
                revoked_count += 1
            
            # Expired
            if root.valid_until and now > root.valid_until:
                expired_count += 1
            
            # Trusted identities
            total_trusted += len(root.trusted_identities)
        
        return {
            "total_roots": total,
            "active_roots": active_count,
            "revoked_roots": revoked_count,
            "expired_roots": expired_count,
            "total_trusted_identities": total_trusted,
            "avg_trusted_per_root": total_trusted / total if total > 0 else 0,
            "identities_in_chains": len(self._trust_chains),
        }
    
    def _generate_root_keypair(self) -> tuple[str, str]:
        """Generate root cryptographic key pair"""
        # Simulate Ed25519 key generation
        private_key_bytes = secrets.token_bytes(32)
        public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        return public_key_bytes.hex(), private_key_bytes.hex()
    
    def _generate_root_fingerprint(
        self,
        root_id: str,
        public_key: str,
        root_name: str,
    ) -> str:
        """
        Generate root trust fingerprint.
        
        Args:
            root_id: Root ID
            public_key: Public key
            root_name: Root name
        
        Returns:
            Root fingerprint as hex string
        """
        # Combine root components
        components = f"ROOT:{root_id}:{public_key}:{root_name}"
        
        # Generate SHA-256 fingerprint
        fingerprint_bytes = hashlib.sha256(components.encode()).digest()
        
        return fingerprint_bytes.hex()
    
    def _generate_root_certificate(
        self,
        root_id: str,
        public_key: str,
        root_name: str,
    ) -> str:
        """
        Generate self-signed root certificate.
        
        Args:
            root_id: Root ID
            public_key: Public key
            root_name: Root name
        
        Returns:
            Root certificate (simulated)
        """
        # Simulate X.509-like certificate structure
        cert_data = {
            "version": "3",
            "subject": f"CN={root_name},O=S_TIER_LLM_CORE,OU=TrustRoot",
            "issuer": f"CN={root_name},O=S_TIER_LLM_CORE,OU=TrustRoot",  # Self-signed
            "serialNumber": root_id,
            "publicKey": public_key,
            "algorithm": self.key_algorithm.value,
            "validity": {
                "notBefore": datetime.utcnow().isoformat(),
                "notAfter": (datetime.utcnow() + timedelta(days=self.default_validity_years * 365)).isoformat(),
            },
        }
        
        # Generate certificate hash
        cert_string = str(cert_data)
        cert_hash = hashlib.sha256(cert_string.encode()).hexdigest()
        
        return f"CERT_{cert_hash}"


__all__ = ["TrustRootsEngine"]
