"""Pytest configuration and fixtures for mayskull.core tests."""

import pytest
import os
from mayskull.core.core.config_manager import ConfigManager


@pytest.fixture(autouse=True)
def reset_config_manager_singleton():
    """Reset ConfigManager singleton before and after each test.
    
    This prevents test isolation issues where configuration state
    from one test affects subsequent tests.
    """
    # Store original environment state
    original_env = os.environ.copy()
    
    # Reset before test
    ConfigManager._instance = None
    
    yield
    
    # Restore environment to original state
    os.environ.clear()
    os.environ.update(original_env)
    
    # Clean up after test
    ConfigManager._instance = None
