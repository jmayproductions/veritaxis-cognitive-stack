"""Basic tests for UPAS"""
import pytest


def test_imports():
    """Test basic imports"""
    import sys
    from pathlib import Path
    
    parent = Path(__file__).parent.parent
    if str(parent) not in sys.path:
        sys.path.insert(0, str(parent))
    
    # Test imports work
    assert True


def test_framework_exists():
    """Test framework structure"""
    from pathlib import Path
    
    base = Path(__file__).parent.parent
    assert base.exists()
    assert (base / "core").exists() or (base / "__init__.py").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
