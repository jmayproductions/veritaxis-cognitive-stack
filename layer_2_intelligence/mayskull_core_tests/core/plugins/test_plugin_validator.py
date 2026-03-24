"""
Tests for plugin manifest validator.
"""

import pytest
from mayskull.core.plugins.validator import PluginValidator
from mayskull.core.plugins.types import PluginType, PluginValidationError


@pytest.fixture
def validator():
    """Create a PluginValidator instance."""
    return PluginValidator(framework_version="1.2.0")


@pytest.fixture
def valid_manifest():
    """Create a valid plugin manifest."""
    return {
        "name": "test-plugin",
        "version": "1.0.0",
        "type": "provider",
        "entry_point": "test_plugin.main:TestPlugin",
        "description": "Test plugin",
        "author": "Test Author",
        "s_tier_version": ">=1.1.0,<2.0.0",
        "dependencies": ["requests>=2.0.0"],
        "hooks": ["on_request_start", "on_request_complete"],
        "permissions": ["network.http", "config.read"],
        "config_schema": {
            "type": "object",
            "properties": {
                "api_key": {"type": "string"}
            }
        }
    }


class TestManifestValidation:
    """Test manifest validation."""
    
    def test_validate_valid_manifest(self, validator, valid_manifest):
        """Test validating a valid manifest."""
        # Should not raise any exception
        validator.validate_manifest(valid_manifest)
    
    def test_validate_missing_name(self, validator, valid_manifest):
        """Test validation fails with missing name."""
        del valid_manifest["name"]
        with pytest.raises(PluginValidationError, match="Missing required fields.*name"):
            validator.validate_manifest(valid_manifest)
    
    def test_validate_missing_version(self, validator, valid_manifest):
        """Test validation fails with missing version."""
        del valid_manifest["version"]
        with pytest.raises(PluginValidationError, match="Missing required fields.*version"):
            validator.validate_manifest(valid_manifest)
    
    def test_validate_missing_type(self, validator, valid_manifest):
        """Test validation fails with missing type."""
        del valid_manifest["type"]
        with pytest.raises(PluginValidationError, match="Missing required fields.*type"):
            validator.validate_manifest(valid_manifest)
    
    def test_validate_missing_entry_point(self, validator, valid_manifest):
        """Test validation fails with missing entry_point."""
        del valid_manifest["entry_point"]
        with pytest.raises(PluginValidationError, match="Missing required fields.*entry_point"):
            validator.validate_manifest(valid_manifest)


class TestNameValidation:
    """Test plugin name validation."""
    
    def test_valid_names(self, validator, valid_manifest):
        """Test valid plugin names."""
        valid_names = [
            "test-plugin",
            "my_plugin",
            "plugin123",
            "a-b-c",
        ]
        for name in valid_names:
            valid_manifest["name"] = name
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_name_too_short(self, validator, valid_manifest):
        """Test name too short."""
        valid_manifest["name"] = "ab"
        with pytest.raises(PluginValidationError, match="at least 3 characters"):
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_name_too_long(self, validator, valid_manifest):
        """Test name too long."""
        valid_manifest["name"] = "a" * 65
        with pytest.raises(PluginValidationError, match="at most 64 characters"):
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_name_uppercase(self, validator, valid_manifest):
        """Test name with uppercase."""
        valid_manifest["name"] = "TestPlugin"
        with pytest.raises(PluginValidationError, match="lowercase letters"):
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_name_spaces(self, validator, valid_manifest):
        """Test name with spaces."""
        valid_manifest["name"] = "test plugin"
        with pytest.raises(PluginValidationError, match="lowercase letters"):
            validator.validate_manifest(valid_manifest)


class TestVersionValidation:
    """Test version validation."""
    
    def test_valid_versions(self, validator, valid_manifest):
        """Test valid semantic versions."""
        valid_versions = [
            "1.0.0",
            "0.1.0",
            "2.3.4",
            "10.20.30",
        ]
        for version in valid_versions:
            valid_manifest["version"] = version
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_version_format(self, validator, valid_manifest):
        """Test invalid version format."""
        # Note: packaging.version is flexible, so we only test genuinely invalid formats
        valid_manifest["version"] = "not-a-version"
        with pytest.raises(PluginValidationError, match="Invalid version format"):
            validator.validate_manifest(valid_manifest)


class TestTypeValidation:
    """Test plugin type validation."""
    
    def test_valid_types(self, validator, valid_manifest):
        """Test all valid plugin types."""
        valid_types = [
            "provider",
            "tool",
            "strategy",
            "cache",
            "observability",
            "security",
        ]
        for plugin_type in valid_types:
            valid_manifest["type"] = plugin_type
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_type(self, validator, valid_manifest):
        """Test invalid plugin type."""
        valid_manifest["type"] = "invalid"
        with pytest.raises(PluginValidationError, match="Invalid plugin type"):
            validator.validate_manifest(valid_manifest)


