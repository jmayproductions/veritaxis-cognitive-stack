#!/usr/bin/env python3
"""
MaySkull Core - Complete Setup Script

This script sets up MaySkull_Core as a self-contained, drop-in installation.
Run this after extracting the repository to a new location.
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, description):
    """Run a shell command and report status"""
    print(f"\n{'='*70}")
    print(f"{description}")
    print(f"{'='*70}")
    print(f"Running: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✓ SUCCESS")
        if result.stdout:
            print(result.stdout)
        return True
    else:
        print("✗ FAILED")
        if result.stderr:
            print(result.stderr)
        if result.stdout:
            print(result.stdout)
        return False

def main():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║              MaySkull AI OS - Setup Wizard                       ║
║                                                                  ║
║  This will set up MaySkull_Core as a self-contained system      ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    # Ensure we're in the right directory
    root = Path(__file__).parent.parent
    os.chdir(root)
    
    print(f"Root directory: {root}")
    print(f"Python executable: {sys.executable}")
    
    # Step 1: Check Python version
    version = sys.version_info
    print(f"\nPython version: {version.major}.{version.minor}.{version.micro}")
    
    if version < (3, 10):
        print("✗ ERROR: Python 3.10+ required")
        return 1
    
    print("✓ Python version OK")
    
    # Step 2: Install package in editable mode
    if not run_command(
        [sys.executable, "-m", "pip", "install", "-e", "."],
        "Step 1: Installing MaySkull package"
    ):
        print("\n⚠ Installation had issues. Attempting to continue...")
    
    # Step 3: Verify imports work
    print(f"\n{'='*70}")
    print("Step 2: Verifying imports")
    print(f"{'='*70}")
    
    try:
        import mayskull
        print(f"✓ mayskull v{mayskull.__version__} imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import mayskull: {e}")
        print("\nTroubleshooting:")
        print("  1. Ensure you're in a virtual environment")
        print("  2. Try: pip install -e . --force-reinstall")
        return 1
    
    # Step 4: Check CLI
    print(f"\n{'='*70}")
    print("Step 3: Verifying CLI")
    print(f"{'='*70}")
    
    result = subprocess.run(
        [sys.executable, "-m", "mayskull.cli", "info"],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        print("✓ CLI working")
        print(result.stdout)
    else:
        print("⚠ CLI had issues (this is non-critical)")
    
    # Step 5: Copy environment template
    env_file = root / ".env"
    env_template = root / ".env.template"
    
    if not env_file.exists() and env_template.exists():
        print(f"\n{'='*70}")
        print("Step 4: Creating .env file")
        print(f"{'='*70}")
        
        import shutil
        shutil.copy(env_template, env_file)
        print(f"✓ Created .env from template")
        print(f"\n⚠ IMPORTANT: Edit .env and add your API keys!")
    
    # Final verification
    print(f"\n{'='*70}")
    print("Step 5: Running ecosystem verification")
    print(f"{'='*70}")
    
    result = subprocess.run(
        [sys.executable, "scripts/verify_ecosystem.py"],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    
    if result.returncode == 0:
        print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║              ✓ MaySkull Core Setup Complete!                     ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

Next steps:
  1. Edit .env with your API keys
  2. Run: mayskull info
  3. Run: mayskull audit
  4. Run tests: pytest tests/ -v

Documentation:
  - QUICKSTART.md - 5-minute tutorial
  - INSTALLATION_GUIDE.md - Detailed setup
  - README.md - Overview and usage

Happy building! 🚀
        """)
        return 0
    else:
        print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║         ⚠ Setup completed with warnings                          ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

Some checks failed. Review the output above.
The system may still be usable, but review any errors.

For help, see INSTALLATION_GUIDE.md
        """)
        return 1

if __name__ == "__main__":
    sys.exit(main())
