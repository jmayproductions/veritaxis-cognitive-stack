# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Run Signatures
# ═══════════════════════════════════════════════════════════════════════════════
# Cryptographic signing and verification of execution runs.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, ClassVar, Dict, List, Optional, Set

from ...core import BaseModule, Result, Ok, Err, CoreException


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RunSignature:
    """
    Cryptographic signature of an execution run.
    
    Contains:
    - Run identification
    - Content hash
    - HMAC signature
    - Verification metadata
    """
    run_id: str
    created_at: datetime
    content_hash: str
    signature: str
    
    # Metadata
    algorithm: str = "HMAC-SHA256"
    version: str = "1.0"
    signer_id: Optional[str] = None
    
    # Verification data
    input_hash: Optional[str] = None
    output_hash: Optional[str] = None
    event_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "run_id": self.run_id,
            "created_at": self.created_at.isoformat(),
            "content_hash": self.content_hash,
            "signature": self.signature,
            "algorithm": self.algorithm,
            "version": self.version,
            "signer_id": self.signer_id,
            "input_hash": self.input_hash,
            "output_hash": self.output_hash,
            "event_count": self.event_count,
        }
    
    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> 'RunSignature':
        """Create from dictionary."""
        return cls(
            run_id=d["run_id"],
            created_at=datetime.fromisoformat(d["created_at"]),
            content_hash=d["content_hash"],
            signature=d["signature"],
            algorithm=d.get("algorithm", "HMAC-SHA256"),
            version=d.get("version", "1.0"),
            signer_id=d.get("signer_id"),
            input_hash=d.get("input_hash"),
            output_hash=d.get("output_hash"),
            event_count=d.get("event_count", 0),
        )
    
    def to_compact(self) -> str:
        """Convert to compact string representation."""
        data = f"{self.run_id}:{self.content_hash}:{self.signature}"
        return base64.urlsafe_b64encode(data.encode()).decode()
    
    @classmethod
    def from_compact(cls, compact: str) -> 'RunSignature':
        """Create from compact string."""
        data = base64.urlsafe_b64decode(compact.encode()).decode()
        run_id, content_hash, signature = data.split(":")
        return cls(
            run_id=run_id,
            created_at=datetime.utcnow(),
            content_hash=content_hash,
            signature=signature,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# SIGNATURE VERIFIER
# ═══════════════════════════════════════════════════════════════════════════════

class SignatureVerifier(BaseModule):
    """
    Signs and verifies execution runs.
    
    Features:
    - HMAC-based signing
    - Key rotation support
    - Signature verification
    - Tamper detection
    
    Example:
        verifier = SignatureVerifier(secret_key="my-secret")
        
        async with verifier.lifecycle():
            # Sign a run
            signature = verifier.sign(
                run_id="run-123",
                content={"events": [...]}
            )
            
            # Later, verify
            is_valid = verifier.verify(signature, content)
    """
    
    MODULE_NAME: ClassVar[str] = "SignatureVerifier"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"signing", "verification", "security"}
    
    def __init__(
        self,
        secret_key: Optional[str] = None,
        signer_id: Optional[str] = None,
        **kwargs,
    ):
        """
        Initialize the verifier.
        
        Args:
            secret_key: HMAC secret key (generated if not provided)
            signer_id: Identifier for this signer
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._secret_key = secret_key or secrets.token_hex(32)
        self._signer_id = signer_id or f"signer-{uuid.uuid4().hex[:8]}"
        self._key_rotation: Dict[str, str] = {}  # version -> key
    
    def _compute_hash(self, content: Dict[str, Any]) -> str:
        """Compute content hash."""
        serialized = json.dumps(content, sort_keys=True, default=str)
        return hashlib.sha256(serialized.encode()).hexdigest()
    
    def _compute_signature(self, content_hash: str) -> str:
        """Compute HMAC signature."""
        signature = hmac.new(
            self._secret_key.encode(),
            content_hash.encode(),
            hashlib.sha256,
        ).hexdigest()
        return signature
    
    def sign(
        self,
        run_id: str,
        content: Dict[str, Any],
        input_data: Optional[Dict[str, Any]] = None,
        output_data: Optional[Dict[str, Any]] = None,
    ) -> RunSignature:
        """
        Sign an execution run.
        
        Args:
            run_id: Run identifier
            content: Full run content to sign
            input_data: Optional input data for separate hash
            output_data: Optional output data for separate hash
            
        Returns:
            Run signature
        """
        content_hash = self._compute_hash(content)
        signature = self._compute_signature(content_hash)
        
        input_hash = self._compute_hash(input_data) if input_data else None
        output_hash = self._compute_hash(output_data) if output_data else None
        
        return RunSignature(
            run_id=run_id,
            created_at=datetime.utcnow(),
            content_hash=content_hash,
            signature=signature,
            signer_id=self._signer_id,
            input_hash=input_hash,
            output_hash=output_hash,
            event_count=len(content.get("events", [])),
        )
    
    def verify(
        self,
        signature: RunSignature,
        content: Dict[str, Any],
    ) -> Result[bool, str]:
        """
        Verify a run signature.
        
        Args:
            signature: The signature to verify
            content: The content to verify against
            
        Returns:
            Result indicating validity
        """
        # Compute content hash
        content_hash = self._compute_hash(content)
        
        # Check hash matches
        if content_hash != signature.content_hash:
            return Err("Content hash mismatch - content has been modified")
        
        # Compute expected signature
        expected_signature = self._compute_signature(content_hash)
        
        # Constant-time comparison
        if not hmac.compare_digest(expected_signature, signature.signature):
            return Err("Signature verification failed")
        
        return Ok(True)
    
    def verify_compact(
        self,
        compact_signature: str,
        content: Dict[str, Any],
    ) -> Result[bool, str]:
        """Verify a compact signature string."""
        try:
            signature = RunSignature.from_compact(compact_signature)
            return self.verify(signature, content)
        except Exception as e:
            return Err(f"Invalid signature format: {e}")
    
    def rotate_key(self, new_key: str, version: str) -> None:
        """
        Rotate to a new secret key.
        
        Args:
            new_key: New secret key
            version: Version identifier for this key
        """
        self._key_rotation[version] = self._secret_key
        self._secret_key = new_key
    
    def verify_with_key_version(
        self,
        signature: RunSignature,
        content: Dict[str, Any],
        key_version: str,
    ) -> Result[bool, str]:
        """Verify using a specific key version."""
        if key_version not in self._key_rotation:
            return Err(f"Unknown key version: {key_version}")
        
        old_key = self._secret_key
        self._secret_key = self._key_rotation[key_version]
        
        try:
            result = self.verify(signature, content)
        finally:
            self._secret_key = old_key
        
        return result


# ═══════════════════════════════════════════════════════════════════════════════
# UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

def generate_run_id() -> str:
    """Generate a unique run ID."""
    return f"run-{uuid.uuid4().hex[:16]}"


def generate_signing_key() -> str:
    """Generate a secure signing key."""
    return secrets.token_hex(32)
