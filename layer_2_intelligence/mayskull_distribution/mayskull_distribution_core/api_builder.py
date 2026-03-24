"""
MaySkull API Builder v1.0.0

Specialized builder for API-first, headless, service-native distributions.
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


class APIBuilder(DistroBuilder):
    """
    MaySkull API Distribution Builder
    
    Builds API-first distributions with:
    - REST API endpoints
    - gRPC support
    - Service-native design
    - Headless operation
    - High-throughput optimization
    """
    
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.COGNITION,
        ComponentCategory.IDENTITY,
        ComponentCategory.INTEGRATION
    ]
    
    OPTIONAL_COMPONENTS = [
        ComponentCategory.MEMORY,
        ComponentCategory.GOVERNANCE
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/api",
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
    
    def build_api(
        self,
        version: str = "1.0.0",
        codename: str = "API",
        include_memory: bool = True,
        include_governance: bool = False,
        enable_rest: bool = True,
        enable_grpc: bool = True,
        enable_graphql: bool = False,
        high_throughput: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build API distribution"""
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_memory:
            components.append(ComponentCategory.MEMORY)
        if include_governance:
            components.append(ComponentCategory.GOVERNANCE)
        
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.API,
            profile=ProfileType.STANDARD,
            version=version,
            include_components=components,
            output_formats=[PackageFormat.DOCKER, PackageFormat.WHEEL, PackageFormat.HELM],
            target_platforms=[
                DeploymentTarget.CONTAINER,
                DeploymentTarget.KUBERNETES
            ],
            sign=sign,
            verify=True,
            build_env={
                "MAYSKULL_API_MODE": "true",
                "MAYSKULL_HEADLESS": "true",
                "MAYSKULL_REST": str(enable_rest).lower(),
                "MAYSKULL_GRPC": str(enable_grpc).lower(),
                "MAYSKULL_GRAPHQL": str(enable_graphql).lower()
            },
            metadata={
                "codename": codename,
                "rest_api": enable_rest,
                "grpc": enable_grpc,
                "graphql": enable_graphql,
                "high_throughput": high_throughput,
                "headless": True,
                **(metadata or {})
            }
        )
        
        self.add_pre_build_hook(self._api_pre_build)
        self.add_component_hook(ComponentCategory.INTEGRATION, self._configure_api_endpoints)
        
        return self.build(config)
    
    def _api_pre_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        result.metadata["api_build"] = True
        result.metadata["service_native"] = True
    
    def _configure_api_endpoints(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        component_dir: Path
    ) -> None:
        """Configure API endpoints"""
        import json
        
        api_config = {
            "api": {
                "rest": {
                    "enabled": config.metadata.get("rest_api", True),
                    "port": 8000,
                    "prefix": "/api/v1"
                },
                "grpc": {
                    "enabled": config.metadata.get("grpc", True),
                    "port": 50051
                },
                "graphql": {
                    "enabled": config.metadata.get("graphql", False),
                    "port": 8001,
                    "path": "/graphql"
                },
                "health": {
                    "enabled": True,
                    "path": "/health"
                }
            }
        }
        
        config_file = component_dir / "api_config.json"
        with open(config_file, "w") as f:
            json.dump(api_config, f, indent=2)
    
    def create_api_manifest(self, version: str, codename: str = "API") -> DistroManifest:
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-api",
            distro_type=DistroType.API,
            version=version,
            codename=codename,
            description="MaySkull API Distribution - Headless, service-native AI",
            components=self.REQUIRED_COMPONENTS + [ComponentCategory.MEMORY],
            supported_targets=[DeploymentTarget.CONTAINER, DeploymentTarget.KUBERNETES],
            default_target=DeploymentTarget.CONTAINER,
            min_memory_gb=2.0,
            min_storage_gb=10.0,
            min_cpu_cores=2,
            gpu_required=False,
            network_required=True,
            license_type=LicenseType.ENTERPRISE,
            signature_level=SignatureLevel.PLATFORM,
            created_at=datetime.utcnow(),
            metadata={"api_first": True, "headless": True, "rest": True, "grpc": True}
        )
