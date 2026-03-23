"""
Plugin Dependency Resolution System
====================================

Resolves plugin dependencies and determines load order.

Features:
- Topological sort for dependency ordering
- Circular dependency detection
- Missing dependency detection
- Dependency graph visualization
- Optional vs required dependencies

Usage:
    from S_TIER_LLM_CORE.plugins.dependency_resolver import DependencyResolver
    
    resolver = DependencyResolver()
    
    # Add plugins
    resolver.add_plugin('plugin_a', dependencies=['plugin_b'])
    resolver.add_plugin('plugin_b', dependencies=[])
    
    # Resolve load order
    order = resolver.resolve()
    # Returns: ['plugin_b', 'plugin_a']
    
    # Check for circular dependencies
    if resolver.has_circular_dependencies():
        cycles = resolver.find_circular_dependencies()
"""

from __future__ import annotations

import logging
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class PluginNode:
    """Node in the dependency graph."""
    name: str
    dependencies: List[str] = field(default_factory=list)
    optional_dependencies: List[str] = field(default_factory=list)
    dependents: Set[str] = field(default_factory=set)  # Plugins that depend on this one


@dataclass
class DependencyError:
    """Represents a dependency error."""
    plugin: str
    error_type: str  # 'missing', 'circular', 'version'
    details: str
    affected_plugins: List[str] = field(default_factory=list)


# ═══════════════════════════════════════════════════════════════════════════════
# DEPENDENCY RESOLVER
# ═══════════════════════════════════════════════════════════════════════════════

