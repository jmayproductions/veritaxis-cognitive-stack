"""
Capability Registry

Centralized capability and feature flag management.
Tracks system capabilities, feature flags, runtime configuration, and dependency requirements.

Key Features:
- Capability definitions with versioning
- Feature flag management
- Dependency tracking
- Runtime capability detection
- Performance characteristics
"""

from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
import yaml
from threading import RLock

from .base import Registry, RegistryEntry


class CapabilityStatus(Enum):
    """Status of a capability."""
    ENABLED = "enabled"
    DISABLED = "disabled"
    EXPERIMENTAL = "experimental"
    DEPRECATED = "deprecated"
    PLANNED = "planned"


class CapabilityType(Enum):
    """Types of capabilities."""
    CORE = "core"  # Core system capabilities
    ADAPTER = "adapter"  # Adapter capabilities (model providers, etc.)
    FEATURE = "feature"  # Feature flags
    INTEGRATION = "integration"  # Third-party integrations
    REASONING = "reasoning"  # Reasoning strategies
    OPTIMIZATION = "optimization"  # Performance optimizations
    SAFETY = "safety"  # Safety features
    OBSERVABILITY = "observability"  # Monitoring and logging


class PerformanceLevel(Enum):
    """Performance characteristics."""
    FAST = "fast"  # <100ms
    MODERATE = "moderate"  # 100ms-1s
    SLOW = "slow"  # 1s-10s
    VERY_SLOW = "very_slow"  # >10s


@dataclass
class DependencySpec:
    """Specification for a capability dependency."""
    capability_id: str
    min_version: Optional[str] = None
    required: bool = True
    fallback: Optional[str] = None  # Fallback capability if not available
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DependencySpec":
        """Create from dictionary."""
        if isinstance(data, str):
            # Simple string dependency
            return cls(capability_id=data)
        return cls(
            capability_id=data["capability_id"],
            min_version=data.get("min_version"),
            required=data.get("required", True),
            fallback=data.get("fallback")
        )


@dataclass
class PerformanceCharacteristics:
    """Performance characteristics of a capability."""
    level: PerformanceLevel
    avg_latency_ms: Optional[float] = None
    memory_usage_mb: Optional[float] = None
    cpu_intensive: bool = False
    io_intensive: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "PerformanceCharacteristics":
        """Create from dictionary."""
        level = data["level"]
        if isinstance(level, str):
            level = PerformanceLevel(level)
        
        return cls(
            level=level,
            avg_latency_ms=data.get("avg_latency_ms"),
            memory_usage_mb=data.get("memory_usage_mb"),
            cpu_intensive=data.get("cpu_intensive", False),
            io_intensive=data.get("io_intensive", False)
        )


