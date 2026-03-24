"""
MaySkull Distribution Core v1.0.0

Complete AI OS distribution and packaging system for MAYSKULL.

This module provides:
- 9 distribution types (sovereign, enterprise, developer, edge, embedded, api, local, cloud, hybrid)
- Full packaging with 16+ formats
- Cryptographic signing and verification
- Installation and rollback systems
- Deployment profiles and presets
- Template generation for Kubernetes, Docker, Terraform, Ansible
- Version management with semantic versioning
- Integrity verification with Merkle trees

Usage:
    from mayskull_distribution_core import (
        DistroBuilder,
        SovereignBuilder,
        EnterpriseBuilder,
        DeveloperBuilder,
        EdgeBuilder,
        EmbeddedBuilder,
        APIBuilder,
        LocalBuilder,
        CloudBuilder,
        HybridBuilder,
        InstallerEngine,
        ProfileManager,
        PresetLibrary,
        SignaturePackager,
        IntegrityVerifier,
        VersionPackager
    )

    # Build sovereign distribution
    builder = SovereignBuilder()
    result = builder.build_sovereign(version="1.0.0")

    # Verify package integrity
    verifier = IntegrityVerifier()
    manifest = verifier.create_manifest(Path("./dist"))
    report = verifier.verify_manifest(manifest, Path("./dist"))

    # Sign package
    signer = SignaturePackager()
    key = signer.generate_key(KeyType.PLATFORM)
    signature = signer.sign_package(package_id, content, manifest)
"""

__version__ = "1.0.0"
__author__ = "MaySkull Platform Team"
__license__ = "Proprietary"

# Core schemas
from .schemas import (
    # Enums
    DistroType,
    BuildState,
    PackageFormat,
    DeploymentTarget,
    LicenseType,
    ComponentCategory,
    SignatureLevel,
    IntegrityStatus,
    ProfileType,
    # Dataclasses
    DistroManifest,
    BuildConfiguration,
    DeploymentProfile,
    PackageArtifact,
    InstallationRecord,
    KernelPackage,
    DistroPreset,
    SignatureRecord,
    IntegrityRecord,
    DeploymentTemplate,
    BuildResult,
    DistributionStatistics
)

# Core registry
from .distro_registry import DistroRegistry

# Core builder
from .distro_builder import DistroBuilder

# Specialized builders
from .sovereign_builder import SovereignBuilder
from .enterprise_builder import EnterpriseBuilder
from .developer_builder import DeveloperBuilder
from .edge_builder import EdgeBuilder
from .embedded_builder import EmbeddedBuilder
from .api_builder import APIBuilder
from .local_builder import LocalBuilder
from .cloud_builder import CloudBuilder
from .hybrid_builder import HybridBuilder

# Kernel packaging
from .kernel_packager import KernelPackager

# Installation
from .installer_engine import InstallerEngine

# Profiles and presets
from .profile_manager import ProfileManager
from .preset_library import PresetLibrary

# Deployment templates
from .deployment_templates import (
    DeploymentTemplateGenerator,
    GeneratedTemplate
)

# Version management
from .version_packager import (
    VersionPackager,
    SemanticVersion,
    VersionedRelease,
    UpgradePath,
    ReleaseChannel,
    VersionBump
)

# Signature management
from .signature_packager import (
    SignaturePackager,
    SigningKey,
    PackageSignature,
    SignatureChain,
    SignatureAlgorithm,
    KeyType
)

# Integrity verification
from .integrity_verifier import (
    IntegrityVerifier,
    FileIntegrity,
    ManifestIntegrity,
    VerificationReport,
    HashAlgorithm,
    IntegrityLevel,
    VerificationResult
)

# Public API
__all__ = [
    # Version
    "__version__",
    "__author__",
    
    # Enums
    "DistroType",
    "BuildState",
    "PackageFormat",
    "DeploymentTarget",
    "LicenseType",
    "ComponentCategory",
    "SignatureLevel",
    "IntegrityStatus",
    "ProfileType",
    "ReleaseChannel",
    "VersionBump",
    "SignatureAlgorithm",
    "KeyType",
    "HashAlgorithm",
    "IntegrityLevel",
    "VerificationResult",
    
    # Dataclasses
    "DistroManifest",
    "BuildConfiguration",
    "DeploymentProfile",
    "PackageArtifact",
    "InstallationRecord",
    "KernelPackage",
    "DistroPreset",
    "SignatureRecord",
    "IntegrityRecord",
    "DeploymentTemplate",
    "BuildResult",
    "DistributionStatistics",
    "SemanticVersion",
    "VersionedRelease",
    "UpgradePath",
    "SigningKey",
    "PackageSignature",
    "SignatureChain",
    "FileIntegrity",
    "ManifestIntegrity",
    "VerificationReport",
    "GeneratedTemplate",
    
    # Core classes
    "DistroRegistry",
    "DistroBuilder",
    
    # Specialized builders
    "SovereignBuilder",
    "EnterpriseBuilder",
    "DeveloperBuilder",
    "EdgeBuilder",
    "EmbeddedBuilder",
    "APIBuilder",
    "LocalBuilder",
    "CloudBuilder",
    "HybridBuilder",
    
    # Kernel
    "KernelPackager",
    
    # Installation
    "InstallerEngine",
    
    # Profiles and presets
    "ProfileManager",
    "PresetLibrary",
    
    # Templates
    "DeploymentTemplateGenerator",
    
    # Version management
    "VersionPackager",
    
    # Signatures
    "SignaturePackager",
    
    # Integrity
    "IntegrityVerifier"
]


def get_version() -> str:
    """Get module version"""
    return __version__


def get_module_info() -> dict:
    """Get module information"""
    return {
        "name": "mayskull_distribution_core",
        "version": __version__,
        "author": __author__,
        "license": __license__,
        "description": "MaySkull AI OS Distribution and Packaging System",
        "distribution_types": [dt.value for dt in DistroType],
        "package_formats": [pf.value for pf in PackageFormat],
        "deployment_targets": [dt.value for dt in DeploymentTarget]
    }
