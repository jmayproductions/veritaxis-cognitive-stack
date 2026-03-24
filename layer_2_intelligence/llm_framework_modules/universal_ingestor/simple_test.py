"""
Simple Test Script

Quick test to verify the core components work.
"""

import sys
from pathlib import Path
import tempfile
import time

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test that all modules can be imported."""
    print("🔍 Testing imports...")
    
    try:
        from ingestor.config import load_config
        print("✅ Config module imported")
        
        from ingestor.discovery import discover_files
        print("✅ Discovery module imported")
        
        from loaders import LoaderManager
        print("✅ Loaders module imported")
        
        print("✅ All core modules imported successfully")
        return True
        
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration loading."""
    print("\n📋 Testing configuration...")
    
    try:
        from ingestor.config import load_config
        config = load_config()
        print(f"✅ Configuration loaded")
        print(f"   Input path: {config.input.base_path}")
        print(f"   Output path: {config.output.base_path}")
        return True
        
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False

def test_file_discovery():
    """Test file discovery."""
    print("\n📁 Testing file discovery...")
    
    try:
        from ingestor.config import load_config
        from ingestor.discovery import discover_files
        
        # Create test file
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "test.txt"
            test_file.write_text("Hello world")
            
            config = load_config()
            files = discover_files(config, str(temp_dir))
            
            print(f"✅ Discovered {len(files)} files")
            return len(files) > 0
            
    except Exception as e:
        print(f"❌ File discovery failed: {e}")
        return False

def test_content_loading():
    """Test content loading."""
    print("\n📄 Testing content loading...")
    
    try:
        from ingestor.config import load_config
        from loaders import LoaderManager
        
        # Create test file
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "test.txt"
            test_content = "This is a test document for content loading."
            test_file.write_text(test_content)
            
            config = load_config()
            loader = LoaderManager(config)
            content = loader.load_file(test_file)
            
            print(f"✅ Loaded content: {len(content)} characters")
            return len(content) > 0
            
    except Exception as e:
        print(f"❌ Content loading failed: {e}")
        return False

def main():
    """Run simple tests."""
    print("🚀 Universal Ingestor - Simple Test")
    print("=" * 40)
    
    tests = [
        ("Imports", test_imports),
        ("Configuration", test_config), 
        ("File Discovery", test_file_discovery),
        ("Content Loading", test_content_loading),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 40)
    print("📊 RESULTS")
    print("=" * 40)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 Core functionality works!")
        print("\n🚀 Next steps:")
        print("  1. Install additional ML dependencies")
        print("  2. Create input files in ./input_data/")
        print("  3. Run: python ingest.py --input ./input_data --output ./output")
    
    return 0 if passed == len(results) else 1

if __name__ == "__main__":
    exit(main())