"""
MaySkull Distribution Registry v1.0.0

Central registry for all MaySkull distributions, builds, packages,
and deployment configurations. Thread-safe, persistent-ready.
"""

import hashlib
import secrets
import threading
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from uuid import UUID, uuid4

from .schemas import (
    DistroType, DistroManifest, BuildConfiguration, BuildResult,
    BuildState, PackageArtifact, PackageFormat, DeploymentTarget,
    InstallationRecord, SignatureLevel, IntegrityStatus,
    DistributionStatistics, ComponentCategory, LicenseType
)


class DistroRegistry:
    """
    MaySkull Distribution Registry
    
    Central registry for managing all distribution artifacts, manifests,
    builds, and installations. Provides thread-safe operations and
    comprehensive query capabilities.
    """
    
    def __init__(self, persistence_path: Optional[str] = None):
        self.persistence_path = persistence_path
        self._lock = threading.RLock()
        
        # Core registries
        self._distros: Dict[UUID, DistroManifest] = {}
        self._distros_by_type: Dict[DistroType, List[UUID]] = {dt: [] for dt in DistroType}
        self._distros_by_name: Dict[str, UUID] = {}
        
        # Build registries
        self._builds: Dict[UUID, BuildResult] = {}
        self._configurations: Dict[UUID, BuildConfiguration] = {}
        self._builds_by_distro: Dict[UUID, List[UUID]] = {}
        
        # Package registries
        self._packages: Dict[UUID, PackageArtifact] = {}
        self._packages_by_format: Dict[PackageFormat, List[UUID]] = {pf: [] for pf in PackageFormat}
        self._packages_by_checksum: Dict[str, UUID] = {}
        
        # Installation registries
        self._installations: Dict[UUID, InstallationRecord] = {}
        self._installations_by_distro: Dict[UUID, List[UUID]] = {}
        self._installations_by_host: Dict[str, List[UUID]] = {}
        
        # Event handlers
        self._on_distro_registered: List[Callable] = []
        self._on_build_completed: List[Callable] = []
        self._on_package_created: List[Callable] = []
        self._on_installation_completed: List[Callable] = []
        
        # Statistics
        self._stats = DistributionStatistics()
    
    # ========================================================================
    # DISTRIBUTION MANAGEMENT
    # ========================================================================
    
    def register_distro(
        self,
        name: str,
        distro_type: DistroType,
        version: str = "1.0.0",
        codename: str = "",
        description: str = "",
        components: Optional[List[ComponentCategory]] = None,
        license_type: LicenseType = LicenseType.SOVEREIGN,
        metadata: Optional[Dict[str, Any]] = None
    ) -> DistroManifest:
        """Register a new MaySkull distribution"""
        with self._lock:
            manifest = DistroManifest(
                distro_id=uuid4(),
                name=name,
                distro_type=distro_type,
                version=version,
                codename=codename,
                description=description,
                components=components or self._default_components_for_type(distro_type),
                license_type=license_type,
                metadata=metadata or {}
            )
            
            # Set default targets based on distro type
            manifest.supported_targets = self._default_targets_for_type(distro_type)
            manifest.default_target = manifest.supported_targets[0] if manifest.supported_targets else DeploymentTarget.CONTAINER
            
            # Register in all indices
            self._distros[manifest.distro_id] = manifest
            self._distros_by_type[distro_type].append(manifest.distro_id)
            self._distros_by_name[name.lower()] = manifest.distro_id
            
            # Update stats
            self._stats.total_distros += 1
            type_name = distro_type.value
            self._stats.distros_by_type[type_name] = self._stats.distros_by_type.get(type_name, 0) + 1
            
            # Fire event
            self._fire_event(self._on_distro_registered, manifest)
            
            return manifest
    
    def get_distro(self, distro_id: UUID) -> Optional[DistroManifest]:
        """Get distribution by ID"""
        with self._lock:
            return self._distros.get(distro_id)
    
    def get_distro_by_name(self, name: str) -> Optional[DistroManifest]:
        """Get distribution by name"""
        with self._lock:
            distro_id = self._distros_by_name.get(name.lower())
            return self._distros.get(distro_id) if distro_id else None
    
    def list_distros(
        self,
        distro_type: Optional[DistroType] = None,
        limit: int = 100
    ) -> List[DistroManifest]:
        """List distributions with optional filtering"""
        with self._lock:
            if distro_type:
                ids = self._distros_by_type.get(distro_type, [])[:limit]
                return [self._distros[did] for did in ids if did in self._distros]
            return list(self._distros.values())[:limit]
    
    def update_distro(
        self,
        distro_id: UUID,
        updates: Dict[str, Any]
    ) -> Optional[DistroManifest]:
        """Update distribution manifest"""
        with self._lock:
            manifest = self._distros.get(distro_id)
            if not manifest:
                return None
            
            for key, value in updates.items():
                if hasattr(manifest, key):
                    setattr(manifest, key, value)
            
            return manifest
    
    def delete_distro(self, distro_id: UUID) -> bool:
        """Delete a distribution"""
        with self._lock:
            manifest = self._distros.pop(distro_id, None)
            if not manifest:
                return False
            
            # Remove from indices
            if distro_id in self._distros_by_type[manifest.distro_type]:
                self._distros_by_type[manifest.distro_type].remove(distro_id)
            self._distros_by_name.pop(manifest.name.lower(), None)
            
            # Update stats
            self._stats.total_distros -= 1
            type_name = manifest.distro_type.value
            if type_name in self._stats.distros_by_type:
                self._stats.distros_by_type[type_name] = max(0, self._stats.distros_by_type[type_name] - 1)
            
            return True
    
    # ========================================================================
    # BUILD MANAGEMENT
    # ========================================================================
    
    def register_build(
        self,
        configuration: BuildConfiguration,
        state: BuildState = BuildState.INITIALIZED
    ) -> BuildResult:
        """Register a new build"""
        with self._lock:
            result = BuildResult(
                build_id=uuid4(),
                configuration_id=configuration.build_id,
                state=state,
                success=False,
                started_at=datetime.utcnow()
            )
            
            self._builds[result.build_id] = result
            self._configurations[configuration.build_id] = configuration
            
            # Update stats
            self._stats.total_builds += 1
            
            return result
    
    def update_build_state(
        self,
        build_id: UUID,
        state: BuildState,
        step: Optional[str] = None,
        log_entry: Optional[str] = None
    ) -> Optional[BuildResult]:
        """Update build state"""
        with self._lock:
            result = self._builds.get(build_id)
            if not result:
                return None
            
            result.state = state
            
            if step:
                if state == BuildState.COMPLETED:
                    result.steps_completed.append(step)
                elif state == BuildState.FAILED:
                    result.steps_failed.append(step)
            
            if log_entry:
                result.build_log += f"[{datetime.utcnow().isoformat()}] {log_entry}\n"
            
            if state in (BuildState.COMPLETED, BuildState.FAILED, BuildState.CANCELLED):
                result.completed_at = datetime.utcnow()
                result.duration_seconds = (result.completed_at - result.started_at).total_seconds()
                result.success = state == BuildState.COMPLETED
                
                if result.success:
                    self._stats.successful_builds += 1
                else:
                    self._stats.failed_builds += 1
                
                self._stats.last_build_at = datetime.utcnow()
                self._fire_event(self._on_build_completed, result)
            
            return result
    
    def complete_build(
        self,
        build_id: UUID,
        artifacts: List[PackageArtifact],
        manifest: Optional[DistroManifest] = None
    ) -> Optional[BuildResult]:
        """Complete a build with artifacts"""
        with self._lock:
            result = self._builds.get(build_id)
            if not result:
                return None
            
            result.state = BuildState.COMPLETED
            result.success = True
            result.artifacts = artifacts
            result.primary_artifact = artifacts[0] if artifacts else None
            result.manifest = manifest
            result.completed_at = datetime.utcnow()
            result.duration_seconds = (result.completed_at - result.started_at).total_seconds()
            
            # Register artifacts
            for artifact in artifacts:
                self._register_package_internal(artifact)
            
            # Update stats
            self._stats.successful_builds += 1
            self._stats.last_build_at = datetime.utcnow()
            
            # Update average build time
            total_time = self._stats.average_build_time_seconds * (self._stats.successful_builds - 1)
            self._stats.average_build_time_seconds = (total_time + result.duration_seconds) / self._stats.successful_builds
            
            self._fire_event(self._on_build_completed, result)
            
            return result
    
    def get_build(self, build_id: UUID) -> Optional[BuildResult]:
        """Get build result by ID"""
        with self._lock:
            return self._builds.get(build_id)
    
    def list_builds(
        self,
        state: Optional[BuildState] = None,
        limit: int = 100
    ) -> List[BuildResult]:
        """List builds with optional filtering"""
        with self._lock:
            builds = list(self._builds.values())
            if state:
                builds = [b for b in builds if b.state == state]
            return sorted(builds, key=lambda b: b.started_at, reverse=True)[:limit]
    
    # ========================================================================
    # PACKAGE MANAGEMENT
    # ========================================================================
    
    def register_package(
        self,
        name: str,
        version: str,
        format: PackageFormat,
        file_path: str,
        file_size_bytes: int,
        checksum_sha256: str,
        signature: Optional[str] = None,
        signature_level: SignatureLevel = SignatureLevel.UNSIGNED,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PackageArtifact:
        """Register a new package artifact"""
        with self._lock:
            artifact = PackageArtifact(
                artifact_id=uuid4(),
                name=name,
                version=version,
                format=format,
                file_path=file_path,
                file_name=file_path.split("/")[-1] if "/" in file_path else file_path.split("\\")[-1],
                file_size_bytes=file_size_bytes,
                checksum_sha256=checksum_sha256,
                signature=signature or "",
                signature_level=signature_level,
                metadata=metadata or {}
            )
            
            self._register_package_internal(artifact)
            
            return artifact
    
    def _register_package_internal(self, artifact: PackageArtifact) -> None:
        """Internal package registration"""
        self._packages[artifact.artifact_id] = artifact
        self._packages_by_format[artifact.format].append(artifact.artifact_id)
        
        if artifact.checksum_sha256:
            self._packages_by_checksum[artifact.checksum_sha256] = artifact.artifact_id
        
        # Update stats
        self._stats.total_packages += 1
        format_name = artifact.format.value
        self._stats.packages_by_format[format_name] = self._stats.packages_by_format.get(format_name, 0) + 1
        self._stats.total_build_size_bytes += artifact.file_size_bytes
        
        self._fire_event(self._on_package_created, artifact)
    
    def get_package(self, artifact_id: UUID) -> Optional[PackageArtifact]:
        """Get package by ID"""
        with self._lock:
            return self._packages.get(artifact_id)
    
    def get_package_by_checksum(self, checksum: str) -> Optional[PackageArtifact]:
        """Get package by SHA256 checksum"""
        with self._lock:
            artifact_id = self._packages_by_checksum.get(checksum)
            return self._packages.get(artifact_id) if artifact_id else None
    
    def list_packages(
        self,
        format: Optional[PackageFormat] = None,
        limit: int = 100
    ) -> List[PackageArtifact]:
        """List packages with optional filtering"""
        with self._lock:
            if format:
                ids = self._packages_by_format.get(format, [])[:limit]
                return [self._packages[pid] for pid in ids if pid in self._packages]
            return list(self._packages.values())[:limit]
    
    def update_package_integrity(
        self,
        artifact_id: UUID,
        status: IntegrityStatus,
        verified_at: Optional[datetime] = None
    ) -> Optional[PackageArtifact]:
        """Update package integrity status"""
        with self._lock:
            artifact = self._packages.get(artifact_id)
            if not artifact:
                return None
            
            artifact.integrity_status = status
            artifact.verified_at = verified_at or datetime.utcnow()
            
            if status == IntegrityStatus.VERIFIED:
                self._stats.integrity_verified += 1
            else:
                self._stats.integrity_failed += 1
            
            return artifact
    
    # ========================================================================
    # INSTALLATION MANAGEMENT
    # ========================================================================
    
    def register_installation(
        self,
        distro_id: UUID,
        package_artifact_id: UUID,
        install_path: str,
        target: DeploymentTarget,
        target_host: str = "",
        install_mode: str = "standard"
    ) -> InstallationRecord:
        """Register a new installation"""
        with self._lock:
            record = InstallationRecord(
                installation_id=uuid4(),
                distro_id=distro_id,
                package_artifact_id=package_artifact_id,
                install_path=install_path,
                install_mode=install_mode,
                target=target,
                target_host=target_host,
                status="pending",
                started_at=datetime.utcnow()
            )
            
            self._installations[record.installation_id] = record
            
            if distro_id not in self._installations_by_distro:
                self._installations_by_distro[distro_id] = []
            self._installations_by_distro[distro_id].append(record.installation_id)
            
            if target_host:
                if target_host not in self._installations_by_host:
                    self._installations_by_host[target_host] = []
                self._installations_by_host[target_host].append(record.installation_id)
            
            self._stats.total_installations += 1
            
            return record
    
    def update_installation_progress(
        self,
        installation_id: UUID,
        progress_percent: float,
        current_step: str,
        status: str = "in_progress"
    ) -> Optional[InstallationRecord]:
        """Update installation progress"""
        with self._lock:
            record = self._installations.get(installation_id)
            if not record:
                return None
            
            record.progress_percent = progress_percent
            record.current_step = current_step
            record.status = status
            
            return record
    
    def complete_installation(
        self,
        installation_id: UUID,
        success: bool,
        installed_components: Optional[List[ComponentCategory]] = None,
        verification_result: str = ""
    ) -> Optional[InstallationRecord]:
        """Complete an installation"""
        with self._lock:
            record = self._installations.get(installation_id)
            if not record:
                return None
            
            record.status = "completed" if success else "failed"
            record.progress_percent = 100.0 if success else record.progress_percent
            record.completed_at = datetime.utcnow()
            record.verified = success
            record.verification_result = verification_result
            record.installed_components = installed_components or []
            
            self._stats.last_install_at = datetime.utcnow()
            
            self._fire_event(self._on_installation_completed, record)
            
            return record
    
    def get_installation(self, installation_id: UUID) -> Optional[InstallationRecord]:
        """Get installation record by ID"""
        with self._lock:
            return self._installations.get(installation_id)
    
    def list_installations(
        self,
        distro_id: Optional[UUID] = None,
        host: Optional[str] = None,
        limit: int = 100
    ) -> List[InstallationRecord]:
        """List installations with optional filtering"""
        with self._lock:
            if distro_id:
                ids = self._installations_by_distro.get(distro_id, [])[:limit]
                return [self._installations[iid] for iid in ids if iid in self._installations]
            if host:
                ids = self._installations_by_host.get(host, [])[:limit]
                return [self._installations[iid] for iid in ids if iid in self._installations]
            return list(self._installations.values())[:limit]
    
    # ========================================================================
    # STATISTICS & EVENTS
    # ========================================================================
    
    def get_statistics(self) -> DistributionStatistics:
        """Get distribution statistics"""
        with self._lock:
            return self._stats
    
    def on_distro_registered(self, handler: Callable[[DistroManifest], None]) -> None:
        """Register handler for distro registration events"""
        self._on_distro_registered.append(handler)
    
    def on_build_completed(self, handler: Callable[[BuildResult], None]) -> None:
        """Register handler for build completion events"""
        self._on_build_completed.append(handler)
    
    def on_package_created(self, handler: Callable[[PackageArtifact], None]) -> None:
        """Register handler for package creation events"""
        self._on_package_created.append(handler)
    
    def on_installation_completed(self, handler: Callable[[InstallationRecord], None]) -> None:
        """Register handler for installation completion events"""
        self._on_installation_completed.append(handler)
    
    def _fire_event(self, handlers: List[Callable], data: Any) -> None:
        """Fire event to all handlers"""
        for handler in handlers:
            try:
                handler(data)
            except Exception:
                pass  # Swallow event handler errors
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _default_components_for_type(self, distro_type: DistroType) -> List[ComponentCategory]:
        """Get default components for distro type"""
        base = [
            ComponentCategory.CORE,
            ComponentCategory.IDENTITY,
            ComponentCategory.GOVERNANCE
        ]
        
        type_components = {
            DistroType.SOVEREIGN: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.SECURITY
            ],
            DistroType.ENTERPRISE: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.SECURITY,
                ComponentCategory.OBSERVABILITY
            ],
            DistroType.DEVELOPER: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.INTEGRATION
            ],
            DistroType.EDGE: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY
            ],
            DistroType.EMBEDDED: base + [
                ComponentCategory.INTELLIGENCE
            ],
            DistroType.API: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.INTEGRATION
            ],
            DistroType.LOCAL: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING
            ],
            DistroType.CLOUD: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.OBSERVABILITY
            ],
            DistroType.HYBRID: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.OBSERVABILITY
            ]
        }
        
        return type_components.get(distro_type, base)
    
    def _default_targets_for_type(self, distro_type: DistroType) -> List[DeploymentTarget]:
        """Get default deployment targets for distro type"""
        targets = {
            DistroType.SOVEREIGN: [
                DeploymentTarget.AIR_GAPPED,
                DeploymentTarget.ON_PREMISES,
                DeploymentTarget.BARE_METAL,
                DeploymentTarget.VM
            ],
            DistroType.ENTERPRISE: [
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.VM,
                DeploymentTarget.ON_PREMISES
            ],
            DistroType.DEVELOPER: [
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP,
                DeploymentTarget.CONTAINER
            ],
            DistroType.EDGE: [
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.CONTAINER
            ],
            DistroType.EMBEDDED: [
                DeploymentTarget.EMBEDDED_SYSTEM
            ],
            DistroType.API: [
                DeploymentTarget.CONTAINER,
                DeploymentTarget.KUBERNETES
            ],
            DistroType.LOCAL: [
                DeploymentTarget.DESKTOP,
                DeploymentTarget.LAPTOP
            ],
            DistroType.CLOUD: [
                DeploymentTarget.AWS,
                DeploymentTarget.AZURE,
                DeploymentTarget.GCP,
                DeploymentTarget.KUBERNETES
            ],
            DistroType.HYBRID: [
                DeploymentTarget.KUBERNETES,
                DeploymentTarget.CONTAINER,
                DeploymentTarget.EDGE_DEVICE,
                DeploymentTarget.DESKTOP
            ]
        }
        
        return targets.get(distro_type, [DeploymentTarget.CONTAINER])
