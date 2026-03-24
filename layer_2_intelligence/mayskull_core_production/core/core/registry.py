"""
mayskull.core - Core Registry
===============================

Centralized registry system for component discovery and management.

Provides:
- Type-safe component registration
- Lazy loading support
- Lifecycle management
- Dependency resolution

Design Philosophy:
- Single source of truth
- Explicit registration
- Thread-safe operations
- Clear ownership semantics
"""

from __future__ import annotations

from typing import (
    Dict,
    List,
    Any,
    Optional,
    Type,
    TypeVar,
    Generic,
    Callable,
    Set,
)
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from threading import RLock
import logging

from .protocols import Lifecycle


T = TypeVar("T")
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# REGISTRY ENTRY
# ═══════════════════════════════════════════════════════════════════════════════


class EntryStatus(Enum):
    """Status of a registry entry."""
    REGISTERED = "registered"
    INITIALIZED = "initialized"
    ACTIVE = "active"
    DISABLED = "disabled"
    DEPRECATED = "deprecated"
    FAILED = "failed"


@dataclass
class RegistryEntry(Generic[T]):
    """
    Entry in a registry.
    
    Wraps a registered component with metadata
    and lifecycle management.
    """
    
    id: str
    name: str
    type: Type[T]
    
    # Factory or instance
    factory: Optional[Callable[[], T]] = None
    instance: Optional[T] = None
    
    # Metadata
    version: str = "1.0.0"
    description: str = ""
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # Status
    status: EntryStatus = EntryStatus.REGISTERED
    
    # Dependencies
    dependencies: List[str] = field(default_factory=list)
    
    # Lifecycle
    registered_at: datetime = field(default_factory=datetime.now)
    initialized_at: Optional[datetime] = None
    
    # Access tracking
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    
    def get_instance(self) -> T:
        """
        Get the component instance.
        
        Creates the instance lazily if a factory was provided.
        """
        if self.instance is not None:
            self.access_count += 1
            self.last_accessed = datetime.now()
            return self.instance
        
        if self.factory is not None:
            self.instance = self.factory()
            self.initialized_at = datetime.now()
            self.status = EntryStatus.INITIALIZED
            self.access_count += 1
            self.last_accessed = datetime.now()
            return self.instance
        
        raise ValueError(f"No instance or factory for entry: {self.id}")
    
    def reset(self) -> None:
        """Reset the entry, clearing the instance."""
        if self.instance is not None:
            # Call shutdown if lifecycle-managed
            if isinstance(self.instance, Lifecycle):
                try:
                    self.instance.shutdown()
                except Exception as e:
                    logger.warning(f"Error shutting down {self.id}: {e}")
            
            self.instance = None
            self.status = EntryStatus.REGISTERED
            self.initialized_at = None


# ═══════════════════════════════════════════════════════════════════════════════
# GENERIC REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════


