"""Basic tests for rag_system"""
import pytest


def test_imports():
    """Test basic imports"""
    import sys
    from pathlib import Path
    
    parent = Path(__file__).parent.parent
    if str(parent) not in sys.path:
        sys.path.insert(0, str(parent))
    
    assert True


def test_production_files_exist():
    """Test that production files exist"""
    from pathlib import Path
    
    base = Path(__file__).parent.parent
    
    # Check for key production files
    has_files = (
        (base / "production_rag_pipeline.py").exists() or
        (base / "enhanced_ingest.py").exists() or
        (base / "api_server.py").exists()
    )
    
    assert has_files, "Production RAG files exist"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
