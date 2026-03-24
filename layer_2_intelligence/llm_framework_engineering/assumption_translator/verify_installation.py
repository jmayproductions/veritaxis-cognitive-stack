#!/usr/bin/env python3
"""
AST Framework - Installation & Environment Verification

Run this script to verify that the AST framework is properly installed
and all dependencies are available.

Usage:
    python verify_installation.py
    
Exit Codes:
    0 = All checks passed ✅
    1 = One or more checks failed ❌
"""

import sys
import os
from pathlib import Path

class VerificationResult:
    def __init__(self):
        self.checks = []
        self.passed = 0
        self.failed = 0
    
    def add_check(self, name: str, passed: bool, message: str = ""):
        status = "✅" if passed else "❌"
        self.checks.append((status, name, message))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
    
    def print_report(self):
        print("\n" + "="*70)
        print("AST Framework - Installation Verification Report")
        print("="*70 + "\n")
        
        for status, name, message in self.checks:
            if message:
                print(f"{status} {name}")
                print(f"  └─ {message}")
            else:
                print(f"{status} {name}")
        
        print("\n" + "="*70)
        print(f"Results: {self.passed} passed, {self.failed} failed")
        print("="*70 + "\n")
        
        if self.failed == 0:
            print("🎉 All checks passed! AST is ready to use.\n")
            print("Next steps:")
            print("  1. Copy .env.example to .env")
            print("  2. Add your ANTHROPIC_API_KEY to .env")
            print("  3. Run: ast init my-system 1.0.0")
            print("  4. Run: ast run my-system")
        else:
            print(f"⚠️  {self.failed} check(s) failed. See details above.\n")
        
        return self.failed == 0

def verify_python_version():
    """Check Python version >= 3.8"""
    version = sys.version_info
    passed = version.major > 3 or (version.major == 3 and version.minor >= 8)
    message = f"Python {version.major}.{version.minor}.{version.micro}"
    return passed, message

def verify_package_installed():
    """Check if assumption_to_system_translator is installed"""
    try:
        import assumption_to_system_translator
        version = getattr(assumption_to_system_translator, '__version__', 'unknown')
        return True, f"Version {version}"
    except ImportError as e:
        return False, f"ImportError: {e}"

def verify_cli_command():
    """Check if 'ast' command is available"""
    try:
        from assumption_to_system_translator.workflow_cli import main
        return True, "CLI entry point accessible"
    except ImportError as e:
        return False, f"Cannot import CLI: {e}"

def verify_dependencies():
    """Check if core dependencies are installed"""
    dependencies = {
        'anthropic': 'Claude API client',
        'dotenv': 'Environment variable loader',
        'pydantic': 'Data validation library'
    }
    
    results = {}
    for pkg, description in dependencies.items():
        try:
            module = __import__(pkg)
            version = getattr(module, '__version__', 'installed')
            results[pkg] = (True, f"{description} (v{version})")
        except ImportError:
            results[pkg] = (False, f"{description} NOT FOUND")
    
    return results

def verify_config_modules():
    """Check if config and logging modules are available"""
    modules = ['logging_config', 'config']
    results = {}
    
    for module_name in modules:
        try:
            module = __import__(f'assumption_to_system_translator.{module_name}', fromlist=[module_name])
            results[module_name] = (True, "Module loaded successfully")
        except ImportError as e:
            results[module_name] = (False, str(e))
    
    return results

def verify_env_file():
    """Check if .env.example exists"""
    env_example = Path('.env.example')
    if env_example.exists():
        return True, ".env.example found"
    else:
        return False, ".env.example not found in current directory"

def verify_api_key():
    """Check if ANTHROPIC_API_KEY is configured"""
    api_key = os.environ.get('ANTHROPIC_API_KEY')
    
    if api_key:
        # Show first and last 4 chars for security
        masked = f"{api_key[:4]}...{api_key[-4:]}"
        return True, f"API key configured ({masked})"
    else:
        return False, "ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key."

def verify_imports():
    """Check if all major components can be imported"""
    components = [
        'Assumption',
        'SystemLogic',
        'FailureTaxonomy',
        'DegradationStrategy',
        'TelemetryDomain',
        'SystemContract',
        'WorkflowOrchestrator',
        'WorkflowCLI',
    ]
    
    results = {}
    try:
        import assumption_to_system_translator as ast
        for component in components:
            if hasattr(ast, component):
                results[component] = (True, "Importable")
            else:
                results[component] = (False, "Not found in module")
    except Exception as e:
        for component in components:
            results[component] = (False, str(e))
    
    return results

def verify_logging_setup():
    """Check if logging can be configured"""
    try:
        from assumption_to_system_translator import setup_logging, get_logger
        logger = get_logger(__name__)
        return True, "Logging infrastructure available"
    except Exception as e:
        return False, f"Logging error: {e}"

def verify_config_loading():
    """Check if configuration can be loaded"""
    try:
        from assumption_to_system_translator import ConfigManager
        # Try to create a config object (will use env variables)
        config = ConfigManager()
        return True, "Configuration management working"
    except Exception as e:
        return False, f"Configuration error: {e}"

def main():
    result = VerificationResult()
    
    print("\n🔍 Verifying AST Framework Installation...\n")
    
    # Python version
    passed, message = verify_python_version()
    result.add_check("Python Version", passed, message)
    
    # Core package
    passed, message = verify_package_installed()
    result.add_check("AST Package", passed, message)
    
    # CLI command
    passed, message = verify_cli_command()
    result.add_check("CLI Entry Point", passed, message)
    
    # Dependencies
    print("\nChecking Dependencies:")
    deps = verify_dependencies()
    for pkg, (passed, message) in deps.items():
        result.add_check(f"  {pkg}", passed, message)
    
    # Config modules
    print("\nChecking Infrastructure Modules:")
    modules = verify_config_modules()
    for module, (passed, message) in modules.items():
        result.add_check(f"  {module}", passed, message)
    
    # Logging setup
    passed, message = verify_logging_setup()
    result.add_check("Logging Infrastructure", passed, message)
    
    # Configuration loading
    passed, message = verify_config_loading()
    result.add_check("Configuration System", passed, message)
    
    # .env file
    passed, message = verify_env_file()
    result.add_check(".env.example Template", passed, message)
    
    # API key
    print("\nChecking Configuration:")
    passed, message = verify_api_key()
    result.add_check("  ANTHROPIC_API_KEY", passed, message)
    
    # Component imports
    print("\nChecking Component Imports:")
    components = verify_imports()
    for component, (passed, message) in components.items():
        result.add_check(f"  {component}", passed, message)
    
    # Print final report
    success = result.print_report()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
