"""
MaySkull Cloud Builder v1.0.0

Specialized builder for scalable, elastic, multi-region cloud distributions.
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


class CloudBuilder(DistroBuilder):
    """
    MaySkull Cloud Distribution Builder
    
    Builds cloud-native distributions with:
    - Horizontal scaling
    - Multi-region support
    - Elastic resource management
    - Kubernetes-native
    - Cloud provider integrations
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
    
    # Supported cloud providers
    CLOUD_PROVIDERS = ["aws", "azure", "gcp", "digitalocean", "oracle"]
    
    def __init__(
        self,
        output_dir: str = "./dist/cloud",
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
    
    def build_cloud(
        self,
        version: str = "1.0.0",
        codename: str = "Cloud",
        include_economics: bool = True,
        include_agents: bool = True,
        include_learning: bool = False,
        include_governance: bool = True,
        auto_scaling: bool = True,
        multi_region: bool = True,
        target_providers: Optional[List[str]] = None,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build cloud distribution"""
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_economics:
            components.append(ComponentCategory.ECONOMICS)
        if include_agents:
            components.append(ComponentCategory.AGENTS)
        if include_learning:
            components.append(ComponentCategory.LEARNING)
        if include_governance:
            components.append(ComponentCategory.GOVERNANCE)
        
        providers = target_providers or ["aws", "gcp", "azure"]
        
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.CLOUD,
            profile=ProfileType.PRODUCTION,
            version=version,
            include_components=components,
            output_formats=[PackageFormat.DOCKER, PackageFormat.HELM, PackageFormat.TERRAFORM],
            target_platforms=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.AWS,
                DeploymentTarget.AZURE,
                DeploymentTarget.GCP
            ],
            sign=sign,
            verify=True,
            build_env={
                "MAYSKULL_CLOUD_MODE": "true",
                "MAYSKULL_AUTO_SCALING": str(auto_scaling).lower(),
                "MAYSKULL_MULTI_REGION": str(multi_region).lower(),
                "MAYSKULL_DISTRIBUTED": "true"
            },
            metadata={
                "codename": codename,
                "auto_scaling": auto_scaling,
                "multi_region": multi_region,
                "cloud_providers": providers,
                "kubernetes_native": True,
                **(metadata or {})
            }
        )
        
        self.add_pre_build_hook(self._cloud_pre_build)
        self.add_post_build_hook(self._cloud_post_build)
        
        return self.build(config)
    
    def _cloud_pre_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        result.metadata["cloud_build"] = True
        result.metadata["distributed"] = True
    
    def _cloud_post_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        if result.success:
            result.metadata["kubernetes_manifests_generated"] = True
            result.metadata["helm_chart_generated"] = True
    
    def create_cloud_manifest(self, version: str, codename: str = "Cloud") -> DistroManifest:
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-cloud",
            distro_type=DistroType.CLOUD,
            version=version,
            codename=codename,
            description="MaySkull Cloud Distribution - Scalable, elastic AI OS",
            components=self.REQUIRED_COMPONENTS + [ComponentCategory.ECONOMICS, ComponentCategory.AGENTS],
            supported_targets=[
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.AWS,
                DeploymentTarget.AZURE,
                DeploymentTarget.GCP
            ],
            default_target=DeploymentTarget.KUBERNETES,
            min_memory_gb=4.0,
            min_storage_gb=20.0,
            min_cpu_cores=2,
            gpu_required=False,
            network_required=True,
            license_type=LicenseType.ENTERPRISE,
            signature_level=SignatureLevel.MAYSKULL_ROOT,
            created_at=datetime.utcnow(),
            metadata={
                "cloud_native": True,
                "auto_scaling": True,
                "multi_region": True,
                "kubernetes_native": True
            }
        )
