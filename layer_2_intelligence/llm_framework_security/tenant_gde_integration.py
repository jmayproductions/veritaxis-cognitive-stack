"""
Tenant Context Integration with GDE (Graceful Degradation Engine)

Integrates hard multi-tenant isolation with existing GDE tenancy system.
"""

from typing import Optional, Dict, Any
import secrets
from .tenant_context import (
    TenantIdentity,
    TenantContext,
    create_tenant_identity
)
try:
    from enterprise.reliability.gde.tenants import TenantProfile
except ImportError:
    # Fallback for when module isn't fully installed
    TenantProfile = None


class TenantIdentityManager:
    """
    Manages mapping between TenantProfile (GDE) and TenantIdentity (isolation).
    
    Bridges the existing GDE tenancy system with the new hard isolation system.
    """
    
    def __init__(self, kms_client: Optional[Any] = None):
        """
        Initialize identity manager.
        
        Args:
            kms_client: Key management service for encryption keys
        """
        self.kms = kms_client
        self._identity_cache: Dict[str, TenantIdentity] = {}
        self._key_store: Dict[str, bytes] = {}  # In-memory key storage (should use KMS)
    
    def get_or_create_identity(
        self,
        profile: TenantProfile
    ) -> TenantIdentity:
        """
        Get or create TenantIdentity from TenantProfile.
        
        Args:
            profile: TenantProfile from GDE
            
        Returns:
            TenantIdentity instance
        """
        # Check cache
        if profile.tenant_id in self._identity_cache:
            return self._identity_cache[profile.tenant_id]
        
        # Get or generate encryption key
        isolation_key = self._get_or_create_key(profile.tenant_id)
        
        # Create identity
        identity = TenantIdentity.from_profile(profile, isolation_key)
        
        # Cache it
        self._identity_cache[profile.tenant_id] = identity
        
        return identity
    
    def _get_or_create_key(self, tenant_id: str) -> bytes:
        """
        Get or create encryption key for tenant.
        
        In production, this should use a proper KMS (AWS KMS, HashiCorp Vault, etc.)
        """
        if tenant_id in self._key_store:
            return self._key_store[tenant_id]
        
        # Generate new key
        if self.kms:
            # Use KMS to generate key
            key = self.kms.generate_data_key(tenant_id)
        else:
            # Fallback: generate locally (NOT RECOMMENDED FOR PRODUCTION)
            key = secrets.token_bytes(32)
        
        self._key_store[tenant_id] = key
        return key
    
    def rotate_key(self, tenant_id: str) -> bytes:
        """
        Rotate encryption key for tenant.
        
        Args:
            tenant_id: Tenant ID
            
        Returns:
            New encryption key
        """
        # Generate new key
        new_key = secrets.token_bytes(32)
        
        # Store new key
        if self.kms:
            self.kms.store_key(tenant_id, new_key)
        else:
            self._key_store[tenant_id] = new_key
        
        # Invalidate cache
        self._identity_cache.pop(tenant_id, None)
        
        return new_key


# Global identity manager
_global_identity_manager = TenantIdentityManager()


def get_identity_manager() -> TenantIdentityManager:
    """Get global identity manager."""
    return _global_identity_manager


def tenant_identity_from_profile(profile: TenantProfile) -> TenantIdentity:
    """
    Convert TenantProfile to TenantIdentity.
    
    This is the primary integration point between GDE and the isolation system.
    
    Args:
        profile: TenantProfile from GDE
        
    Returns:
        TenantIdentity for isolation system
        
    Example:
        >>> from gde.tenants import TenantProfile
        >>> profile = TenantProfile.for_enterprise_tier("tenant_123")
        >>> identity = tenant_identity_from_profile(profile)
        >>> with TenantContext.activate(identity):
        ...     # Now all operations have hard isolation
        ...     documents = rag.search("query")
    """
    return _global_identity_manager.get_or_create_identity(profile)


__all__ = [
    'TenantIdentityManager',
    'get_identity_manager',
    'tenant_identity_from_profile',
]