@dataclass
class CapabilityInfo:
    """Information about a system capability."""
    capability_id: str
    type: CapabilityType
    name: str
    description: str
    status: CapabilityStatus = CapabilityStatus.ENABLED
    version: str = "1.0.0"
    dependencies: List[DependencySpec] = field(default_factory=list)
    performance: Optional[PerformanceCharacteristics] = None
    config: Dict[str, Any] = field(default_factory=dict)
    tags: Set[str] = field(default_factory=set)
    detector: Optional[Callable[[], bool]] = None  # Runtime detection function
    enabled_by_default: bool = True
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CapabilityInfo":
        """Create CapabilityInfo from dictionary."""
        # Parse type
        cap_type = data["type"]
        if isinstance(cap_type, str):
            cap_type = CapabilityType(cap_type)
        
        # Parse status
        status = data.get("status", "enabled")
        if isinstance(status, str):
            status = CapabilityStatus(status)
        
        # Parse dependencies
        dependencies = []
        for dep_data in data.get("dependencies", []):
            dependencies.append(DependencySpec.from_dict(dep_data))
        
        # Parse performance
        performance = None
        if "performance" in data:
            performance = PerformanceCharacteristics.from_dict(data["performance"])
        
        return cls(
            capability_id=data["capability_id"],
            type=cap_type,
            name=data["name"],
            description=data["description"],
            status=status,
            version=data.get("version", "1.0.0"),
            dependencies=dependencies,
            performance=performance,
            config=data.get("config", {}),
            tags=set(data.get("tags", [])),
            enabled_by_default=data.get("enabled_by_default", True)
        )
    
    def is_available(self, registry: 'CapabilityRegistry') -> bool:
        """
        Check if capability is available.
        
        Considers:
        - Status (must not be PLANNED)
        - Dependencies (all required deps must be available)
        - Runtime detector (if provided)
        """
        # Check status
        if self.status == CapabilityStatus.PLANNED:
            return False
        
        # Check dependencies
        for dep in self.dependencies:
            if not dep.required:
                continue
            
            try:
                dep_cap = registry.get_capability(dep.capability_id)
                if not dep_cap.is_available(registry):
                    # Check for fallback
                    if dep.fallback:
                        fallback_cap = registry.get_capability(dep.fallback)
                        if fallback_cap.is_available(registry):
                            continue
                    return False
            except Exception:
                return False
        
        # Check runtime detector
        if self.detector is not None:
            try:
                return self.detector()
            except Exception:
                return False
        
        return True
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """Get a configuration value."""
        return self.config.get(key, default)