class Registry(Generic[T]):
    """
    Generic registry for component management.
    
    Features:
    - Type-safe registration and retrieval
    - Lazy instantiation via factories
    - Dependency resolution
    - Thread-safe operations
    
    Example:
        # Create a registry for providers
        providers = Registry[LLMProvider]("providers")
        
        # Register a provider
        providers.register(
            id="openai",
            name="OpenAI Provider",
            factory=lambda: OpenAIProvider(api_key=os.environ["OPENAI_API_KEY"]),
        )
        
        # Get the provider (lazily created)
        provider = providers.get("openai")
    """
    
    def __init__(self, name: str):
        self.name = name
        self._entries: Dict[str, RegistryEntry[T]] = {}
        self._aliases: Dict[str, str] = {}  # alias -> id
        self._lock = RLock()
    
    def register(
        self,
        id: str,
        name: str,
        type: Type[T] = object,  # type: ignore
        factory: Optional[Callable[[], T]] = None,
        instance: Optional[T] = None,
        version: str = "1.0.0",
        description: str = "",
        tags: Optional[List[str]] = None,
        dependencies: Optional[List[str]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        aliases: Optional[List[str]] = None,
    ) -> RegistryEntry[T]:
        """
        Register a component.
        
        Either factory or instance must be provided.
        Factory enables lazy instantiation.
        """
        if factory is None and instance is None:
            raise ValueError("Either factory or instance must be provided")
        
        with self._lock:
            if id in self._entries:
                raise ValueError(f"Entry already registered: {id}")
            
            entry = RegistryEntry(
                id=id,
                name=name,
                type=type,
                factory=factory,
                instance=instance,
                version=version,
                description=description,
                tags=tags or [],
                dependencies=dependencies or [],
                metadata=metadata or {},
            )
            
            self._entries[id] = entry
            
            # Register aliases
            if aliases:
                for alias in aliases:
                    self._aliases[alias] = id
            
            logger.debug(f"Registered {self.name}/{id}: {name}")
            return entry
    
    def get(self, id: str) -> Optional[T]:
        """
        Get a component instance by ID.
        
        Returns None if not found.
        """
        entry = self.get_entry(id)
        if entry is None:
            return None
        return entry.get_instance()
    
    def get_or_raise(self, id: str) -> T:
        """
        Get a component instance by ID.
        
        Raises KeyError if not found.
        """
        result = self.get(id)
        if result is None:
            raise KeyError(f"Entry not found: {id}")
        return result
    
    def get_entry(self, id: str) -> Optional[RegistryEntry[T]]:
        """Get the registry entry by ID."""
        with self._lock:
            # Check direct ID first
            if id in self._entries:
                return self._entries[id]
            
            # Check aliases
            if id in self._aliases:
                return self._entries[self._aliases[id]]
            
            return None
    
    def contains(self, id: str) -> bool:
        """Check if an entry exists."""
        with self._lock:
            return id in self._entries or id in self._aliases
    
    def unregister(self, id: str) -> bool:
        """
        Unregister a component.
        
        Returns True if found and removed.
        """
        with self._lock:
            if id not in self._entries:
                return False
            
            entry = self._entries[id]
            entry.reset()
            
            del self._entries[id]
            
            # Remove aliases
            self._aliases = {
                alias: target
                for alias, target in self._aliases.items()
                if target != id
            }
            
            logger.debug(f"Unregistered {self.name}/{id}")
            return True
    
    def list_all(self) -> List[RegistryEntry[T]]:
        """List all registered entries."""
        with self._lock:
            return list(self._entries.values())
    
    def list_ids(self) -> List[str]:
        """List all registered IDs."""
        with self._lock:
            return list(self._entries.keys())
    
    def find_by_tag(self, tag: str) -> List[RegistryEntry[T]]:
        """Find entries with a specific tag."""
        with self._lock:
            return [
                entry for entry in self._entries.values()
                if tag in entry.tags
            ]
    
    def find_by_type(self, type: Type) -> List[RegistryEntry[T]]:
        """Find entries of a specific type."""
        with self._lock:
            return [
                entry for entry in self._entries.values()
                if issubclass(entry.type, type)
            ]
    
    def clear(self) -> None:
        """Clear all entries."""
        with self._lock:
            for entry in self._entries.values():
                entry.reset()
            self._entries.clear()
            self._aliases.clear()
    
    def __len__(self) -> int:
        return len(self._entries)
    
    def __contains__(self, id: str) -> bool:
        return self.contains(id)
    
    def __iter__(self):
        return iter(self._entries.values())


# ═══════════════════════════════════════════════════════════════════════════════
# CAPABILITY REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════


class CapabilityLevel(Enum):
    """Capability importance level."""
    REQUIRED = "required"
    RECOMMENDED = "recommended"
    OPTIONAL = "optional"


@dataclass
class Capability:
    """
    Definition of a framework capability.
    
    Represents an optional feature that may require
    additional dependencies.
    """
    
    name: str
    packages: List[str]
    level: CapabilityLevel
    description: str
    install_command: str
    test_import: Optional[str] = None
    
    _available: Optional[bool] = None
    
    def is_available(self) -> bool:
        """Check if the capability is available."""
        if self._available is not None:
            return self._available
        
        if self.test_import:
            try:
                __import__(self.test_import)
                self._available = True
            except ImportError:
                self._available = False
        else:
            self._available = True
        
        return self._available


class CapabilityRegistry:
    """
    Registry for optional capabilities.
    
    Provides explicit dependency management with clear
    installation instructions when capabilities are missing.
    """
    
    _instance: Optional["CapabilityRegistry"] = None
    
    def __init__(self):
        self._capabilities: Dict[str, Capability] = {}
    
    @classmethod
    def get_instance(cls) -> "CapabilityRegistry":
        """Get singleton instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def register(self, capability: Capability) -> None:
        """Register a capability."""
        self._capabilities[capability.name] = capability
    
    def has(self, name: str) -> bool:
        """Check if a capability is available."""
        cap = self._capabilities.get(name)
        if cap is None:
            return False
        return cap.is_available()
    
    def require(self, name: str) -> None:
        """
        Require a capability.
        
        Raises MissingCapabilityError if not available.
        """
        from .exceptions import MissingCapabilityError
        
        cap = self._capabilities.get(name)
        if cap is None:
            raise MissingCapabilityError(
                capability=name,
                install_command=None,
            )
        
        if not cap.is_available():
            raise MissingCapabilityError(
                capability=name,
                install_command=cap.install_command,
            )
    
    def get_missing(self) -> List[Capability]:
        """Get list of missing capabilities."""
        return [
            cap for cap in self._capabilities.values()
            if not cap.is_available()
        ]
    
    def get_available(self) -> List[Capability]:
        """Get list of available capabilities."""
        return [
            cap for cap in self._capabilities.values()
            if cap.is_available()
        ]


# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL REGISTRIES
# ═══════════════════════════════════════════════════════════════════════════════


# These are initialized by the framework on startup
_registries: Dict[str, Registry] = {}


def get_registry(name: str) -> Optional[Registry]:
    """Get a global registry by name."""
    return _registries.get(name)


def register_global_registry(name: str, registry: Registry) -> None:
    """Register a global registry."""
    _registries[name] = registry


def list_global_registries() -> List[str]:
    """List all global registry names."""
    return list(_registries.keys())
