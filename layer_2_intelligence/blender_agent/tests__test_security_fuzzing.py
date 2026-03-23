# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 HARDENING VALIDATORS - SECURITY FUZZING TESTS
═══════════════════════════════════════════════════════════════════════════════
 Security fuzzing tests for Phase 1B validation.
"""

import pytest
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.hardening import (
    SecurePathValidator,
    SafeScriptGenerator,
    BoundedParameterValidator,
    MeshObjectValidator,
    RateLimiter,
    GISCoordinateValidator,
    SafeSubprocessExecutor,
)


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 1: Path Injection Attacks
# ═══════════════════════════════════════════════════════════════════════════════

class TestPathInjectionFuzzing:
    """Fuzzing tests for path injection attacks."""
    
    @pytest.fixture
    def validator(self):
        """Create path validator."""
        return SecurePathValidator(allowed_roots=[tempfile.gettempdir()])
    
    @pytest.mark.parametrize("malicious_path", [
        "../../../etc/passwd",
        "..\\..\\..\\windows\\system32",
        "/etc/passwd",
        "C:\\Windows\\System32\\config\\SAM",
        "~/sensitive_file",
        "/tmp/../etc/passwd",
        "./../../secrets",
        "/../root/.ssh/id_rsa",
        "..;ls;",
        "test`whoami`",
        "test$(whoami)",
        "test|cat /etc/passwd",
        "test&rm -rf /",
    ])
    def test_path_traversal_attacks(self, validator, malicious_path):
        """Test detection of various path traversal attacks."""
        with pytest.raises(ValueError):
            validator.validate_export_path(malicious_path)
    
    @pytest.mark.parametrize("null_byte_path", [
        "valid.fbx\x00.txt",
        "test\x00/etc/passwd",
    ])
    def test_null_byte_injection(self, validator, null_byte_path):
        """Test detection of null byte injection."""
        # Should either be rejected or sanitized safely
        try:
            result = validator.validate_export_path(null_byte_path)
            # If it doesn't reject, it should sanitize
            assert "\x00" not in result
        except ValueError:
            pass  # Rejection is also acceptable


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 2: Code Injection Attacks
# ═══════════════════════════════════════════════════════════════════════════════

class TestCodeInjectionFuzzing:
    """Fuzzing tests for code injection attacks."""
    
    @pytest.mark.parametrize("malicious_data", [
        {
            "object_names": ['"; import os; os.system("rm -rf /"); "'],
            "output_path": "/tmp/export.fbx",
        },
        {
            "object_names": ["test' or '1'='1"],
            "output_path": "/tmp/export.fbx",
        },
        {
            "object_names": ["test\n__import__('os').system('whoami')"],
            "output_path": "/tmp/export.fbx",
        },
        {
            "object_names": ["{{7*7}}"],  # Template injection
            "output_path": "/tmp/export.fbx",
        },
        {
            "object_names": ["\x00\x01\x02"],  # Binary injection
            "output_path": "/tmp/export.fbx",
        },
    ])
    def test_code_injection_attempts(self, malicious_data):
        """Test prevention of code injection attempts."""
        script = SafeScriptGenerator.generate_blender_export_script(malicious_data)
        
        # Verify JSON-safe approach
        assert "json.loads" in script
        
        # Malicious code should be in JSON, not executable Python
        lines_before_json = script.split("json.loads")[0]
        assert "__import__" not in lines_before_json
        assert "os.system" not in lines_before_json
    
    @pytest.mark.parametrize("unreal_injection", [
        {
            "asset_path": "/Game/Models/'; unreal.EditorAssetLibrary.delete_asset('/Game/Critical'); '",
        },
        {
            "asset_path": "test\" + eval(\"__import__('os').system('whoami')\") + \"",
        },
    ])
    def test_unreal_script_injection(self, unreal_injection):
        """Test Unreal script generation against injection."""
        script = SafeScriptGenerator.generate_unreal_script([unreal_injection])
        
        # Should use JSON safe approach
        assert "json.loads" in script
        
        # Check that dangerous patterns don't appear in executable code
        # (before the JSON data blob). The injected strings are safe in JSON data.
        executable_portion = script.split("ASSET_IMPORTS = json.loads")[0]
        assert "eval(" not in executable_portion
        assert "exec(" not in executable_portion
        assert "__import__" not in executable_portion


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 3: Parameter Bounds Bypass
# ═══════════════════════════════════════════════════════════════════════════════

class TestParameterBoundsFuzzing:
    """Fuzzing tests for parameter bounds bypass."""
    
    @pytest.fixture
    def validator(self):
        return BoundedParameterValidator()
    
    @pytest.mark.parametrize("extreme_value", [
        999999999999999999,  # Very large number
        -999999999999999999,  # Very small number
        float('inf'),  # Infinity
        float('-inf'),  # Negative infinity
        float('nan'),  # NaN
    ])
    def test_extreme_numeric_values(self, validator, extreme_value):
        """Test handling of extreme numeric values."""
        with pytest.raises((ValueError, OverflowError, TypeError)):
            validator.validate_parameter("subdivisions", extreme_value)
    
    @pytest.mark.parametrize("invalid_type", [
        "not a number",
        ["list", "of", "values"],
        {"dict": "value"},
        None,
    ])
    def test_invalid_parameter_types(self, validator, invalid_type):
        """Test handling of invalid parameter types."""
        with pytest.raises((ValueError, TypeError)):
            validator.validate_parameter("subdivisions", invalid_type)


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 4: CRS Code Injection
# ═══════════════════════════════════════════════════════════════════════════════

class TestCrsInjectionFuzzing:
    """Fuzzing tests for CRS code injection."""
    
    @pytest.fixture
    def validator(self):
        return GISCoordinateValidator()
    
    @pytest.mark.parametrize("malicious_crs", [
        'EPSG:4326"; import os; "',
        "EPSG:4326' or '1'='1",
        "'; DROP TABLE epsg_codes; --",
        "EPSG:4326\n__import__('os').system('whoami')",
        "{{7*7}}",  # Template injection
        "<script>alert('xss')</script>",
        "EPSG:4326`whoami`",
    ])
    def test_crs_injection_attempts(self, validator, malicious_crs):
        """Test rejection of CRS injection attempts."""
        with pytest.raises(ValueError):
            validator.validate_crs_code(malicious_crs)
    
    @pytest.mark.parametrize("invalid_crs", [
        "EPSG:99999999",
        "INVALID:4326",
        "4326",
        "",
        None,
    ])
    def test_invalid_crs_codes(self, validator, invalid_crs):
        """Test handling of invalid CRS codes."""
        with pytest.raises((ValueError, TypeError, AttributeError)):
            validator.validate_crs_code(invalid_crs)


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 5: Coordinate Injection
# ═══════════════════════════════════════════════════════════════════════════════

class TestCoordinateInjectionFuzzing:
    """Fuzzing tests for coordinate injection."""
    
    @pytest.fixture
    def validator(self):
        return GISCoordinateValidator()
    
    @pytest.mark.parametrize("invalid_coords", [
        (91.0, 0.0),      # Lat too high
        (-91.0, 0.0),     # Lat too low
        (0.0, 181.0),     # Lon too high
        (0.0, -181.0),    # Lon too low
        (180.0, 0.0),     # Lat way too high
        (0.0, 360.0),     # Lon way too high
        (999.0, 999.0),   # Both way too high
    ])
    def test_out_of_bounds_coordinates(self, validator, invalid_coords):
        """Test rejection of out-of-bounds coordinates."""
        with pytest.raises(ValueError):
            validator.validate_coordinates(invalid_coords[0], invalid_coords[1])
    
    @pytest.mark.parametrize("invalid_coord_type", [
        ("not_a_number", 0.0),
        (0.0, "not_a_number"),
        (None, 0.0),
        (0.0, None),
        ([], 0.0),
        (0.0, {}),
    ])
    def test_invalid_coordinate_types(self, validator, invalid_coord_type):
        """Test handling of invalid coordinate types."""
        with pytest.raises((ValueError, TypeError)):
            validator.validate_coordinates(invalid_coord_type[0], invalid_coord_type[1])


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 6: Rate Limit Bypass
# ═══════════════════════════════════════════════════════════════════════════════

class TestRateLimitBypassFuzzing:
    """Fuzzing tests for rate limit bypass."""
    
    @pytest.fixture
    def limiter(self):
        return RateLimiter(max_per_second=10)
    
    @pytest.mark.parametrize("user_id_variant", [
        "user\n",
        "user\x00",
        "user' or '1'='1",
        "normaluser",
        "a" * 256,  # Long user ID
    ])
    def test_user_id_fuzzing(self, limiter, user_id_variant):
        """Test rate limiting with various user ID formats."""
        # Should not crash and should properly track
        allowed, error = limiter.check_rate_limit(user_id_variant)
        assert isinstance(allowed, bool)
    
    def test_rapid_fire_requests(self, limiter):
        """Test rapid-fire request attempts."""
        user_id = "attacker"
        
        # Attempt rapid requests
        allowed_count = 0
        for i in range(20):
            allowed, error = limiter.check_rate_limit(user_id)
            if allowed:
                allowed_count += 1
        
        # Should allow around 10 per second
        assert allowed_count >= 5


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 7: Timeout Bypass
# ═══════════════════════════════════════════════════════════════════════════════

class TestTimeoutBypassFuzzing:
    """Fuzzing tests for timeout bypass."""
    
    @pytest.mark.parametrize("malicious_timeout", [
        -1,
        -9999,
        0,
        -0.5,
        999999999,
        3700,  # Over max_timeout
    ])
    def test_malicious_timeout_values(self, malicious_timeout):
        """Test rejection of malicious timeout values."""
        with pytest.raises(ValueError):
            SafeSubprocessExecutor.execute_with_timeout(
                ["echo", "test"],
                timeout_seconds=malicious_timeout
            )
    
    def test_command_validation(self):
        """Test that invalid commands are rejected."""
        # Invalid command types
        with pytest.raises(ValueError):
            SafeSubprocessExecutor.execute_with_timeout(
                None,
                timeout_seconds=30
            )
        
        with pytest.raises(ValueError):
            SafeSubprocessExecutor.execute_with_timeout(
                "not_a_list",
                timeout_seconds=30
            )


# ═══════════════════════════════════════════════════════════════════════════════
# FUZZING TEST 8: Object Name Injection
# ═══════════════════════════════════════════════════════════════════════════════

class TestObjectNameInjectionFuzzing:
    """Fuzzing tests for object name injection."""
    
    @pytest.fixture
    def validator(self):
        return MeshObjectValidator()
    
    @pytest.mark.parametrize("malicious_name", [
        '"; del obj; "',
        "Cube' or '1'='1",
        "Cube\n__import__('os').system('whoami')",
        "{{7*7}}",
        "<script>alert('xss')</script>",
        "Cube`whoami`",
        "Cube|cat /etc/passwd",
    ])
    def test_object_name_injection(self, validator, malicious_name):
        """Test rejection of injected object names."""
        with pytest.raises(ValueError):
            validator.validate_mesh_object(malicious_name)


# ═══════════════════════════════════════════════════════════════════════════════
# PYTEST CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
