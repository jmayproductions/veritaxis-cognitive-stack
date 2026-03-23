"""
Blender Agent Build Verification & System Check
================================================

Comprehensive validation of the Blender Agent framework.
"""

import sys
import importlib
from pathlib import Path
from typing import Dict, List, Tuple

# ANSI color codes
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class BlenderAgentVerifier:
    """Comprehensive build verification system"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        self.results: List[Tuple[str, bool, str]] = []
    
    def check(self, name: str, test_func, *args, **kwargs) -> bool:
        """Run a verification check"""
        try:
            result = test_func(*args, **kwargs)
            if result:
                self.passed += 1
                self.results.append((name, True, ""))
                print(f"{Colors.GREEN}✓{Colors.RESET} {name}")
                return True
            else:
                self.failed += 1
                self.results.append((name, False, "Check returned False"))
                print(f"{Colors.RED}✗{Colors.RESET} {name}")
                return False
        except Exception as e:
            self.failed += 1
            self.results.append((name, False, str(e)))
            print(f"{Colors.RED}✗{Colors.RESET} {name}: {e}")
            return False
    
    def warn(self, message: str):
        """Print warning"""
        self.warnings += 1
        print(f"{Colors.YELLOW}⚠{Colors.RESET} {message}")
    
    def section(self, title: str):
        """Print section header"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{title.center(70)}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    
    def summary(self):
        """Print verification summary"""
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\n{Colors.BOLD}{'='*70}{Colors.RESET}")
        print(f"{Colors.BOLD}BUILD VERIFICATION SUMMARY{Colors.RESET}".center(80))
        print(f"{Colors.BOLD}{'='*70}{Colors.RESET}")
        
        print(f"\n{Colors.GREEN}Passed:{Colors.RESET}   {self.passed}")
        print(f"{Colors.RED}Failed:{Colors.RESET}   {self.failed}")
        print(f"{Colors.YELLOW}Warnings:{Colors.RESET} {self.warnings}")
        print(f"{Colors.CYAN}Pass Rate:{Colors.RESET} {pass_rate:.1f}%\n")
        
        if self.failed == 0:
            print(f"{Colors.GREEN}{Colors.BOLD}🎉 BUILD VERIFICATION COMPLETE - ALL CHECKS PASSED{Colors.RESET}")
            print(f"{Colors.GREEN}System is ready for production deployment{Colors.RESET}\n")
            return True
        else:
            print(f"{Colors.RED}{Colors.BOLD}❌ BUILD VERIFICATION FAILED{Colors.RESET}")
            print(f"{Colors.RED}Please review failed checks above{Colors.RESET}\n")
            return False


def verify_core_imports():
    """Verify all core modules can be imported"""
    try:
        from blender_agent.core import (
            BlenderAgent, ModuleRegistry, CommandProtocol,
            ValidationEngine, HeadlessExecutor, AgentLogger,
            BlenderState, CacheManager, BlenderVersionManager, get_logger
        )
        return True
    except ImportError as e:
        print(f"   Import error: {e}")
        return False


def verify_module_imports():
    """Verify all module imports"""
    modules = [
        'scene_module', 'material_module', 'animation_module',
        'camera_array_module', 'render_module', 'dataset_capture_module',
        'geometry_nodes_module', 'export_module', 'rigging_module',
        'pixel_shader_module', 'validation_module', 'recovery_module',
        'asset_import_module', 'lighting_module', 'post_process_module'
    ]
    
    for module_name in modules:
        try:
            importlib.import_module(f'blender_agent.modules.{module_name}')
        except ImportError as e:
            print(f"   Failed to import {module_name}: {e}")
            return False
    
    return True


def verify_registry_modules():
    """Verify module registry configuration"""
    from blender_agent.core.registry import ModuleRegistry
    
    # Check all builtin modules are registered
    expected_modules = {
        'scene', 'material', 'animation', 'camera_array', 'render',
        'dataset_capture', 'geometry_nodes', 'export', 'rigging',
        'pixel_shader', 'validation', 'recovery', 'asset_import',
        'lighting', 'post_process'
    }
    
    registered = set(ModuleRegistry.BUILTIN_MODULES.keys())
    missing = expected_modules - registered
    
    if missing:
        print(f"   Missing modules: {missing}")
        return False
    
    return True


def verify_command_protocol():
    """Verify command protocol schemas"""
    from blender_agent.core.protocol import CommandProtocol
    
    protocol = CommandProtocol()
    
    # Check major command categories exist
    expected_categories = [
        'SCENE', 'OBJECT', 'MATERIAL', 'ANIMATION',
        'CAMERA', 'RENDER', 'EXPORT', 'DATASET'
    ]
    
    for category in expected_categories:
        if category not in protocol.COMMAND_SCHEMAS:
            print(f"   Missing category: {category}")
            return False
    
    # Count total commands
    total_commands = sum(len(cmds) for cmds in protocol.COMMAND_SCHEMAS.values())
    
    if total_commands < 30:
        print(f"   Too few commands: {total_commands} (expected 30+)")
        return False
    
    return True


