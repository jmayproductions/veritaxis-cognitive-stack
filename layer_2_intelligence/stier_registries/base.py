"""
Base Registry - Generic Runtime Registry System
================================================

Provides a thread-safe, type-safe generic registry with YAML loading support.

Features:
- Generic typing: Registry[T] for any type T
- Thread-safe operations with RLock
- YAML loading from configuration files
- Runtime registration and discovery
- Singleton pattern support
- Validation and error handling

Usage:
    from S_TIER_LLM_CORE.registries.base import Registry
    
    # Create a registry
    registry = Registry[MyType](name="my_registry")
    
    # Register items
    registry.register("key", my_item)
    
    # Retrieve items
    item = registry.get("key")
    
    # List all items
    items = registry.list()
"""

from typing import TypeVar, Generic, Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
from threading import RLock
from pathlib import Path
import yaml
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


@dataclass
class RegistryEntry(Generic[T]):
    """Entry in a registry with metadata"""
    key: str
    value: T
    metadata: Dict[str, Any] = field(default_factory=dict)
    registered_at: float = field(default_factory=lambda: __import__('time').time())
    version: str = "1.0.0"
    tags: List[str] = field(default_factory=list)


class RegistryError(Exception):
    """Base exception for registry operations"""
    pass


class DuplicateKeyError(RegistryError):
    """Raised when attempting to register a duplicate key"""
    pass


class KeyNotFoundError(RegistryError):
    """Raised when a key is not found in the registry"""
    pass


