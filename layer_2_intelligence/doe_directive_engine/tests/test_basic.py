"""Basic tests for DOE (Design of Experiments)"""
import pytest


def test_imports():
    """Test basic imports"""
    import numpy
    import scipy
    import pandas
    assert True, "Core dependencies available"


def test_framework_exists():
    """Test framework structure"""
    from pathlib import Path
    
    base = Path(__file__).parent.parent
    assert base.exists()
    
    # Check for veritaxis directory
    veritaxis_exists = (base / "veritaxis").exists()
    frontend_exists = (base / "frontend").exists()
    
    assert veritaxis_exists or frontend_exists, "Framework structure exists"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
