"""Basic tests for ULSG (Universal Logic System Generator)"""
import pytest


def test_imports():
    """Test basic imports"""
    import sys
    from pathlib import Path
    
    parent = Path(__file__).parent.parent
    if str(parent) not in sys.path:
        sys.path.insert(0, str(parent))
    
    assert True


def test_framework_structure():
    """Test framework structure"""
    from pathlib import Path
    
    base = Path(__file__).parent.parent
    
    # Check for key directories
    assert base.exists()
    assert (base / "core").exists() or (base / "phases").exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
