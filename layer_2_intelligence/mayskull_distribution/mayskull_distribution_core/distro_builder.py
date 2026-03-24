"""
MaySkull Distribution Builder v1.0.0

Core build orchestrator for MaySkull AI OS distributions.
Manages the complete build pipeline from configuration to artifact generation.
"""

import hashlib
import os
import shutil
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from uuid import UUID, uuid4

from .schemas import (
    DistroType, DistroManifest, BuildConfiguration, BuildResult,
    BuildState, PackageArtifact, PackageFormat, DeploymentTarget,
    ComponentCategory, ProfileType, SignatureLevel, LicenseType
)


class DistroBuilder:
    """
    MaySkull Distribution Builder
    
    Central orchestrator for building MaySkull distributions.
    Coordinates component selection, packaging, signing, and verification.
    """
    
    def __init__(
        self,
        output_dir: str = "./dist",
        cache_dir: str = "./.build_cache",
        signing_key: Optional[str] = None
    ):
        self.output_dir = Path(output_dir)
        self.cache_dir = Path(cache_dir)
        self.signing_key = signing_key
        
        self._lock = threading.RLock()
        
        # Active builds
        self._active_builds: Dict[UUID, BuildResult] = {}
        
        # Build hooks
        self._pre_build_hooks: List[Callable] = []
        self._post_build_hooks: List[Callable] = []
        self._component_hooks: Dict[ComponentCategory, List[Callable]] = {}
        
        # Component builders
        self._component_builders: Dict[ComponentCategory, Callable] = {}
        
        # Ensure directories exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    # ========================================================================
    # BUILD PIPELINE
    # ========================================================================
    
    def create_build(
        self,
        distro_type: DistroType,
        version: str = "1.0.0",
        profile: ProfileType = ProfileType.STANDARD,
        components: Optional[List[ComponentCategory]] = None,
        output_formats: Optional[List[PackageFormat]] = None,
        target_platforms: Optional[List[DeploymentTarget]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BuildConfiguration:
        """Create a new build configuration"""
        config = BuildConfiguration(
            build_id=uuid4(),
            distro_type=distro_type,
            profile=profile,
            version=version,
            include_components=components or self._default_components(distro_type),
            output_formats=output_formats or [PackageFormat.MAYSKULL_PKG],
            target_platforms=target_platforms or [DeploymentTarget.CONTAINER],
            output_dir=str(self.output_dir),
            artifact_prefix="mayskull",
            metadata=metadata or {}
        )
        
        return config
    
    def build(self, config: BuildConfiguration) -> BuildResult:
        """Execute complete build pipeline"""
        with self._lock:
            result = BuildResult(
                build_id=uuid4(),
                configuration_id=config.build_id,
                state=BuildState.INITIALIZED,
                started_at=datetime.utcnow()
            )
            
            self._active_builds[result.build_id] = result
        
        try:
            # Pre-build hooks
            result.state = BuildState.CONFIGURING
            self._log_build(result, "Starting build pipeline")
            self._run_hooks(self._pre_build_hooks, config, result)
            
            # Configure build environment
            build_env = self._configure_build_env(config, result)
            
            # Build phase
            result.state = BuildState.BUILDING
            self._log_build(result, f"Building {config.distro_type.value} distro")
            
            # Build each component
            built_components = []
            for component in config.include_components:
                self._log_build(result, f"Building component: {component.value}")
                component_path = self._build_component(component, config, build_env)
                built_components.append((component, component_path))
                result.steps_completed.append(f"build_{component.value}")
            
            # Package phase
            result.state = BuildState.PACKAGING
            self._log_build(result, "Packaging distribution")
            
            artifacts = []
            for pkg_format in config.output_formats:
                self._log_build(result, f"Creating {pkg_format.value} package")
                artifact = self._create_package(
                    config, build_env, built_components, pkg_format
                )
                artifacts.append(artifact)
                result.steps_completed.append(f"package_{pkg_format.value}")
            
            # Signing phase
            if config.sign:
                result.state = BuildState.SIGNING
                self._log_build(result, "Signing artifacts")
                for artifact in artifacts:
                    self._sign_artifact(artifact)
                    result.steps_completed.append(f"sign_{artifact.artifact_id}")
            
            # Verification phase
            if config.verify:
                result.state = BuildState.VERIFYING
                self._log_build(result, "Verifying build integrity")
                for artifact in artifacts:
                    self._verify_artifact(artifact)
                    result.steps_completed.append(f"verify_{artifact.artifact_id}")
            
            # Create manifest
            manifest = self._create_manifest(config, artifacts)
            
            # Complete build
            result.state = BuildState.COMPLETED
            result.success = True
            result.artifacts = artifacts
            result.primary_artifact = artifacts[0] if artifacts else None
            result.manifest = manifest
            result.completed_at = datetime.utcnow()
            result.duration_seconds = (result.completed_at - result.started_at).total_seconds()
            
            self._log_build(result, f"Build completed in {result.duration_seconds:.2f}s")
            
            # Post-build hooks
            self._run_hooks(self._post_build_hooks, config, result)
            
        except Exception as e:
            result.state = BuildState.FAILED
            result.success = False
            result.error_log += f"Build failed: {str(e)}\n"
            result.completed_at = datetime.utcnow()
            result.duration_seconds = (result.completed_at - result.started_at).total_seconds()
            self._log_build(result, f"Build failed: {str(e)}")
        
        finally:
            with self._lock:
                self._active_builds.pop(result.build_id, None)
        
        return result
    
    async def build_async(self, config: BuildConfiguration) -> BuildResult:
        """Async build execution"""
        import asyncio
        return await asyncio.to_thread(self.build, config)
    
    def cancel_build(self, build_id: UUID) -> bool:
        """Cancel an active build"""
        with self._lock:
            result = self._active_builds.get(build_id)
            if result and result.state not in (BuildState.COMPLETED, BuildState.FAILED, BuildState.CANCELLED):
                result.state = BuildState.CANCELLED
                result.completed_at = datetime.utcnow()
                return True
            return False
    
    def get_active_builds(self) -> List[BuildResult]:
        """Get list of active builds"""
        with self._lock:
            return list(self._active_builds.values())
    
    # ========================================================================
    # COMPONENT BUILDING
    # ========================================================================
    
    def register_component_builder(
        self,
        component: ComponentCategory,
        builder: Callable[[ComponentCategory, BuildConfiguration, Dict], Path]
    ) -> None:
        """Register custom component builder"""
        self._component_builders[component] = builder
    
    def _build_component(
        self,
        component: ComponentCategory,
        config: BuildConfiguration,
        build_env: Dict[str, Any]
    ) -> Path:
        """Build a single component"""
        # Use custom builder if registered
        if component in self._component_builders:
            return self._component_builders[component](component, config, build_env)
        
        # Default component building
        component_dir = build_env["build_dir"] / component.value
        component_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate component manifest
        manifest = {
            "name": component.value,
            "version": config.version,
            "distro_type": config.distro_type.value,
            "built_at": datetime.utcnow().isoformat(),
            "build_id": str(config.build_id)
        }
        
        manifest_path = component_dir / "component.json"
        import json
        with open(manifest_path, "w") as f:
            json.dump(manifest, f, indent=2)
        
        # Run component hooks
        if component in self._component_hooks:
            for hook in self._component_hooks[component]:
                hook(component, config, component_dir)
        
        return component_dir
    
    # ========================================================================
    # PACKAGING
    # ========================================================================
    
    def _create_package(
        self,
        config: BuildConfiguration,
        build_env: Dict[str, Any],
        components: List[tuple],
        pkg_format: PackageFormat
    ) -> PackageArtifact:
        """Create distribution package"""
        build_dir = build_env["build_dir"]
        version_str = f"{config.version}"
        if config.version_suffix:
            version_str += f"-{config.version_suffix}"
        
        # Package naming
        pkg_name = f"{config.artifact_prefix}-{config.distro_type.value}-{version_str}"
        
        # Generate package based on format
        if pkg_format == PackageFormat.MAYSKULL_PKG:
            output_path, size = self._package_mayskull_native(pkg_name, build_dir, config)
        elif pkg_format == PackageFormat.TAR_GZ:
            output_path, size = self._package_tar_gz(pkg_name, build_dir, config)
        elif pkg_format == PackageFormat.ZIP:
            output_path, size = self._package_zip(pkg_name, build_dir, config)
        elif pkg_format == PackageFormat.DOCKER:
            output_path, size = self._package_docker(pkg_name, build_dir, config)
        elif pkg_format == PackageFormat.WHEEL:
            output_path, size = self._package_wheel(pkg_name, build_dir, config)
        else:
            output_path, size = self._package_tar_gz(pkg_name, build_dir, config)
        
        # Calculate checksums
        sha256 = self._calculate_checksum(output_path, "sha256")
        sha512 = self._calculate_checksum(output_path, "sha512")
        
        artifact = PackageArtifact(
            artifact_id=uuid4(),
            name=pkg_name,
            version=config.version,
            format=pkg_format,
            file_path=str(output_path),
            file_name=output_path.name,
            file_size_bytes=size,
            checksum_sha256=sha256,
            checksum_sha512=sha512,
            signature_level=SignatureLevel.UNSIGNED,
            created_at=datetime.utcnow()
        )
        
        return artifact
    
    def _package_mayskull_native(
        self,
        pkg_name: str,
        build_dir: Path,
        config: BuildConfiguration
    ) -> tuple:
        """Create MaySkull native package"""
        output_path = self.output_dir / f"{pkg_name}.msk"
        
        # Create package structure
        pkg_dir = build_dir / "package"
        pkg_dir.mkdir(exist_ok=True)
        
        # Copy components
        for item in build_dir.iterdir():
            if item.is_dir() and item != pkg_dir:
                shutil.copytree(item, pkg_dir / item.name, dirs_exist_ok=True)
        
        # Create package manifest
        import json
        manifest = {
            "format": "mayskull_pkg",
            "format_version": "1.0",
            "name": pkg_name,
            "version": config.version,
            "distro_type": config.distro_type.value,
            "created_at": datetime.utcnow().isoformat()
        }
        
        with open(pkg_dir / "MANIFEST.json", "w") as f:
            json.dump(manifest, f, indent=2)
        
        # Create archive
        shutil.make_archive(
            str(output_path.with_suffix("")),
            "gztar",
            pkg_dir
        )
        
        # Rename to .msk
        gz_path = output_path.with_suffix(".tar.gz")
        if gz_path.exists():
            gz_path.rename(output_path)
        
        if output_path.exists():
            size = output_path.stat().st_size
        else:
            # Fallback if archive creation differs
            tar_path = self.output_dir / f"{pkg_name}.tar.gz"
            if tar_path.exists():
                tar_path.rename(output_path)
                size = output_path.stat().st_size
            else:
                size = 0
        
        return output_path, size
    
    def _package_tar_gz(
        self,
        pkg_name: str,
        build_dir: Path,
        config: BuildConfiguration
    ) -> tuple:
        """Create tar.gz package"""
        output_path = self.output_dir / f"{pkg_name}.tar.gz"
        
        shutil.make_archive(
            str(output_path.with_suffix("").with_suffix("")),
            "gztar",
            build_dir
        )
        
        size = output_path.stat().st_size if output_path.exists() else 0
        return output_path, size
    
    def _package_zip(
        self,
        pkg_name: str,
        build_dir: Path,
        config: BuildConfiguration
    ) -> tuple:
        """Create ZIP package"""
        output_path = self.output_dir / f"{pkg_name}.zip"
        
        shutil.make_archive(
            str(output_path.with_suffix("")),
            "zip",
            build_dir
        )
        
        size = output_path.stat().st_size if output_path.exists() else 0
        return output_path, size
    
    def _package_docker(
        self,
        pkg_name: str,
        build_dir: Path,
        config: BuildConfiguration
    ) -> tuple:
        """Create Docker image tarball"""
        output_path = self.output_dir / f"{pkg_name}-docker.tar"
        
        # Generate Dockerfile
        dockerfile = self._generate_dockerfile(config)
        dockerfile_path = build_dir / "Dockerfile"
        with open(dockerfile_path, "w") as f:
            f.write(dockerfile)
        
        # Create tarball of build context
        shutil.make_archive(
            str(output_path.with_suffix("")),
            "tar",
            build_dir
        )
        
        size = output_path.stat().st_size if output_path.exists() else 0
        return output_path, size
    
    def _package_wheel(
        self,
        pkg_name: str,
        build_dir: Path,
        config: BuildConfiguration
    ) -> tuple:
        """Create Python wheel package"""
        # Generate wheel structure
        wheel_name = pkg_name.replace("-", "_")
        output_path = self.output_dir / f"{wheel_name}-py3-none-any.whl"
        
        # Create wheel as ZIP with proper structure
        wheel_dir = build_dir / "wheel"
        wheel_dir.mkdir(exist_ok=True)
        
        # Package directory
        pkg_code_dir = wheel_dir / wheel_name
        pkg_code_dir.mkdir(exist_ok=True)
        
        # Create __init__.py
        with open(pkg_code_dir / "__init__.py", "w") as f:
            f.write(f'"""MaySkull Distribution - {config.distro_type.value}"""\n')
            f.write(f'__version__ = "{config.version}"\n')
        
        # Create METADATA
        dist_info = wheel_dir / f"{wheel_name}-{config.version}.dist-info"
        dist_info.mkdir(exist_ok=True)
        
        with open(dist_info / "METADATA", "w") as f:
            f.write(f"Metadata-Version: 2.1\n")
            f.write(f"Name: {pkg_name}\n")
            f.write(f"Version: {config.version}\n")
            f.write(f"Summary: MaySkull AI OS - {config.distro_type.value} distribution\n")
        
        with open(dist_info / "WHEEL", "w") as f:
            f.write("Wheel-Version: 1.0\n")
            f.write("Generator: mayskull-distro-builder\n")
            f.write("Root-Is-Purelib: true\n")
            f.write("Tag: py3-none-any\n")
        
        # Create wheel archive
        shutil.make_archive(
            str(output_path.with_suffix("")),
            "zip",
            wheel_dir
        )
        
        # Rename to .whl
        zip_path = output_path.with_suffix(".zip")
        if zip_path.exists():
            zip_path.rename(output_path)
        
        size = output_path.stat().st_size if output_path.exists() else 0
        return output_path, size
    
    # ========================================================================
    # SIGNING & VERIFICATION
    # ========================================================================
    
    def _sign_artifact(self, artifact: PackageArtifact) -> None:
        """Sign a package artifact"""
        if not self.signing_key:
            artifact.signature_level = SignatureLevel.UNSIGNED
            return
        
        # Generate signature from checksum
        import hmac
        signature = hmac.new(
            self.signing_key.encode() if isinstance(self.signing_key, str) else self.signing_key,
            artifact.checksum_sha256.encode(),
            hashlib.sha256
        ).hexdigest()
        
        artifact.signature = signature
        artifact.signature_level = SignatureLevel.PLATFORM
        artifact.signed_at = datetime.utcnow()
        artifact.signing_key_id = hashlib.sha256(self.signing_key.encode()).hexdigest()[:16]
    
    def _verify_artifact(self, artifact: PackageArtifact) -> bool:
        """Verify artifact integrity"""
        if not Path(artifact.file_path).exists():
            return False
        
        actual_sha256 = self._calculate_checksum(Path(artifact.file_path), "sha256")
        return actual_sha256 == artifact.checksum_sha256
    
    def _calculate_checksum(self, file_path: Path, algorithm: str = "sha256") -> str:
        """Calculate file checksum"""
        if not file_path.exists():
            return ""
        
        hash_func = hashlib.new(algorithm)
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    
    # ========================================================================
    # MANIFEST GENERATION
    # ========================================================================
    
    def _create_manifest(
        self,
        config: BuildConfiguration,
        artifacts: List[PackageArtifact]
    ) -> DistroManifest:
        """Create distribution manifest"""
        primary = artifacts[0] if artifacts else None
        
        manifest = DistroManifest(
            distro_id=uuid4(),
            name=f"mayskull-{config.distro_type.value}",
            distro_type=config.distro_type,
            version=config.version,
            components=config.include_components,
            package_format=primary.format if primary else PackageFormat.MAYSKULL_PKG,
            package_size_bytes=primary.file_size_bytes if primary else 0,
            checksum_sha256=primary.checksum_sha256 if primary else "",
            checksum_sha512=primary.checksum_sha512 if primary else "",
            supported_targets=config.target_platforms,
            default_target=config.target_platforms[0] if config.target_platforms else DeploymentTarget.CONTAINER,
            signature_level=primary.signature_level if primary else SignatureLevel.UNSIGNED,
            signature=primary.signature if primary else "",
            created_at=datetime.utcnow(),
            build_platform=f"mayskull-builder-{config.build_id}",
            metadata=config.metadata
        )
        
        return manifest
    
    # ========================================================================
    # BUILD ENVIRONMENT
    # ========================================================================
    
    def _configure_build_env(
        self,
        config: BuildConfiguration,
        result: BuildResult
    ) -> Dict[str, Any]:
        """Configure build environment"""
        # Create temp build directory
        build_dir = Path(tempfile.mkdtemp(prefix="mayskull_build_"))
        
        env = {
            "build_dir": build_dir,
            "output_dir": self.output_dir,
            "cache_dir": self.cache_dir,
            "distro_type": config.distro_type,
            "version": config.version,
            "config": config,
            "build_id": result.build_id
        }
        
        # Apply config environment
        env.update(config.build_env)
        
        return env
    
    def _generate_dockerfile(self, config: BuildConfiguration) -> str:
        """Generate Dockerfile for distribution"""
        return f"""# MaySkull AI OS - {config.distro_type.value} Distribution
# Generated by MaySkull Distribution Builder
# Version: {config.version}

FROM python:3.11-slim

LABEL maintainer="MaySkull Team"
LABEL version="{config.version}"
LABEL distro_type="{config.distro_type.value}"

# Environment
ENV MAYSKULL_DISTRO={config.distro_type.value}
ENV MAYSKULL_VERSION={config.version}
ENV PYTHONUNBUFFERED=1

# Working directory
WORKDIR /mayskull

# Copy distribution
COPY . /mayskull/

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt 2>/dev/null || true

# Entry point
ENTRYPOINT ["python", "-m", "mayskull"]
CMD ["--help"]
"""
    
    # ========================================================================
    # HOOKS
    # ========================================================================
    
    def add_pre_build_hook(self, hook: Callable) -> None:
        """Add pre-build hook"""
        self._pre_build_hooks.append(hook)
    
    def add_post_build_hook(self, hook: Callable) -> None:
        """Add post-build hook"""
        self._post_build_hooks.append(hook)
    
    def add_component_hook(self, component: ComponentCategory, hook: Callable) -> None:
        """Add component-specific build hook"""
        if component not in self._component_hooks:
            self._component_hooks[component] = []
        self._component_hooks[component].append(hook)
    
    def _run_hooks(self, hooks: List[Callable], *args) -> None:
        """Run build hooks"""
        for hook in hooks:
            try:
                hook(*args)
            except Exception as e:
                pass  # Swallow hook errors
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def _log_build(self, result: BuildResult, message: str) -> None:
        """Log build message"""
        timestamp = datetime.utcnow().isoformat()
        result.build_log += f"[{timestamp}] {message}\n"
    
    def _default_components(self, distro_type: DistroType) -> List[ComponentCategory]:
        """Get default components for distro type"""
        base = [ComponentCategory.CORE, ComponentCategory.IDENTITY]
        
        type_map = {
            DistroType.SOVEREIGN: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.AGENTS,
                ComponentCategory.LEARNING,
                ComponentCategory.SECURITY
            ],
            DistroType.ENTERPRISE: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.GOVERNANCE,
                ComponentCategory.ECONOMICS,
                ComponentCategory.OBSERVABILITY
            ],
            DistroType.DEVELOPER: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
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
                ComponentCategory.INTEGRATION
            ],
            DistroType.LOCAL: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS
            ],
            DistroType.CLOUD: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.MEMORY,
                ComponentCategory.ECONOMICS,
                ComponentCategory.OBSERVABILITY
            ],
            DistroType.HYBRID: base + [
                ComponentCategory.INTELLIGENCE,
                ComponentCategory.COGNITION,
                ComponentCategory.MEMORY,
                ComponentCategory.AGENTS,
                ComponentCategory.OBSERVABILITY
            ]
        }
        
        return type_map.get(distro_type, base)
    
    def clean_build_cache(self) -> int:
        """Clean build cache, returns bytes freed"""
        if not self.cache_dir.exists():
            return 0
        
        total_size = sum(f.stat().st_size for f in self.cache_dir.rglob("*") if f.is_file())
        shutil.rmtree(self.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        return total_size
