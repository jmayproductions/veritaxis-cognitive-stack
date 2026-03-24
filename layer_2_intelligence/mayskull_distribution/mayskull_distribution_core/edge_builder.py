"""
MaySkull Edge Builder v1.0.0

Specialized builder for edge distributions - lightweight,
low-latency, low-resource, offline-capable deployments.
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


class EdgeBuilder(DistroBuilder):
    """
    MaySkull Edge Distribution Builder
    
    Builds lightweight edge distributions with:
    - Minimal footprint
    - Low-latency inference
    - Low-resource requirements
    - Offline capabilities
    - Optimized for edge devices
    """
    
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.IDENTITY
    ]
    
    OPTIONAL_COMPONENTS = [
        ComponentCategory.MEMORY,
        ComponentCategory.GOVERNANCE
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/edge",
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
    
    def build_edge(
        self,
        version: str = "1.0.0",
        codename: str = "Edge",
        include_memory: bool = True,
        include_governance: bool = False,
        optimize_size: bool = True,
        low_memory_mode: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build edge distribution"""
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_memory:
            components.append(ComponentCategory.MEMORY)
        if include_governance:
            components.append(ComponentCategory.GOVERNANCE)
        
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.EDGE,
            profile=ProfileType.MINIMAL,
            version=version,
            include_components=components,
            output_formats=[PackageFormat.TAR_GZ, PackageFormat.MAYSKULL_PKG],
            target_platforms=[
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.CONTAINER
            ],
            sign=sign,
            verify=True,
            optimize=True,
            strip_debug=True,
            compress=True,
            build_env={
                "MAYSKULL_EDGE": "true",
                "MAYSKULL_LOW_MEMORY": str(low_memory_mode).lower(),
                "MAYSKULL_LIGHTWEIGHT": "true"
            },
            metadata={
                "codename": codename,
                "optimize_size": optimize_size,
                "low_memory_mode": low_memory_mode,
                "edge_optimized": True,
                **(metadata or {})
            }
        )
        
        self.add_pre_build_hook(self._edge_pre_build)
        self.add_post_build_hook(self._edge_post_build)
        
        return self.build(config)
    
    def _edge_pre_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        result.metadata["edge_build"] = True
        result.metadata["lightweight"] = True
    
    def _edge_post_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        if result.success:
            result.metadata["size_optimized"] = True
    
    def create_edge_manifest(self, version: str, codename: str = "Edge") -> DistroManifest:
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-edge",
            distro_type=DistroType.EDGE,
            version=version,
            codename=codename,
            description="MaySkull Edge Distribution - Lightweight, low-latency AI",
            components=self.REQUIRED_COMPONENTS + [ComponentCategory.MEMORY],
            supported_targets=[DeploymentTarget.EDGE_DEVICE, DeploymentTarget.CONTAINER],
            default_target=DeploymentTarget.EDGE_DEVICE,
            min_memory_gb=1.0,
            min_storage_gb=5.0,
            min_cpu_cores=1,
            gpu_required=False,
            network_required=False,
            license_type=LicenseType.ENTERPRISE,
            signature_level=SignatureLevel.PLATFORM,
            created_at=datetime.utcnow(),
            metadata={"lightweight": True, "low_latency": True, "offline_capable": True}
        )
