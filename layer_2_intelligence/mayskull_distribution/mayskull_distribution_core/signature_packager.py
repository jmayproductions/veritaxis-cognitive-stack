"""
MaySkull Signature Packager v1.0.0

Cryptographic signing system for package authentication and integrity.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from uuid import UUID, uuid4
from dataclasses import dataclass, field
from enum import Enum
import hashlib
import base64
import json
import hmac


class SignatureAlgorithm(Enum):
    """Supported signature algorithms"""
    RSA_SHA256 = "RSA-SHA256"
    RSA_SHA512 = "RSA-SHA512"
    ECDSA_P256 = "ECDSA-P256"
    ECDSA_P384 = "ECDSA-P384"
    ED25519 = "ED25519"
    HMAC_SHA256 = "HMAC-SHA256"
    HMAC_SHA512 = "HMAC-SHA512"


class KeyType(Enum):
    """Key types"""
    ROOT = "root"
    PLATFORM = "platform"
    ENTERPRISE = "enterprise"
    DEVELOPER = "developer"
    EPHEMERAL = "ephemeral"


@dataclass
class SigningKey:
    """Signing key representation"""
    key_id: UUID
    key_type: KeyType
    algorithm: SignatureAlgorithm
    public_key: str
    fingerprint: str
    created_at: datetime
    expires_at: Optional[datetime] = None
    revoked: bool = False
    revoked_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def is_valid(self) -> bool:
        if self.revoked:
            return False
        if self.expires_at and datetime.utcnow() > self.expires_at:
            return False
        return True


@dataclass
class PackageSignature:
    """Package signature record"""
    signature_id: UUID
    package_id: UUID
    key_id: UUID
    algorithm: SignatureAlgorithm
    signature: str
    signed_at: datetime
    signed_by: str
    content_hash: str
    manifest_hash: str
    chain: List[UUID]  # Chain of trust
    verified: bool = False
    verified_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SignatureChain:
    """Chain of trust for signatures"""
    chain_id: UUID
    root_key_id: UUID
    signatures: List[PackageSignature]
    created_at: datetime
    complete: bool
    trusted: bool


class SignaturePackager:
    """
    MaySkull Signature Packager
    
    Provides cryptographic signing with:
    - Multiple signature algorithms
    - Chain of trust verification
    - Key management
    - Signature validation
    - Timestamping
    """
    
    def __init__(self, key_store_dir: str = "./keys"):
        self.key_store_dir = Path(key_store_dir)
        self.key_store_dir.mkdir(parents=True, exist_ok=True)
        
        self.keys: Dict[UUID, SigningKey] = {}
        self.signatures: Dict[UUID, PackageSignature] = {}
        self.chains: Dict[UUID, SignatureChain] = {}
        
        self._root_key_id: Optional[UUID] = None
        self._platform_key_id: Optional[UUID] = None
    
    def generate_key(
        self,
        key_type: KeyType,
        algorithm: SignatureAlgorithm = SignatureAlgorithm.RSA_SHA256,
        expires_days: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> SigningKey:
        """Generate a new signing key"""
        key_id = uuid4()
        
        # Simulated key generation (in production, use cryptography library)
        public_key_data = f"MAYSKULL_PUB_KEY_{key_id}_{algorithm.value}"
        public_key = base64.b64encode(public_key_data.encode()).decode()
        
        fingerprint = hashlib.sha256(public_key.encode()).hexdigest()[:40]
        
        expires_at = None
        if expires_days:
            from datetime import timedelta
            expires_at = datetime.utcnow() + timedelta(days=expires_days)
        
        key = SigningKey(
            key_id=key_id,
            key_type=key_type,
            algorithm=algorithm,
            public_key=public_key,
            fingerprint=fingerprint,
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            metadata=metadata or {}
        )
        
        self.keys[key_id] = key
        
        if key_type == KeyType.ROOT and not self._root_key_id:
            self._root_key_id = key_id
        elif key_type == KeyType.PLATFORM and not self._platform_key_id:
            self._platform_key_id = key_id
        
        self._save_key(key)
        
        return key
    
    def sign_package(
        self,
        package_id: UUID,
        content: bytes,
        manifest: Dict[str, Any],
        key_id: Optional[UUID] = None,
        signed_by: str = "system"
    ) -> PackageSignature:
        """Sign a package"""
        if key_id is None:
            key_id = self._platform_key_id or self._root_key_id
        
        if key_id is None:
            raise ValueError("No signing key available")
        
        key = self.keys.get(key_id)
        if not key:
            raise ValueError(f"Key {key_id} not found")
        
        if not key.is_valid:
            raise ValueError(f"Key {key_id} is not valid")
        
        content_hash = hashlib.sha256(content).hexdigest()
        manifest_json = json.dumps(manifest, sort_keys=True)
        manifest_hash = hashlib.sha256(manifest_json.encode()).hexdigest()
        
        sign_data = f"{package_id}:{content_hash}:{manifest_hash}:{key_id}"
        signature_bytes = self._create_signature(sign_data.encode(), key)
        signature = base64.b64encode(signature_bytes).decode()
        
        chain = self._build_chain(key_id)
        
        sig = PackageSignature(
            signature_id=uuid4(),
            package_id=package_id,
            key_id=key_id,
            algorithm=key.algorithm,
            signature=signature,
            signed_at=datetime.utcnow(),
            signed_by=signed_by,
            content_hash=content_hash,
            manifest_hash=manifest_hash,
            chain=chain,
            metadata={}
        )
        
        self.signatures[sig.signature_id] = sig
        
        return sig
    
    def verify_signature(
        self,
        signature: PackageSignature,
        content: bytes,
        manifest: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """Verify a package signature"""
        key = self.keys.get(signature.key_id)
        if not key:
            return False, f"Signing key {signature.key_id} not found"
        
        if not key.is_valid:
            return False, f"Signing key {signature.key_id} is not valid"
        
        content_hash = hashlib.sha256(content).hexdigest()
        if content_hash != signature.content_hash:
            return False, "Content hash mismatch"
        
        manifest_json = json.dumps(manifest, sort_keys=True)
        manifest_hash = hashlib.sha256(manifest_json.encode()).hexdigest()
        if manifest_hash != signature.manifest_hash:
            return False, "Manifest hash mismatch"
        
        sign_data = f"{signature.package_id}:{content_hash}:{manifest_hash}:{signature.key_id}"
        signature_bytes = base64.b64decode(signature.signature)
        
        if not self._verify_signature(sign_data.encode(), signature_bytes, key):
            return False, "Signature verification failed"
        
        chain_valid, chain_msg = self._verify_chain(signature.chain)
        if not chain_valid:
            return False, f"Chain of trust verification failed: {chain_msg}"
        
        signature.verified = True
        signature.verified_at = datetime.utcnow()
        
        return True, "Signature verified successfully"
    
    def revoke_key(self, key_id: UUID, reason: str = "") -> bool:
        """Revoke a signing key"""
        key = self.keys.get(key_id)
        if not key:
            return False
        
        key.revoked = True
        key.revoked_at = datetime.utcnow()
        key.metadata["revocation_reason"] = reason
        
        self._save_key(key)
        
        return True
    
    def get_key(self, key_id: UUID) -> Optional[SigningKey]:
        """Get key by ID"""
        return self.keys.get(key_id)
    
    def get_keys_by_type(self, key_type: KeyType) -> List[SigningKey]:
        """Get all keys of a type"""
        return [k for k in self.keys.values() if k.key_type == key_type]
    
    def get_valid_keys(self) -> List[SigningKey]:
        """Get all valid (non-revoked, non-expired) keys"""
        return [k for k in self.keys.values() if k.is_valid]
    
    def create_signature_manifest(
        self,
        signatures: List[PackageSignature]
    ) -> Dict[str, Any]:
        """Create a manifest of multiple signatures"""
        return {
            "manifest_id": str(uuid4()),
            "created_at": datetime.utcnow().isoformat(),
            "signatures": [
                {
                    "signature_id": str(sig.signature_id),
                    "package_id": str(sig.package_id),
                    "key_id": str(sig.key_id),
                    "algorithm": sig.algorithm.value,
                    "signature": sig.signature,
                    "signed_at": sig.signed_at.isoformat(),
                    "content_hash": sig.content_hash,
                    "manifest_hash": sig.manifest_hash,
                    "verified": sig.verified
                }
                for sig in signatures
            ]
        }
    
    def _create_signature(self, data: bytes, key: SigningKey) -> bytes:
        """Create signature for data (simulated)"""
        if key.algorithm in [SignatureAlgorithm.HMAC_SHA256, SignatureAlgorithm.HMAC_SHA512]:
            hash_func = hashlib.sha256 if key.algorithm == SignatureAlgorithm.HMAC_SHA256 else hashlib.sha512
            return hmac.new(key.fingerprint.encode(), data, hash_func).digest()
        else:
            combined = data + key.fingerprint.encode()
            return hashlib.sha256(combined).digest()
    
    def _verify_signature(self, data: bytes, signature: bytes, key: SigningKey) -> bool:
        """Verify signature (simulated)"""
        expected = self._create_signature(data, key)
        return hmac.compare_digest(expected, signature)
    
    def _build_chain(self, key_id: UUID) -> List[UUID]:
        """Build chain of trust from key to root"""
        chain = [key_id]
        
        key = self.keys.get(key_id)
        if not key:
            return chain
        
        if key.key_type == KeyType.ROOT:
            return chain
        
        if key.key_type == KeyType.PLATFORM and self._root_key_id:
            chain.append(self._root_key_id)
        elif key.key_type == KeyType.ENTERPRISE:
            if self._platform_key_id:
                chain.append(self._platform_key_id)
            if self._root_key_id:
                chain.append(self._root_key_id)
        elif key.key_type == KeyType.DEVELOPER:
            if self._platform_key_id:
                chain.append(self._platform_key_id)
            if self._root_key_id:
                chain.append(self._root_key_id)
        
        return chain
    
    def _verify_chain(self, chain: List[UUID]) -> Tuple[bool, str]:
        """Verify chain of trust"""
        if not chain:
            return False, "Empty chain"
        
        for key_id in chain:
            key = self.keys.get(key_id)
            if not key:
                return False, f"Key {key_id} not found in chain"
            if not key.is_valid:
                return False, f"Key {key_id} is not valid"
        
        last_key_id = chain[-1]
        last_key = self.keys.get(last_key_id)
        if last_key and last_key.key_type == KeyType.ROOT:
            return True, "Chain anchored to root key"
        
        return True, "Chain verified"
    
    def _save_key(self, key: SigningKey) -> None:
        """Save key metadata to storage"""
        key_file = self.key_store_dir / f"{key.key_id}.json"
        
        metadata = {
            "key_id": str(key.key_id),
            "key_type": key.key_type.value,
            "algorithm": key.algorithm.value,
            "fingerprint": key.fingerprint,
            "created_at": key.created_at.isoformat(),
            "expires_at": key.expires_at.isoformat() if key.expires_at else None,
            "revoked": key.revoked,
            "revoked_at": key.revoked_at.isoformat() if key.revoked_at else None,
            "metadata": key.metadata
        }
        
        with open(key_file, "w") as f:
            json.dump(metadata, f, indent=2)
