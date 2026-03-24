"""
MaySkull Installer Engine v1.0.0

Complete installation system for MaySkull AI OS distributions.
Handles installation, configuration, verification, and rollback.
"""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
from uuid import UUID, uuid4

from .schemas import (
    DistroManifest, PackageArtifact, InstallationRecord,
    DeploymentTarget, ComponentCategory, IntegrityStatus
)


class InstallerEngine:
    """
    MaySkull Installer Engine
    
    Handles complete installation lifecycle for MaySkull distributions:
    - Package extraction
    - Dependency resolution
    - Component installation
    - Configuration
    - Verification
    - Rollback support
    """
    
    def __init__(
        self,
        install_base: str = "/opt/mayskull",
        temp_dir: Optional[str] = None,
        verify_integrity: bool = True
    ):
        self.install_base = Path(install_base)
        self.temp_dir = Path(temp_dir) if temp_dir else Path(tempfile.gettempdir()) / "mayskull_install"
        self.verify_integrity = verify_integrity
        
        self._lock = threading.RLock()
        
        # Active installations
        self._active_installations: Dict[UUID, InstallationRecord] = {}
        
        # Completed installations
        self._completed_installations: Dict[UUID, InstallationRecord] = {}
        
        # Installation hooks
        self._pre_install_hooks: List[Callable] = []
        self._post_install_hooks: List[Callable] = []
        self._component_hooks: Dict[ComponentCategory, List[Callable]] = {}
        
        # Rollback snapshots
        self._snapshots: Dict[UUID, str] = {}
    
    # ========================================================================
    # INSTALLATION
    # ========================================================================
    
    def install(
        self,
        package: PackageArtifact,
        manifest: DistroManifest,
        target: DeploymentTarget = DeploymentTarget.CONTAINER,
        install_path: Optional[str] = None,
        install_mode: str = "standard",
        components: Optional[List[ComponentCategory]] = None,
        config_overrides: Optional[Dict[str, Any]] = None,
        create_snapshot: bool = True
    ) -> InstallationRecord:
        """Install MaySkull distribution"""
        
        # Create installation record
        record = InstallationRecord(
            installation_id=uuid4(),
            distro_id=manifest.distro_id,
            package_artifact_id=package.artifact_id,
            install_path=install_path or str(self.install_base / manifest.name),
            install_mode=install_mode,
            target=target,
            status="initializing",
            started_at=datetime.utcnow()
        )
        
        with self._lock:
            self._active_installations[record.installation_id] = record
        
        try:
            # Pre-install hooks
            self._run_hooks(self._pre_install_hooks, record, manifest)
            
            # Step 1: Verify package integrity
            record.status = "verifying"
            record.current_step = "Verifying package integrity"
            record.progress_percent = 5.0
            
            if self.verify_integrity and not self._verify_package(package):
                raise ValueError("Package integrity verification failed")
            
            # Step 2: Create snapshot for rollback
            if create_snapshot:
                record.current_step = "Creating rollback snapshot"
                record.progress_percent = 10.0
                snapshot_path = self._create_snapshot(record.install_path)
                if snapshot_path:
                    self._snapshots[record.installation_id] = snapshot_path
                    record.rollback_available = True
                    record.rollback_snapshot = snapshot_path
            
            # Step 3: Extract package
            record.status = "extracting"
            record.current_step = "Extracting package"
            record.progress_percent = 15.0
            
            extract_path = self._extract_package(package)
            
            # Step 4: Prepare installation directory
            record.current_step = "Preparing installation directory"
            record.progress_percent = 25.0
            
            install_dir = Path(record.install_path)
            install_dir.mkdir(parents=True, exist_ok=True)
            
            # Step 5: Install components
            record.status = "installing"
            components_to_install = components or manifest.components
            total_components = len(components_to_install)
            
            for i, component in enumerate(components_to_install):
                record.current_step = f"Installing {component.value}"
                record.progress_percent = 30.0 + (i / total_components) * 40.0
                
                success = self._install_component(
                    component, extract_path, install_dir, manifest
                )
                
                if success:
                    record.installed_components.append(component)
                else:
                    record.skipped_components.append(component)
            
            # Step 6: Install dependencies
            record.current_step = "Installing dependencies"
            record.progress_percent = 75.0
            
            self._install_dependencies(install_dir, manifest)
            
            # Step 7: Apply configuration
            record.current_step = "Applying configuration"
            record.progress_percent = 85.0
            
            self._apply_configuration(install_dir, manifest, config_overrides)
            
            # Step 8: Run post-install scripts
            record.current_step = "Running post-install scripts"
            record.progress_percent = 90.0
            
            self._run_post_install_scripts(install_dir, record)
            
            # Step 9: Verify installation
            record.current_step = "Verifying installation"
            record.progress_percent = 95.0
            
            verification_result = self._verify_installation(install_dir, manifest)
            record.verified = verification_result["success"]
            record.verification_result = verification_result["message"]
            
            # Complete installation
            record.status = "completed"
            record.current_step = "Installation complete"
            record.progress_percent = 100.0
            record.completed_at = datetime.utcnow()
            
            # Post-install hooks
            self._run_hooks(self._post_install_hooks, record, manifest)
            
        except Exception as e:
            record.status = "failed"
            record.current_step = f"Installation failed: {str(e)}"
            record.completed_at = datetime.utcnow()
            
            # Attempt rollback if snapshot exists
            if record.rollback_available:
                self._rollback(record)
        
        finally:
            with self._lock:
                self._active_installations.pop(record.installation_id, None)
                self._completed_installations[record.installation_id] = record
        
        return record
    
    async def install_async(
        self,
        package: PackageArtifact,
        manifest: DistroManifest,
        **kwargs
    ) -> InstallationRecord:
        """Async installation"""
        import asyncio
        return await asyncio.to_thread(self.install, package, manifest, **kwargs)
    
    # ========================================================================
    # PACKAGE OPERATIONS
    # ========================================================================
    
    def _verify_package(self, package: PackageArtifact) -> bool:
        """Verify package integrity"""
        if not Path(package.file_path).exists():
            return False
        
        actual_checksum = self._calculate_checksum(Path(package.file_path))
        return actual_checksum == package.checksum_sha256
    
    def _extract_package(self, package: PackageArtifact) -> Path:
        """Extract package to temp directory"""
        extract_path = self.temp_dir / str(package.artifact_id)
        extract_path.mkdir(parents=True, exist_ok=True)
        
        package_path = Path(package.file_path)
        
        if package_path.suffix in (".gz", ".msk"):
            import tarfile
            with tarfile.open(package_path, "r:gz") as tar:
                tar.extractall(extract_path)
        elif package_path.suffix == ".zip":
            import zipfile
            with zipfile.ZipFile(package_path, "r") as zip_ref:
                zip_ref.extractall(extract_path)
        elif package_path.suffix == ".tar":
            import tarfile
            with tarfile.open(package_path, "r") as tar:
                tar.extractall(extract_path)
        else:
            # Copy as-is for unknown formats
            shutil.copy(package_path, extract_path)
        
        return extract_path
    
    # ========================================================================
    # COMPONENT INSTALLATION
    # ========================================================================
    
    def _install_component(
        self,
        component: ComponentCategory,
        source_path: Path,
        install_dir: Path,
        manifest: DistroManifest
    ) -> bool:
        """Install a single component"""
        try:
            component_name = component.value
            source_component = source_path / component_name
            
            if not source_component.exists():
                # Try alternative locations
                for item in source_path.rglob(component_name):
                    if item.is_dir():
                        source_component = item
                        break
            
            if source_component.exists():
                dest_component = install_dir / component_name
                shutil.copytree(source_component, dest_component, dirs_exist_ok=True)
            
            # Run component-specific hooks
            if component in self._component_hooks:
                for hook in self._component_hooks[component]:
                    hook(component, source_path, install_dir)
            
            return True
            
        except Exception:
            return False
    
    def _install_dependencies(
        self,
        install_dir: Path,
        manifest: DistroManifest
    ) -> bool:
        """Install Python dependencies"""
        requirements_file = install_dir / "requirements.txt"
        
        if requirements_file.exists():
            try:
                subprocess.run(
                    ["pip", "install", "-r", str(requirements_file), "--quiet"],
                    check=True,
                    capture_output=True
                )
                return True
            except subprocess.CalledProcessError:
                return False
        
        return True
    
    # ========================================================================
    # CONFIGURATION
    # ========================================================================
    
    def _apply_configuration(
        self,
        install_dir: Path,
        manifest: DistroManifest,
        config_overrides: Optional[Dict[str, Any]] = None
    ) -> None:
        """Apply configuration"""
        config_dir = install_dir / "config"
        config_dir.mkdir(exist_ok=True)
        
        # Create main config
        config = {
            "mayskull": {
                "distro_id": str(manifest.distro_id),
                "distro_type": manifest.distro_type.value,
                "version": manifest.version,
                "install_path": str(install_dir),
                "installed_at": datetime.utcnow().isoformat()
            }
        }
        
        if config_overrides:
            self._deep_merge(config, config_overrides)
        
        config_file = config_dir / "mayskull.json"
        with open(config_file, "w") as f:
            json.dump(config, f, indent=2)
        
        # Create environment file
        env_file = install_dir / ".env"
        with open(env_file, "w") as f:
            f.write(f"MAYSKULL_HOME={install_dir}\n")
            f.write(f"MAYSKULL_DISTRO={manifest.distro_type.value}\n")
            f.write(f"MAYSKULL_VERSION={manifest.version}\n")
    
    def _deep_merge(self, base: Dict, override: Dict) -> None:
        """Deep merge dictionaries"""
        for key, value in override.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._deep_merge(base[key], value)
            else:
                base[key] = value
    
    # ========================================================================
    # POST-INSTALL
    # ========================================================================
    
    def _run_post_install_scripts(
        self,
        install_dir: Path,
        record: InstallationRecord
    ) -> None:
        """Run post-install scripts"""
        scripts_dir = install_dir / "scripts" / "post_install"
        
        if not scripts_dir.exists():
            return
        
        for script in sorted(scripts_dir.glob("*.py")):
            try:
                subprocess.run(
                    ["python", str(script)],
                    cwd=str(install_dir),
                    check=True,
                    capture_output=True
                )
                record.post_install_scripts.append(script.name)
            except subprocess.CalledProcessError:
                pass
        
        for script in sorted(scripts_dir.glob("*.sh")):
            try:
                subprocess.run(
                    ["bash", str(script)],
                    cwd=str(install_dir),
                    check=True,
                    capture_output=True
                )
                record.post_install_scripts.append(script.name)
            except subprocess.CalledProcessError:
                pass
    
    def _verify_installation(
        self,
        install_dir: Path,
        manifest: DistroManifest
    ) -> Dict[str, Any]:
        """Verify installation integrity"""
        result = {"success": True, "message": "Installation verified", "issues": []}
        
        # Check main directories exist
        required_dirs = ["config"]
        for dir_name in required_dirs:
            if not (install_dir / dir_name).exists():
                result["issues"].append(f"Missing directory: {dir_name}")
        
        # Check components
        for component in manifest.components:
            component_path = install_dir / component.value
            if not component_path.exists():
                result["issues"].append(f"Missing component: {component.value}")
        
        # Check config file
        config_file = install_dir / "config" / "mayskull.json"
        if not config_file.exists():
            result["issues"].append("Missing configuration file")
        
        if result["issues"]:
            result["success"] = False
            result["message"] = f"Verification failed: {len(result['issues'])} issues found"
        
        return result
    
    # ========================================================================
    # ROLLBACK
    # ========================================================================
    
    def _create_snapshot(self, install_path: str) -> Optional[str]:
        """Create snapshot for rollback"""
        install_dir = Path(install_path)
        
        if not install_dir.exists():
            return None
        
        snapshot_dir = self.temp_dir / "snapshots"
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        
        snapshot_path = snapshot_dir / f"snapshot_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
        
        shutil.copytree(install_dir, snapshot_path)
        
        return str(snapshot_path)
    
    def _rollback(self, record: InstallationRecord) -> bool:
        """Rollback installation to snapshot"""
        if not record.rollback_snapshot:
            return False
        
        snapshot_path = Path(record.rollback_snapshot)
        if not snapshot_path.exists():
            return False
        
        install_dir = Path(record.install_path)
        
        try:
            # Remove failed installation
            if install_dir.exists():
                shutil.rmtree(install_dir)
            
            # Restore snapshot
            shutil.copytree(snapshot_path, install_dir)
            
            return True
        except Exception:
            return False
    
    def rollback_installation(self, installation_id: UUID) -> bool:
        """Manually rollback an installation"""
        record = self._completed_installations.get(installation_id)
        if not record:
            return False
        
        return self._rollback(record)
    
    # ========================================================================
    # UNINSTALL
    # ========================================================================
    
    def uninstall(
        self,
        installation_id: UUID,
        remove_data: bool = False,
        remove_config: bool = False
    ) -> bool:
        """Uninstall MaySkull distribution"""
        record = self._completed_installations.get(installation_id)
        if not record:
            return False
        
        install_dir = Path(record.install_path)
        
        if not install_dir.exists():
            return False
        
        try:
            if remove_data and remove_config:
                # Complete removal
                shutil.rmtree(install_dir)
            else:
                # Selective removal
                for item in install_dir.iterdir():
                    if item.name == "data" and not remove_data:
                        continue
                    if item.name == "config" and not remove_config:
                        continue
                    
                    if item.is_dir():
                        shutil.rmtree(item)
                    else:
                        item.unlink()
            
            # Remove from completed installations
            self._completed_installations.pop(installation_id, None)
            
            return True
            
        except Exception:
            return False
    
    # ========================================================================
    # UTILITIES
    # ========================================================================
    
    def _calculate_checksum(self, file_path: Path) -> str:
        """Calculate SHA256 checksum"""
        sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def add_pre_install_hook(self, hook: Callable) -> None:
        """Add pre-install hook"""
        self._pre_install_hooks.append(hook)
    
    def add_post_install_hook(self, hook: Callable) -> None:
        """Add post-install hook"""
        self._post_install_hooks.append(hook)
    
    def add_component_hook(self, component: ComponentCategory, hook: Callable) -> None:
        """Add component-specific installation hook"""
        if component not in self._component_hooks:
            self._component_hooks[component] = []
        self._component_hooks[component].append(hook)
    
    def _run_hooks(self, hooks: List[Callable], *args) -> None:
        """Run hooks"""
        for hook in hooks:
            try:
                hook(*args)
            except Exception:
                pass
    
    def get_installation(self, installation_id: UUID) -> Optional[InstallationRecord]:
        """Get installation record"""
        return (
            self._active_installations.get(installation_id) or
            self._completed_installations.get(installation_id)
        )
    
    def list_installations(self) -> List[InstallationRecord]:
        """List all installations"""
        return list(self._completed_installations.values())
    
    def get_active_installations(self) -> List[InstallationRecord]:
        """Get active installations"""
        return list(self._active_installations.values())
    
    def cleanup_temp(self) -> int:
        """Cleanup temp directory, returns bytes freed"""
        if not self.temp_dir.exists():
            return 0
        
        total_size = sum(
            f.stat().st_size for f in self.temp_dir.rglob("*") if f.is_file()
        )
        
        shutil.rmtree(self.temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        return total_size
