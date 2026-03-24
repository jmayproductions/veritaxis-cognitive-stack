#!/usr/bin/env python3
"""
MaySkull Core - Complete Installation & Ecosystem Verification

This script performs a comprehensive check to ensure MaySkull_Core
is fully self-contained and ready for drop-in deployment.
"""

import sys
import os
from pathlib import Path

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

def print_header(text):
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}{text.center(70)}{RESET}")
    print(f"{BLUE}{'='*70}{RESET}\n")

def print_success(text):
    print(f"{GREEN}✓{RESET} {text}")

def print_error(text):
    print(f"{RED}✗{RESET} {text}")

def print_warning(text):
    print(f"{YELLOW}⚠{RESET} {text}")

def check_python_version():
    """Verify Python version is 3.10+"""
    version = sys.version_info
    if version >= (3, 10):
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor} (requires 3.10+)")
        return False

def check_directory_structure():
    """Verify all required directories exist"""
    root = Path(__file__).parent.parent
    required_dirs = [
        "mayskull",
        "mayskull/core",
        "mayskull/integration",
        "mayskull/common",
        "config",
        "docs",
        "scripts",
        "tests",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        full_path = root / dir_path
        if full_path.exists():
            print_success(f"Directory: {dir_path}/")
        else:
            print_error(f"Missing: {dir_path}/")
            all_exist = False
    
    return all_exist

def check_required_files():
    """Verify all required files exist"""
    root = Path(__file__).parent.parent
    required_files = [
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        ".env.template",
        ".gitignore",
        "README.md",
        "QUICKSTART.md",
        "INSTALLATION_GUIDE.md",
        "LICENSE",
        "CHANGELOG.md",
        "Dockerfile",
        "docker-compose.yml",
        "mayskull/__init__.py",
        "mayskull/cli.py",
        "mayskull/common/config.py",
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = root / file_path
        if full_path.exists():
            print_success(f"File: {file_path}")
        else:
            print_error(f"Missing: {file_path}")
            all_exist = False
    
    return all_exist

def check_package_imports():
    """Verify key package imports work"""
    imports_to_test = [
        ("mayskull", "Package root"),
        ("mayskull.common", "Common utilities"),
        ("mayskull.common.config", "Config manager"),
        ("mayskull.core", "Core logic"),
        ("mayskull.integration", "Integration layer"),
    ]
    
    all_imported = True
    for module_name, description in imports_to_test:
        try:
            __import__(module_name)
            print_success(f"{description}: {module_name}")
        except ImportError as e:
            print_error(f"{description}: {module_name} - {e}")
            all_imported = False
    
    return all_imported

def check_core_components():
    """Verify core components can be instantiated"""
    try:
        from mayskull.core.reliability import CircuitBreaker
        cb = CircuitBreaker("test-circuit")
        print_success("CircuitBreaker instantiated")
        
        from mayskull.common.config import config
        env = config.core.environment
        print_success(f"Config loaded (env: {env})")
        
        return True
    except Exception as e:
        print_error(f"Core component check failed: {e}")
        return False

def check_cli_availability():
    """Check if CLI command is available"""
    try:
        from mayskull import cli
        print_success("CLI module accessible")
        return True
    except ImportError as e:
        print_error(f"CLI not available: {e}")
        return False

def check_no_external_dependencies():
    """Verify no imports reference parent frameworks directory"""
    root = Path(__file__).parent.parent
    
    # Search for any references to S_TIER_LLM_CORE or external paths
    problematic_imports = []
    
    for py_file in root.rglob("*.py"):
        if "__pycache__" in str(py_file) or ".venv" in str(py_file):
            continue
            
        try:
            with open(py_file, 'r', encoding='utf-8') as f:
                content = f.read()
                if "S_TIER_LLM_CORE" in content and "S_TIER_LLM_CORE" not in str(py_file):
                    # Check if it's in a comment or string
                    lines = content.split('\n')
                    for i, line in enumerate(lines, 1):
                        if "S_TIER_LLM_CORE" in line and "import" in line and not line.strip().startswith("#"):
                            problematic_imports.append((str(py_file.relative_to(root)), i, line.strip()))
        except Exception:
            pass
    
    if problematic_imports:
        print_error("Found references to old S_TIER_LLM_CORE namespace:")
        for file_path, line_num, line in problematic_imports[:5]:  # Show first 5
            print(f"  {file_path}:{line_num}: {line[:60]}")
        if len(problematic_imports) > 5:
            print(f"  ... and {len(problematic_imports) - 5} more")
        return False
    else:
        print_success("No external namespace dependencies")
        return True

def main():
    print_header("MaySkull Core - Ecosystem Verification")
    
    results = {}
    
    print_header("1. Python Environment")
    results['python'] = check_python_version()
    
    print_header("2. Directory Structure")
    results['dirs'] = check_directory_structure()
    
    print_header("3. Required Files")
    results['files'] = check_required_files()
    
    print_header("4. Package Imports")
    results['imports'] = check_package_imports()
    
    print_header("5. Core Components")
    results['components'] = check_core_components()
    
    print_header("6. CLI Availability")
    results['cli'] = check_cli_availability()
    
    print_header("7. Self-Containment Check")
    results['isolated'] = check_no_external_dependencies()
    
    # Summary
    print_header("Verification Summary")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    print(f"\nChecks Passed: {passed}/{total}")
    
    if all(results.values()):
        print(f"\n{GREEN}{'='*70}{RESET}")
        print(f"{GREEN}{'SUCCESS: MaySkull Core is ready for deployment!'.center(70)}{RESET}")
        print(f"{GREEN}{'='*70}{RESET}\n")
        
        print("Next steps:")
        print("  1. Install dependencies: pip install -e .")
        print("  2. Configure environment: cp .env.template .env")
        print("  3. Verify installation: mayskull info")
        print("  4. Run tests: pytest tests/")
        
        return 0
    else:
        print(f"\n{RED}{'='*70}{RESET}")
        print(f"{RED}{'FAILED: Some checks did not pass'.center(70)}{RESET}")
        print(f"{RED}{'='*70}{RESET}\n")
        
        print("Failed checks:")
        for check, passed in results.items():
            if not passed:
                print(f"  - {check}")
        
        return 1

if __name__ == "__main__":
    sys.exit(main())
