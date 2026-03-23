"""
Base Adapter Classes
====================

Provides base classes for adapters that wire external implementations
into S_TIER_LLM_CORE interfaces.

Features:
- Lazy loading: Only import when needed
- Graceful degradation: Handle missing dependencies
- Error handling: Clear error messages
- Type safety: Maintain protocol compliance

Usage:
    from S_TIER_LLM_CORE.adapters.base import BaseAdapter
    
    class MyAdapter(BaseAdapter):
        def _load_implementation(self):
            from external_lib import Implementation
            return Implementation()
"""

from typing import Any, Optional, Callable, Dict
from abc import ABC, abstractmethod
import importlib
import logging


logger = logging.getLogger(__name__)


class AdapterError(Exception):
    """Base exception for adapter errors"""
    pass


class DependencyNotFoundError(AdapterError):
    """Raised when required dependency is not available"""
    
    def __init__(self, message: str, module_name: Optional[str] = None, install_cmd: Optional[str] = None):
        """
        Initialize dependency not found error.
        
        Args:
            message: Error message
            module_name: Name of missing module
            install_cmd: Command to install dependency
        """
        self.module_name = module_name
        self.install_cmd = install_cmd
        
        if module_name and install_cmd:
            full_message = f"Cannot load {module_name}: {message}\n\nInstall with: {install_cmd}"
        else:
            full_message = message
        
        super().__init__(full_message)


class InitializationError(AdapterError):
    """Raised when adapter initialization fails"""
    
    def __init__(self, message: str, original_error: Optional[Exception] = None):
        """
        Initialize error.
        
        Args:
            message: Error message
            original_error: Original exception that caused failure
        """
        self.original_error = original_error
        
        if original_error:
            full_message = f"{message}\n\nOriginal error: {original_error}"
        else:
            full_message = message
        
        super().__init__(full_message)


class BaseAdapter(ABC):
    """
    Base class for all adapters.
    
    Provides lazy loading, error handling, and common utilities
    for adapting external implementations to S_TIER interfaces.
    
    Subclasses must implement:
    - _load_implementation(): Load the external implementation
    - _get_module_name(): Return the module to lazy-load
    
    Example:
        class CausalReasonerAdapter(BaseAdapter):
            def _load_implementation(self):
                from llm_logic.causal_reasoning import CausalReasoner
                return CausalReasoner()
            
            def _get_module_name(self) -> str:
                return "llm_logic.causal_reasoning"
    """
    
    def __init__(self, **config):
        """
        Initialize adapter.
        
        Args:
            **config: Configuration passed to implementation
        """
        self._config = config
        self._implementation: Optional[Any] = None
        self._loaded = False
        self._load_error: Optional[Exception] = None
    
    @abstractmethod
    def _load_implementation(self) -> Any:
        """
        Load the external implementation.
        
        This method should import and instantiate the external class.
        Will be called lazily on first use.
        
        Returns:
            Instance of the external implementation
        
        Raises:
            ImportError: If module cannot be imported
            Exception: If instantiation fails
        """
        pass
    
    @abstractmethod
    def _get_module_name(self) -> str:
        """
        Get the name of the module to lazy-load.
        
        Returns:
            Full module path (e.g., "llm_logic.causal_reasoning")
        """
        pass
    
    def _ensure_loaded(self) -> None:
        """
        Ensure implementation is loaded.
        
        Loads implementation on first call, then caches.
        
        Raises:
            DependencyNotFoundError: If module cannot be imported
            InitializationError: If initialization fails
        """
        if self._loaded:
            return
        
        if self._load_error:
            raise self._load_error
        
        try:
            logger.debug(f"Loading implementation for {self.__class__.__name__}")
            self._implementation = self._load_implementation()
            self._loaded = True
            logger.info(f"Successfully loaded {self.__class__.__name__}")
        except ImportError as e:
            error = DependencyNotFoundError(
                f"Cannot load {self._get_module_name()}: {e}\n"
                f"Install with: pip install -e llm_logic"
            )
            self._load_error = error
            raise error
        except Exception as e:
            error = InitializationError(
                f"Failed to initialize {self.__class__.__name__}: {e}"
            )
            self._load_error = error
            raise error
    
    def _get_implementation(self) -> Any:
        """
        Get the loaded implementation.
        
        Returns:
            The external implementation instance
        
        Raises:
            DependencyNotFoundError: If module cannot be imported
            InitializationError: If initialization fails
        """
        self._ensure_loaded()
        return self._implementation
    
    def is_available(self) -> bool:
        """
        Check if implementation is available.
        
        Returns:
            True if module can be loaded, False otherwise
        """
        if self._loaded:
            return True
        
        try:
            importlib.import_module(self._get_module_name())
            return True
        except ImportError:
            return False
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get adapter configuration.
        
        Returns:
            Configuration dict
        """
        return self._config.copy()
    
    def __repr__(self) -> str:
        status = "loaded" if self._loaded else "not loaded"
        return f"<{self.__class__.__name__} ({status})>"


class AsyncAdapterMixin:
    """
    Mixin for adapters that need async support.
    
    Provides utilities for wrapping sync methods as async.
    """
    
    async def _run_sync(self, func: Callable, *args, **kwargs) -> Any:
        """
        Run a synchronous function asynchronously.
        
        Uses asyncio.to_thread to avoid blocking.
        
        Args:
            func: Synchronous function to run
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Function result
        """
        import asyncio
        return await asyncio.to_thread(func, *args, **kwargs)


class CachingAdapterMixin:
    """
    Mixin for adapters that want to cache results.
    
    Provides simple in-memory caching utilities.
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cache: Dict[str, Any] = {}
        self._cache_enabled = kwargs.get('enable_cache', True)
    
    def _cache_key(self, *args, **kwargs) -> str:
        """
        Generate cache key from arguments.
        
        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments
        
        Returns:
            Cache key string
        """
        import hashlib
        import json
        
        key_data = {
            'args': str(args),
            'kwargs': str(sorted(kwargs.items()))
        }
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(key_str.encode()).hexdigest()
    
    def _get_cached(self, key: str) -> Optional[Any]:
        """
        Get cached value.
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None
        """
        if not self._cache_enabled:
            return None
        return self._cache.get(key)
    
    def _set_cached(self, key: str, value: Any) -> None:
        """
        Set cached value.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        if self._cache_enabled:
            self._cache[key] = value
    
    def clear_cache(self) -> None:
        """Clear all cached values"""
        self._cache.clear()
