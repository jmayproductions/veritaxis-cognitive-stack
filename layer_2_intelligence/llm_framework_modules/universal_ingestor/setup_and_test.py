"""
Quick Setup and Test Script

Installs dependencies and runs the test suite.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"   Command: {cmd}")
        print(f"   Error: {e.stderr}")
        return False

def main():
    """Setup and test the Universal Ingestor."""
    print("🚀 Universal Ingestor - Quick Setup & Test")
    print("=" * 50)
    
    # Change to project directory
    project_root = Path(__file__).parent
    os.chdir(project_root)
    
    print(f"📁 Working directory: {project_root}")
    
    # Install basic dependencies with pip
    basic_deps = [
        "pillow",
        "opencv-python", 
        "pydantic",
        "pyyaml",
        "rich",
        "pytesseract",
        "numpy",
        "faiss-cpu",  # CPU version of FAISS
        "sentence-transformers",
        "spacy",
        "langdetect",
        "pymongo",
    ]
    
    print("\n📦 Installing basic dependencies...")
    for dep in basic_deps:
        success = run_command(f"pip install {dep}", f"Installing {dep}")
        if not success:
            print(f"⚠️ Failed to install {dep}, continuing...")
    
    # Try to install optional ML dependencies
    ml_deps = [
        "torch",
        "transformers", 
        "paddlepaddle",
        "paddleocr",
    ]
    
    print("\n🤖 Installing ML dependencies (optional)...")
    for dep in ml_deps:
        success = run_command(f"pip install {dep}", f"Installing {dep}")
        if not success:
            print(f"⚠️ {dep} not installed (optional)")
    
    # Download spacy model
    print("\n📚 Downloading spaCy model...")
    run_command("python -m spacy download en_core_web_sm", "Downloading spaCy English model")
    
    # Create required directories
    print("\n📂 Creating directories...")
    directories = [
        "test_input",
        "test_output",
        "test_output/chunks",
        "test_output/vector_index",
        "logs"
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(exist_ok=True)
        print(f"✅ Created {dir_path}")
    
    # Run the test
    print("\n🧪 Running test suite...")
    success = run_command("python test_system.py", "Running comprehensive tests")
    
    if success:
        print("\n🎉 Setup and testing completed successfully!")
        print("\n🚀 To use the Universal Ingestor:")
        print("   python ingest.py --input ./test_input --output ./test_output")
        print("\n📖 See README.md for full documentation")
    else:
        print("\n⚠️ Some tests failed, but basic functionality should work")
        print("   Try running individual components to debug issues")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())