def verify_logger():
    """Verify logging system"""
    from blender_agent.core.logger import AgentLogger, get_logger
    
    logger = get_logger()
    
    # Test basic logging
    logger.info("Test log message")
    logger.debug("Debug message")
    
    # Test timer
    logger.start_timer("test")
    duration = logger.stop_timer("test")
    
    return duration >= 0


def verify_state_manager():
    """Verify state management"""
    from blender_agent.core.state import BlenderState, ObjectState, SceneSnapshot
    
    state = BlenderState()
    
    # Test snapshot creation
    snapshot = state.create_snapshot("test_snapshot")
    
    # Test object state
    obj_state = ObjectState(name="TestCube", type="MESH")
    state.update_object(obj_state)
    
    # Test retrieval
    retrieved = state.get_object("TestCube")
    
    return retrieved is not None and retrieved.name == "TestCube"


def verify_cache_manager():
    """Verify cache system"""
    from blender_agent.core.cache import CacheManager
    
    cache = CacheManager()
    
    # Test set/get
    cache.set("test_key", {"value": 42})
    result = cache.get("test_key")
    
    if result != {"value": 42}:
        return False
    
    # Test stats
    stats = cache.get_stats()
    
    return stats['hits'] > 0


def verify_version_manager():
    """Verify version detection"""
    from blender_agent.core.version_manager import BlenderVersionManager
    
    manager = BlenderVersionManager()
    
    # Try to find installations (may be empty if Blender not installed)
    installations = manager.find_installations()
    
    # This is okay to be empty - just verify it doesn't crash
    return True


def count_files():
    """Count implementation files"""
    root = Path(__file__).parent
    
    counts = {
        'core': len(list((root / 'core').glob('*.py'))),
        'modules': len(list((root / 'modules').glob('*.py'))),
        'examples': len(list((root / 'examples').glob('*'))) if (root / 'examples').exists() else 0,
        'total_python': len(list(root.rglob('*.py')))
    }
    
    return counts


def verify_documentation():
    """Verify documentation files exist"""
    root = Path(__file__).parent
    
    required_docs = [
        'README.md',
        'runner.py'
    ]
    
    for doc in required_docs:
        if not (root / doc).exists():
            print(f"   Missing: {doc}")
            return False
    
    return True


def verify_module_specs():
    """Verify all modules have proper specs"""
    from blender_agent.core.registry import ModuleRegistry
    
    class MockAgent:
        def _run_blender_script(self, script):
            return ""
    
    agent = MockAgent()
    registry = ModuleRegistry(agent)
    
    # Try to load all modules
    for module_name in ModuleRegistry.BUILTIN_MODULES.keys():
        try:
            module = registry.get_module(module_name)
            spec = module.get_spec()
            
            # Verify spec has required fields
            if not spec.name or not spec.commands:
                print(f"   Module {module_name} has invalid spec")
                return False
                
        except Exception as e:
            print(f"   Failed to load module {module_name}: {e}")
            return False
    
    return True


def main():
    """Run full verification suite"""
    verifier = BlenderAgentVerifier()
    
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}BLENDER AGENT BUILD VERIFICATION{Colors.RESET}".center(80))
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*70}{Colors.RESET}\n")
    
    # Core System Checks
    verifier.section("Core System Verification")
    verifier.check("Core module imports", verify_core_imports)
    verifier.check("Module imports", verify_module_imports)
    verifier.check("Module registry", verify_registry_modules)
    verifier.check("Command protocol", verify_command_protocol)
    verifier.check("Module specifications", verify_module_specs)
    
    # Component Checks
    verifier.section("Component Verification")
    verifier.check("Logger system", verify_logger)
    verifier.check("State manager", verify_state_manager)
    verifier.check("Cache manager", verify_cache_manager)
    verifier.check("Version manager", verify_version_manager)
    
    # Documentation & Structure
    verifier.section("Documentation & Structure")
    verifier.check("Documentation files", verify_documentation)
    
    # File Count Statistics
    verifier.section("Implementation Statistics")
    counts = count_files()
    
    print(f"Core modules:      {counts['core']} files")
    print(f"Feature modules:   {counts['modules']} files")
    print(f"Example files:     {counts['examples']} files")
    print(f"Total Python files: {counts['total_python']} files")
    
    # Module Count
    from blender_agent.core.registry import ModuleRegistry
    print(f"\nRegistered modules: {len(ModuleRegistry.BUILTIN_MODULES)}")
    
    # Command Count
    from blender_agent.core.protocol import CommandProtocol
    protocol = CommandProtocol()
    total_commands = sum(len(cmds) for cmds in protocol.COMMAND_SCHEMAS.values())
    print(f"Total commands:     {total_commands}")
    
    # Final Summary
    success = verifier.summary()
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