class DependencyResolver:
    """
    Resolves plugin dependencies using topological sort.
    
    Features:
    - Topological sort (Kahn's algorithm)
    - Circular dependency detection (DFS-based)
    - Missing dependency detection
    - Dependency graph analysis
    """
    
    def __init__(self):
        """Initialize dependency resolver."""
        self._plugins: Dict[str, PluginNode] = {}
        self._errors: List[DependencyError] = []
    
    def add_plugin(
        self,
        name: str,
        dependencies: Optional[List[str]] = None,
        optional_dependencies: Optional[List[str]] = None
    ) -> None:
        """
        Add a plugin to the dependency graph.
        
        Args:
            name: Plugin name
            dependencies: Required dependencies
            optional_dependencies: Optional dependencies (won't fail if missing)
        """
        if name in self._plugins:
            logger.warning(f"Plugin '{name}' already added, updating dependencies")
        
        self._plugins[name] = PluginNode(
            name=name,
            dependencies=dependencies or [],
            optional_dependencies=optional_dependencies or []
        )
        
        # Update dependents for all dependencies
        for dep in (dependencies or []):
            if dep in self._plugins:
                self._plugins[dep].dependents.add(name)
        
        # Also check if any existing plugins depend on this new plugin
        for plugin_name, plugin in self._plugins.items():
            if plugin_name != name and name in plugin.dependencies:
                self._plugins[name].dependents.add(plugin_name)
    
    def remove_plugin(self, name: str) -> bool:
        """
        Remove a plugin from the graph.
        
        Args:
            name: Plugin name
            
        Returns:
            True if removed, False if not found
        """
        if name not in self._plugins:
            return False
        
        # Remove from dependents of dependencies
        for dep in self._plugins[name].dependencies:
            if dep in self._plugins:
                self._plugins[dep].dependents.discard(name)
        
        del self._plugins[name]
        return True
    
    def has_plugin(self, name: str) -> bool:
        """Check if plugin is in the graph."""
        return name in self._plugins
    
    def get_dependencies(self, name: str) -> List[str]:
        """Get dependencies for a plugin."""
        if name not in self._plugins:
            return []
        return self._plugins[name].dependencies.copy()
    
    def get_dependents(self, name: str) -> Set[str]:
        """Get plugins that depend on this plugin."""
        if name not in self._plugins:
            return set()
        return self._plugins[name].dependents.copy()
    
    def validate_dependencies(self) -> bool:
        """
        Validate all dependencies exist.
        
        Returns:
            True if all valid, False if missing dependencies found
        """
        self._errors.clear()
        all_valid = True
        
        for plugin_name, plugin in self._plugins.items():
            for dep in plugin.dependencies:
                if dep not in self._plugins:
                    all_valid = False
                    self._errors.append(DependencyError(
                        plugin=plugin_name,
                        error_type='missing',
                        details=f"Required dependency '{dep}' not found",
                        affected_plugins=[plugin_name]
                    ))
                    logger.error(
                        f"Plugin '{plugin_name}' has missing dependency: '{dep}'"
                    )
        
        return all_valid
    
    def has_circular_dependencies(self) -> bool:
        """
        Check if there are circular dependencies.
        
        Returns:
            True if circular dependencies exist
        """
        cycles = self.find_circular_dependencies()
        return len(cycles) > 0
    
    def find_circular_dependencies(self) -> List[List[str]]:
        """
        Find all circular dependency chains.
        
        Uses DFS-based cycle detection.
        
        Returns:
            List of cycles (each cycle is a list of plugin names)
        """
        cycles = []
        visited = set()
        rec_stack = set()
        path = []
        
        def dfs(node: str) -> bool:
            """DFS with cycle detection."""
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            if node in self._plugins:
                for dep in self._plugins[node].dependencies:
                    if dep not in visited:
                        if dfs(dep):
                            return True
                    elif dep in rec_stack:
                        # Found a cycle
                        cycle_start = path.index(dep)
                        cycle = path[cycle_start:] + [dep]
                        cycles.append(cycle)
                        logger.error(f"Circular dependency detected: {' -> '.join(cycle)}")
                        return True
            
            path.pop()
            rec_stack.remove(node)
            return False
        
        # Check each plugin
        for plugin_name in self._plugins:
            if plugin_name not in visited:
                dfs(plugin_name)
        
        # Add to errors
        for cycle in cycles:
            if cycle:  # Ensure cycle is not empty
                self._errors.append(DependencyError(
                    plugin=cycle[0],
                    error_type='circular',
                    details=f"Circular dependency: {' -> '.join(cycle)}",
                    affected_plugins=cycle
                ))
        
        return cycles
    
    def resolve(self, validate: bool = True) -> List[str]:
        """
        Resolve dependencies and return load order.
        
        Uses Kahn's algorithm for topological sort.
        
        Args:
            validate: Validate dependencies before resolving
            
        Returns:
            List of plugin names in load order (dependencies first)
            
        Raises:
            ValueError: If circular dependencies or missing dependencies found
        """
        if validate:
            # Check for missing dependencies
            if not self.validate_dependencies():
                raise ValueError(
                    f"Missing dependencies found: "
                    f"{[e.details for e in self._errors if e.error_type == 'missing']}"
                )
            
            # Check for circular dependencies
            cycles = self.find_circular_dependencies()
            if cycles:
                raise ValueError(
                    f"Circular dependencies found: "
                    f"{[' -> '.join(c) for c in cycles]}"
                )
        
        # Kahn's algorithm for topological sort
        # In-degree = number of dependencies a plugin has
        in_degree = {}
        for name in self._plugins:
            in_degree[name] = len(self._plugins[name].dependencies)
        
        # Queue of plugins with no dependencies (in-degree 0)
        queue = deque([name for name, degree in in_degree.items() if degree == 0])
        result = []
        
        while queue:
            # Process plugin with no remaining dependencies
            current = queue.popleft()
            result.append(current)
            
            # For each plugin that depends on current, reduce its in-degree
            if current in self._plugins:
                for dependent in self._plugins[current].dependents:
                    if dependent in in_degree:
                        in_degree[dependent] -= 1
                        if in_degree[dependent] == 0:
                            queue.append(dependent)
        
        # If result doesn't contain all plugins, there's a cycle
        if len(result) != len(self._plugins):
            remaining = set(self._plugins.keys()) - set(result)
            raise ValueError(
                f"Could not resolve all plugins. "
                f"Possible circular dependency involving: {remaining}"
            )
        
        logger.info(f"Resolved load order: {result}")
        return result
    
    def resolve_safe(self) -> Tuple[List[str], List[DependencyError]]:
        """
        Resolve dependencies without raising exceptions.
        
        Returns:
            Tuple of (load_order, errors)
        """
        try:
            order = self.resolve(validate=True)
            return order, []
        except ValueError:
            return [], self._errors.copy()
    
    def get_load_order_for(self, plugin_name: str) -> List[str]:
        """
        Get load order for a specific plugin and its dependencies.
        
        Args:
            plugin_name: Plugin name
            
        Returns:
            Load order including the plugin and all its dependencies
        """
        if plugin_name not in self._plugins:
            return []
        
        # Create subgraph with only this plugin and dependencies
        subgraph = DependencyResolver()
        visited = set()
        
        def add_with_deps(name: str):
            """Recursively add plugin with dependencies."""
            if name in visited or name not in self._plugins:
                return
            visited.add(name)
            
            plugin = self._plugins[name]
            subgraph.add_plugin(
                name,
                dependencies=plugin.dependencies,
                optional_dependencies=plugin.optional_dependencies
            )
            
            for dep in plugin.dependencies:
                add_with_deps(dep)
        
        add_with_deps(plugin_name)
        
        try:
            return subgraph.resolve(validate=False)
        except ValueError:
            return []
    
    def get_dependency_graph(self) -> Dict[str, List[str]]:
        """
        Get dependency graph as dictionary.
        
        Returns:
            Dictionary mapping plugin_name -> list of dependencies
        """
        return {
            name: plugin.dependencies.copy()
            for name, plugin in self._plugins.items()
        }
    
    def get_reverse_dependency_graph(self) -> Dict[str, Set[str]]:
        """
        Get reverse dependency graph (dependents).
        
        Returns:
            Dictionary mapping plugin_name -> set of dependents
        """
        return {
            name: plugin.dependents.copy()
            for name, plugin in self._plugins.items()
        }
    
    def get_errors(self) -> List[DependencyError]:
        """Get all dependency errors."""
        return self._errors.copy()
    
    def clear(self) -> None:
        """Clear all plugins and errors."""
        self._plugins.clear()
        self._errors.clear()
    
    def __len__(self) -> int:
        """Get number of plugins in graph."""
        return len(self._plugins)
    
    def __contains__(self, plugin_name: str) -> bool:
        """Check if plugin is in graph."""
        return plugin_name in self._plugins


# ═══════════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def resolve_plugin_order(
    plugins: Dict[str, List[str]]
) -> List[str]:
    """
    Convenience function to resolve plugin load order.
    
    Args:
        plugins: Dictionary mapping plugin_name -> list of dependencies
        
    Returns:
        List of plugin names in load order
        
    Example:
        plugins = {
            'plugin_a': ['plugin_b'],
            'plugin_b': [],
            'plugin_c': ['plugin_a', 'plugin_b']
        }
        order = resolve_plugin_order(plugins)
        # Returns: ['plugin_b', 'plugin_a', 'plugin_c']
    """
    resolver = DependencyResolver()
    
    for name, deps in plugins.items():
        resolver.add_plugin(name, dependencies=deps)
    
    return resolver.resolve()
