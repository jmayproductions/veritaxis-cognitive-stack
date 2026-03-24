"""
MaySkull Local Builder v1.0.0

Specialized builder for local-first, desktop-native distributions.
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


class LocalBuilder(DistroBuilder):
    """
    MaySkull Local Distribution Builder
    
    Builds local-first distributions with:
    - Desktop-native integration
    - Workstation optimization
    - Local memory and agents
    - Local learning
    - Offline-capable
    """
    
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.COGNITION,
        ComponentCategory.MEMORY,
        ComponentCategory.IDENTITY
    ]
    
    OPTIONAL_COMPONENTS = [
        ComponentCategory.AGENTS,
        ComponentCategory.LEARNING,
        ComponentCategory.GOVERNANCE
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/local",
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
    
    def build_local(
        self,
        version: str = "1.0.0",
        codename: str = "Local",
        include_agents: bool = True,
        include_learning: bool = True,
        include_governance: bool = False,
        desktop_integration: bool = True,
        local_models: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build local distribution"""
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_agents:
            components.append(ComponentCategory.AGENTS)
        if include_learning:
            components.append(ComponentCategory.LEARNING)
        if include_governance:
            components.append(ComponentCategory.GOVERNANCE)
        
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.LOCAL,
            profile=ProfileType.STANDARD,
            version=version,
            include_components=components,
            output_formats=[PackageFormat.MAYSKULL_PKG, PackageFormat.ZIP, PackageFormat.MSI],
            target_platforms=[
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP
            ],
            sign=sign,
            verify=True,
            build_env={
                "MAYSKULL_LOCAL_MODE": "true",
                "MAYSKULL_DESKTOP_INTEGRATION": str(desktop_integration).lower(),
                "MAYSKULL_LOCAL_MODELS": str(local_models).lower()
            },
            metadata={
                "codename": codename,
                "desktop_integration": desktop_integration,
                "local_models": local_models,
                "local_memory": True,
                "local_agents": include_agents,
                "local_learning": include_learning,
                **(metadata or {})
            }
        )
        
        self.add_pre_build_hook(self._local_pre_build)
        
        return self.build(config)
    
    def _local_pre_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        result.metadata["local_build"] = True
        result.metadata["desktop_native"] = True
    
    def create_local_manifest(self, version: str, codename: str = "Local") -> DistroManifest:
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-local",
            distro_type=DistroType.LOCAL,
            version=version,
            codename=codename,
            description="MaySkull Local Distribution - Desktop-native AI",
            components=self.REQUIRED_COMPONENTS + [ComponentCategory.AGENTS, ComponentCategory.LEARNING],
            supported_targets=[DeploymentTarget.DESKTOP, DeploymentTarget.LAPTOP],
            default_target=DeploymentTarget.DESKTOP,
            min_memory_gb=4.0,
            min_storage_gb=20.0,
            min_cpu_cores=2,
            gpu_required=False,
            network_required=False,
            license_type=LicenseType.PROFESSIONAL,
            signature_level=SignatureLevel.PLATFORM,
            created_at=datetime.utcnow(),
            metadata={"local_first": True, "desktop_native": True, "offline_capable": True}
        )
