"""
MaySkull Hybrid Builder v1.0.0

Specialized builder for hybrid distributions combining local, cloud, and edge.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    DistroType, DistroManifest, BuildConfiguration, BuildResult,
    PackageFormat, DeploymentTarget, ComponentCategory,
    ProfileType, LicenseType, SignatureLevel
)
from .distro_builder import DistroBuilder


class HybridBuilder(DistroBuilder):
    """
    MaySkull Hybrid Distribution Builder
    
    Builds hybrid distributions with:
    - Combined local + cloud + edge
    - Synchronized state
    - Offline-first with cloud backup
    - Edge-to-cloud data flow
    - Flexible deployment modes
    """
    
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.COGNITION,
        ComponentCategory.MEMORY,
        ComponentCategory.IDENTITY,
        ComponentCategory.OBSERVABILITY
    ]
    
    OPTIONAL_COMPONENTS = [
        ComponentCategory.ECONOMICS,
        ComponentCategory.AGENTS,
        ComponentCategory.LEARNING,
        ComponentCategory.GOVERNANCE
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/hybrid",
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
    
    def build_hybrid(
        self,
        version: str = "1.0.0",
        codename: str = "Hybrid",
        include_economics: bool = True,
        include_agents: bool = True,
        include_learning: bool = True,
        include_governance: bool = True,
        edge_sync: bool = True,
        cloud_backup: bool = True,
        offline_capable: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build hybrid distribution"""
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_economics:
            components.append(ComponentCategory.ECONOMICS)
        if include_agents:
            components.append(ComponentCategory.AGENTS)
        if include_learning:
            components.append(ComponentCategory.LEARNING)
        if include_governance:
            components.append(ComponentCategory.GOVERNANCE)
        
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.HYBRID,
            profile=ProfileType.FULL,
            version=version,
            include_components=components,
            output_formats=[
                PackageFormat.MAYSKULL_PKG,
                PackageFormat.DOCKER,
                PackageFormat.HELM,
                PackageFormat.TAR_GZ
            ],
            target_platforms=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.DESKTOP
            ],
            sign=sign,
            verify=True,
            build_env={
                "MAYSKULL_HYBRID_MODE": "true",
                "MAYSKULL_EDGE_SYNC": str(edge_sync).lower(),
                "MAYSKULL_CLOUD_BACKUP": str(cloud_backup).lower(),
                "MAYSKULL_OFFLINE_CAPABLE": str(offline_capable).lower()
            },
            metadata={
                "codename": codename,
                "edge_sync": edge_sync,
                "cloud_backup": cloud_backup,
                "offline_capable": offline_capable,
                "hybrid_mode": True,
                **(metadata or {})
            }
        )
        
        self.add_pre_build_hook(self._hybrid_pre_build)
        self.add_post_build_hook(self._hybrid_post_build)
        self.add_component_hook(ComponentCategory.MEMORY, self._configure_sync)
        
        return self.build(config)
    
    def _hybrid_pre_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        result.metadata["hybrid_build"] = True
        result.metadata["multi_tier"] = True
    
    def _hybrid_post_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        if result.success:
            result.metadata["sync_configured"] = True
    
    def _configure_sync(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        component_dir: Path
    ) -> None:
        """Configure sync settings for hybrid deployment"""
        import json
        
        sync_config = {
            "sync": {
                "edge_to_cloud": {
                    "enabled": True,
                    "interval_seconds": 300,
                    "batch_size": 1000
                },
                "cloud_to_edge": {
                    "enabled": True,
                    "selective": True
                },
                "conflict_resolution": "last_write_wins",
                "offline_queue": {
                    "enabled": True,
                    "max_size_mb": 100
                }
            }
        }
        
        config_file = component_dir / "sync_config.json"
        with open(config_file, "w") as f:
            json.dump(sync_config, f, indent=2)
    
    def create_hybrid_manifest(self, version: str, codename: str = "Hybrid") -> DistroManifest:
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-hybrid",
            distro_type=DistroType.HYBRID,
            version=version,
            codename=codename,
            description="MaySkull Hybrid Distribution - Local + Cloud + Edge",
            components=self.REQUIRED_COMPONENTS + [
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING
            ],
            supported_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.DESKTOP
            ],
            default_target=DeploymentTarget.KUBERNETES,
            min_memory_gb=4.0,
            min_storage_gb=20.0,
            min_cpu_cores=2,
            gpu_required=False,
            network_required=False,  # Offline capable
            license_type=LicenseType.ENTERPRISE,
            signature_level=SignatureLevel.MAYSKULL_ROOT,
            created_at=datetime.utcnow(),
            metadata={
                "hybrid_mode": True,
                "edge_sync": True,
                "cloud_backup": True,
                "offline_capable": True
            }
        )