class TestEntryPointValidation:
    """Test entry point validation."""
    
    def test_valid_entry_points(self, validator, valid_manifest):
        """Test valid entry point formats."""
        valid_entries = [
            "module:Class",
            "package.module:Class",
            "a.b.c:MyClass",
        ]
        for entry in valid_entries:
            valid_manifest["entry_point"] = entry
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_entry_point_no_colon(self, validator, valid_manifest):
        """Test entry point without colon."""
        valid_manifest["entry_point"] = "module.Class"
        with pytest.raises(PluginValidationError, match="format.*module.*Class"):
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_entry_point_empty_module(self, validator, valid_manifest):
        """Test entry point with empty module."""
        valid_manifest["entry_point"] = ":Class"
        with pytest.raises(PluginValidationError, match="Invalid module path"):
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_entry_point_empty_class(self, validator, valid_manifest):
        """Test entry point with empty class."""
        valid_manifest["entry_point"] = "module:"
        with pytest.raises(PluginValidationError, match="Invalid class name"):
            validator.validate_manifest(valid_manifest)


class TestVersionCompatibility:
    """Test version compatibility checking."""
    
    def test_compatible_versions(self, validator):
        """Test compatible version specs."""
        compatible_specs = [
            ">=1.0.0",
            ">=1.1.0,<2.0.0",
            ">=1.2.0",
            "<2.0.0",
        ]
        for required_spec in compatible_specs:
            assert validator.check_version_compatibility(required_spec)
    
    def test_incompatible_versions(self, validator):
        """Test incompatible version specs."""
        incompatible_specs = [
            ">=2.0.0",
            "<1.0.0",
            ">=1.3.0",
        ]
        for required_spec in incompatible_specs:
            assert not validator.check_version_compatibility(required_spec)
    
    def test_parse_version_spec(self, validator):
        """Test parsing version specifications."""
        specs = [
            ">=1.0.0",
            ">=1.1.0,<2.0.0",
            ">1.0.0,<=2.0.0",
        ]
        for spec in specs:
            # Should not raise
            validator._parse_version_spec(spec)


class TestDependencyValidation:
    """Test dependency validation."""
    
    def test_valid_dependencies(self, validator, valid_manifest):
        """Test valid dependency formats."""
        valid_deps = [
            ["requests>=2.0.0"],
            ["numpy>=1.20.0", "pandas>=1.3.0"],
            [],
        ]
        for deps in valid_deps:
            valid_manifest["dependencies"] = deps
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_dependency_format(self, validator, valid_manifest):
        """Test invalid dependency format."""
        valid_manifest["dependencies"] = ["invalid format with spaces"]
        with pytest.raises(PluginValidationError, match="Invalid dependency"):
            validator.validate_manifest(valid_manifest)


class TestHookValidation:
    """Test hook validation."""
    
    def test_valid_hooks(self, validator, valid_manifest):
        """Test valid hook names."""
        valid_hooks = [
            ["on_request_start"],
            ["on_request_start", "on_request_complete"],
            ["on_framework_init", "on_framework_shutdown"],
        ]
        for hooks in valid_hooks:
            valid_manifest["hooks"] = hooks
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_hook_name(self, validator, valid_manifest):
        """Test invalid hook name."""
        valid_manifest["hooks"] = ["invalid_hook"]
        with pytest.raises(PluginValidationError, match="Invalid hook"):
            validator.validate_manifest(valid_manifest)


class TestPermissionValidation:
    """Test permission validation."""
    
    def test_valid_permissions(self, validator, valid_manifest):
        """Test valid permission names."""
        valid_perms = [
            ["config.read"],
            ["config.read", "config.write"],
            ["network.http", "filesystem.read"],
        ]
        for perms in valid_perms:
            valid_manifest["permissions"] = perms
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_permission_name(self, validator, valid_manifest):
        """Test invalid permission name."""
        valid_manifest["permissions"] = ["invalid_permission"]
        with pytest.raises(PluginValidationError, match="Invalid permission"):
            validator.validate_manifest(valid_manifest)


class TestConfigSchemaValidation:
    """Test config schema validation."""
    
    def test_valid_config_schemas(self, validator, valid_manifest):
        """Test valid config schemas."""
        valid_schemas = [
            {"type": "object", "properties": {}},
            {"type": "object", "properties": {"key": {"type": "string"}}},
        ]
        for schema in valid_schemas:
            valid_manifest["config_schema"] = schema
            # Should not raise any exception
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_config_schema_no_type(self, validator, valid_manifest):
        """Test config schema without type."""
        valid_manifest["config_schema"] = {"properties": {}}
        with pytest.raises(PluginValidationError, match="missing.*type"):
            validator.validate_manifest(valid_manifest)
    
    def test_invalid_config_schema_type(self, validator, valid_manifest):
        """Test config schema with invalid type."""
        valid_manifest["config_schema"] = {"type": "string"}
        with pytest.raises(PluginValidationError, match="must be.*object"):
            validator.validate_manifest(valid_manifest)
