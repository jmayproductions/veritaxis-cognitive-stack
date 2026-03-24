# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Identity Sovereignty
# ═══════════════════════════════════════════════════════════════════════════════

"""
Identity sovereignty.

Self-sovereign identity management.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class SovereigntyLevel(Enum):
    """Sovereignty levels."""
    FULL = "full"  # Complete self-control
    DELEGATED = "delegated"  # Partial delegation
    FEDERATED = "federated"  # Federation-managed
    CUSTODIAL = "custodial"  # Third-party custody


class ConsentType(Enum):
    """Consent types."""
    ACCESS = "access"
    SHARE = "share"
    MODIFY = "modify"
    DELETE = "delete"
    DELEGATE = "delegate"


@dataclass
class ConsentRecord:
    """Consent record."""
    id: str
    identity_id: str
    grantee: str
    consent_type: ConsentType
    scope: Set[str]
    granted_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    revoked: bool = False


@dataclass
class SovereignIdentity:
    """Sovereign identity."""
    id: str
    level: SovereigntyLevel
    owner: str
    delegations: Dict[str, Set[str]] = field(default_factory=dict)
    consents: List[str] = field(default_factory=list)
    recovery_keys: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


class IdentitySovereignty:
    """
    Identity sovereignty engine.
    
    Manages self-sovereign identity.
    """
    
    def __init__(self, node_id: str):
        self._node_id = node_id
        self._identities: Dict[str, SovereignIdentity] = {}
        self._consents: Dict[str, ConsentRecord] = {}
        
        # Statistics
        self._stats = {
            "sovereign_identities": 0,
            "consents_granted": 0,
            "consents_revoked": 0,
            "delegations": 0,
        }
    
    def create_sovereign_identity(
        self,
        owner: str,
        level: SovereigntyLevel = SovereigntyLevel.FULL,
        recovery_keys: Optional[List[str]] = None,
    ) -> SovereignIdentity:
        """Create sovereign identity."""
        identity_id = f"sov-{owner[:8]}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        identity = SovereignIdentity(
            id=identity_id,
            level=level,
            owner=owner,
            recovery_keys=recovery_keys or [],
        )
        
        self._identities[identity_id] = identity
        self._stats["sovereign_identities"] += 1
        
        return identity
    
    def grant_consent(
        self,
        identity_id: str,
        grantee: str,
        consent_type: ConsentType,
        scope: Set[str],
        expires_at: Optional[datetime] = None,
    ) -> ConsentRecord:
        """Grant consent."""
        consent_id = f"cons-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        
        consent = ConsentRecord(
            id=consent_id,
            identity_id=identity_id,
            grantee=grantee,
            consent_type=consent_type,
            scope=scope,
            expires_at=expires_at,
        )
        
        self._consents[consent_id] = consent
        
        if identity_id in self._identities:
            self._identities[identity_id].consents.append(consent_id)
        
        self._stats["consents_granted"] += 1
        
        return consent
    
    def revoke_consent(
        self,
        consent_id: str,
    ) -> Dict[str, Any]:
        """Revoke consent."""
        if consent_id not in self._consents:
            return {"revoked": False, "reason": "not_found"}
        
        self._consents[consent_id].revoked = True
        self._stats["consents_revoked"] += 1
        
        return {"revoked": True, "consent_id": consent_id}
    
    def check_consent(
        self,
        identity_id: str,
        grantee: str,
        consent_type: ConsentType,
        scope_item: str,
    ) -> bool:
        """Check if consent exists."""
        for consent in self._consents.values():
            if consent.identity_id != identity_id:
                continue
            if consent.grantee != grantee:
                continue
            if consent.consent_type != consent_type:
                continue
            if consent.revoked:
                continue
            if consent.expires_at and consent.expires_at < datetime.now():
                continue
            if scope_item in consent.scope:
                return True
        
        return False
    
    def delegate(
        self,
        identity_id: str,
        delegate: str,
        permissions: Set[str],
    ) -> Dict[str, Any]:
        """Delegate permissions."""
        if identity_id not in self._identities:
            return {"delegated": False, "reason": "identity_not_found"}
        
        identity = self._identities[identity_id]
        identity.delegations[delegate] = permissions
        
        self._stats["delegations"] += 1
        
        return {
            "delegated": True,
            "identity_id": identity_id,
            "delegate": delegate,
            "permissions": list(permissions),
        }
    
    def revoke_delegation(
        self,
        identity_id: str,
        delegate: str,
    ) -> Dict[str, Any]:
        """Revoke delegation."""
        if identity_id not in self._identities:
            return {"revoked": False, "reason": "identity_not_found"}
        
        identity = self._identities[identity_id]
        
        if delegate in identity.delegations:
            del identity.delegations[delegate]
            return {"revoked": True, "delegate": delegate}
        
        return {"revoked": False, "reason": "delegation_not_found"}
    
    def check_delegation(
        self,
        identity_id: str,
        delegate: str,
        permission: str,
    ) -> bool:
        """Check if delegation exists."""
        if identity_id not in self._identities:
            return False
        
        identity = self._identities[identity_id]
        
        if delegate not in identity.delegations:
            return False
        
        return permission in identity.delegations[delegate]
    
    def add_recovery_key(
        self,
        identity_id: str,
        recovery_key: str,
    ) -> Dict[str, Any]:
        """Add recovery key."""
        if identity_id not in self._identities:
            return {"added": False, "reason": "identity_not_found"}
        
        identity = self._identities[identity_id]
        identity.recovery_keys.append(recovery_key)
        
        return {"added": True, "recovery_keys_count": len(identity.recovery_keys)}
    
    def recover_identity(
        self,
        identity_id: str,
        recovery_key: str,
        new_owner: str,
    ) -> Dict[str, Any]:
        """Recover identity with recovery key."""
        if identity_id not in self._identities:
            return {"recovered": False, "reason": "identity_not_found"}
        
        identity = self._identities[identity_id]
        
        if recovery_key not in identity.recovery_keys:
            return {"recovered": False, "reason": "invalid_recovery_key"}
        
        old_owner = identity.owner
        identity.owner = new_owner
        
        # Remove used recovery key
        identity.recovery_keys.remove(recovery_key)
        
        return {
            "recovered": True,
            "identity_id": identity_id,
            "old_owner": old_owner,
            "new_owner": new_owner,
        }
    
    def update_sovereignty_level(
        self,
        identity_id: str,
        level: SovereigntyLevel,
    ) -> Dict[str, Any]:
        """Update sovereignty level."""
        if identity_id not in self._identities:
            return {"updated": False, "reason": "identity_not_found"}
        
        identity = self._identities[identity_id]
        old_level = identity.level
        identity.level = level
        
        return {
            "updated": True,
            "old_level": old_level.value,
            "new_level": level.value,
        }
    
    def get_identity(
        self,
        identity_id: str,
    ) -> Optional[SovereignIdentity]:
        """Get sovereign identity."""
        return self._identities.get(identity_id)
    
    def get_consents_for_identity(
        self,
        identity_id: str,
    ) -> List[ConsentRecord]:
        """Get consents for identity."""
        return [
            c for c in self._consents.values()
            if c.identity_id == identity_id and not c.revoked
        ]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get sovereignty statistics."""
        return {
            "node_id": self._node_id,
            "total_consents": len(self._consents),
            "active_consents": len([c for c in self._consents.values() if not c.revoked]),
            **self._stats,
        }
