"""
MaySkullDistributionCore Schemas v1.0.0

Complete type system for MaySkull AI OS distribution, packaging,
deployment profiles, and build configurations.

This module defines all data structures for:
- Distribution types and formats
- Build configurations
- Deployment profiles
- Package manifests
- Signature schemas
- Integrity verification
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Set
from uuid import UUID, uuid4


# ============================================================================
# DISTRIBUTION TYPE ENUMS
# ============================================================================


class DistroType(Enum):
    """MaySkull distribution types"""
    SOVEREIGN = "sovereign"              # Air-gapped, offline-first, zero external deps
    ENTERPRISE = "enterprise"            # Compliance-ready, multi-tenant, IAM
    DEVELOPER = "developer"              # SDK, API tools, dev environment
    EDGE = "edge"                        # Lightweight, low-latency, offline-capable
    EMBEDDED = "embedded"                # Device-integrated, hardware-bound
    API = "api"                          # API-first, headless, service-native
    LOCAL = "local"                      # Desktop-native, workstation-first
    CLOUD = "cloud"                      # Scalable, elastic, multi-region
    HYBRID = "hybrid"                    # Local + cloud + edge combined


class BuildState(Enum):
    """Build pipeline states"""
    INITIALIZED = "initialized"          # Build initialized
    CONFIGURING = "configuring"          # Configuration in progress
    BUILDING = "building"                # Build in progress
    PACKAGING = "packaging"              # Packaging artifacts
    SIGNING = "signing"                  # Cryptographic signing
    VERIFYING = "verifying"              # Integrity verification
    COMPLETED = "completed"              # Build completed
    FAILED = "failed"                    # Build failed
    CANCELLED = "cancelled"              # Build cancelled


class PackageFormat(Enum):
    """Distribution package formats"""
    MAYSKULL_PKG = "mayskull_pkg"        # MaySkull native package
    MAYSKULL_ISO = "mayskull_iso"        # Bootable ISO image
    DOCKER = "docker"                    # Docker container image
    OCI = "oci"                          # OCI container image
    WHEEL = "wheel"                      # Python wheel
    TAR_GZ = "tar_gz"                    # Compressed tarball
    ZIP = "zip"                          # ZIP archive
    SNAP = "snap"                        # Snap package
    FLATPAK = "flatpak"                  # Flatpak package
    MSI = "msi"                          # Windows installer
    DEB = "deb"                          # Debian package
    RPM = "rpm"                          # RPM package
    APK = "apk"                          # Alpine package
    HELM = "helm"                        # Kubernetes Helm chart
    TERRAFORM = "terraform"              # Terraform module
    ANSIBLE = "ansible"                  # Ansible collection


class DeploymentTarget(Enum):
    """Deployment target environments"""
    BARE_METAL = "bare_metal"            # Physical server
    VM = "vm"                            # Virtual machine
    CONTAINER = "container"              # Container runtime
    KUBERNETES = "kubernetes"            # Kubernetes cluster
    AWS = "aws"                          # Amazon Web Services
    AZURE = "azure"                      # Microsoft Azure
    GCP = "gcp"                          # Google Cloud Platform
    ON_PREMISES = "on_premises"          # On-premises datacenter
    EDGE_DEVICE = "edge_device"          # Edge computing device
    EMBEDDED_SYSTEM = "embedded_system"  # Embedded hardware
    DESKTOP = "desktop"                  # Desktop workstation
    LAPTOP = "laptop"                    # Portable workstation
    AIR_GAPPED = "air_gapped"            # Air-gapped environment


class LicenseType(Enum):
    """MaySkull license types"""
    SOVEREIGN = "sovereign"              # Sovereign license (full ownership)
    ENTERPRISE = "enterprise"            # Enterprise license
    PROFESSIONAL = "professional"        # Professional license
    DEVELOPER = "developer"              # Developer license
    COMMUNITY = "community"              # Community license
    EVALUATION = "evaluation"            # Evaluation/trial
    ACADEMIC = "academic"                # Academic/research
    GOVERNMENT = "government"            # Government/public sector
    OEM = "oem"                          # OEM embedded license


class ComponentCategory(Enum):
    """MaySkull component categories"""
    CORE = "core"                        # Core kernel components
    INTELLIGENCE = "intelligence"        # Model intelligence
    COGNITION = "cognition"              # Cognitive routing
    MEMORY = "memory"                    # Memory systems
    GOVERNANCE = "governance"            # Governance framework
    ECONOMICS = "economics"              # Economics engine
    AGENTS = "agents"                    # Agent substrate
    LEARNING = "learning"                # Learning core
    IDENTITY = "identity"                # Platform identity
    DISTRIBUTION = "distribution"        # Distribution (this module)
    INTEGRATION = "integration"          # Integration adapters
    SECURITY = "security"                # Security subsystem
    OBSERVABILITY = "observability"      # Monitoring/metrics


class SignatureLevel(Enum):
    """Build signature trust levels"""
    MAYSKULL_ROOT = "mayskull_root"      # MaySkull root CA signed
    PLATFORM = "platform"                # Platform-level signed
    ENTERPRISE = "enterprise"            # Enterprise-level signed
    DEVELOPER = "developer"              # Developer-signed
    SELF_SIGNED = "self_signed"          # Self-signed (testing)
    UNSIGNED = "unsigned"                # No signature


class IntegrityStatus(Enum):
    """Package integrity status"""
    VERIFIED = "verified"                # Integrity verified
    UNVERIFIED = "unverified"            # Not yet verified
    COMPROMISED = "compromised"          # Integrity violation
    EXPIRED = "expired"                  # Signature expired
    REVOKED = "revoked"                  # Certificate revoked
    INVALID = "invalid"                  # Invalid signature


class ProfileType(Enum):
    """Deployment profile types"""
    MINIMAL = "minimal"                  # Minimal footprint
    STANDARD = "standard"                # Standard deployment
    FULL = "full"                        # Full feature set
    CUSTOM = "custom"                    # Custom configuration
    PERFORMANCE = "performance"          # Performance-optimized
    SECURITY = "security"                # Security-hardened
    DEVELOPMENT = "development"          # Development environment
    PRODUCTION = "production"            # Production-ready


# ============================================================================
# DISTRIBUTION MODELS
# ============================================================================


@dataclass
class DistroManifest:
    """Complete distribution manifest"""
    distro_id: UUID = field(default_factory=uuid4)
    name: str = ""
    distro_type: DistroType = DistroType.SOVEREIGN
    version: str = "1.0.0"
    build_number: int = 0
    codename: str = ""
    description: str = ""
    
    # Components included
    components: List[ComponentCategory] = field(default_factory=list)
    optional_components: List[ComponentCategory] = field(default_factory=list)
    excluded_components: List[ComponentCategory] = field(default_factory=list)
    
    # Package info
    package_format: PackageFormat = PackageFormat.MAYSKULL_PKG
    package_size_bytes: int = 0
    compressed_size_bytes: int = 0
    checksum_sha256: str = ""
    checksum_sha512: str = ""
    
    # Targets
    supported_targets: List[DeploymentTarget] = field(default_factory=list)
    default_target: DeploymentTarget = DeploymentTarget.CONTAINER
    
    # Requirements
    min_memory_gb: float = 4.0
    min_storage_gb: float = 10.0
    min_cpu_cores: int = 2
    gpu_required: bool = False
    network_required: bool = False
    
    # License
    license_type: LicenseType = LicenseType.SOVEREIGN
    license_key: Optional[str] = None
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    created_by: str = "mayskull-builder"
    release_date: Optional[datetime] = None
    eol_date: Optional[datetime] = None
    
    # Signature
    signature_level: SignatureLevel = SignatureLevel.MAYSKULL_ROOT
    signature: str = ""
    signing_key_id: str = ""
    certificate_chain: List[str] = field(default_factory=list)
    
    # Build metadata
    build_host: str = ""
    build_platform: str = ""
    git_commit: str = ""
    git_branch: str = ""
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BuildConfiguration:
    """Build pipeline configuration"""
    build_id: UUID = field(default_factory=uuid4)
    distro_type: DistroType = DistroType.SOVEREIGN
    profile: ProfileType = ProfileType.STANDARD
    
    # Version info
    version: str = "1.0.0"
    version_suffix: str = ""  # e.g., "alpha", "beta", "rc1"
    build_number: int = 0
    
    # Components
    include_components: List[ComponentCategory] = field(default_factory=list)
    exclude_components: List[ComponentCategory] = field(default_factory=list)
    component_versions: Dict[str, str] = field(default_factory=dict)
    
    # Build options
    optimize: bool = True
    strip_debug: bool = True
    compress: bool = True
    sign: bool = True
    verify: bool = True
    
    # Output
    output_formats: List[PackageFormat] = field(default_factory=list)
    output_dir: str = "./dist"
    artifact_prefix: str = "mayskull"
    
    # Targets
    target_platforms: List[DeploymentTarget] = field(default_factory=list)
    cross_compile: bool = False
    
    # Environment
    build_env: Dict[str, str] = field(default_factory=dict)
    build_args: List[str] = field(default_factory=list)
    
    # Signing
    signing_key: Optional[str] = None
    signing_cert: Optional[str] = None
    timestamp_server: Optional[str] = None
    
    # Caching
    use_cache: bool = True
    cache_dir: str = "./.build_cache"
    
    # Parallelism
    parallel_jobs: int = 4
    
    # Timeouts
    build_timeout_seconds: int = 3600
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DeploymentProfile:
    """Deployment profile definition"""
    profile_id: UUID = field(default_factory=uuid4)
    name: str = ""
    profile_type: ProfileType = ProfileType.STANDARD
    description: str = ""
    
    # Target environment
    target: DeploymentTarget = DeploymentTarget.CONTAINER
    distro_type: DistroType = DistroType.SOVEREIGN
    
    # Resource allocation
    cpu_cores: int = 2
    memory_gb: float = 4.0
    storage_gb: float = 20.0
    gpu_count: int = 0
    
    # Network configuration
    network_mode: str = "bridge"
    exposed_ports: List[int] = field(default_factory=list)
    internal_ports: List[int] = field(default_factory=list)
    dns_servers: List[str] = field(default_factory=list)
    
    # Security
    run_as_root: bool = False
    read_only_root: bool = True
    privileged: bool = False
    capabilities_add: List[str] = field(default_factory=list)
    capabilities_drop: List[str] = field(default_factory=list)
    security_opts: List[str] = field(default_factory=list)
    
    # Environment
    environment: Dict[str, str] = field(default_factory=dict)
    secrets: List[str] = field(default_factory=list)
    config_files: List[str] = field(default_factory=list)
    
    # Volumes
    volumes: Dict[str, str] = field(default_factory=dict)
    persistent_storage: bool = True
    
    # Health checks
    health_check_enabled: bool = True
    health_check_interval: int = 30
    health_check_timeout: int = 10
    health_check_retries: int = 3
    health_check_command: str = ""
    
    # Scaling
    min_replicas: int = 1
    max_replicas: int = 10
    auto_scaling: bool = False
    
    # Lifecycle
    restart_policy: str = "always"
    graceful_shutdown_seconds: int = 30
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PackageArtifact:
    """Build artifact/package"""
    artifact_id: UUID = field(default_factory=uuid4)
    name: str = ""
    version: str = ""
    format: PackageFormat = PackageFormat.MAYSKULL_PKG
    
    # File info
    file_path: str = ""
    file_name: str = ""
    file_size_bytes: int = 0
    
    # Checksums
    checksum_md5: str = ""
    checksum_sha256: str = ""
    checksum_sha512: str = ""
    
    # Signature
    signature: str = ""
    signature_level: SignatureLevel = SignatureLevel.MAYSKULL_ROOT
    signing_key_id: str = ""
    signed_at: Optional[datetime] = None
    
    # Integrity
    integrity_status: IntegrityStatus = IntegrityStatus.UNVERIFIED
    verified_at: Optional[datetime] = None
    
    # Manifest
    manifest: Optional[DistroManifest] = None
    
    # Dependencies
    dependencies: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InstallationRecord:
    """Installation tracking record"""
    installation_id: UUID = field(default_factory=uuid4)
    distro_id: UUID = field(default_factory=uuid4)
    package_artifact_id: UUID = field(default_factory=uuid4)
    
    # Installation details
    install_path: str = ""
    install_mode: str = "standard"  # standard, minimal, custom
    
    # Target
    target: DeploymentTarget = DeploymentTarget.CONTAINER
    target_host: str = ""
    target_platform: str = ""
    
    # Status
    status: str = "pending"
    progress_percent: float = 0.0
    current_step: str = ""
    
    # Timestamps
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    # Verification
    verified: bool = False
    verification_result: str = ""
    
    # Components installed
    installed_components: List[ComponentCategory] = field(default_factory=list)
    skipped_components: List[ComponentCategory] = field(default_factory=list)
    
    # Post-install
    post_install_scripts: List[str] = field(default_factory=list)
    
    # Rollback
    rollback_available: bool = False
    rollback_snapshot: str = ""
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class KernelPackage:
    """MaySkull kernel package definition"""
    kernel_id: UUID = field(default_factory=uuid4)
    kernel_name: str = "mayskull"
    version: str = "1.0.0"
    
    # Core components
    core_modules: List[str] = field(default_factory=list)
    intelligence_modules: List[str] = field(default_factory=list)
    memory_modules: List[str] = field(default_factory=list)
    governance_modules: List[str] = field(default_factory=list)
    
    # Kernel config
    kernel_config: Dict[str, Any] = field(default_factory=dict)
    boot_config: Dict[str, Any] = field(default_factory=dict)
    
    # Entry points
    entry_point: str = "mayskull.core.kernel:main"
    cli_entry: str = "mayskull.cli:main"
    api_entry: str = "mayskull.api:create_app"
    
    # Dependencies
    python_version: str = ">=3.10"
    dependencies: List[str] = field(default_factory=list)
    optional_dependencies: Dict[str, List[str]] = field(default_factory=dict)
    
    # Size
    package_size_bytes: int = 0
    installed_size_bytes: int = 0
    
    # Checksums
    checksum_sha256: str = ""
    
    # Signature
    signed: bool = False
    signature: str = ""
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DistroPreset:
    """Pre-configured distribution preset"""
    preset_id: UUID = field(default_factory=uuid4)
    name: str = ""
    preset_type: str = ""  # sovereign, enterprise, etc.
    description: str = ""
    
    # Base configuration
    distro_type: DistroType = DistroType.SOVEREIGN
    profile_type: ProfileType = ProfileType.STANDARD
    
    # Components
    default_components: List[ComponentCategory] = field(default_factory=list)
    optional_components: List[ComponentCategory] = field(default_factory=list)
    excluded_components: List[ComponentCategory] = field(default_factory=list)
    
    # Default profiles
    deployment_profiles: List[str] = field(default_factory=list)
    
    # Recommended targets
    recommended_targets: List[DeploymentTarget] = field(default_factory=list)
    
    # Resource requirements
    min_resources: Dict[str, Any] = field(default_factory=dict)
    recommended_resources: Dict[str, Any] = field(default_factory=dict)
    
    # Features
    features_enabled: List[str] = field(default_factory=list)
    features_disabled: List[str] = field(default_factory=list)
    
    # Security
    security_level: str = "standard"  # minimal, standard, hardened, paranoid
    
    # License
    compatible_licenses: List[LicenseType] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SignatureRecord:
    """Cryptographic signature record"""
    signature_id: UUID = field(default_factory=uuid4)
    target_id: UUID = field(default_factory=uuid4)
    target_type: str = ""  # package, manifest, config
    
    # Signature data
    algorithm: str = "ed25519"
    signature: str = ""
    signature_timestamp: datetime = field(default_factory=datetime.utcnow)
    
    # Key info
    signing_key_id: str = ""
    public_key: str = ""
    
    # Certificate chain
    certificate: str = ""
    certificate_chain: List[str] = field(default_factory=list)
    
    # Verification
    verified: bool = False
    verified_at: Optional[datetime] = None
    verification_result: str = ""
    
    # Expiration
    valid_from: datetime = field(default_factory=datetime.utcnow)
    valid_until: Optional[datetime] = None
    
    # Trust level
    signature_level: SignatureLevel = SignatureLevel.MAYSKULL_ROOT
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IntegrityRecord:
    """Integrity verification record"""
    integrity_id: UUID = field(default_factory=uuid4)
    target_id: UUID = field(default_factory=uuid4)
    target_type: str = ""  # package, artifact, installation
    target_path: str = ""
    
    # Checksums
    expected_sha256: str = ""
    actual_sha256: str = ""
    expected_sha512: str = ""
    actual_sha512: str = ""
    
    # Verification
    status: IntegrityStatus = IntegrityStatus.UNVERIFIED
    verified_at: Optional[datetime] = None
    
    # Components verified
    components_verified: List[str] = field(default_factory=list)
    components_failed: List[str] = field(default_factory=list)
    
    # File manifest
    file_manifest: Dict[str, str] = field(default_factory=dict)  # path -> checksum
    
    # Signature verification
    signature_verified: bool = False
    signature_record_id: Optional[UUID] = None
    
    # Tampering detection
    tamper_detected: bool = False
    tamper_details: List[str] = field(default_factory=list)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass 
class DeploymentTemplate:
    """Deployment template for infrastructure-as-code"""
    template_id: UUID = field(default_factory=uuid4)
    name: str = ""
    description: str = ""
    template_type: str = ""  # kubernetes, docker, terraform, ansible
    
    # Target platform
    target: DeploymentTarget = DeploymentTarget.CONTAINER
    distro_type: DistroType = DistroType.SOVEREIGN
    
    # Template content
    template_content: str = ""
    template_format: str = "yaml"  # yaml, json, hcl, ini
    
    # Variables
    variables: Dict[str, Any] = field(default_factory=dict)
    required_variables: List[str] = field(default_factory=list)
    optional_variables: List[str] = field(default_factory=list)
    
    # Dependencies
    template_dependencies: List[str] = field(default_factory=list)
    
    # Validation
    validated: bool = False
    validation_errors: List[str] = field(default_factory=list)
    
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BuildResult:
    """Build pipeline result"""
    build_id: UUID = field(default_factory=uuid4)
    configuration_id: UUID = field(default_factory=uuid4)
    
    # Status
    state: BuildState = BuildState.COMPLETED
    success: bool = True
    
    # Artifacts
    artifacts: List[PackageArtifact] = field(default_factory=list)
    primary_artifact: Optional[PackageArtifact] = None
    
    # Manifest
    manifest: Optional[DistroManifest] = None
    
    # Timing
    started_at: datetime = field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    duration_seconds: float = 0.0
    
    # Steps
    steps_completed: List[str] = field(default_factory=list)
    steps_failed: List[str] = field(default_factory=list)
    
    # Logs
    build_log: str = ""
    error_log: str = ""
    
    # Verification
    integrity_verified: bool = False
    signature_verified: bool = False
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DistributionStatistics:
    """Distribution module statistics"""
    total_distros: int = 0
    distros_by_type: Dict[str, int] = field(default_factory=dict)
    total_builds: int = 0
    successful_builds: int = 0
    failed_builds: int = 0
    total_packages: int = 0
    total_installations: int = 0
    packages_by_format: Dict[str, int] = field(default_factory=dict)
    builds_by_target: Dict[str, int] = field(default_factory=dict)
    average_build_time_seconds: float = 0.0
    total_build_size_bytes: int = 0
    signatures_valid: int = 0
    signatures_invalid: int = 0
    integrity_verified: int = 0
    integrity_failed: int = 0
    last_build_at: Optional[datetime] = None
    last_install_at: Optional[datetime] = None
