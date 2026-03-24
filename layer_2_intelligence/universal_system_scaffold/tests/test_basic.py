"""Basic tests for universal_system_scafffold"""
import pytest


def test_imports():
    """Test basic imports"""
    import pydantic
    import yaml
    import jinja2
    assert True, "Core dependencies available"


def test_framework_exists():
    """Test framework structure"""
    from pathlib import Path
    
    base = Path(__file__).parent.parent
    assert base.exists()
    assert (base / "core").exists() or (base / "templates").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
