"""
Plugin loader and discovery for S_TIER_LLM_CORE.

Handles plugin discovery from directories, loading plugin classes, and dependency resolution.
"""

import importlib
import importlib.util
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Type
import yaml
import logging

from .base import Plugin, PluginManifest
from .types import (
    PluginType,
    PluginState,
    PluginError,
    PluginLoadError,
    PluginDependencyError,
)
from .validator import PluginValidator

logger = logging.getLogger(__name__)


class PluginLoader:
    """Handles plugin discovery and loading."""
    
    def __init__(self, validator: Optional[PluginValidator] = None):
        """Initialize plugin loader.
        
        Args:
            validator: Plugin validator instance
        """
        self.validator = validator or PluginValidator()
        self._loaded_modules: Dict[str, Any] = {}
    
    def discover_plugins(self, directory: Path) -> List[PluginManifest]:
        """Discover all plugins in a directory.
        
        Args:
            directory: Path to directory containing plugins
        
        Returns:
            List of discovered plugin manifests
        """
        discovered = []
        
        if not directory.exists():
            logger.warning(f"Plugin directory does not exist: {directory}")
            return discovered
        
        if not directory.is_dir():
            logger.error(f"Not a directory: {directory}")
            return discovered
        
        logger.info(f"Scanning for plugins in: {directory}")
        
        # Look for plugin.yaml in subdirectories
        for plugin_dir in directory.iterdir():
            if not plugin_dir.is_dir():
                continue
            
            manifest_file = plugin_dir / "plugin.yaml"
            
            if not manifest_file.exists():
                # Try plugin.yml
                manifest_file = plugin_dir / "plugin.yml"
            
            if not manifest_file.exists():
                continue
            
            try:
                manifest = self.load_manifest(manifest_file)
                discovered.append(manifest)
                logger.info(
                    f"Discovered plugin: {manifest.name} v{manifest.version} "
                    f"({manifest.type.value})"
                )
            except Exception as e:
                logger.error(f"Failed to load manifest from {manifest_file}: {e}")
        
        return discovered
    
    def load_manifest(self, manifest_path: Path) -> PluginManifest:
        """Load and validate a plugin manifest.
        
        Args:
            manifest_path: Path to plugin.yaml
        
        Returns:
            Validated plugin manifest
        
        Raises:
            PluginLoadError: If manifest cannot be loaded
        """
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            
            if not data:
                raise PluginLoadError(f"Empty manifest file: {manifest_path}")
            
            # Validate manifest
            self.validator.validate_manifest(data)
            
            # Create manifest object
            manifest = PluginManifest.from_dict(data)
            
            return manifest
            
        except yaml.YAMLError as e:
            raise PluginLoadError(f"Invalid YAML in {manifest_path}: {e}")
        except Exception as e:
            raise PluginLoadError(f"Failed to load manifest {manifest_path}: {e}")
    
    def load_plugin_class(self, manifest: PluginManifest, plugin_dir: Optional[Path] = None) -> Type[Plugin]:
        """Load the plugin class from the entry point.
        
        Args:
            manifest: Plugin manifest
            plugin_dir: Optional directory containing the plugin module
        
        Returns:
            Plugin class
        
        Raises:
            PluginLoadError: If plugin class cannot be loaded
        """
        try:
            # Parse entry point: "module.path:ClassName"
            if ":" not in manifest.entry_point:
                raise PluginLoadError(
                    f"Invalid entry point format: {manifest.entry_point}. "
                    "Expected 'module.path:ClassName'"
                )
            
            module_path, class_name = manifest.entry_point.split(":", 1)
            
            # If plugin_dir provided, add to sys.path
            if plugin_dir:
                plugin_dir_str = str(plugin_dir)
                if plugin_dir_str not in sys.path:
                    sys.path.insert(0, plugin_dir_str)
            
            # Import module
            try:
                module = importlib.import_module(module_path)
            except ModuleNotFoundError as e:
                # Try loading as file if module not found
                if plugin_dir:
                    module = self._load_module_from_file(module_path, plugin_dir)
                else:
                    raise PluginLoadError(
                        f"Module not found: {module_path}. Error: {e}"
                    )
            
            # Get class
            if not hasattr(module, class_name):
                raise PluginLoadError(
                    f"Class {class_name} not found in module {module_path}"
                )
            
            plugin_class = getattr(module, class_name)
            
            # Verify it's a Plugin subclass
            if not issubclass(plugin_class, Plugin):
                raise PluginLoadError(
                    f"Plugin class {class_name} must inherit from Plugin"
                )
            
            # Cache module
            self._loaded_modules[manifest.name] = module
            
            logger.debug(f"Loaded plugin class: {class_name} from {module_path}")
            
            return plugin_class
            
        except Exception as e:
            raise PluginLoadError(f"Failed to load plugin class: {e}")
    
    def instantiate_plugin(
        self,
        plugin_class: Type[Plugin],
        manifest: PluginManifest,
        config: Dict[str, Any]
    ) -> Plugin:
        """Instantiate a plugin.
        
        Args:
            plugin_class: Plugin class
            manifest: Plugin manifest
            config: Plugin configuration
        
        Returns:
            Plugin instance
        
        Raises:
            PluginLoadError: If plugin cannot be instantiated
        """
        try:
            plugin = plugin_class(manifest, config)
            plugin.state = PluginState.LOADING
            
            # Validate configuration
            plugin.validate_config()
            
            plugin.state = PluginState.LOADED
            
            logger.debug(f"Instantiated plugin: {manifest.name}")
            
            return plugin
            
        except Exception as e:
            raise PluginLoadError(f"Failed to instantiate plugin: {e}")
    
    def check_dependencies(self, manifest: PluginManifest) -> List[str]:
        """Check if plugin dependencies are met.
        
        Args:
            manifest: Plugin manifest
        
        Returns:
            List of missing dependencies (empty if all met)
        """
        missing = []
        
        for dependency in manifest.dependencies:
            # Parse dependency (package>=version format)
            package_name = dependency.split(">=")[0].split("<=")[0].split("==")[0]
            
            try:
                importlib.import_module(package_name)
            except ModuleNotFoundError:
                missing.append(dependency)
                logger.warning(f"Missing dependency for plugin {manifest.name}: {dependency}")
        
        return missing
    
    def _load_module_from_file(self, module_path: str, plugin_dir: Path) -> Any:
        """Load a module from a file path.
        
        Args:
            module_path: Module path (e.g., "my_plugin.main")
            plugin_dir: Directory containing the plugin
        
        Returns:
            Loaded module
        
        Raises:
            PluginLoadError: If module cannot be loaded
        """
        # Convert module path to file path
        file_parts = module_path.split(".")
        file_path = plugin_dir / "/".join(file_parts[:-1]) / f"{file_parts[-1]}.py"
        
        if not file_path.exists():
            # Try __init__.py
            file_path = plugin_dir / "/".join(file_parts) / "__init__.py"
        
        if not file_path.exists():
            raise PluginLoadError(f"Module file not found: {file_path}")
        
        # Load module from file
        spec = importlib.util.spec_from_file_location(module_path, file_path)
        if spec is None or spec.loader is None:
            raise PluginLoadError(f"Failed to create module spec for {file_path}")
        
        module = importlib.util.module_from_spec(spec)
        sys.modules[module_path] = module
        spec.loader.exec_module(module)
        
        return module
    
    def unload_plugin_module(self, plugin_name: str) -> None:
        """Unload a plugin's module.
        
        Args:
            plugin_name: Name of the plugin
        """
        if plugin_name in self._loaded_modules:
            module = self._loaded_modules[plugin_name]
            module_name = module.__name__
            
            # Remove from sys.modules
            if module_name in sys.modules:
                del sys.modules[module_name]
            
            # Remove from cache
            del self._loaded_modules[plugin_name]
            
            logger.debug(f"Unloaded plugin module: {module_name}")


