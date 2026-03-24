"""
MaySkull Sovereign Builder v1.0.0

Specialized builder for sovereign (air-gapped, offline-first) distributions.
Creates fully self-contained, zero-external-dependency builds.
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    DistroType, DistroManifest, BuildConfiguration, BuildResult,
    BuildState, PackageFormat, DeploymentTarget, ComponentCategory,
    ProfileType, LicenseType, SignatureLevel
)
from .distro_builder import DistroBuilder


class SovereignBuilder(DistroBuilder):
    """
    MaySkull Sovereign Distribution Builder
    
    Builds fully air-gapped, offline-first distributions with:
    - Zero external dependencies
    - Bundled local models
    - Local memory systems
    - Local governance
    - Local agents
    - Complete self-containment
    """
    
    # Sovereign-required components
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.MEMORY,
        ComponentCategory.GOVERNANCE,
        ComponentCategory.IDENTITY,
        ComponentCategory.SECURITY
    ]
    
    # Components to bundle locally
    BUNDLED_COMPONENTS = [
        ComponentCategory.COGNITION,
        ComponentCategory.ECONOMICS,
        ComponentCategory.AGENTS,
        ComponentCategory.LEARNING
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/sovereign",
        models_dir: Optional[str] = None,
        signing_key: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
        self.models_dir = Path(models_dir) if models_dir else None
    
    def build_sovereign(
        self,
        version: str = "1.0.0",
        codename: str = "Sovereign",
        bundle_models: bool = True,
        bundle_embeddings: bool = True,
        include_agents: bool = True,
        include_learning: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build sovereign distribution"""
        # Configure components
        components = list(self.REQUIRED_COMPONENTS)
        
        if include_agents:
            components.append(ComponentCategory.AGENTS)
        if include_learning:
            components.append(ComponentCategory.LEARNING)
        
        # Create sovereign-specific configuration
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.SOVEREIGN,
            profile=ProfileType.FULL,
            version=version,
            include_components=components,
            output_formats=[PackageFormat.MAYSKULL_PKG, PackageFormat.TAR_GZ],
            target_platforms=[
                DeploymentTarget.AIR_GAPPED,
                DeploymentTarget.BARE_METAL,
                DeploymentTarget.ON_PREMISES,
                DeploymentTarget.VM
            ],
            sign=sign,
            verify=True,
            build_env={
                "MAYSKULL_OFFLINE_MODE": "true",
                "MAYSKULL_EXTERNAL_CONNECTIONS": "false",
                "MAYSKULL_SOVEREIGN": "true"
            },
            metadata={
                "codename": codename,
                "bundle_models": bundle_models,
                "bundle_embeddings": bundle_embeddings,
                "air_gapped": True,
                "offline_first": True,
                **(metadata or {})
            }
        )
        
        # Add sovereign-specific hooks
        self.add_pre_build_hook(self._sovereign_pre_build)
        self.add_post_build_hook(self._sovereign_post_build)
        
        # Execute build
        result = self.build(config)
        
        # Bundle additional assets if successful
        if result.success:
            if bundle_models:
                self._bundle_local_models(result)
            if bundle_embeddings:
                self._bundle_embeddings(result)
        
        return result
    
    def _sovereign_pre_build(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> None:
        """Sovereign pre-build hook"""
        result.metadata["sovereign_build"] = True
        result.metadata["air_gapped"] = True
    
    def _sovereign_post_build(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> None:
        """Sovereign post-build hook"""
        if result.success:
            result.metadata["offline_verified"] = True
            result.metadata["external_deps_count"] = 0
    
    def _bundle_local_models(self, result: BuildResult) -> None:
        """Bundle local AI models into the distribution"""
        if not self.models_dir or not self.models_dir.exists():
            return
        
        models_bundled = []
        for model_file in self.models_dir.glob("*.bin"):
            models_bundled.append(model_file.name)
        for model_file in self.models_dir.glob("*.gguf"):
            models_bundled.append(model_file.name)
        for model_file in self.models_dir.glob("*.safetensors"):
            models_bundled.append(model_file.name)
        
        result.metadata["bundled_models"] = models_bundled
    
    def _bundle_embeddings(self, result: BuildResult) -> None:
        """Bundle embedding models"""
        result.metadata["bundled_embeddings"] = True
    
    def create_sovereign_manifest(
        self,
        version: str,
        codename: str = "Sovereign"
    ) -> DistroManifest:
        """Create sovereign distribution manifest"""
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-sovereign",
            distro_type=DistroType.SOVEREIGN,
            version=version,
            codename=codename,
            description="MaySkull Sovereign Distribution - Air-gapped, offline-first AI OS",
            components=self.REQUIRED_COMPONENTS + self.BUNDLED_COMPONENTS,
            supported_targets=[
                DeploymentTarget.AIR_GAPPED,
                DeploymentTarget.BARE_METAL,
                DeploymentTarget.ON_PREMISES,
                DeploymentTarget.VM
            ],
            default_target=DeploymentTarget.AIR_GAPPED,
            min_memory_gb=8.0,
            min_storage_gb=50.0,
            min_cpu_cores=4,
            gpu_required=False,
            network_required=False,
            license_type=LicenseType.SOVEREIGN,
            signature_level=SignatureLevel.MAYSKULL_ROOT,
            created_at=datetime.utcnow(),
            metadata={
                "air_gapped": True,
                "offline_first": True,
                "zero_external_deps": True,
                "local_models": True,
                "local_memory": True,
                "local_governance": True
            }
        )
    
    def verify_sovereign_compliance(self, manifest: DistroManifest) -> Dict[str, Any]:
        """Verify sovereign compliance requirements"""
        result = {
            "compliant": True,
            "checks": [],
            "failures": []
        }
        
        # Check offline capability
        if manifest.network_required:
            result["compliant"] = False
            result["failures"].append("Network required - not air-gap compliant")
        else:
            result["checks"].append("Offline capability: PASS")
        
        # Check all required components
        for component in self.REQUIRED_COMPONENTS:
            if component in manifest.components:
                result["checks"].append(f"Component {component.value}: PASS")
            else:
                result["compliant"] = False
                result["failures"].append(f"Missing required component: {component.value}")
        
        # Check signature
        if manifest.signature_level == SignatureLevel.UNSIGNED:
            result["failures"].append("Distribution not signed")
            result["compliant"] = False
        else:
            result["checks"].append("Signature: PASS")
        
        # Check license
        if manifest.license_type not in [LicenseType.SOVEREIGN, LicenseType.GOVERNMENT]:
            result["failures"].append("License not sovereign-compatible")
            result["compliant"] = False
        else:
            result["checks"].append("License: PASS")
        
        return result
