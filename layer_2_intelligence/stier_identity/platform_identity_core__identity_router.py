"""
IdentityRouter Engine v1.0.0

Identity orchestration engine that coordinates all identity subsystems,
manages identity lifecycle, and provides unified identity operations.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any

from .schemas import (
    SystemIdentity,
    KernelIdentity,
    DeploymentIdentity,
    IdentityStatistics,
    IdentityType,
    IdentityState,
    TrustLevel,
    SignatureAlgorithm,
    NamespaceScope,
    AuthorityLevel,
)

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


class IdentityRouter:
    """
    Identity orchestration engine - central coordinator for all identity operations.
    
    Coordinates:
    - System identity
    - Kernel identity
    - Cryptographic identity
    - Trust roots
    - Platform signatures
    - Deployment identity
    - Namespace sovereignty
    - Version lineage
    - Authority anchors
    - Platform fingerprints
    """
    
    def __init__(
        self,
        platform: str = "S_TIER_LLM_CORE",
        key_algorithm: SignatureAlgorithm = SignatureAlgorithm.ED25519,
    ):
        self.platform = platform
        self.key_algorithm = key_algorithm
        
        # Initialize all engines
        self.system_identity = SystemIdentityEngine(platform=platform, key_algorithm=key_algorithm)
        self.kernel_identity = KernelIdentityEngine(key_algorithm=key_algorithm)
        self.cryptographic_identity = CryptographicIdentityEngine(default_algorithm=key_algorithm)
        self.trust_roots = TrustRootsEngine(key_algorithm=key_algorithm)
        self.platform_signature = PlatformSignatureEngine(default_algorithm=key_algorithm)
        self.deployment_identity = DeploymentIdentityEngine()
        self.namespace_registry = NamespaceRegistryEngine()
        self.version_lineage = VersionLineageEngine()
        self.authority_anchors = AuthorityAnchorsEngine()
        self.platform_fingerprint = PlatformFingerprintEngine()
        
        # Lock
        self._lock = asyncio.Lock()
    
    async def bootstrap_platform_identity(
        self,
        system_name: str,
        system_version: str,
        kernel_version: str,
        kernel_build: str,
        deployment_name: str,
        deployment_type: str,
        environment: str,
        region: str,
    ) -> Dict[str, Any]:
        """
        Bootstrap complete platform identity (system + kernel + deployment).
        
        Args:
            system_name: System name
            system_version: System version
            kernel_version: Kernel version
            kernel_build: Kernel build
            deployment_name: Deployment name
            deployment_type: Deployment type
            environment: Environment
            region: Region
        
        Returns:
            Dict with all created identities
        """
        async with self._lock:
            # 1. Create system identity
            system = await self.system_identity.create_system_identity(
                system_name=system_name,
                system_version=system_version,
                system_type="core",
                environment=environment,
                region=region,
            )
            
            # 2. Create kernel identity
            kernel = await self.kernel_identity.create_kernel_identity(
                kernel_version=kernel_version,
                kernel_build=kernel_build,
                system_id=system.system_id,
                capabilities={"core", "routing", "memory", "governance"},
            )
            
            # 3. Create deployment identity
            deployment = await self.deployment_identity.create_deployment_identity(
                deployment_name=deployment_name,
                deployment_type=deployment_type,
                environment=environment,
                region=region,
                system_id=system.system_id,
                kernel_id=kernel.kernel_id,
            )
            
            # 4. Create cryptographic identities for each
            crypto_system = await self.cryptographic_identity.create_cryptographic_identity(
                identity_id=system.system_id,
                identity_type=IdentityType.SYSTEM,
                trust_level=TrustLevel.SYSTEM,
            )
            
            crypto_kernel = await self.cryptographic_identity.create_cryptographic_identity(
                identity_id=kernel.kernel_id,
                identity_type=IdentityType.KERNEL,
                trust_level=TrustLevel.KERNEL,
            )
            
            # 5. Create trust root
            trust_root = await self.trust_roots.create_trust_root(
                root_name=f"{self.platform}_ROOT",
            )
            
            # Add identities to trust chain
            await self.trust_roots.add_trusted_identity(trust_root.root_id, system.system_id)
            await self.trust_roots.add_trusted_identity(trust_root.root_id, kernel.kernel_id)
            
            # 6. Register core namespace
            namespace = await self.namespace_registry.register_namespace(
                namespace=f"{self.platform.lower()}.core",
                scope=NamespaceScope.PLATFORM,
                owner_id=system.system_id,
                owner_type=IdentityType.SYSTEM,
                authority_level=AuthorityLevel.SOVEREIGN,
                sovereign=True,
            )
            
            # 7. Create version lineage
            lineage = await self.version_lineage.create_lineage(
                version=system_version,
                identity_id=system.system_id,
                identity_type=IdentityType.SYSTEM,
                build_id=kernel_build,
            )
            
            # 8. Create authority anchor
            authority = await self.authority_anchors.create_authority_anchor(
                anchor_name=f"{self.platform}_AUTHORITY",
                identity_id=system.system_id,
                identity_type=IdentityType.SYSTEM,
                authority_level=AuthorityLevel.SOVEREIGN,
                scope=NamespaceScope.PLATFORM,
                can_delegate=True,
                permissions={"admin", "deploy", "configure", "audit"},
            )
            
            # 9. Generate platform fingerprint
            fingerprint = await self.platform_fingerprint.generate_platform_fingerprint(
                system_id=system.system_id,
                kernel_id=kernel.kernel_id,
                deployment_id=deployment.deployment_id,
                system_fingerprint=system.fingerprint,
                kernel_fingerprint=kernel.kernel_fingerprint,
                deployment_fingerprint=deployment.deployment_id,  # Use ID as fingerprint
                platform=self.platform,
                environment=environment,
            )
            
            return {
                "system": system,
                "kernel": kernel,
                "deployment": deployment,
                "crypto_system": crypto_system,
                "crypto_kernel": crypto_kernel,
                "trust_root": trust_root,
                "namespace": namespace,
                "lineage": lineage,
                "authority": authority,
                "fingerprint": fingerprint,
            }
    
    async def get_complete_identity(
        self,
        system_id: str,
    ) -> Dict[str, Any]:
        """
        Get complete identity information for system.
        
        Args:
            system_id: System ID
        
        Returns:
            Dict with all identity components
        """
        # System identity
        system = await self.system_identity.get_system_identity(system_id)
        if not system:
            return {}
        
        # Kernels
        kernels = await self.kernel_identity.get_kernels_by_system(system_id)
        
        # Deployments
        deployments = await self.deployment_identity.get_deployments_by_system(system_id)
        
        # Crypto identity
        crypto = await self.cryptographic_identity.get_cryptographic_identity(system_id)
        
        # Trust roots
        trust_roots = await self.trust_roots.get_trust_roots_for_identity(system_id)
        
        # Namespaces
        namespaces = await self.namespace_registry.get_namespaces_by_owner(system_id)
        
        # Version lineage
        lineages = await self.version_lineage.get_lineages_by_identity(system_id)
        
        # Authority
        authorities = await self.authority_anchors.get_anchors_by_identity(system_id)
        
        # Fingerprints
        fingerprints = await self.platform_fingerprint.get_fingerprints_by_system(system_id)
        
        return {
            "system": system,
            "kernels": kernels,
            "deployments": deployments,
            "cryptographic_identity": crypto,
            "trust_roots": trust_roots,
            "namespaces": namespaces,
            "version_lineages": lineages,
            "authorities": authorities,
            "fingerprints": fingerprints,
        }
    
    async def verify_platform_integrity(
        self,
        system_id: str,
    ) -> Dict[str, Any]:
        """
        Verify complete platform identity integrity.
        
        Args:
            system_id: System ID
        
        Returns:
            Verification results
        """
        results = {
            "system_valid": False,
            "kernel_valid": False,
            "crypto_valid": False,
            "trust_valid": False,
            "namespace_valid": False,
            "authority_valid": False,
            "fingerprint_valid": False,
            "overall_valid": False,
        }
        
        # Verify system
        system = await self.system_identity.get_system_identity(system_id)
        if system and system.state == IdentityState.ACTIVE:
            results["system_valid"] = True
        
        # Verify kernel
        kernels = await self.kernel_identity.get_kernels_by_system(system_id)
        if kernels and any(k.state == IdentityState.ACTIVE for k in kernels):
            results["kernel_valid"] = True
        
        # Verify crypto identity
        crypto = await self.cryptographic_identity.get_cryptographic_identity(system_id)
        if crypto and crypto.state == IdentityState.ACTIVE and not crypto.revoked:
            results["crypto_valid"] = True
        
        # Verify trust
        trust_roots = await self.trust_roots.get_trust_roots_for_identity(system_id)
        if trust_roots:
            results["trust_valid"] = True
        
        # Verify namespace
        namespaces = await self.namespace_registry.get_namespaces_by_owner(system_id)
        if namespaces:
            results["namespace_valid"] = True
        
        # Verify authority
        authorities = await self.authority_anchors.get_anchors_by_identity(system_id)
        if authorities and any(a.state == IdentityState.ACTIVE for a in authorities):
            results["authority_valid"] = True
        
        # Verify fingerprints
        fingerprints = await self.platform_fingerprint.get_fingerprints_by_system(system_id)
        if fingerprints and any(fp.valid for fp in fingerprints):
            results["fingerprint_valid"] = True
        
        # Overall validity
        results["overall_valid"] = all([
            results["system_valid"],
            results["kernel_valid"],
            results["crypto_valid"],
            results["trust_valid"],
        ])
        
        return results
    
    async def get_platform_statistics(self) -> IdentityStatistics:
        """Get comprehensive platform identity statistics"""
        # Get stats from all engines
        system_stats = await self.system_identity.get_statistics()
        kernel_stats = await self.kernel_identity.get_statistics()
        crypto_stats = await self.cryptographic_identity.get_statistics()
        trust_stats = await self.trust_roots.get_statistics()
        namespace_stats = await self.namespace_registry.get_statistics()
        lineage_stats = await self.version_lineage.get_statistics()
        authority_stats = await self.authority_anchors.get_statistics()
        fingerprint_stats = await self.platform_fingerprint.get_statistics()
        
        # Aggregate
        total_identities = (
            system_stats["total_systems"] +
            kernel_stats["total_kernels"]
        )
        
        active_identities = (
            system_stats["active_systems"] +
            kernel_stats["active_kernels"]
        )
        
        return IdentityStatistics(
            total_identities=total_identities,
            active_identities=active_identities,
            suspended_identities=(
                system_stats.get("suspended_systems", 0) +
                kernel_stats.get("suspended_kernels", 0)
            ),
            revoked_identities=(
                system_stats.get("revoked_systems", 0) +
                kernel_stats.get("revoked_kernels", 0)
            ),
            identities_by_type={
                "system": system_stats["total_systems"],
                "kernel": kernel_stats["total_kernels"],
            },
            trust_roots_count=trust_stats["total_roots"],
            authority_anchors_count=authority_stats["total_anchors"],
            registered_namespaces=namespace_stats["total_namespaces"],
            sovereign_namespaces=namespace_stats["sovereign_namespaces"],
            active_keys=crypto_stats["total_identities"],
            expired_keys=crypto_stats["expired_keys"],
            signatures_issued=0,  # Would track from signature engine
            lineage_depth_max=lineage_stats["max_depth"],
            version_branches=lineage_stats["total_lineages"],
            timestamp=datetime.utcnow(),
        )


__all__ = ["IdentityRouter"]