class CapabilityRegistry:
    """
    Registry for managing system capabilities and feature flags.
    
    Features:
    - Capability definitions with versioning
    - Dependency tracking and resolution
    - Runtime capability detection
    - Feature flag management
    - Performance characteristics
    
    Example:
        >>> registry = CapabilityRegistry()
        >>> registry.load_from_yaml("capability_registry.yaml")
        >>> 
        >>> # Check if capability is available
        >>> if registry.is_capability_available("semantic_cache"):
        >>>     cache = registry.get_capability("semantic_cache")
        >>>     threshold = cache.get_config_value("similarity_threshold", 0.95)
        >>> 
        >>> # Get all enabled features
        >>> features = registry.find_by_status(CapabilityStatus.ENABLED)
    """
    
    def __init__(self):
        """Initialize the capability registry."""
        self._registry: Registry[CapabilityInfo] = Registry[CapabilityInfo](name="capabilities")
        self._lock = RLock()
        self._runtime_overrides: Dict[str, bool] = {}  # Runtime enable/disable
    
    def register_capability(
        self,
        capability_id: str,
        type: CapabilityType,
        name: str,
        description: str,
        status: CapabilityStatus = CapabilityStatus.ENABLED,
        version: str = "1.0.0",
        dependencies: Optional[List[DependencySpec]] = None,
        performance: Optional[PerformanceCharacteristics] = None,
        config: Optional[Dict[str, Any]] = None,
        tags: Optional[Set[str]] = None,
        detector: Optional[Callable[[], bool]] = None,
        enabled_by_default: bool = True,
        overwrite: bool = False
    ) -> CapabilityInfo:
        """
        Register a new capability.
        
        Args:
            capability_id: Unique identifier
            type: Capability type
            name: Human-readable name
            description: Capability description
            status: Current status
            version: Semantic version
            dependencies: Required dependencies
            performance: Performance characteristics
            config: Configuration dictionary
            tags: Optional tags
            detector: Runtime detection function
            enabled_by_default: Whether enabled by default
            overwrite: Whether to overwrite existing
            
        Returns:
            Created CapabilityInfo
        """
        with self._lock:
            capability_info = CapabilityInfo(
                capability_id=capability_id,
                type=type,
                name=name,
                description=description,
                status=status,
                version=version,
                dependencies=dependencies or [],
                performance=performance,
                config=config or {},
                tags=tags or set(),
                detector=detector,
                enabled_by_default=enabled_by_default
            )
            
            self._registry.register(
                key=capability_id,
                value=capability_info,
                metadata={"type": type.value, "status": status.value},
                overwrite=overwrite,
                tags=list(tags) if tags else []
            )
            
            return capability_info
    
    def get_capability(self, capability_id: str) -> CapabilityInfo:
        """Get capability by ID."""
        return self._registry.require(capability_id)
    
    def list_capabilities(
        self,
        type: Optional[CapabilityType] = None,
        status: Optional[CapabilityStatus] = None,
        tags: Optional[List[str]] = None
    ) -> List[str]:
        """
        List capability IDs, optionally filtered.
        
        Args:
            type: Filter by type
            status: Filter by status
            tags: Filter by tags
            
        Returns:
            List of capability IDs
        """
        if type is None and status is None and tags is None:
            return self._registry.list()
        
        # Filter
        results = []
        for cap_id in self._registry.list():
            cap = self._registry.get(cap_id)
            if cap is None:
                continue
            
            # Type filter
            if type is not None and cap.type != type:
                continue
            
            # Status filter
            if status is not None and cap.status != status:
                continue
            
            # Tags filter
            if tags is not None and not any(tag in cap.tags for tag in tags):
                continue
            
            results.append(cap_id)
        
        return results
    
    def find_by_type(self, type: CapabilityType) -> List[CapabilityInfo]:
        """Find all capabilities of a specific type."""
        cap_ids = self.list_capabilities(type=type)
        return [self._registry.require(cid) for cid in cap_ids]
    
    def find_by_status(self, status: CapabilityStatus) -> List[CapabilityInfo]:
        """Find all capabilities with a specific status."""
        cap_ids = self.list_capabilities(status=status)
        return [self._registry.require(cid) for cid in cap_ids]
    
    def find_by_tag(self, tag: str) -> List[CapabilityInfo]:
        """Find all capabilities with a specific tag."""
        cap_ids = self.list_capabilities(tags=[tag])
        return [self._registry.require(cid) for cid in cap_ids]
    
    def is_capability_available(self, capability_id: str) -> bool:
        """
        Check if a capability is available.
        
        Args:
            capability_id: Capability to check
            
        Returns:
            True if available, False otherwise
        """
        # Check runtime override
        if capability_id in self._runtime_overrides:
            return self._runtime_overrides[capability_id]
        
        try:
            cap = self.get_capability(capability_id)
            return cap.is_available(self)
        except Exception:
            return False
    
    def enable_capability(self, capability_id: str) -> None:
        """Enable a capability at runtime."""
        with self._lock:
            self._runtime_overrides[capability_id] = True
    
    def disable_capability(self, capability_id: str) -> None:
        """Disable a capability at runtime."""
        with self._lock:
            self._runtime_overrides[capability_id] = False
    
    def get_dependencies(self, capability_id: str, recursive: bool = False) -> List[str]:
        """
        Get dependencies for a capability.
        
        Args:
            capability_id: Capability to check
            recursive: Whether to get transitive dependencies
            
        Returns:
            List of dependency capability IDs
        """
        cap = self.get_capability(capability_id)
        deps = [dep.capability_id for dep in cap.dependencies]
        
        if recursive:
            all_deps = set(deps)
            for dep_id in deps:
                try:
                    transitive = self.get_dependencies(dep_id, recursive=True)
                    all_deps.update(transitive)
                except Exception:
                    pass
            return list(all_deps)
        
        return deps
    
    def get_dependents(self, capability_id: str) -> List[str]:
        """
        Get capabilities that depend on this one.
        
        Args:
            capability_id: Capability to check
            
        Returns:
            List of dependent capability IDs
        """
        dependents = []
        for cap_id in self._registry.list():
            cap = self._registry.get(cap_id)
            if cap is None:
                continue
            
            dep_ids = [dep.capability_id for dep in cap.dependencies]
            if capability_id in dep_ids:
                dependents.append(cap_id)
        
        return dependents
    
    def get_config(self, capability_id: str, key: str, default: Any = None) -> Any:
        """
        Get configuration value for a capability.
        
        Args:
            capability_id: Capability ID
            key: Config key
            default: Default value if not found
            
        Returns:
            Configuration value
        """
        cap = self.get_capability(capability_id)
        return cap.get_config_value(key, default)
    
    def set_config(self, capability_id: str, key: str, value: Any) -> None:
        """
        Set configuration value for a capability.
        
        Args:
            capability_id: Capability ID
            key: Config key
            value: Value to set
        """
        with self._lock:
            cap = self.get_capability(capability_id)
            cap.config[key] = value
    
    def load_from_yaml(self, yaml_path: str) -> None:
        """
        Load capabilities from YAML configuration.
        
        Expected format:
        ```yaml
        capabilities:
          - capability_id: semantic_cache
            type: optimization
            name: Semantic Cache
            description: Cache similar queries
            status: enabled
            version: "1.0.0"
            performance:
              level: fast
              avg_latency_ms: 50
            config:
              similarity_threshold: 0.95
            tags: ["caching", "optimization"]
        ```
        """
        path = Path(yaml_path)
        if not path.exists():
            # Try relative to this file
            path = Path(__file__).parent / yaml_path
            if not path.exists():
                raise FileNotFoundError(f"YAML file not found: {yaml_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        # Load capabilities
        for cap_data in data.get("capabilities", []):
            cap_info = CapabilityInfo.from_dict(cap_data)
            self._registry.register(
                key=cap_info.capability_id,
                value=cap_info,
                metadata={"type": cap_info.type.value, "status": cap_info.status.value},
                tags=list(cap_info.tags)
            )
    
    def export_to_dict(self) -> Dict[str, Any]:
        """Export all capabilities to dictionary format."""
        capabilities = []
        for cap_id in self._registry.list():
            cap = self._registry.require(cap_id)
            
            cap_dict = {
                "capability_id": cap.capability_id,
                "type": cap.type.value,
                "name": cap.name,
                "description": cap.description,
                "status": cap.status.value,
                "version": cap.version,
                "enabled_by_default": cap.enabled_by_default,
                "tags": list(cap.tags),
                "config": cap.config
            }
            
            # Add dependencies
            if cap.dependencies:
                cap_dict["dependencies"] = [
                    {
                        "capability_id": dep.capability_id,
                        "min_version": dep.min_version,
                        "required": dep.required,
                        "fallback": dep.fallback
                    }
                    for dep in cap.dependencies
                ]
            
            # Add performance
            if cap.performance:
                cap_dict["performance"] = {
                    "level": cap.performance.level.value,
                    "avg_latency_ms": cap.performance.avg_latency_ms,
                    "memory_usage_mb": cap.performance.memory_usage_mb,
                    "cpu_intensive": cap.performance.cpu_intensive,
                    "io_intensive": cap.performance.io_intensive
                }
            
            capabilities.append(cap_dict)
        
        return {"capabilities": capabilities}


# Singleton instance
_capability_registry_instance: Optional[CapabilityRegistry] = None
_instance_lock = RLock()


def get_capability_registry() -> CapabilityRegistry:
    """
    Get the singleton CapabilityRegistry instance.
    
    Returns:
        Shared CapabilityRegistry instance
    """
    global _capability_registry_instance
    
    if _capability_registry_instance is None:
        with _instance_lock:
            if _capability_registry_instance is None:
                _capability_registry_instance = CapabilityRegistry()
                
                # Try to load default YAML
                yaml_path = Path(__file__).parent / "capability_registry.yaml"
                if yaml_path.exists():
                    _capability_registry_instance.load_from_yaml(str(yaml_path))
    
    return _capability_registry_instance


def reset_capability_registry() -> None:
    """Reset the singleton instance (useful for testing)."""
    global _capability_registry_instance
    with _instance_lock:
        _capability_registry_instance = None
