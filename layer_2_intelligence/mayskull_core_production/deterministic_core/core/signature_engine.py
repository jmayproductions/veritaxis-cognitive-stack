# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Signature Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import hmac
import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum


class SignatureScheme(str, Enum):
    """Signature schemes."""
    HMAC_SHA256 = "hmac_sha256"
    HMAC_SHA512 = "hmac_sha512"


@dataclass
class Signature:
    """Cryptographic signature."""
    signature_id: str
    signature_value: str
    scheme: SignatureScheme
    timestamp: datetime
    data_hash: str
    metadata: Dict[str, Any] = field(default_factory=dict)


class SignatureEngine:
    """
    Cryptographic signing for execution verification.
    
    Provides:
    - Tamper-evident signatures
    - Execution authenticity
    - Non-repudiation
    """
    
    def __init__(
        self,
        secret_key: Optional[str] = None,
        scheme: SignatureScheme = SignatureScheme.HMAC_SHA256,
    ):
        self._secret_key = secret_key or self._generate_key()
        self._scheme = scheme
        self._signatures: Dict[str, Signature] = {}
    
    def _generate_key(self) -> str:
        """Generate a secret key."""
        import secrets
        return secrets.token_hex(32)
    
    def sign(
        self,
        data: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Sign data with the secret key.
        
        Args:
            data: Data (usually a hash) to sign
            metadata: Optional metadata to include
            
        Returns:
            Signature string
        """
        import uuid
        
        # Compute signature
        if self._scheme == SignatureScheme.HMAC_SHA256:
            signature_value = hmac.new(
                self._secret_key.encode(),
                data.encode(),
                hashlib.sha256,
            ).hexdigest()
        elif self._scheme == SignatureScheme.HMAC_SHA512:
            signature_value = hmac.new(
                self._secret_key.encode(),
                data.encode(),
                hashlib.sha512,
            ).hexdigest()
        else:
            signature_value = hmac.new(
                self._secret_key.encode(),
                data.encode(),
                hashlib.sha256,
            ).hexdigest()
        
        # Record signature
        signature_id = str(uuid.uuid4())
        sig = Signature(
            signature_id=signature_id,
            signature_value=signature_value,
            scheme=self._scheme,
            timestamp=datetime.now(),
            data_hash=data,
            metadata=metadata or {},
        )
        self._signatures[signature_id] = sig
        
        return signature_value
    
    def verify(
        self,
        data: str,
        signature: str,
    ) -> bool:
        """
        Verify a signature.
        
        Args:
            data: Original data
            signature: Signature to verify
            
        Returns:
            True if signature is valid
        """
        expected = self.sign(data)
        return hmac.compare_digest(expected, signature)
    
    def sign_snapshot(
        self,
        snapshot_hash: str,
        execution_id: Optional[str] = None,
    ) -> str:
        """Sign a snapshot hash."""
        metadata = {"type": "snapshot"}
        if execution_id:
            metadata["execution_id"] = execution_id
        return self.sign(snapshot_hash, metadata)
    
    def sign_execution(
        self,
        execution_hash: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Sign an execution hash."""
        metadata = {"type": "execution"}
        if context:
            metadata["context"] = context
        return self.sign(execution_hash, metadata)
    
    def create_certificate(
        self,
        data_hash: str,
        issuer: str = "DeterministicCore",
        subject: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Create a signed certificate for data."""
        import uuid
        
        certificate = {
            "certificate_id": str(uuid.uuid4()),
            "issuer": issuer,
            "subject": subject or "execution",
            "data_hash": data_hash,
            "issued_at": datetime.now().isoformat(),
            "scheme": self._scheme.value,
        }
        
        # Sign the certificate
        cert_data = f"{certificate['issuer']}:{certificate['subject']}:{data_hash}"
        certificate["signature"] = self.sign(cert_data)
        
        return certificate
    
    def verify_certificate(
        self,
        certificate: Dict[str, Any],
    ) -> bool:
        """Verify a certificate's signature."""
        cert_data = f"{certificate['issuer']}:{certificate['subject']}:{certificate['data_hash']}"
        return self.verify(cert_data, certificate.get("signature", ""))
    
    def get_signature(self, signature_id: str) -> Optional[Signature]:
        """Get a signature by ID."""
        return self._signatures.get(signature_id)
    
    def get_signatures_for_hash(self, data_hash: str) -> List[Signature]:
        """Get all signatures for a hash."""
        return [
            sig for sig in self._signatures.values()
            if sig.data_hash == data_hash
        ]
    
    def rotate_key(self, new_key: Optional[str] = None) -> str:
        """Rotate the secret key."""
        old_key = self._secret_key
        self._secret_key = new_key or self._generate_key()
        return old_key
    
    def get_stats(self) -> Dict[str, Any]:
        """Get signature statistics."""
        return {
            "total_signatures": len(self._signatures),
            "scheme": self._scheme.value,
        }
    
    @property
    def scheme(self) -> SignatureScheme:
        """Current signature scheme."""
        return self._scheme
