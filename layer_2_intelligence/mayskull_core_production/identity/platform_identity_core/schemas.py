"""
PlatformIdentityCore Schemas v1.0.0

Complete type system for platform identity, kernel sovereignty, 
cryptographic identity, trust roots, and namespace control.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import UUID


# ============================================================================
# ENUMS
# ============================================================================


class IdentityType(Enum):
    """Types of identity entities"""
    SYSTEM = "system"                    # System-level identity
    KERNEL = "kernel"                    # Kernel identity
    PLATFORM = "platform"                # Platform identity
    DEPLOYMENT = "deployment"            # Deployment instance
    NAMESPACE = "namespace"              # Namespace identity
    AGENT = "agent"                      # Agent identity
    SERVICE = "service"                  # Service identity
    COMPONENT = "component"              # Component identity


class IdentityState(Enum):
    """Identity lifecycle states"""
    INITIALIZING = "initializing"        # Identity being created
    ACTIVE = "active"                    # Identity active
    SUSPENDED = "suspended"              # Identity suspended
    REVOKED = "revoked"                  # Identity revoked
    EXPIRED = "expired"                  # Identity expired
    ROTATING = "rotating"                # Keys rotating
    ARCHIVED = "archived"                # Identity archived


class TrustLevel(Enum):
    """Trust hierarchy levels"""
    ROOT = "root"                        # Root trust anchor
    PLATFORM = "platform"                # Platform trust
    KERNEL = "kernel"                    # Kernel trust
    SYSTEM = "system"                    # System trust
    SERVICE = "service"                  # Service trust
    COMPONENT = "component"              # Component trust
    EXTERNAL = "external"                # External trust
    UNTRUSTED = "untrusted"             # No trust


class SignatureAlgorithm(Enum):
    """Cryptographic signature algorithms"""
    ED25519 = "ed25519"                  # EdDSA signature
    RSA_4096 = "rsa_4096"               # RSA 4096-bit
    ECDSA_P256 = "ecdsa_p256"           # ECDSA P-256
    ECDSA_P384 = "ecdsa_p384"           # ECDSA P-384
    DILITHIUM = "dilithium"             # Post-quantum (future)


class NamespaceScope(Enum):
    """Namespace sovereignty scopes"""
    GLOBAL = "global"                    # Global namespace
    PLATFORM = "platform"                # Platform namespace
    KERNEL = "kernel"                    # Kernel namespace
    SYSTEM = "system"                    # System namespace
    SERVICE = "service"                  # Service namespace
    LOCAL = "local"                      # Local namespace
    ISOLATED = "isolated"                # Isolated namespace


class AuthorityLevel(Enum):
    """Authority hierarchy levels"""
    SOVEREIGN = "sovereign"              # Sovereign authority
    PLATFORM = "platform"                # Platform authority
    KERNEL = "kernel"                    # Kernel authority
    SYSTEM = "system"                    # System authority
    SERVICE = "service"                  # Service authority
    LIMITED = "limited"                  # Limited authority
    NONE = "none"                        # No authority


class LineageRelation(Enum):
    """Version lineage relationships"""
    PARENT = "parent"                    # Parent version
    CHILD = "child"                      # Child version
    SIBLING = "sibling"                  # Sibling version
    FORK = "fork"                        # Forked version
    MERGE = "merge"                      # Merged version
    PATCH = "patch"                      # Patch version


# ============================================================================
# IDENTITY MODELS
# ============================================================================


@dataclass
class SystemIdentity:
    """System-level identity"""
    system_id: str                       # Unique system identifier
    system_name: str                     # System name
    system_version: str                  # System version
    system_type: str                     # System type
    created_at: datetime
    state: IdentityState
    
    # Cryptographic identity
    public_key: str                      # Public key (hex)
    key_algorithm: SignatureAlgorithm
    fingerprint: str                     # System fingerprint
    
    # Platform context
    platform: str                        # Platform name
    environment: str                     # Environment (prod/dev/test)
    region: Optional[str] = None         # Deployment region
    
    # Trust
    trust_level: TrustLevel = TrustLevel.SYSTEM
    trust_roots: List[str] = field(default_factory=list)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)


@dataclass
class KernelIdentity:
    """Kernel-level identity"""
    kernel_id: str                       # Unique kernel identifier
    kernel_version: str                  # Kernel version
    kernel_build: str                    # Build identifier
    created_at: datetime
    state: IdentityState
    
    # Cryptographic identity
    public_key: str                      # Kernel public key
    key_algorithm: SignatureAlgorithm
    kernel_fingerprint: str              # Kernel fingerprint
    
    # Lineage
    parent_kernel: Optional[str] = None  # Parent kernel ID
    lineage_depth: int = 0               # Depth in lineage tree
    
    # System binding
    system_id: str = ""                  # Bound system ID
    
    # Capabilities
    capabilities: Set[str] = field(default_factory=set)
    
    # Trust
    trust_level: TrustLevel = TrustLevel.KERNEL
    authority_level: AuthorityLevel = AuthorityLevel.KERNEL
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PlatformSignature:
    """Platform cryptographic signature"""
    signature_id: str                    # Unique signature ID
    signer_id: str                       # Identity that signed
    signer_type: IdentityType            # Type of signer
    
    # Signature
    signature: str                       # Signature bytes (hex)
    algorithm: SignatureAlgorithm        # Algorithm used
    
    # Signed data
    data_hash: str                       # Hash of signed data (SHA-256)
    data_type: str                       # Type of data signed
    
    # Validity
    signed_at: datetime
    expires_at: Optional[datetime] = None
    valid: bool = True
    
    # Chain
    parent_signature: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DeploymentIdentity:
    """Deployment instance identity"""
    deployment_id: str                   # Unique deployment ID
    deployment_name: str                 # Deployment name
    deployment_type: str                 # Type (production/staging/dev)
    created_at: datetime
    state: IdentityState
    
    # Environment
    environment: str                     # Environment name
    region: str                          # Deployment region
    
    # Binding
    system_id: str                       # Bound system
    kernel_id: str                       # Bound kernel
    
    # Optional fields with defaults
    zone: Optional[str] = None           # Availability zone
    
    # Network
    endpoints: List[str] = field(default_factory=list)
    
    # Instance
    instance_id: str = ""                # Cloud instance ID
    hostname: str = ""                   # Host name
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)


@dataclass
class NamespaceRegistration:
    """Namespace sovereignty registration"""
    namespace_id: str                    # Unique namespace ID
    namespace: str                       # Namespace string
    scope: NamespaceScope                # Namespace scope
    created_at: datetime
    state: IdentityState
    
    # Ownership
    owner_id: str                        # Owner identity
    owner_type: IdentityType             # Owner type
    
    # Authority
    authority_level: AuthorityLevel      # Authority level
    authority_proof: str                 # Proof of authority
    
    # Sovereignty
    sovereign: bool = True               # Sovereign namespace
    delegatable: bool = False            # Can delegate authority
    
    # Hierarchy
    parent_namespace: Optional[str] = None
    child_namespaces: List[str] = field(default_factory=list)
    
    # Permissions
    read_only: bool = False
    sealed: bool = False                 # Sealed from modification
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VersionLineage:
    """Version lineage record"""
    lineage_id: str                      # Unique lineage ID
    version: str                         # Version identifier
    created_at: datetime
    relation: LineageRelation            # Relationship to parent
    
    # Identity
    identity_id: str                     # Associated identity
    identity_type: IdentityType          # Type of identity
    
    # Build
    build_id: str                        # Build identifier
    
    # Integrity
    checksum: str                        # Version checksum
    
    # Optional fields with defaults
    parent_version: Optional[str] = None
    lineage_depth: int = 0               # Depth in tree
    commit_hash: Optional[str] = None    # Git commit
    signed: bool = False                 # Cryptographically signed
    signature_id: Optional[str] = None   # Signature reference
    
    # Mutations
    mutations: List[str] = field(default_factory=list)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CryptographicIdentity:
    """Cryptographic identity keys and materials"""
    identity_id: str                     # Associated identity
    identity_type: IdentityType          # Type of identity
    
    # Keys
    public_key: str                      # Public key (hex)
    key_algorithm: SignatureAlgorithm    # Algorithm
    key_fingerprint: str                 # Key fingerprint
    
    # Key lifecycle
    created_at: datetime
    
    # Trust
    trust_level: TrustLevel              # Trust level
    
    # Optional with defaults
    expires_at: Optional[datetime] = None
    rotation_due: Optional[datetime] = None
    
    # Key chain
    previous_keys: List[str] = field(default_factory=list)
    
    # Certificates
    certificates: List[str] = field(default_factory=list)
    
    # Trust
    trusted_by: List[str] = field(default_factory=list)
    
    # State
    state: IdentityState = IdentityState.ACTIVE
    revoked: bool = False
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustRoot:
    """Root trust anchor"""
    root_id: str                         # Root trust ID
    root_name: str                       # Root name
    created_at: datetime
    
    # Root key
    public_key: str                      # Root public key
    key_algorithm: SignatureAlgorithm    # Algorithm
    fingerprint: str                     # Root fingerprint
    
    # Authority
    authority_level: AuthorityLevel = AuthorityLevel.SOVEREIGN
    sovereign: bool = True
    
    # Trust chain
    trusted_identities: List[str] = field(default_factory=list)
    
    # Certificates
    root_certificate: Optional[str] = None
    
    # Validity
    valid_from: datetime = field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = None
    
    # State
    state: IdentityState = IdentityState.ACTIVE
    revoked: bool = False
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthorityAnchor:
    """Authority control anchor"""
    anchor_id: str                       # Authority anchor ID
    anchor_name: str                     # Anchor name
    authority_level: AuthorityLevel      # Authority level
    created_at: datetime
    
    # Identity binding
    identity_id: str                     # Bound identity
    identity_type: IdentityType          # Identity type
    
    # Authority scope
    scope: NamespaceScope                # Authority scope
    namespaces: List[str] = field(default_factory=list)
    
    # Delegation
    delegated_from: Optional[str] = None # Parent authority
    can_delegate: bool = False           # Can delegate authority
    
    # Permissions
    permissions: Set[str] = field(default_factory=set)
    
    # Proof
    authority_proof: str = ""            # Cryptographic proof
    proof_signature: str = ""            # Proof signature
    
    # State
    state: IdentityState = IdentityState.ACTIVE
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PlatformFingerprint:
    """Platform fingerprint"""
    fingerprint_id: str                  # Fingerprint ID
    fingerprint: str                     # Fingerprint hash
    created_at: datetime
    
    # Components
    system_fingerprint: str              # System component
    kernel_fingerprint: str              # Kernel component
    deployment_fingerprint: str          # Deployment component
    
    # Environment
    platform: str                        # Platform name
    environment: str                     # Environment
    
    # Integrity
    components_hash: str                 # Hash of all components
    
    # Binding
    system_id: str                       # Bound system
    kernel_id: str                       # Bound kernel
    deployment_id: str                   # Bound deployment
    
    # Optional with defaults
    signature: Optional[str] = None      # Overall signature
    
    # Validity
    valid: bool = True
    verified_at: Optional[datetime] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IdentityProvenance:
    """Identity provenance trail"""
    provenance_id: str                   # Provenance ID
    identity_id: str                     # Tracked identity
    identity_type: IdentityType          # Identity type
    
    # Timeline
    created_at: datetime
    events: List[Dict[str, Any]] = field(default_factory=list)
    
    # Chain
    parent_identity: Optional[str] = None
    derived_identities: List[str] = field(default_factory=list)
    
    # Mutations
    mutations: List[Dict[str, Any]] = field(default_factory=list)
    
    # Verification
    verified: bool = False
    verification_signature: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IdentityStatistics:
    """Identity system statistics"""
    # Counts
    total_identities: int = 0
    active_identities: int = 0
    suspended_identities: int = 0
    revoked_identities: int = 0
    
    # By type
    identities_by_type: Dict[str, int] = field(default_factory=dict)
    
    # Trust
    trust_roots_count: int = 0
    authority_anchors_count: int = 0
    
    # Namespaces
    registered_namespaces: int = 0
    sovereign_namespaces: int = 0
    
    # Cryptographic
    active_keys: int = 0
    expired_keys: int = 0
    signatures_issued: int = 0
    
    # Lineage
    lineage_depth_max: int = 0
    version_branches: int = 0
    
    # Timestamp
    timestamp: datetime = field(default_factory=datetime.utcnow)


# ============================================================================
# EXPORTED TYPES
# ============================================================================

__all__ = [
    # Enums
    "IdentityType",
    "IdentityState",
    "TrustLevel",
    "SignatureAlgorithm",
    "NamespaceScope",
    "AuthorityLevel",
    "LineageRelation",
    
    # Identity Models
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
