"""
MaySkull Embedded Builder v1.0.0

Specialized builder for embedded distributions - device-integrated,
hardware-bound, identity-locked deployments.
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


class EmbeddedBuilder(DistroBuilder):
    """
    MaySkull Embedded Distribution Builder
    
    Builds embedded distributions with:
    - Device integration
    - Hardware binding
    - Identity locking
    - Minimal footprint
    - Real-time capable
    """
    
    REQUIRED_COMPONENTS = [
        ComponentCategory.CORE,
        ComponentCategory.INTELLIGENCE,
        ComponentCategory.IDENTITY
    ]
    
    def __init__(
        self,
        output_dir: str = "./dist/embedded",
        signing_key: Optional[str] = None,
        hardware_id: Optional[str] = None
    ):
        super().__init__(output_dir=output_dir, signing_key=signing_key)
        self.hardware_id = hardware_id
    
    def build_embedded(
        self,
        version: str = "1.0.0",
        codename: str = "Embedded",
        hardware_bind: bool = True,
        identity_lock: bool = True,
        minimal_footprint: bool = True,
        sign: bool = True,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildResult:
        """Build embedded distribution"""
        components = list(self.REQUIRED_COMPONENTS)
        
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=DistroType.EMBEDDED,
            profile=ProfileType.MINIMAL,
            version=version,
            include_components=components,
            output_formats=[PackageFormat.TAR_GZ],
            target_platforms=[DeploymentTarget.EMBEDDED_SYSTEM],
            sign=sign,
            verify=True,
            optimize=True,
            strip_debug=True,
            compress=True,
            build_env={
                "MAYSKULL_EMBEDDED": "true",
                "MAYSKULL_HARDWARE_BIND": str(hardware_bind).lower(),
                "MAYSKULL_IDENTITY_LOCK": str(identity_lock).lower(),
                "MAYSKULL_MINIMAL": "true"
            },
            metadata={
                "codename": codename,
                "hardware_bind": hardware_bind,
                "identity_lock": identity_lock,
                "minimal_footprint": minimal_footprint,
                "hardware_id": self.hardware_id,
                **(metadata or {})
            }
        )
        
        self.add_pre_build_hook(self._embedded_pre_build)
        
        return self.build(config)
    
    def _embedded_pre_build(self, config: BuildConfiguration, result: BuildResult) -> None:
        result.metadata["embedded_build"] = True
        result.metadata["device_integrated"] = True
    
    def create_embedded_manifest(self, version: str, codename: str = "Embedded") -> DistroManifest:
        return DistroManifest(
            distro_id=uuid4(),
            name="mayskull-embedded",
            distro_type=DistroType.EMBEDDED,
            version=version,
            codename=codename,
            description="MaySkull Embedded Distribution - Device-integrated AI",
            components=self.REQUIRED_COMPONENTS,
            supported_targets=[DeploymentTarget.EMBEDDED_SYSTEM],
            default_target=DeploymentTarget.EMBEDDED_SYSTEM,
            min_memory_gb=0.25,
            min_storage_gb=1.0,
            min_cpu_cores=1,
            gpu_required=False,
            network_required=False,
            license_type=LicenseType.OEM,
            signature_level=SignatureLevel.PLATFORM,
            created_at=datetime.utcnow(),
            metadata={"hardware_bound": True, "identity_locked": True, "minimal_footprint": True}
        )
