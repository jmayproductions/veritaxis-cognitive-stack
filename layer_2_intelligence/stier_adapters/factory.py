"""
Adapter Factory
===============

Unified factory for creating and managing adapters.

Features:
- Auto-discovery of available adapters
- Lazy instantiation with configuration
- Adapter registration and lookup
- Availability checking
- Configuration management

Usage:
    from S_TIER_LLM_CORE.adapters.factory import AdapterFactory
    
    factory = AdapterFactory()
    
    # Get adapter by name
    causal = factory.get_adapter('causal')
    
    # Get adapter with config
    cache = factory.get_adapter('semantic_cache', config={
        'similarity_threshold': 0.9,
        'max_cache_size': 1000
    })
    
    # Check availability
    if factory.is_available('game_theory'):
        game_theory = factory.get_adapter('game_theory')
    
    # List all available adapters
    available = factory.list_available()
    
    # Get all adapters
    all_adapters = factory.get_all_adapters()
"""

from typing import Dict, Optional, Any, List, Type, Set
from pathlib import Path
import importlib
import inspect
import logging

from .base import BaseAdapter, DependencyNotFoundError

logger = logging.getLogger(__name__)


class AdapterFactory:
    """
    Factory for creating and managing adapters.
    
    Features:
    - Auto-discovery of adapter classes
    - Lazy instantiation
    - Configuration management
    - Singleton adapter instances
    - Availability checking
    """
    
    # Adapter name mappings (user-friendly name -> class name)
    ADAPTER_REGISTRY: Dict[str, str] = {
        'causal': 'CausalReasonerAdapter',
        'causal_reasoning': 'CausalReasonerAdapter',
        'bayesian': 'BayesianAdapter',
        'bayesian_confidence': 'BayesianAdapter',
        'game_theory': 'GameTheoryAdapter',
        'strategic': 'GameTheoryAdapter',
        'multi_agent': 'MultiAgentAdapter',
        'multi_agent_orchestration': 'MultiAgentAdapter',
        'meta_learning': 'MetaLearningAdapter',
        'meta': 'MetaLearningAdapter',
        'reinforcement_learning': 'ReinforcementLearningAdapter',
        'rl': 'ReinforcementLearningAdapter',
        'neuro_symbolic': 'NeuroSymbolicAdapter',
        'neuro': 'NeuroSymbolicAdapter',
        'advanced_rag': 'AdvancedRAGAdapter',
        'rag': 'AdvancedRAGAdapter',
        'semantic_cache': 'SemanticCacheAdapter',
        'cache': 'SemanticCacheAdapter',
        'knowledge': 'KnowledgeAdapter',
        'knowledge_graph': 'KnowledgeAdapter',
        'conversation_memory': 'ConversationMemoryAdapter',
        'conversation': 'ConversationMemoryAdapter',
        'memory': 'ConversationMemoryAdapter',
    }
    
    def __init__(self, auto_discover: bool = True):
        """
        Initialize adapter factory.
        
        Args:
            auto_discover: Automatically discover adapters on initialization
        """
        self._adapters: Dict[str, BaseAdapter] = {}
        self._adapter_classes: Dict[str, Type[BaseAdapter]] = {}
        self._configs: Dict[str, Dict[str, Any]] = {}
        
        if auto_discover:
            self._discover_adapters()
    
    def _discover_adapters(self) -> None:
        """Discover available adapter classes by scanning adapters directory."""
        adapters_dir = Path(__file__).parent
        
        # Get all *_adapter.py files
        adapter_files = list(adapters_dir.glob('*_adapter.py'))
        
        for adapter_file in adapter_files:
            module_name = adapter_file.stem  # e.g., 'causal_adapter'
            
            try:
                # Try multiple import methods
                module = None
                
                # Method 1: Try direct import from adapters
                try:
                    module = importlib.import_module(f'adapters.{module_name}')
                except (ImportError, ModuleNotFoundError):
                    pass
                
                # Method 2: Try S_TIER_LLM_CORE path
                if not module:
                    try:
                        module = importlib.import_module(f'S_TIER_LLM_CORE.adapters.{module_name}')
                    except (ImportError, ModuleNotFoundError):
                        pass
                
                # Method 3: Try __package__ based import
                if not module:
                    try:
                        package = __package__ or 'adapters'
                        module = importlib.import_module(f'.{module_name}', package=package)
                    except (ImportError, ModuleNotFoundError, ValueError):
                        pass
                
                if module:
                    # Find adapter classes (classes that inherit from BaseAdapter)
                    for name, obj in inspect.getmembers(module, inspect.isclass):
                        if (issubclass(obj, BaseAdapter) and 
                            obj is not BaseAdapter and
                            name.endswith('Adapter')):
                            
                            self._adapter_classes[name] = obj
                            logger.debug(f"Discovered adapter: {name}")
                        
            except Exception as e:
                logger.debug(f"Could not import {module_name}: {e}")
    
    def register_adapter(
        self,
        name: str,
        adapter_class: Type[BaseAdapter],
        aliases: Optional[List[str]] = None
    ) -> None:
        """
        Register adapter class manually.
        
        Args:
            name: Class name (e.g., 'CausalReasonerAdapter')
            adapter_class: Adapter class
            aliases: Optional list of alias names
        """
        self._adapter_classes[name] = adapter_class
        
        if aliases:
            for alias in aliases:
                self.ADAPTER_REGISTRY[alias] = name
        
        logger.info(f"Registered adapter: {name}")
    
    def get_adapter(
        self,
        name: str,
        config: Optional[Dict[str, Any]] = None,
        force_new: bool = False
    ) -> Optional[BaseAdapter]:
        """
        Get adapter instance by name.
        
        Args:
            name: Adapter name (e.g., 'causal', 'CausalReasonerAdapter')
            config: Optional configuration dictionary
            force_new: Force creation of new instance (don't use singleton)
            
        Returns:
            Adapter instance or None if not available
        """
        # Resolve alias to class name
        class_name = self.ADAPTER_REGISTRY.get(name, name)
        
        # Check if already instantiated (singleton pattern)
        if not force_new and class_name in self._adapters:
            # Update config if provided
            if config:
                self._configs[class_name] = config
            return self._adapters[class_name]
        
        # Get adapter class
        adapter_class = self._adapter_classes.get(class_name)
        
        if not adapter_class:
            logger.warning(f"Adapter not found: {name} (resolved to {class_name})")
            return None
        
        # Create instance
        try:
            # Merge configs: stored config + provided config
            merged_config = self._configs.get(class_name, {}).copy()
            if config:
                merged_config.update(config)
            
            adapter = adapter_class(config=merged_config) if merged_config else adapter_class()
            
            # Store singleton instance
            if not force_new:
                self._adapters[class_name] = adapter
                if config:
                    self._configs[class_name] = merged_config
            
            return adapter
            
        except DependencyNotFoundError as e:
            logger.warning(f"Adapter {class_name} dependencies not available: {e}")
            return None
        except Exception as e:
            logger.error(f"Failed to create adapter {class_name}: {e}")
            return None
    
    def is_available(self, name: str) -> bool:
        """
        Check if adapter is available (dependencies installed).
        
        Args:
            name: Adapter name
            
        Returns:
            True if adapter is available
        """
        adapter = self.get_adapter(name)
        if not adapter:
            return False
        
        return adapter.is_available()
    
    def list_available(self) -> List[str]:
        """
        List all available adapter names.
        
        Returns:
            List of available adapter class names
        """
        available = []
        
        for class_name in self._adapter_classes.keys():
            adapter = self.get_adapter(class_name)
            if adapter and adapter.is_available():
                available.append(class_name)
        
        return available
    
    def list_all(self) -> List[str]:
        """
        List all registered adapter names (including unavailable).
        
        Returns:
            List of all adapter class names
        """
        return list(self._adapter_classes.keys())
    
    def get_all_adapters(
        self,
        config: Optional[Dict[str, Any]] = None,
        only_available: bool = True
    ) -> Dict[str, BaseAdapter]:
        """
        Get all adapter instances.
        
        Args:
            config: Optional global configuration for all adapters
            only_available: Only return available adapters
            
        Returns:
            Dictionary of adapter_name -> adapter_instance
        """
        adapters = {}
        
        for class_name in self._adapter_classes.keys():
            adapter = self.get_adapter(class_name, config=config)
            
            if adapter:
                if only_available and not adapter.is_available():
                    continue
                adapters[class_name] = adapter
        
        return adapters
    
    def clear_cache(self) -> None:
        """Clear all cached adapter instances."""
        self._adapters.clear()
        logger.info("Cleared adapter cache")
    
    def set_config(self, name: str, config: Dict[str, Any]) -> None:
        """
        Set configuration for adapter.
        
        Args:
            name: Adapter name
            config: Configuration dictionary
        """
        class_name = self.ADAPTER_REGISTRY.get(name, name)
        self._configs[class_name] = config
        
        # Update existing instance if it exists
        if class_name in self._adapters:
            # Clear and recreate with new config
            del self._adapters[class_name]
            self.get_adapter(name, config=config)
    
    def get_config(self, name: str) -> Dict[str, Any]:
        """
        Get configuration for adapter.
        
        Args:
            name: Adapter name
            
        Returns:
            Configuration dictionary
        """
        class_name = self.ADAPTER_REGISTRY.get(name, name)
        return self._configs.get(class_name, {}).copy()
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get factory statistics.
        
        Returns:
            Statistics dictionary
        """
        total_registered = len(self._adapter_classes)
        total_instantiated = len(self._adapters)
        available = len(self.list_available())
        
        return {
            'total_registered': total_registered,
            'total_instantiated': total_instantiated,
            'available': available,
            'unavailable': total_registered - available,
            'adapter_classes': list(self._adapter_classes.keys()),
            'instantiated_adapters': list(self._adapters.keys()),
            'available_adapters': self.list_available(),
        }
    
    def __repr__(self) -> str:
        """String representation."""
        stats = self.get_statistics()
        return (
            f"AdapterFactory("
            f"registered={stats['total_registered']}, "
            f"available={stats['available']}, "
            f"instantiated={stats['total_instantiated']})"
        )


# Global factory instance (singleton)
_global_factory: Optional[AdapterFactory] = None


def get_factory() -> AdapterFactory:
    """
    Get global adapter factory instance (singleton).
    
    Returns:
        Global AdapterFactory instance
    """
    global _global_factory
    
    if _global_factory is None:
        _global_factory = AdapterFactory()
    
    return _global_factory


def get_adapter(name: str, config: Optional[Dict[str, Any]] = None) -> Optional[BaseAdapter]:
    """
    Convenience function to get adapter from global factory.
    
    Args:
        name: Adapter name
        config: Optional configuration
        
    Returns:
        Adapter instance
    """
    return get_factory().get_adapter(name, config=config)


def is_available(name: str) -> bool:
    """
    Convenience function to check adapter availability.
    
    Args:
        name: Adapter name
        
    Returns:
        True if adapter is available
    """
    return get_factory().is_available(name)
