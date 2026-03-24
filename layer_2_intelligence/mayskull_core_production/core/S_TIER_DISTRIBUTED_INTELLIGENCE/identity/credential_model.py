# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Credential Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Credential model.

Verifiable credentials for distributed intelligence.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import hashlib
import secrets


class CredentialType(Enum):
    """Credential types."""
    IDENTITY = "identity"
    CAPABILITY = "capability"
    AUTHORIZATION = "authorization"
    ATTESTATION = "attestation"
    DELEGATION = "delegation"


class CredentialStatus(Enum):
    """Credential statuses."""
    VALID = "valid"
    EXPIRED = "expired"
    REVOKED = "revoked"
    SUSPENDED = "suspended"


@dataclass
class Credential:
    """Verifiable credential."""
    id: str
    type: CredentialType
    issuer: str
    subject: str
    claims: Dict[str, Any]
    signature: str
    status: CredentialStatus = CredentialStatus.VALID
    issued_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None


class CredentialModel:
    """
    Credential model.
    
    Manages verifiable credentials.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._credentials: Dict[str, Credential] = {}
        self._revocation_list: set = set()
        
        # Issuer key (simulated)
        self._issuer_key = secrets.token_hex(32)
        
        # Statistics
        self._stats = {
            "credentials_issued": 0,
            "credentials_revoked": 0,
            "verifications": 0,
        }
    
    def issue(
        self,
        credential_type: CredentialType,
        subject: str,
        claims: Dict[str, Any],
        expires_at: Optional[datetime] = None,
    ) -> Credential:
        """Issue credential."""
        cred_id = f"cred-{secrets.token_hex(8)}"
        
        # Create signature
        sig_data = f"{cred_id}{subject}{self._issuer_key}"
        signature = hashlib.sha256(sig_data.encode()).hexdigest()
        
        credential = Credential(
            id=cred_id,
            type=credential_type,
            issuer=self._node_id,
            subject=subject,
            claims=claims,
            signature=signature,
            expires_at=expires_at,
        )
        
        self._credentials[cred_id] = credential
        self._stats["credentials_issued"] += 1
        
        return credential
    
    def verify(
        self,
        credential_id: str,
    ) -> Dict[str, Any]:
        """Verify credential."""
        self._stats["verifications"] += 1
        
        if credential_id not in self._credentials:
            return {"valid": False, "reason": "not_found"}
        
        credential = self._credentials[credential_id]
        
        # Check revocation
        if credential_id in self._revocation_list:
            return {"valid": False, "reason": "revoked"}
        
        if credential.status == CredentialStatus.REVOKED:
            return {"valid": False, "reason": "revoked"}
        
        if credential.status == CredentialStatus.SUSPENDED:
            return {"valid": False, "reason": "suspended"}
        
        # Check expiration
        if credential.expires_at and credential.expires_at < datetime.now():
            credential.status = CredentialStatus.EXPIRED
            return {"valid": False, "reason": "expired"}
        
        # Verify signature
        sig_data = f"{credential.id}{credential.subject}{self._issuer_key}"
        expected_sig = hashlib.sha256(sig_data.encode()).hexdigest()
        
        if credential.signature != expected_sig:
            return {"valid": False, "reason": "invalid_signature"}
        
        return {
            "valid": True,
            "credential_id": credential_id,
            "type": credential.type.value,
            "claims": credential.claims,
        }
    
    def revoke(
        self,
        credential_id: str,
    ) -> Dict[str, Any]:
        """Revoke credential."""
        if credential_id not in self._credentials:
            return {"revoked": False, "reason": "not_found"}
        
        self._credentials[credential_id].status = CredentialStatus.REVOKED
        self._revocation_list.add(credential_id)
        
        self._stats["credentials_revoked"] += 1
        
        return {"revoked": True, "credential_id": credential_id}
    
    def suspend(
        self,
        credential_id: str,
    ) -> Dict[str, Any]:
        """Suspend credential."""
        if credential_id not in self._credentials:
            return {"suspended": False, "reason": "not_found"}
        
        self._credentials[credential_id].status = CredentialStatus.SUSPENDED
        
        return {"suspended": True, "credential_id": credential_id}
    
    def reinstate(
        self,
        credential_id: str,
    ) -> Dict[str, Any]:
        """Reinstate suspended credential."""
        if credential_id not in self._credentials:
            return {"reinstated": False, "reason": "not_found"}
        
        credential = self._credentials[credential_id]
        
        if credential.status == CredentialStatus.REVOKED:
            return {"reinstated": False, "reason": "cannot_reinstate_revoked"}
        
        if credential_id in self._revocation_list:
            return {"reinstated": False, "reason": "in_revocation_list"}
        
        credential.status = CredentialStatus.VALID
        
        return {"reinstated": True, "credential_id": credential_id}
    
    def get_credential(
        self,
        credential_id: str,
    ) -> Optional[Credential]:
        """Get credential by ID."""
        return self._credentials.get(credential_id)
    
    def list_credentials(
        self,
        subject: Optional[str] = None,
        credential_type: Optional[CredentialType] = None,
        status: Optional[CredentialStatus] = None,
    ) -> List[Credential]:
        """List credentials with filters."""
        creds = list(self._credentials.values())
        
        if subject:
            creds = [c for c in creds if c.subject == subject]
        
        if credential_type:
            creds = [c for c in creds if c.type == credential_type]
        
        if status:
            creds = [c for c in creds if c.status == status]
        
        return creds
    
    def get_revocation_list(self) -> List[str]:
        """Get revocation list."""
        return list(self._revocation_list)
    
    def is_revoked(
        self,
        credential_id: str,
    ) -> bool:
        """Check if credential is revoked."""
        return credential_id in self._revocation_list
    
    def get_stats(self) -> Dict[str, Any]:
        """Get credential statistics."""
        return {
            "node_id": self._node_id,
            "total_credentials": len(self._credentials),
            "revoked_count": len(self._revocation_list),
            **self._stats,
        }