class Registry(Generic[T]):
    """
    Thread-safe generic registry for runtime registration and discovery.
    
    Type Parameters:
        T: The type of items stored in this registry
    
    Attributes:
        name: Human-readable name of this registry
        _entries: Internal storage for registry entries
        _lock: Thread-safety lock
        _validator: Optional validation function for new entries
        _factory: Optional factory function for creating items from dict/YAML
    """
    
    def __init__(
        self,
        name: str,
        validator: Optional[Callable[[str, T], bool]] = None,
        factory: Optional[Callable[[Dict[str, Any]], T]] = None
    ):
        """
        Initialize a new registry.
        
        Args:
            name: Name of this registry (for logging/debugging)
            validator: Optional function to validate entries before registration
            factory: Optional factory function to create T from dict (for YAML loading)
        """
        self.name = name
        self._entries: Dict[str, RegistryEntry[T]] = {}
        self._lock = RLock()
        self._validator = validator
        self._factory = factory
        logger.info(f"Registry '{name}' initialized")
    
    def register(
        self,
        key: str,
        value: T,
        metadata: Optional[Dict[str, Any]] = None,
        overwrite: bool = False,
        tags: Optional[List[str]] = None
    ) -> None:
        """
        Register an item in the registry.
        
        Args:
            key: Unique identifier for this item
            value: The item to register
            metadata: Optional metadata dictionary
            overwrite: If True, allows overwriting existing keys
            tags: Optional list of tags for categorization
        
        Raises:
            DuplicateKeyError: If key exists and overwrite=False
            RegistryError: If validation fails
        """
        with self._lock:
            # Check for duplicates
            if key in self._entries and not overwrite:
                raise DuplicateKeyError(
                    f"Key '{key}' already exists in registry '{self.name}'. "
                    f"Use overwrite=True to replace."
                )
            
            # Validate if validator provided
            if self._validator and not self._validator(key, value):
                raise RegistryError(
                    f"Validation failed for key '{key}' in registry '{self.name}'"
                )
            
            # Create entry
            entry = RegistryEntry(
                key=key,
                value=value,
                metadata=metadata or {},
                tags=tags or []
            )
            
            self._entries[key] = entry
            action = "Updated" if key in self._entries else "Registered"
            logger.info(f"{action} '{key}' in registry '{self.name}'")
    
    def get(self, key: str, default: Optional[T] = None) -> Optional[T]:
        """
        Retrieve an item from the registry.
        
        Args:
            key: The key to look up
            default: Default value if key not found
        
        Returns:
            The registered item, or default if not found
        """
        with self._lock:
            entry = self._entries.get(key)
            return entry.value if entry else default
    
    def get_entry(self, key: str) -> Optional[RegistryEntry[T]]:
        """
        Retrieve the full registry entry (with metadata).
        
        Args:
            key: The key to look up
        
        Returns:
            The RegistryEntry or None if not found
        """
        with self._lock:
            return self._entries.get(key)
    
    def require(self, key: str) -> T:
        """
        Retrieve an item, raising exception if not found.
        
        Args:
            key: The key to look up
        
        Returns:
            The registered item
        
        Raises:
            KeyNotFoundError: If key not found
        """
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                raise KeyNotFoundError(
                    f"Key '{key}' not found in registry '{self.name}'"
                )
            return entry.value
    
    def list(
        self,
        tags: Optional[List[str]] = None,
        filter_func: Optional[Callable[[RegistryEntry[T]], bool]] = None
    ) -> List[str]:
        """
        List all keys in the registry.
        
        Args:
            tags: Optional list of tags to filter by (AND logic)
            filter_func: Optional custom filter function
        
        Returns:
            List of keys matching the filters
        """
        with self._lock:
            keys = []
            for key, entry in self._entries.items():
                # Tag filtering
                if tags and not all(tag in entry.tags for tag in tags):
                    continue
                
                # Custom filtering
                if filter_func and not filter_func(entry):
                    continue
                
                keys.append(key)
            
            return sorted(keys)
    
    def items(self) -> List[tuple[str, T]]:
        """
        Get all (key, value) pairs.
        
        Returns:
            List of (key, value) tuples
        """
        with self._lock:
            return [(key, entry.value) for key, entry in self._entries.items()]
    
    def entries(self) -> List[RegistryEntry[T]]:
        """
        Get all registry entries with full metadata.
        
        Returns:
            List of RegistryEntry objects
        """
        with self._lock:
            return list(self._entries.values())
    
    def discover(
        self,
        pattern: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> List[T]:
        """
        Discover items matching criteria.
        
        Args:
            pattern: Optional glob-style pattern for key matching
            tags: Optional list of tags to filter by
        
        Returns:
            List of matching items
        """
        import fnmatch
        
        with self._lock:
            items = []
            for key, entry in self._entries.items():
                # Pattern matching
                if pattern and not fnmatch.fnmatch(key, pattern):
                    continue
                
                # Tag filtering
                if tags and not all(tag in entry.tags for tag in tags):
                    continue
                
                items.append(entry.value)
            
            return items
    
    def remove(self, key: str) -> bool:
        """
        Remove an item from the registry.
        
        Args:
            key: The key to remove
        
        Returns:
            True if item was removed, False if key didn't exist
        """
        with self._lock:
            if key in self._entries:
                del self._entries[key]
                logger.info(f"Removed '{key}' from registry '{self.name}'")
                return True
            return False
    
    def clear(self) -> None:
        """Clear all entries from the registry."""
        with self._lock:
            count = len(self._entries)
            self._entries.clear()
            logger.info(f"Cleared {count} entries from registry '{self.name}'")
    
    def size(self) -> int:
        """
        Get the number of registered items.
        
        Returns:
            Number of items in the registry
        """
        with self._lock:
            return len(self._entries)
    
    def contains(self, key: str) -> bool:
        """
        Check if a key exists in the registry.
        
        Args:
            key: The key to check
        
        Returns:
            True if key exists, False otherwise
        """
        with self._lock:
            return key in self._entries
    
    def load_from_yaml(
        self,
        yaml_path: Path,
        key_field: str = "name",
        overwrite: bool = False
    ) -> int:
        """
        Load entries from a YAML file.
        
        Args:
            yaml_path: Path to YAML file
            key_field: Field in YAML dict to use as registry key
            overwrite: If True, allows overwriting existing keys
        
        Returns:
            Number of items loaded
        
        Raises:
            RegistryError: If factory is not configured
            FileNotFoundError: If YAML file doesn't exist
        """
        if not self._factory:
            raise RegistryError(
                f"Cannot load YAML into registry '{self.name}': "
                f"no factory function configured"
            )
        
        if not yaml_path.exists():
            raise FileNotFoundError(f"YAML file not found: {yaml_path}")
        
        with open(yaml_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        if not data:
            logger.warning(f"Empty YAML file: {yaml_path}")
            return 0
        
        loaded = 0
        with self._lock:
            # Handle both list and dict formats
            items = data if isinstance(data, list) else [data]
            
            for item_data in items:
                if not isinstance(item_data, dict):
                    logger.warning(f"Skipping non-dict item: {item_data}")
                    continue
                
                # Extract key
                key = item_data.get(key_field)
                if not key:
                    logger.warning(f"Item missing '{key_field}' field: {item_data}")
                    continue
                
                try:
                    # Use factory to create item
                    item = self._factory(item_data)
                    
                    # Extract metadata and tags
                    metadata = item_data.get('metadata', {})
                    tags = item_data.get('tags', [])
                    
                    # Register
                    self.register(
                        key=key,
                        value=item,
                        metadata=metadata,
                        tags=tags,
                        overwrite=overwrite
                    )
                    loaded += 1
                
                except Exception as e:
                    logger.error(f"Failed to load item '{key}': {e}")
        
        logger.info(f"Loaded {loaded} items from {yaml_path} into registry '{self.name}'")
        return loaded
    
    def export_to_dict(self) -> Dict[str, Any]:
        """
        Export registry to dictionary format.
        
        Returns:
            Dictionary representation of all entries
        """
        with self._lock:
            return {
                "registry_name": self.name,
                "entry_count": len(self._entries),
                "entries": [
                    {
                        "key": key,
                        "value": entry.value,
                        "metadata": entry.metadata,
                        "tags": entry.tags,
                        "registered_at": entry.registered_at,
                        "version": entry.version
                    }
                    for key, entry in self._entries.items()
                ]
            }
    
    def __len__(self) -> int:
        """Support len() operation"""
        return self.size()
    
    def __contains__(self, key: str) -> bool:
        """Support 'in' operator"""
        return self.contains(key)
    
    def __getitem__(self, key: str) -> T:
        """Support registry[key] syntax"""
        return self.require(key)
    
    def __repr__(self) -> str:
        return f"<Registry '{self.name}' with {self.size()} entries>"


class SingletonRegistry(Registry[T]):
    """
    Registry with singleton pattern - one instance per registry name.
    
    Usage:
        registry1 = SingletonRegistry.get_instance("models")
        registry2 = SingletonRegistry.get_instance("models")
        # registry1 is registry2 → True
    """
    
    _instances: Dict[str, 'SingletonRegistry'] = {}
    _instances_lock = RLock()
    
    @classmethod
    def get_instance(
        cls,
        name: str,
        validator: Optional[Callable[[str, T], bool]] = None,
        factory: Optional[Callable[[Dict[str, Any]], T]] = None
    ) -> 'SingletonRegistry[T]':
        """
        Get or create a singleton registry instance.
        
        Args:
            name: Registry name (used as singleton key)
            validator: Optional validator (only used on first creation)
            factory: Optional factory (only used on first creation)
        
        Returns:
            Singleton registry instance for this name
        """
        with cls._instances_lock:
            if name not in cls._instances:
                instance = cls(name=name, validator=validator, factory=factory)
                cls._instances[name] = instance
                logger.info(f"Created singleton registry instance: '{name}'")
            return cls._instances[name]
    
    @classmethod
    def clear_instances(cls) -> None:
        """Clear all singleton instances (for testing)"""
        with cls._instances_lock:
            cls._instances.clear()
