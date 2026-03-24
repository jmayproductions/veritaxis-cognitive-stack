# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Node Identity
# ═══════════════════════════════════════════════════════════════════════════════

"""
Node identity management.

Handles cryptographic identity for nodes.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import hashlib
import secrets


class IdentityType(Enum):
    """Identity types."""
    SELF_SIGNED = "self_signed"
    CA_SIGNED = "ca_signed"
    FEDERATED = "federated"
    SOVEREIGN = "sovereign"


class CredentialType(Enum):
    """Credential types."""
    PUBLIC_KEY = "public_key"
    CERTIFICATE = "certificate"
    TOKEN = "token"
    ATTESTATION = "attestation"


@dataclass
class Credential:
    """Node credential."""
    id: str
    cred_type: CredentialType
    value: str
    issuer: str
    issued_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class NodeIdentity:
    """
    Node identity manager.
    
    Manages cryptographic identity for a node.
    """
    
    def __init__(
        self,
        node_id: str,
        identity_type: IdentityType = IdentityType.SELF_SIGNED,
    ):
        self._node_id = node_id
        self._identity_type = identity_type
        
        # Key material (simulated)
        self._private_key: Optional[str] = None
        self._public_key: Optional[str] = None
        
        # Credentials
        self._credentials: Dict[str, Credential] = {}
        
        # Identity chain
        self._attestations: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "signatures_created": 0,
            "signatures_verified": 0,
            "attestations_received": 0,
        }
        
        # Generate initial keys
        self._generate_keys()
    
    @property
    def node_id(self) -> str:
        """Get node ID."""
        return self._node_id
    
    @property
    def public_key(self) -> Optional[str]:
        """Get public key."""
        return self._public_key
    
    @property
    def identity_type(self) -> IdentityType:
        """Get identity type."""
        return self._identity_type
    
    def _generate_keys(self) -> None:
        """Generate key pair."""
        # Simulated key generation
        self._private_key = secrets.token_hex(32)
        self._public_key = hashlib.sha256(
            self._private_key.encode()
        ).hexdigest()
    
    def sign(self, data: bytes) -> str:
        """Sign data with private key."""
        if not self._private_key:
            raise ValueError("No private key available")
        
        # Simulated signing
        signature = hashlib.sha256(
            data + self._private_key.encode()
        ).hexdigest()
        
        self._stats["signatures_created"] += 1
        
        return signature
    
    def verify(
        self,
        data: bytes,
        signature: str,
        public_key: str,
    ) -> bool:
        """Verify signature."""
        # Simulated verification
        # In production, use proper crypto
        self._stats["signatures_verified"] += 1
        
        return len(signature) == 64  # Basic check
    
    def add_credential(
        self,
        cred_type: CredentialType,
        value: str,
        issuer: str,
        expires_at: Optional[datetime] = None,
    ) -> Credential:
        """Add credential."""
        cred_id = f"CRED-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        credential = Credential(
            id=cred_id,
            cred_type=cred_type,
            value=value,
            issuer=issuer,
            expires_at=expires_at,
        )
        
        self._credentials[cred_id] = credential
        
        return credential
    
    def get_credential(
        self,
        cred_id: str,
    ) -> Optional[Credential]:
        """Get credential by ID."""
        return self._credentials.get(cred_id)
    
    def get_credentials(
        self,
        cred_type: Optional[CredentialType] = None,
    ) -> List[Credential]:
        """Get credentials."""
        creds = list(self._credentials.values())
        
        if cred_type:
            creds = [c for c in creds if c.cred_type == cred_type]
        
        return creds
    
    def revoke_credential(
        self,
        cred_id: str,
    ) -> Dict[str, Any]:
        """Revoke credential."""
        if cred_id not in self._credentials:
            return {"revoked": False, "reason": "not_found"}
        
        del self._credentials[cred_id]
        
        return {"revoked": True, "cred_id": cred_id}
    
    def add_attestation(
        self,
        attester: str,
        claim: str,
        signature: str,
    ) -> Dict[str, Any]:
        """Add attestation from another node."""
        attestation = {
            "attester": attester,
            "claim": claim,
            "signature": signature,
            "received_at": datetime.now().isoformat(),
        }
        
        self._attestations.append(attestation)
        self._stats["attestations_received"] += 1
        
        return {
            "added": True,
            "attestation": attestation,
        }
    
    def get_attestations(self) -> List[Dict[str, Any]]:
        """Get attestations."""
        return self._attestations.copy()
    
    def create_attestation(
        self,
        target: str,
        claim: str,
    ) -> Dict[str, Any]:
        """Create attestation for another node."""
        data = f"{target}:{claim}".encode()
        signature = self.sign(data)
        
        return {
            "attester": self._node_id,
            "target": target,
            "claim": claim,
            "signature": signature,
        }
    
    def export_identity(self) -> Dict[str, Any]:
        """Export public identity information."""
        return {
            "node_id": self._node_id,
            "identity_type": self._identity_type.value,
            "public_key": self._public_key,
            "credentials": [
                {
                    "id": c.id,
                    "type": c.cred_type.value,
                    "issuer": c.issuer,
                }
                for c in self._credentials.values()
            ],
            "attestations": len(self._attestations),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get identity statistics."""
        return {
            "node_id": self._node_id,
            "identity_type": self._identity_type.value,
            "has_keys": self._public_key is not None,
            "credentials": len(self._credentials),
            "attestations": len(self._attestations),
            **self._stats,
        }
