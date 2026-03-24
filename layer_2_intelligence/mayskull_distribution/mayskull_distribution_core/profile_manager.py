"""
MaySkull Profile Manager v1.0.0

Deployment profile management for MaySkull distributions.
Handles profile creation, validation, and deployment configuration.
"""

import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from uuid import UUID, uuid4

from .schemas import (
    DeploymentProfile, ProfileType, DeploymentTarget, DistroType,
    ComponentCategory
)


class ProfileManager:
    """
    MaySkull Profile Manager
    
    Manages deployment profiles for different environments and use cases.
    Provides profile templates, validation, and customization.
    """
    
    def __init__(self, profiles_dir: Optional[str] = None):
        self.profiles_dir = Path(profiles_dir) if profiles_dir else None
        self._lock = threading.RLock()
        
        # Profile storage
        self._profiles: Dict[UUID, DeploymentProfile] = {}
        self._profiles_by_name: Dict[str, UUID] = {}
        self._profiles_by_type: Dict[ProfileType, List[UUID]] = {pt: [] for pt in ProfileType}
        
        # Initialize built-in profiles
        self._init_builtin_profiles()
    
    # ========================================================================
    # PROFILE MANAGEMENT
    # ========================================================================
    
    def create_profile(
        self,
        name: str,
        profile_type: ProfileType = ProfileType.STANDARD,
        target: DeploymentTarget = DeploymentTarget.CONTAINER,
        distro_type: DistroType = DistroType.SOVEREIGN,
        description: str = "",
        cpu_cores: int = 2,
        memory_gb: float = 4.0,
        storage_gb: float = 20.0,
        gpu_count: int = 0,
        environment: Optional[Dict[str, str]] = None,
        volumes: Optional[Dict[str, str]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> DeploymentProfile:
        """Create a new deployment profile"""
        with self._lock:
            profile = DeploymentProfile(
                profile_id=uuid4(),
                name=name,
                profile_type=profile_type,
                description=description or f"MaySkull {profile_type.value} profile",
                target=target,
                distro_type=distro_type,
                cpu_cores=cpu_cores,
                memory_gb=memory_gb,
                storage_gb=storage_gb,
                gpu_count=gpu_count,
                environment=environment or self._default_environment(distro_type),
                volumes=volumes or {},
                created_at=datetime.utcnow(),
                metadata=metadata or {}
            )
            
            # Apply profile type defaults
            self._apply_profile_defaults(profile)
            
            # Register profile
            self._profiles[profile.profile_id] = profile
            self._profiles_by_name[name.lower()] = profile.profile_id
            self._profiles_by_type[profile_type].append(profile.profile_id)
            
            return profile
    
    def get_profile(self, profile_id: UUID) -> Optional[DeploymentProfile]:
        """Get profile by ID"""
        with self._lock:
            return self._profiles.get(profile_id)
    
    def get_profile_by_name(self, name: str) -> Optional[DeploymentProfile]:
        """Get profile by name"""
        with self._lock:
            profile_id = self._profiles_by_name.get(name.lower())
            return self._profiles.get(profile_id) if profile_id else None
    
    def list_profiles(
        self,
        profile_type: Optional[ProfileType] = None,
        target: Optional[DeploymentTarget] = None
    ) -> List[DeploymentProfile]:
        """List profiles with optional filtering"""
        with self._lock:
            profiles = list(self._profiles.values())
            
            if profile_type:
                profiles = [p for p in profiles if p.profile_type == profile_type]
            
            if target:
                profiles = [p for p in profiles if p.target == target]
            
            return profiles
    
    def update_profile(
        self,
        profile_id: UUID,
        updates: Dict[str, Any]
    ) -> Optional[DeploymentProfile]:
        """Update profile"""
        with self._lock:
            profile = self._profiles.get(profile_id)
            if not profile:
                return None
            
            for key, value in updates.items():
                if hasattr(profile, key):
                    setattr(profile, key, value)
            
            return profile
    
    def delete_profile(self, profile_id: UUID) -> bool:
        """Delete profile"""
        with self._lock:
            profile = self._profiles.pop(profile_id, None)
            if not profile:
                return False
            
            self._profiles_by_name.pop(profile.name.lower(), None)
            if profile_id in self._profiles_by_type[profile.profile_type]:
                self._profiles_by_type[profile.profile_type].remove(profile_id)
            
            return True
    
    def clone_profile(
        self,
        profile_id: UUID,
        new_name: str
    ) -> Optional[DeploymentProfile]:
        """Clone an existing profile"""
        with self._lock:
            source = self._profiles.get(profile_id)
            if not source:
                return None
            
            return self.create_profile(
                name=new_name,
                profile_type=source.profile_type,
                target=source.target,
                distro_type=source.distro_type,
                description=f"Clone of {source.name}",
                cpu_cores=source.cpu_cores,
                memory_gb=source.memory_gb,
                storage_gb=source.storage_gb,
                gpu_count=source.gpu_count,
                environment=dict(source.environment),
                volumes=dict(source.volumes),
                metadata=dict(source.metadata)
            )
    
    # ========================================================================
    # PROFILE VALIDATION
    # ========================================================================
    
    def validate_profile(self, profile: DeploymentProfile) -> Dict[str, Any]:
        """Validate deployment profile"""
        result = {"valid": True, "errors": [], "warnings": []}
        
        # Validate resources
        if profile.cpu_cores < 1:
            result["errors"].append("CPU cores must be at least 1")
        
        if profile.memory_gb < 0.5:
            result["errors"].append("Memory must be at least 0.5 GB")
        
        if profile.storage_gb < 1.0:
            result["errors"].append("Storage must be at least 1 GB")
        
        # Validate for target
        target_requirements = self._get_target_requirements(profile.target)
        
        if profile.cpu_cores < target_requirements.get("min_cpu", 1):
            result["warnings"].append(
                f"CPU cores below recommended for {profile.target.value}"
            )
        
        if profile.memory_gb < target_requirements.get("min_memory", 1):
            result["warnings"].append(
                f"Memory below recommended for {profile.target.value}"
            )
        
        # Validate for distro type
        distro_requirements = self._get_distro_requirements(profile.distro_type)
        
        if profile.memory_gb < distro_requirements.get("min_memory", 2):
            result["warnings"].append(
                f"Memory may be insufficient for {profile.distro_type.value} distro"
            )
        
        # Check security settings
        if profile.run_as_root:
            result["warnings"].append("Running as root is not recommended")
        
        if profile.privileged:
            result["warnings"].append("Privileged mode is a security risk")
        
        # Set validity
        result["valid"] = len(result["errors"]) == 0
        
        return result
    
    def _get_target_requirements(self, target: DeploymentTarget) -> Dict[str, Any]:
        """Get minimum requirements for target"""
        requirements = {
            DeploymentTarget.EMBEDDED_SYSTEM: {"min_cpu": 1, "min_memory": 0.5},
            DeploymentTarget.EDGE_DEVICE: {"min_cpu": 2, "min_memory": 1},
            DeploymentTarget.CONTAINER: {"min_cpu": 2, "min_memory": 2},
            DeploymentTarget.VM: {"min_cpu": 2, "min_memory": 4},
            DeploymentTarget.KUBERNETES: {"min_cpu": 2, "min_memory": 4},
            DeploymentTarget.BARE_METAL: {"min_cpu": 4, "min_memory": 8},
        }
        return requirements.get(target, {"min_cpu": 2, "min_memory": 2})
    
    def _get_distro_requirements(self, distro_type: DistroType) -> Dict[str, Any]:
        """Get minimum requirements for distro type"""
        requirements = {
            DistroType.EMBEDDED: {"min_memory": 0.5, "min_storage": 1},
            DistroType.EDGE: {"min_memory": 1, "min_storage": 5},
            DistroType.API: {"min_memory": 2, "min_storage": 10},
            DistroType.DEVELOPER: {"min_memory": 4, "min_storage": 20},
            DistroType.LOCAL: {"min_memory": 4, "min_storage": 20},
            DistroType.ENTERPRISE: {"min_memory": 8, "min_storage": 50},
            DistroType.CLOUD: {"min_memory": 4, "min_storage": 20},
            DistroType.SOVEREIGN: {"min_memory": 8, "min_storage": 50},
            DistroType.HYBRID: {"min_memory": 8, "min_storage": 50},
        }
        return requirements.get(distro_type, {"min_memory": 4, "min_storage": 20})
    
    # ========================================================================
    # PROFILE TEMPLATES
    # ========================================================================
    
    def get_template(
        self,
        profile_type: ProfileType,
        distro_type: DistroType = DistroType.SOVEREIGN
    ) -> DeploymentProfile:
        """Get profile template for type"""
        template_name = f"template_{profile_type.value}_{distro_type.value}"
        
        template = self.get_profile_by_name(template_name)
        if template:
            return template
        
        # Create new template
        return self.create_profile(
            name=template_name,
            profile_type=profile_type,
            distro_type=distro_type,
            description=f"Template for {profile_type.value} {distro_type.value}"
        )
    
    def _init_builtin_profiles(self) -> None:
        """Initialize built-in profiles"""
        # Minimal profile
        self.create_profile(
            name="minimal",
            profile_type=ProfileType.MINIMAL,
            cpu_cores=1,
            memory_gb=1.0,
            storage_gb=5.0,
            description="Minimal footprint deployment"
        )
        
        # Standard profile
        self.create_profile(
            name="standard",
            profile_type=ProfileType.STANDARD,
            cpu_cores=2,
            memory_gb=4.0,
            storage_gb=20.0,
            description="Standard deployment profile"
        )
        
        # Full profile
        self.create_profile(
            name="full",
            profile_type=ProfileType.FULL,
            cpu_cores=4,
            memory_gb=8.0,
            storage_gb=50.0,
            description="Full feature deployment"
        )
        
        # Performance profile
        self.create_profile(
            name="performance",
            profile_type=ProfileType.PERFORMANCE,
            cpu_cores=8,
            memory_gb=16.0,
            storage_gb=100.0,
            gpu_count=1,
            description="Performance-optimized deployment"
        )
        
        # Security-hardened profile
        self.create_profile(
            name="security",
            profile_type=ProfileType.SECURITY,
            cpu_cores=2,
            memory_gb=4.0,
            storage_gb=20.0,
            description="Security-hardened deployment"
        )
        
        # Development profile
        self.create_profile(
            name="development",
            profile_type=ProfileType.DEVELOPMENT,
            target=DeploymentTarget.DESKTOP,
            cpu_cores=4,
            memory_gb=8.0,
            storage_gb=50.0,
            description="Development environment"
        )
        
        # Production profile
        self.create_profile(
            name="production",
            profile_type=ProfileType.PRODUCTION,
            target=DeploymentTarget.KUBERNETES,
            cpu_cores=4,
            memory_gb=8.0,
            storage_gb=50.0,
            description="Production deployment"
        )
    
    def _apply_profile_defaults(self, profile: DeploymentProfile) -> None:
        """Apply default settings based on profile type"""
        type_defaults = {
            ProfileType.MINIMAL: {
                "read_only_root": True,
                "run_as_root": False,
                "min_replicas": 1,
                "max_replicas": 1,
                "auto_scaling": False
            },
            ProfileType.STANDARD: {
                "read_only_root": True,
                "run_as_root": False,
                "min_replicas": 1,
                "max_replicas": 5,
                "auto_scaling": True
            },
            ProfileType.FULL: {
                "read_only_root": True,
                "run_as_root": False,
                "min_replicas": 2,
                "max_replicas": 10,
                "auto_scaling": True
            },
            ProfileType.PERFORMANCE: {
                "read_only_root": False,
                "run_as_root": False,
                "min_replicas": 2,
                "max_replicas": 20,
                "auto_scaling": True
            },
            ProfileType.SECURITY: {
                "read_only_root": True,
                "run_as_root": False,
                "privileged": False,
                "capabilities_drop": ["ALL"],
                "capabilities_add": ["NET_BIND_SERVICE"],
                "security_opts": ["no-new-privileges:true"]
            },
            ProfileType.DEVELOPMENT: {
                "read_only_root": False,
                "run_as_root": False,
                "min_replicas": 1,
                "max_replicas": 1,
                "auto_scaling": False
            },
            ProfileType.PRODUCTION: {
                "read_only_root": True,
                "run_as_root": False,
                "min_replicas": 2,
                "max_replicas": 10,
                "auto_scaling": True,
                "health_check_enabled": True
            }
        }
        
        defaults = type_defaults.get(profile.profile_type, {})
        for key, value in defaults.items():
            if hasattr(profile, key):
                setattr(profile, key, value)
    
    def _default_environment(self, distro_type: DistroType) -> Dict[str, str]:
        """Get default environment variables"""
        env = {
            "MAYSKULL_DISTRO": distro_type.value,
            "MAYSKULL_LOG_LEVEL": "INFO",
            "PYTHONUNBUFFERED": "1"
        }
        
        type_env = {
            DistroType.SOVEREIGN: {
                "MAYSKULL_OFFLINE_MODE": "true",
                "MAYSKULL_EXTERNAL_CONNECTIONS": "false"
            },
            DistroType.ENTERPRISE: {
                "MAYSKULL_AUDIT_MODE": "true",
                "MAYSKULL_COMPLIANCE_MODE": "true"
            },
            DistroType.DEVELOPER: {
                "MAYSKULL_DEBUG": "true",
                "MAYSKULL_HOT_RELOAD": "true"
            }
        }
        
        env.update(type_env.get(distro_type, {}))
        return env
    
    # ========================================================================
    # PERSISTENCE
    # ========================================================================
    
    def save_profiles(self) -> bool:
        """Save profiles to disk"""
        if not self.profiles_dir:
            return False
        
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        
        for profile in self._profiles.values():
            profile_file = self.profiles_dir / f"{profile.name}.json"
            with open(profile_file, "w") as f:
                json.dump(self._profile_to_dict(profile), f, indent=2)
        
        return True
    
    def load_profiles(self) -> int:
        """Load profiles from disk, returns count loaded"""
        if not self.profiles_dir or not self.profiles_dir.exists():
            return 0
        
        count = 0
        for profile_file in self.profiles_dir.glob("*.json"):
            try:
                with open(profile_file) as f:
                    data = json.load(f)
                    self._profile_from_dict(data)
                    count += 1
            except Exception:
                pass
        
        return count
    
    def _profile_to_dict(self, profile: DeploymentProfile) -> Dict[str, Any]:
        """Convert profile to dictionary"""
        return {
            "profile_id": str(profile.profile_id),
            "name": profile.name,
            "profile_type": profile.profile_type.value,
            "description": profile.description,
            "target": profile.target.value,
            "distro_type": profile.distro_type.value,
            "cpu_cores": profile.cpu_cores,
            "memory_gb": profile.memory_gb,
            "storage_gb": profile.storage_gb,
            "gpu_count": profile.gpu_count,
            "environment": profile.environment,
            "volumes": profile.volumes,
            "network_mode": profile.network_mode,
            "exposed_ports": profile.exposed_ports,
            "read_only_root": profile.read_only_root,
            "run_as_root": profile.run_as_root,
            "privileged": profile.privileged,
            "min_replicas": profile.min_replicas,
            "max_replicas": profile.max_replicas,
            "auto_scaling": profile.auto_scaling,
            "health_check_enabled": profile.health_check_enabled,
            "created_at": profile.created_at.isoformat(),
            "metadata": profile.metadata
        }
    
    def _profile_from_dict(self, data: Dict[str, Any]) -> DeploymentProfile:
        """Create profile from dictionary"""
        profile = DeploymentProfile(
            profile_id=UUID(data.get("profile_id", str(uuid4()))),
            name=data.get("name", ""),
            profile_type=ProfileType(data.get("profile_type", "standard")),
            description=data.get("description", ""),
            target=DeploymentTarget(data.get("target", "container")),
            distro_type=DistroType(data.get("distro_type", "sovereign")),
            cpu_cores=data.get("cpu_cores", 2),
            memory_gb=data.get("memory_gb", 4.0),
            storage_gb=data.get("storage_gb", 20.0),
            gpu_count=data.get("gpu_count", 0),
            environment=data.get("environment", {}),
            volumes=data.get("volumes", {}),
            network_mode=data.get("network_mode", "bridge"),
            exposed_ports=data.get("exposed_ports", []),
            read_only_root=data.get("read_only_root", True),
            run_as_root=data.get("run_as_root", False),
            privileged=data.get("privileged", False),
            min_replicas=data.get("min_replicas", 1),
            max_replicas=data.get("max_replicas", 10),
            auto_scaling=data.get("auto_scaling", False),
            health_check_enabled=data.get("health_check_enabled", True),
            metadata=data.get("metadata", {})
        )
        
        # Register profile
        with self._lock:
            self._profiles[profile.profile_id] = profile
            self._profiles_by_name[profile.name.lower()] = profile.profile_id
            self._profiles_by_type[profile.profile_type].append(profile.profile_id)
        
        return profile
    
    # ========================================================================
    # EXPORT / IMPORT
    # ========================================================================
    
    def export_profile(self, profile_id: UUID) -> Optional[str]:
        """Export profile to JSON string"""
        profile = self._profiles.get(profile_id)
        if not profile:
            return None
        
        return json.dumps(self._profile_to_dict(profile), indent=2)
    
    def import_profile(self, json_str: str) -> Optional[DeploymentProfile]:
        """Import profile from JSON string"""
        try:
            data = json.loads(json_str)
            return self._profile_from_dict(data)
        except Exception:
            return None