class PluginDiscoveryService:
    """Service for discovering plugins from multiple sources."""
    
    def __init__(self, loader: Optional[PluginLoader] = None):
        """Initialize discovery service.
        
        Args:
            loader: Plugin loader instance
        """
        self.loader = loader or PluginLoader()
        self._discovery_paths: List[Path] = []
    
    @property
    def discovery_paths(self) -> List[Path]:
        """Get list of discovery paths."""
        return self._discovery_paths
    
    def add_discovery_path(self, path: str | Path) -> None:
        """Add a path to search for plugins.
        
        Args:
            path: Directory path to search
        """
        path = Path(path).resolve()
        
        if not path.exists():
            logger.warning(f"Discovery path does not exist: {path}")
            return
        
        if path not in self._discovery_paths:
            self._discovery_paths.append(path)
            logger.info(f"Added plugin discovery path: {path}")
    
    def discover_all(self) -> List[PluginManifest]:
        """Discover plugins from all configured paths.
        
        Returns:
            List of discovered plugin manifests
        """
        all_plugins = []
        
        for path in self._discovery_paths:
            try:
                plugins = self.loader.discover_plugins(path)
                all_plugins.extend(plugins)
            except Exception as e:
                logger.error(f"Error discovering plugins in {path}: {e}")
        
        # Remove duplicates (by name)
        seen = set()
        unique_plugins = []
        
        for plugin in all_plugins:
            if plugin.name not in seen:
                seen.add(plugin.name)
                unique_plugins.append(plugin)
            else:
                logger.warning(f"Duplicate plugin found: {plugin.name}")
        
        logger.info(f"Discovered {len(unique_plugins)} unique plugins")
        
        return unique_plugins
    
    def find_plugin_directory(self, plugin_name: str) -> Optional[Path]:
        """Find the directory containing a plugin.
        
        Args:
            plugin_name: Name of the plugin
        
        Returns:
            Path to plugin directory, or None if not found
        """
        for discovery_path in self._discovery_paths:
            plugin_dir = discovery_path / plugin_name
            
            if plugin_dir.exists() and plugin_dir.is_dir():
                manifest_file = plugin_dir / "plugin.yaml"
                if not manifest_file.exists():
                    manifest_file = plugin_dir / "plugin.yml"
                
                if manifest_file.exists():
                    return plugin_dir
        
        return None
