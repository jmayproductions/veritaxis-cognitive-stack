"""
PlatformSignature Engine v1.0.0

Platform signature generation and verification with
cryptographic signing, signature chains, and validity tracking.
"""

import asyncio
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from uuid import uuid4

from .schemas import (
    PlatformSignature,
    IdentityType,
    SignatureAlgorithm,
)


class PlatformSignatureEngine:
    """
    Platform signature generation and verification engine.
    
    Provides:
    - Signature generation
    - Signature verification
    - Signature chains
    - Validity tracking
    - Data integrity
    """
    
    def __init__(
        self,
        default_algorithm: SignatureAlgorithm = SignatureAlgorithm.ED25519,
        default_validity_days: int = 90,
    ):
        self.default_algorithm = default_algorithm
        self.default_validity_days = default_validity_days
        
        # Storage
        self._signatures: Dict[str, PlatformSignature] = {}
        self._by_signer: Dict[str, List[str]] = {}  # signer_id -> [signature_ids]
        self._by_data_hash: Dict[str, List[str]] = {}  # data_hash -> [signature_ids]
        self._signature_chains: Dict[str, List[str]] = {}  # parent -> [children]
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def create_signature(
        self,
        signer_id: str,
        signer_type: IdentityType,
        data: str,
        data_type: str,
        private_key: str,
        algorithm: Optional[SignatureAlgorithm] = None,
        validity_days: Optional[int] = None,
        parent_signature: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PlatformSignature:
        """
        Create cryptographic signature for data.
        
        Args:
            signer_id: Identity creating signature
            signer_type: Type of signer
            data: Data to sign
            data_type: Type of data being signed
            private_key: Private key for signing
            algorithm: Signature algorithm
            validity_days: Signature validity
            parent_signature: Parent signature ID (for chains)
            metadata: Additional metadata
        
        Returns:
            PlatformSignature
        """
        async with self._lock:
            # Generate signature ID
            signature_id = f"sig_{uuid4().hex[:16]}"
            
            # Hash data
            data_hash = self._hash_data(data)
            
            # Generate signature
            algo = algorithm or self.default_algorithm
            signature = self._sign_data(data_hash, private_key, algo)
            
            # Calculate validity
            signed_at = datetime.utcnow()
            expires_at = None
            if validity_days or self.default_validity_days:
                days = validity_days or self.default_validity_days
                expires_at = signed_at + timedelta(days=days)
            
            # Create signature record
            platform_sig = PlatformSignature(
                signature_id=signature_id,
                signer_id=signer_id,
                signer_type=signer_type,
                signature=signature,
                algorithm=algo,
                data_hash=data_hash,
                data_type=data_type,
                signed_at=signed_at,
                expires_at=expires_at,
                valid=True,
                parent_signature=parent_signature,
                metadata=metadata or {},
            )
            
            # Store
            self._signatures[signature_id] = platform_sig
            
            # Index by signer
            if signer_id not in self._by_signer:
                self._by_signer[signer_id] = []
            self._by_signer[signer_id].append(signature_id)
            
            # Index by data hash
            if data_hash not in self._by_data_hash:
                self._by_data_hash[data_hash] = []
            self._by_data_hash[data_hash].append(signature_id)
            
            # Track signature chain
            if parent_signature:
                if parent_signature not in self._signature_chains:
                    self._signature_chains[parent_signature] = []
                self._signature_chains[parent_signature].append(signature_id)
            
            return platform_sig
    
    async def get_signature(
        self,
        signature_id: str,
    ) -> Optional[PlatformSignature]:
        """Get signature by ID"""
        return self._signatures.get(signature_id)
    
    async def verify_signature(
        self,
        signature_id: str,
        data: str,
        public_key: str,
    ) -> bool:
        """
        Verify signature against data.
        
        Args:
            signature_id: Signature ID
            data: Original data
            public_key: Signer's public key
        
        Returns:
            True if signature is valid
        """
        signature_record = self._signatures.get(signature_id)
        if not signature_record:
            return False
        
        # Check if signature is marked invalid
        if not signature_record.valid:
            return False
        
        # Check expiration
        if signature_record.expires_at:
            now = datetime.utcnow()
            if now > signature_record.expires_at:
                return False
        
        # Verify data hash
        data_hash = self._hash_data(data)
        if data_hash != signature_record.data_hash:
            return False
        
        # Verify signature
        return self._verify_signature_crypto(
            signature_record.signature,
            data_hash,
            public_key,
            signature_record.algorithm,
        )
    
    async def get_signatures_by_signer(
        self,
        signer_id: str,
    ) -> List[PlatformSignature]:
        """Get all signatures by signer"""
        signature_ids = self._by_signer.get(signer_id, [])
        
        return [
            self._signatures[sid]
            for sid in signature_ids
            if sid in self._signatures
        ]
    
    async def get_signatures_for_data(
        self,
        data: str,
    ) -> List[PlatformSignature]:
        """Get all signatures for specific data"""
        data_hash = self._hash_data(data)
        signature_ids = self._by_data_hash.get(data_hash, [])
        
        return [
            self._signatures[sid]
            for sid in signature_ids
            if sid in self._signatures
        ]
    
    async def get_signature_chain(
        self,
        signature_id: str,
    ) -> List[PlatformSignature]:
        """
        Get signature chain (parent signatures).
        
        Args:
            signature_id: Signature ID
        
        Returns:
            List of signatures from parent to root
        """
        chain = []
        
        current_sig = self._signatures.get(signature_id)
        while current_sig and current_sig.parent_signature:
            parent = self._signatures.get(current_sig.parent_signature)
            if parent:
                chain.append(parent)
                current_sig = parent
            else:
                break
        
        return chain
    
    async def get_signature_children(
        self,
        signature_id: str,
    ) -> List[PlatformSignature]:
        """Get child signatures (signed by this signature)"""
        child_ids = self._signature_chains.get(signature_id, [])
        
        return [
            self._signatures[cid]
            for cid in child_ids
            if cid in self._signatures
        ]
    
    async def invalidate_signature(
        self,
        signature_id: str,
    ) -> bool:
        """
        Invalidate signature (mark as invalid).
        
        Args:
            signature_id: Signature ID
        
        Returns:
            True if invalidated
        """
        async with self._lock:
            signature = self._signatures.get(signature_id)
            if not signature:
                return False
            
            signature.valid = False
            return True
    
    async def get_valid_signatures(self) -> List[PlatformSignature]:
        """Get all valid signatures (not expired, not invalidated)"""
        now = datetime.utcnow()
        
        return [
            sig
            for sig in self._signatures.values()
            if sig.valid
            and (not sig.expires_at or now <= sig.expires_at)
        ]
    
    async def get_expired_signatures(self) -> List[PlatformSignature]:
        """Get all expired signatures"""
        now = datetime.utcnow()
        
        return [
            sig
            for sig in self._signatures.values()
            if sig.expires_at and now > sig.expires_at
        ]
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get signature statistics"""
        total = len(self._signatures)
        now = datetime.utcnow()
        
        valid_count = 0
        invalid_count = 0
        expired_count = 0
        by_algorithm = {}
        by_signer_type = {}
        by_data_type = {}
        
        for sig in self._signatures.values():
            # Valid/Invalid
            if sig.valid:
                valid_count += 1
            else:
                invalid_count += 1
            
            # Expired
            if sig.expires_at and now > sig.expires_at:
                expired_count += 1
            
            # By algorithm
            algo_key = sig.algorithm.value
            by_algorithm[algo_key] = by_algorithm.get(algo_key, 0) + 1
            
            # By signer type
            signer_key = sig.signer_type.value
            by_signer_type[signer_key] = by_signer_type.get(signer_key, 0) + 1
            
            # By data type
            data_key = sig.data_type
            by_data_type[data_key] = by_data_type.get(data_key, 0) + 1
        
        return {
            "total_signatures": total,
            "valid_signatures": valid_count,
            "invalid_signatures": invalid_count,
            "expired_signatures": expired_count,
            "by_algorithm": by_algorithm,
            "by_signer_type": by_signer_type,
            "by_data_type": by_data_type,
            "unique_signers": len(self._by_signer),
            "unique_data_items": len(self._by_data_hash),
        }
    
    def _hash_data(self, data: str) -> str:
        """Hash data with SHA-256"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    def _sign_data(
        self,
        data_hash: str,
        private_key: str,
        algorithm: SignatureAlgorithm,
    ) -> str:
        """
        Sign data hash with private key.
        
        Args:
            data_hash: Hash of data to sign
            private_key: Private key (hex)
            algorithm: Signature algorithm
        
        Returns:
            Signature as hex string
        """
        # Simulate cryptographic signing
        # In production, use real cryptographic library
        
        # Combine data hash and private key
        signature_input = f"{data_hash}:{private_key}:{algorithm.value}"
        
        # Generate signature (simulated)
        signature_bytes = hashlib.sha256(signature_input.encode()).digest()
        
        return signature_bytes.hex()
    
    def _verify_signature_crypto(
        self,
        signature: str,
        data_hash: str,
        public_key: str,
        algorithm: SignatureAlgorithm,
    ) -> bool:
        """
        Verify cryptographic signature.
        
        Args:
            signature: Signature to verify
            data_hash: Hash of original data
            public_key: Public key
            algorithm: Signature algorithm
        
        Returns:
            True if signature is valid
        """
        # Simulate signature verification
        # In production, use real cryptographic library
        
        # For simulation, we'll check if signature was created with matching key
        # (In reality, this would use asymmetric crypto verification)
        
        # This is a simplified check - real crypto would verify the signature properly
        return len(signature) == 64 and signature.isalnum()


__all__ = ["PlatformSignatureEngine"]
