"""
Plugin manifest validator for S_TIER_LLM_CORE.

Validates plugin manifests, checks dependencies, and verifies compatibility.
"""

import re
from typing import Any, Dict, List, Optional
from packaging import version
import logging

from .types import (
    PluginType,
    PluginPermission,
    HookPoint,
    PluginValidationError,
    PluginVersionError,
    PluginDependencyError,
)

logger = logging.getLogger(__name__)


class PluginValidator:
    """Validator for plugin manifests and configurations."""
    
    def __init__(self, framework_version: str = "1.1.0"):
        """Initialize validator.
        
        Args:
            framework_version: Current S_TIER framework version
        """
        self.framework_version = framework_version
    
    def validate_manifest(self, manifest_data: Dict[str, Any]) -> None:
        """Validate a plugin manifest.
        
        Args:
            manifest_data: Manifest dictionary loaded from YAML
        
        Raises:
            PluginValidationError: If manifest is invalid
        """
        # Check required fields
        self._check_required_fields(manifest_data)
        
        # Validate field types and formats
        self._validate_name(manifest_data["name"])
        self._validate_version(manifest_data["version"])
        self._validate_type(manifest_data["type"])
        self._validate_entry_point(manifest_data["entry_point"])
        
        # Validate optional fields
        if "s_tier_version" in manifest_data:
            self._validate_s_tier_version(manifest_data["s_tier_version"])
        
        if "dependencies" in manifest_data:
            self._validate_dependencies(manifest_data["dependencies"])
        
        if "hooks" in manifest_data:
            self._validate_hooks(manifest_data["hooks"])
        
        if "permissions" in manifest_data:
            self._validate_permissions(manifest_data["permissions"])
        
        if "config_schema" in manifest_data:
            self._validate_config_schema(manifest_data["config_schema"])
    
    def check_version_compatibility(self, plugin_version_spec: str) -> bool:
        """Check if plugin is compatible with current framework version.
        
        Args:
            plugin_version_spec: Version specification (e.g., ">=1.1.0,<2.0.0")
        
        Returns:
            True if compatible, False otherwise
        """
        try:
            # Parse version spec
            specs = self._parse_version_spec(plugin_version_spec)
            
            # Check each specification
            current = version.parse(self.framework_version)
            
            for operator, ver_str in specs:
                ver = version.parse(ver_str)
                
                if operator == ">=":
                    if not (current >= ver):
                        return False
                elif operator == "<=":
                    if not (current <= ver):
                        return False
                elif operator == ">":
                    if not (current > ver):
                        return False
                elif operator == "<":
                    if not (current < ver):
                        return False
                elif operator == "==":
                    if not (current == ver):
                        return False
                elif operator == "!=":
                    if not (current != ver):
                        return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking version compatibility: {e}")
            return False
    
    def _check_required_fields(self, data: Dict[str, Any]) -> None:
        """Check that all required fields are present."""
        required = ["name", "version", "author", "description", "type", "entry_point"]
        
        missing = [field for field in required if field not in data]
        
        if missing:
            raise PluginValidationError(
                f"Missing required fields: {', '.join(missing)}"
            )
    
    def _validate_name(self, name: str) -> None:
        """Validate plugin name."""
        if not isinstance(name, str):
            raise PluginValidationError("Plugin name must be a string")
        
        if not re.match(r"^[a-z0-9-_]+$", name):
            raise PluginValidationError(
                "Plugin name must contain only lowercase letters, numbers, hyphens, and underscores"
            )
        
        if len(name) < 3:
            raise PluginValidationError("Plugin name must be at least 3 characters")
        
        if len(name) > 64:
            raise PluginValidationError("Plugin name must be at most 64 characters")
    
    def _validate_version(self, ver: str) -> None:
        """Validate version string."""
        if not isinstance(ver, str):
            raise PluginValidationError("Version must be a string")
        
        try:
            version.parse(ver)
        except Exception:
            raise PluginValidationError(
                f"Invalid version format: {ver}. Must be semantic version (e.g., 1.0.0)"
            )
    
    def _validate_type(self, plugin_type: str) -> None:
        """Validate plugin type."""
        if not isinstance(plugin_type, str):
            raise PluginValidationError("Plugin type must be a string")
        
        try:
            PluginType(plugin_type)
        except ValueError:
            valid_types = [t.value for t in PluginType]
            raise PluginValidationError(
                f"Invalid plugin type: {plugin_type}. Must be one of: {', '.join(valid_types)}"
            )
    
    def _validate_entry_point(self, entry_point: str) -> None:
        """Validate entry point format."""
        if not isinstance(entry_point, str):
            raise PluginValidationError("Entry point must be a string")
        
        if ":" not in entry_point:
            raise PluginValidationError(
                "Entry point must be in format 'module.path:ClassName'"
            )
        
        module_path, class_name = entry_point.split(":", 1)
        
        if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_.]*$", module_path):
            raise PluginValidationError(f"Invalid module path: {module_path}")
        
        if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", class_name):
            raise PluginValidationError(f"Invalid class name: {class_name}")
    
    def _validate_s_tier_version(self, ver_spec: str) -> None:
        """Validate S_TIER version specification."""
        if not isinstance(ver_spec, str):
            raise PluginValidationError("s_tier_version must be a string")
        
        try:
            self._parse_version_spec(ver_spec)
        except Exception as e:
            raise PluginValidationError(
                f"Invalid version specification: {ver_spec}. Error: {e}"
            )
        
        # Check compatibility
        if not self.check_version_compatibility(ver_spec):
            raise PluginVersionError(
                f"Plugin requires S_TIER {ver_spec}, but current version is {self.framework_version}"
            )
    
    def _validate_dependencies(self, dependencies: List[str]) -> None:
        """Validate plugin dependencies."""
        if not isinstance(dependencies, list):
            raise PluginValidationError("Dependencies must be a list")
        
        for dep in dependencies:
            if not isinstance(dep, str):
                raise PluginValidationError(f"Dependency must be a string: {dep}")
            
            # Basic format check (package_name>=version)
            if not re.match(r"^[a-zA-Z0-9_-]+([><=!]+[0-9.]+)?$", dep):
                raise PluginValidationError(f"Invalid dependency format: {dep}")
    
    def _validate_hooks(self, hooks: List[str]) -> None:
        """Validate hook names."""
        if not isinstance(hooks, list):
            raise PluginValidationError("Hooks must be a list")
        
        valid_hooks = [h.value for h in HookPoint]
        
        for hook in hooks:
            if not isinstance(hook, str):
                raise PluginValidationError(f"Hook must be a string: {hook}")
            
            if hook not in valid_hooks:
                raise PluginValidationError(
                    f"Invalid hook: {hook}. Must be one of: {', '.join(valid_hooks)}"
                )
    
    def _validate_permissions(self, permissions: List[str]) -> None:
        """Validate permission names."""
        if not isinstance(permissions, list):
            raise PluginValidationError("Permissions must be a list")
        
        valid_permissions = [p.value for p in PluginPermission]
        
        for perm in permissions:
            if not isinstance(perm, str):
                raise PluginValidationError(f"Permission must be a string: {perm}")
            
            if perm not in valid_permissions:
                raise PluginValidationError(
                    f"Invalid permission: {perm}. Must be one of: {', '.join(valid_permissions)}"
                )
    
    def _validate_config_schema(self, schema: Dict[str, Any]) -> None:
        """Validate configuration schema."""
        if not isinstance(schema, dict):
            raise PluginValidationError("Config schema must be a dictionary")
        
        # Check that schema has a 'type' field (required for JSON Schema)
        if "type" not in schema:
            raise PluginValidationError("Config schema missing 'type' - required")
        
        # The root type should be 'object'
        if schema.get("type") != "object":
            raise PluginValidationError("Config schema root must be 'object'")
        
        # If there are properties, validate them
        if "properties" in schema:
            properties = schema["properties"]
            if not isinstance(properties, dict):
                raise PluginValidationError("Config schema properties must be a dictionary")
            
            valid_field_types = ["string", "integer", "float", "boolean", "array", "object"]
            for prop_name, prop_schema in properties.items():
                if not isinstance(prop_schema, dict):
                    raise PluginValidationError(
                        f"Config schema property '{prop_name}' must be a dictionary"
                    )
                
                if "type" in prop_schema:
                    if prop_schema["type"] not in valid_field_types:
                        raise PluginValidationError(
                            f"Config schema property '{prop_name}' has invalid type: {prop_schema['type']}"
                        )
    
    def _parse_version_spec(self, spec: str) -> List[tuple[str, str]]:
        """Parse version specification string.
        
        Args:
            spec: Version specification (e.g., ">=1.1.0,<2.0.0")
        
        Returns:
            List of (operator, version) tuples
        """
        specs = []
        
        # Split by comma
        for part in spec.split(","):
            part = part.strip()
            
            # Match operator and version
            match = re.match(r"^([><=!]+)(.+)$", part)
            if not match:
                raise ValueError(f"Invalid version specification: {part}")
            
            operator, ver = match.groups()
            
            # Validate version
            version.parse(ver)
            
            specs.append((operator, ver))
        
        return specs
