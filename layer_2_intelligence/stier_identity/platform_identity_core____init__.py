"""
PlatformIdentityCore v1.0.0

Sovereign platform identity and kernel sovereignty layer for S_TIER_LLM_CORE.

This module transforms S_TIER_LLM_CORE into a cryptographically-rooted,
namespace-sovereign, OS-grade AI platform with complete identity management.
"""

__version__ = "1.0.0"

# Core engines
from .system_identity import SystemIdentityEngine
from .kernel_identity import KernelIdentityEngine
from .cryptographic_identity import CryptographicIdentityEngine
from .trust_roots import TrustRootsEngine
from .platform_signature import PlatformSignatureEngine
from .deployment_identity import DeploymentIdentityEngine
from .namespace_registry import NamespaceRegistryEngine
from .version_lineage import VersionLineageEngine
from .authority_anchors import AuthorityAnchorsEngine
from .platform_fingerprint import PlatformFingerprintEngine

# Orchestration
from .identity_router import IdentityRouter

# Schemas
from .schemas import (
    # Enums
    IdentityType,
    IdentityState,
    TrustLevel,
    SignatureAlgorithm,
    NamespaceScope,
    AuthorityLevel,
    LineageRelation,
    
    # Identity models
    SystemIdentity,
    KernelIdentity,
    PlatformSignature,
    DeploymentIdentity,
    NamespaceRegistration,
    VersionLineage,
    CryptographicIdentity,
    TrustRoot,
    AuthorityAnchor,
    PlatformFingerprint,
    IdentityProvenance,
    IdentityStatistics,
)


__all__ = [
    # Version
    "__version__",
    
    # Core engines
    "SystemIdentityEngine",
    "KernelIdentityEngine",
    "CryptographicIdentityEngine",
    "TrustRootsEngine",
    "PlatformSignatureEngine",
    "DeploymentIdentityEngine",
    "NamespaceRegistryEngine",
    "VersionLineageEngine",
    "AuthorityAnchorsEngine",
    "PlatformFingerprintEngine",
    
    # Orchestration
    "IdentityRouter",
    
    # Enums
    "IdentityType",
    "IdentityState",
    "TrustLevel",
    "SignatureAlgorithm",
    "NamespaceScope",
    "AuthorityLevel",
    "LineageRelation",
    
    # Identity models
    "SystemIdentity",
    "KernelIdentity",
    "PlatformSignature",
    "DeploymentIdentity",
    "NamespaceRegistration",
    "VersionLineage",
    "CryptographicIdentity",
    "TrustRoot",
    "AuthorityAnchor",
    "PlatformFingerprint",
    "IdentityProvenance",
    "IdentityStatistics",
]
