# -*- coding: utf-8 -*-
"""
═══════════════════════════════════════════════════════════════════════════════
 PYTEST CONFIGURATION
═══════════════════════════════════════════════════════════════════════════════
 Shared fixtures and configuration for Phase 1B test suite.
"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

# Mock Blender API and related modules before importing any modules that depend on them
sys.modules['bpy'] = MagicMock()
sys.modules['bmesh'] = MagicMock()
sys.modules['mathutils'] = MagicMock()

from core.hardening import (
    SecurePathValidator,
    SafeScriptGenerator,
    BoundedParameterValidator,
    MeshObjectValidator,
    RateLimiter,
    GISCoordinateValidator,
    SafeSubprocessExecutor,
    HardeningManager,
)


# ═══════════════════════════════════════════════════════════════════════════════
# GLOBAL PYTEST CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "fuzzing: marks tests as fuzzing tests"
    )
    config.addinivalue_line(
        "markers", "performance: marks tests as performance tests"
    )


# ═══════════════════════════════════════════════════════════════════════════════
# SHARED FIXTURES
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def temp_dir():
    """Provide a temporary directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def test_paths(temp_dir):
    """Provide test path fixtures."""
    return {
        "valid": temp_dir / "test.fbx",
        "valid_dir": temp_dir,
        "root": temp_dir,
    }


@pytest.fixture
def path_validator(test_paths):
    """Provide path validator with test root."""
    return SecurePathValidator(allowed_roots=[str(test_paths["root"])])


@pytest.fixture
def param_validator():
    """Provide parameter validator."""
    return BoundedParameterValidator()


@pytest.fixture
def script_generator():
    """Provide script generator."""
    return SafeScriptGenerator


@pytest.fixture
def mesh_validator():
    """Provide mesh object validator."""
    return MeshObjectValidator()


@pytest.fixture
def rate_limiter():
    """Provide rate limiter."""
    return RateLimiter(max_per_second=10.0)


@pytest.fixture
def gis_validator():
    """Provide GIS coordinate validator."""
    return GISCoordinateValidator()


@pytest.fixture
def subprocess_executor():
    """Provide subprocess executor."""
    return SafeSubprocessExecutor(timeout=300, max_timeout=3600)


@pytest.fixture
def hardening_manager():
    """Provide hardening manager."""
    return HardeningManager()


# ═══════════════════════════════════════════════════════════════════════════════
# TEST DATA FIXTURES
# ═══════════════════════════════════════════════════════════════════════════════

@pytest.fixture
def blender_export_data():
    """Provide sample Blender export data."""
    return {
        "object_names": ["Cube", "Sphere", "Cylinder"],
        "output_path": "/tmp/export.fbx",
    }


@pytest.fixture
def unreal_asset_data():
    """Provide sample Unreal asset data."""
    return [
        {"asset_path": "/Game/Models/Character"},
        {"asset_path": "/Game/Models/Environment"},
    ]


@pytest.fixture
def terrain_generation_params():
    """Provide sample terrain generation parameters."""
    return {
        "subdivisions": 64,
        "scale": 1.0,
        "octaves": 8,
        "crs": "EPSG:4326",
    }


@pytest.fixture
def gis_coordinates():
    """Provide sample GIS coordinates."""
    return {
        "valid": (40.7128, -74.0060),      # NYC
        "valid_alt": (51.5074, -0.1278),   # London
        "latitude_high": (91.0, 0.0),
        "latitude_low": (-91.0, 0.0),
        "longitude_high": (0.0, 181.0),
        "longitude_low": (0.0, -181.0),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MOCK OBJECTS & UTILITIES
# ═══════════════════════════════════════════════════════════════════════════════

class MockBlenderObject:
    """Mock Blender object."""
    
    def __init__(self, name="Cube", type="MESH"):
        self.name = name
        self.type = type


class MockBlenderScene:
    """Mock Blender scene."""
    
    def __init__(self):
        self.objects = {
            "Cube": MockBlenderObject("Cube"),
            "Sphere": MockBlenderObject("Sphere"),
        }
    
    def __getitem__(self, key):
        return self.objects.get(key)


@pytest.fixture
def mock_blender_scene():
    """Provide mock Blender scene."""
    return MockBlenderScene()


# ═══════════════════════════════════════════════════════════════════════════════
# PYTEST HOOKS
# ═══════════════════════════════════════════════════════════════════════════════

def pytest_collection_modifyitems(config, items):
    """Modify items during collection."""
    for item in items:
        # Add slow marker to certain tests
        if "test_" in item.nodeid and "performance" in item.nodeid:
            item.add_marker(pytest.mark.performance)
        
        if "fuzzing" in item.nodeid:
            item.add_marker(pytest.mark.fuzzing)
