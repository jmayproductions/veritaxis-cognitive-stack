"""
CryptographicIdentity Engine v1.0.0

Cryptographic identity management with key lifecycle,
rotation, certificates, and trust chains.
"""

import asyncio
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from uuid import uuid4

from .schemas import (
    CryptographicIdentity,
    IdentityType,
    IdentityState,
    SignatureAlgorithm,
    TrustLevel,
)


class CryptographicIdentityEngine:
    """
    Cryptographic identity management engine.
    
    Provides:
    - Key generation and management
    - Key rotation
    - Key expiration tracking
    - Certificate management
    - Trust chain management
    - Key fingerprinting
    """
    
    def __init__(
        self,
        default_algorithm: SignatureAlgorithm = SignatureAlgorithm.ED25519,
        default_key_validity_days: int = 365,
        rotation_warning_days: int = 30,
    ):
        self.default_algorithm = default_algorithm
        self.default_key_validity_days = default_key_validity_days
        self.rotation_warning_days = rotation_warning_days
        
        # Storage
        self._identities: Dict[str, CryptographicIdentity] = {}
        self._by_fingerprint: Dict[str, str] = {}  # fingerprint -> identity_id
        self._by_entity: Dict[str, str] = {}  # entity_id -> crypto_identity_id
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_cryptographic_identity(
        self,
        identity_id: str,
        identity_type: IdentityType,
        trust_level: TrustLevel = TrustLevel.SYSTEM,
        key_algorithm: Optional[SignatureAlgorithm] = None,
        validity_days: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> CryptographicIdentity:
        """
        Create new cryptographic identity with key generation.
        
        Args:
            identity_id: Associated identity ID (system/kernel/agent/etc)
            identity_type: Type of identity
            trust_level: Trust level
            key_algorithm: Key algorithm (default: Ed25519)
            validity_days: Key validity in days (default: 365)
            metadata: Additional metadata
        
        Returns:
            CryptographicIdentity with generated keys
        """
        async with self._lock:
            algorithm = key_algorithm or self.default_algorithm
            validity = validity_days or self.default_key_validity_days
            
            # Generate key pair
            public_key, private_key = self._generate_keypair(algorithm)
            
            # Generate key fingerprint
            key_fingerprint = self._generate_key_fingerprint(public_key, algorithm)
            
            # Calculate expiration
            created_at = datetime.utcnow()
            expires_at = created_at + timedelta(days=validity)
            rotation_due = expires_at - timedelta(days=self.rotation_warning_days)
            
            # Create identity
            crypto_identity = CryptographicIdentity(
                identity_id=identity_id,
                identity_type=identity_type,
                public_key=public_key,
                key_algorithm=algorithm,
                key_fingerprint=key_fingerprint,
                created_at=created_at,
                expires_at=expires_at,
                rotation_due=rotation_due,
                previous_keys=[],
                certificates=[],
                trust_level=trust_level,
                trusted_by=[],
                state=IdentityState.ACTIVE,
                revoked=False,
                metadata=metadata or {},
            )
            
            # Store
            self._identities[identity_id] = crypto_identity
            self._by_fingerprint[key_fingerprint] = identity_id
            self._by_entity[identity_id] = identity_id
            
            return crypto_identity
    
    async def get_cryptographic_identity(
        self,
        identity_id: str,
    ) -> Optional[CryptographicIdentity]:
        """Get cryptographic identity by ID"""
        return self._identities.get(identity_id)
    
    async def get_identity_by_fingerprint(
        self,
        fingerprint: str,
    ) -> Optional[CryptographicIdentity]:
        """Get identity by key fingerprint"""
        identity_id = self._by_fingerprint.get(fingerprint)
        if identity_id:
            return self._identities.get(identity_id)
        return None
    
    async def rotate_key(
        self,
        identity_id: str,
        new_validity_days: Optional[int] = None,
    ) -> bool:
        """
        Rotate cryptographic key (generate new key, archive old).
        
        Args:
            identity_id: Identity ID
            new_validity_days: Validity for new key
        
        Returns:
            True if rotated successfully
        """
        async with self._lock:
            identity = self._identities.get(identity_id)
            if not identity:
                return False
            
            # Archive old key
            identity.previous_keys.append(identity.public_key)
            
            # Remove old fingerprint mapping
            if identity.key_fingerprint in self._by_fingerprint:
                del self._by_fingerprint[identity.key_fingerprint]
            
            # Generate new key pair
            new_public_key, new_private_key = self._generate_keypair(identity.key_algorithm)
            new_fingerprint = self._generate_key_fingerprint(new_public_key, identity.key_algorithm)
            
            # Update identity
            identity.public_key = new_public_key
            identity.key_fingerprint = new_fingerprint
            identity.state = IdentityState.ACTIVE
            
            # Update expiration
            validity = new_validity_days or self.default_key_validity_days
            created_at = datetime.utcnow()
            identity.expires_at = created_at + timedelta(days=validity)
            identity.rotation_due = identity.expires_at - timedelta(days=self.rotation_warning_days)
            
            # Store new fingerprint mapping
            self._by_fingerprint[new_fingerprint] = identity_id
            
            return True
    
    async def verify_key(
        self,
        identity_id: str,
        public_key: str,
    ) -> bool:
        """
        Verify public key matches identity.
        
        Args:
            identity_id: Identity ID
            public_key: Public key to verify
        
        Returns:
            True if key matches (current or previous)
        """
        identity = self._identities.get(identity_id)
        if not identity:
            return False
        
        # Check current key
        if identity.public_key == public_key:
            return True
        
        # Check previous keys
        if public_key in identity.previous_keys:
            return True
        
        return False
    
    async def add_certificate(
        self,
        identity_id: str,
        certificate: str,
    ) -> bool:
        """
        Add certificate to identity.
        
        Args:
            identity_id: Identity ID
            certificate: Certificate data
        
        Returns:
            True if added
        """
        async with self._lock:
            identity = self._identities.get(identity_id)
            if not identity:
                return False
            
            if certificate not in identity.certificates:
                identity.certificates.append(certificate)
            
            return True
    
    async def add_trust(
        self,
        identity_id: str,
        trusted_by_id: str,
    ) -> bool:
        """
        Add trust relationship (identity is trusted by another).
        
        Args:
            identity_id: Identity being trusted
            trusted_by_id: Identity providing trust
        
        Returns:
            True if added
        """
        async with self._lock:
            identity = self._identities.get(identity_id)
            if not identity:
                return False
            
            if trusted_by_id not in identity.trusted_by:
                identity.trusted_by.append(trusted_by_id)
            
            return True
    
    async def revoke_key(
        self,
        identity_id: str,
    ) -> bool:
        """
        Revoke cryptographic identity (permanent).
        
        Args:
            identity_id: Identity ID
        
        Returns:
            True if revoked
        """
        async with self._lock:
            identity = self._identities.get(identity_id)
            if not identity:
                return False
            
            identity.state = IdentityState.REVOKED
            identity.revoked = True
            
            return True
    
    async def check_expiration(
        self,
        identity_id: str,
    ) -> Dict[str, Any]:
        """
        Check key expiration status.
        
        Args:
            identity_id: Identity ID
        
        Returns:
            Dict with expiration info
        """
        identity = self._identities.get(identity_id)
        if not identity:
            return {"error": "Identity not found"}
        
        now = datetime.utcnow()
        
        # Check if expired
        expired = False
        if identity.expires_at:
            expired = now > identity.expires_at
        
        # Check if rotation due
        rotation_due = False
        days_until_rotation = None
        if identity.rotation_due:
            rotation_due = now > identity.rotation_due
            days_until_rotation = (identity.rotation_due - now).days
        
        # Days until expiration
        days_until_expiration = None
        if identity.expires_at:
            days_until_expiration = (identity.expires_at - now).days
        
        return {
            "identity_id": identity_id,
            "expired": expired,
            "rotation_due": rotation_due,
            "days_until_expiration": days_until_expiration,
            "days_until_rotation": days_until_rotation,
            "state": identity.state.value,
            "revoked": identity.revoked,
        }
    
    async def get_keys_needing_rotation(self) -> List[CryptographicIdentity]:
        """
        Get all identities with keys needing rotation.
        
        Returns:
            List of identities needing rotation
        """
        now = datetime.utcnow()
        
        needing_rotation = []
        for identity in self._identities.values():
            if identity.rotation_due and now > identity.rotation_due:
                if not identity.revoked and identity.state == IdentityState.ACTIVE:
                    needing_rotation.append(identity)
        
        return needing_rotation
    
    async def get_expired_keys(self) -> List[CryptographicIdentity]:
        """
        Get all identities with expired keys.
        
        Returns:
            List of identities with expired keys
        """
        now = datetime.utcnow()
        
        expired = []
        for identity in self._identities.values():
            if identity.expires_at and now > identity.expires_at:
                if not identity.revoked:
                    expired.append(identity)
        
        return expired
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get cryptographic identity statistics"""
        total = len(self._identities)
        now = datetime.utcnow()
        
        by_state = {}
        by_algorithm = {}
        by_trust_level = {}
        expired_count = 0
        rotation_due_count = 0
        revoked_count = 0
        
        for identity in self._identities.values():
            # By state
            state_key = identity.state.value
            by_state[state_key] = by_state.get(state_key, 0) + 1
            
            # By algorithm
            algo_key = identity.key_algorithm.value
            by_algorithm[algo_key] = by_algorithm.get(algo_key, 0) + 1
            
            # By trust level
            trust_key = identity.trust_level.value
            by_trust_level[trust_key] = by_trust_level.get(trust_key, 0) + 1
            
            # Expiration
            if identity.expires_at and now > identity.expires_at:
                expired_count += 1
            
            # Rotation due
            if identity.rotation_due and now > identity.rotation_due:
                rotation_due_count += 1
            
            # Revoked
            if identity.revoked:
                revoked_count += 1
        
        return {
            "total_identities": total,
            "active_identities": by_state.get("active", 0),
            "expired_keys": expired_count,
            "keys_needing_rotation": rotation_due_count,
            "revoked_identities": revoked_count,
            "by_algorithm": by_algorithm,
            "by_trust_level": by_trust_level,
            "unique_fingerprints": len(self._by_fingerprint),
        }
    
    def _generate_keypair(
        self,
        algorithm: SignatureAlgorithm,
    ) -> tuple[str, str]:
        """
        Generate cryptographic key pair.
        
        Args:
            algorithm: Signature algorithm
        
        Returns:
            (public_key, private_key) as hex strings
        """
        if algorithm == SignatureAlgorithm.ED25519:
            # Simulate Ed25519 (32 bytes)
            private_key_bytes = secrets.token_bytes(32)
            public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        elif algorithm == SignatureAlgorithm.RSA_4096:
            # Simulate RSA-4096 (512 bytes)
            private_key_bytes = secrets.token_bytes(512)
            public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        elif algorithm in (SignatureAlgorithm.ECDSA_P256, SignatureAlgorithm.ECDSA_P384):
            # Simulate ECDSA (32 or 48 bytes)
            size = 32 if algorithm == SignatureAlgorithm.ECDSA_P256 else 48
            private_key_bytes = secrets.token_bytes(size)
            public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        else:
            # Default to Ed25519-like
            private_key_bytes = secrets.token_bytes(32)
            public_key_bytes = hashlib.sha256(private_key_bytes).digest()
        
        return public_key_bytes.hex(), private_key_bytes.hex()
    
    def _generate_key_fingerprint(
        self,
        public_key: str,
        algorithm: SignatureAlgorithm,
    ) -> str:
        """
        Generate key fingerprint.
        
        Args:
            public_key: Public key (hex)
            algorithm: Algorithm
        
        Returns:
            Key fingerprint as hex string
        """
        # Combine key and algorithm
        data = f"{public_key}:{algorithm.value}"
        
        # Generate SHA-256 fingerprint
        fingerprint_bytes = hashlib.sha256(data.encode()).digest()
        
        return fingerprint_bytes.hex()


__all__ = ["CryptographicIdentityEngine"]
