"""
Build Verification Script for Unity Implementation Intelligence Module #158

Verifies that all components are properly installed and functional.
"""

import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))


def check_file_exists(filepath: Path) -> Tuple[bool, str]:
    """Check if a file exists"""
    if filepath.exists():
        size_kb = filepath.stat().st_size / 1024
        return True, f"✅ {filepath.name} ({size_kb:.1f} KB)"
    return False, f"❌ {filepath.name} MISSING"


def verify_directory_structure() -> Dict[str, bool]:
    """Verify all required directories exist"""
    
    print("\n" + "=" * 80)
    print("DIRECTORY STRUCTURE VERIFICATION")
    print("=" * 80)
    
    base_path = Path(__file__).parent.parent
    
    required_dirs = [
        "generators",
        "mappers",
        "templates",
        "examples"
    ]
    
    results = {}
    for dir_name in required_dirs:
        dir_path = base_path / dir_name
        exists = dir_path.exists()
        results[dir_name] = exists
        status = "✅" if exists else "❌"
        print(f"{status} {dir_name}/")
    
    return results


def verify_core_files() -> Dict[str, bool]:
    """Verify all core Python files exist"""
    
    print("\n" + "=" * 80)
    print("CORE FILES VERIFICATION")
    print("=" * 80)
    
    base_path = Path(__file__).parent.parent
    
    required_files = {
        "Engine": base_path / "engine.py",
        "Init": base_path / "__init__.py",
        "README": base_path / "README.md",
        "CSharp Generator": base_path / "generators" / "csharp_generator.py",
        "Project Scaffolder": base_path / "generators" / "project_scaffolder.py",
        "Component Mapper": base_path / "mappers" / "component_mapper.py",
        "Example Integration": base_path / "examples" / "example_integration.py",
        "Examples README": base_path / "examples" / "README_EXAMPLES.md",
    }
    
    results = {}
    total_size = 0
    
    for name, filepath in required_files.items():
        exists, msg = check_file_exists(filepath)
        results[name] = exists
        print(msg)
        if exists:
            total_size += filepath.stat().st_size
    
    print(f"\n📦 Total Size: {total_size / 1024:.1f} KB")
    
    return results


def verify_imports() -> Dict[str, bool]:
    """Verify all modules can be imported"""
    
    print("\n" + "=" * 80)
    print("IMPORT VERIFICATION")
    print("=" * 80)
    
    results = {}
    
    # Test imports
    imports_to_test = [
        ("UnityImplementationEngine", "from unity_implementation_intelligence import UnityImplementationEngine"),
        ("CSharpGenerator", "from unity_implementation_intelligence.generators.csharp_generator import CSharpGenerator"),
        ("ProjectScaffolder", "from unity_implementation_intelligence.generators.project_scaffolder import ProjectScaffolder"),
        ("ComponentMapper", "from unity_implementation_intelligence.mappers.component_mapper import ComponentMapper"),
        ("UnityScript", "from unity_implementation_intelligence.generators.csharp_generator import UnityScript"),
        ("ComponentPattern", "from unity_implementation_intelligence.mappers.component_mapper import ComponentPattern"),
    ]
    
    for name, import_statement in imports_to_test:
        try:
            exec(import_statement)
            results[name] = True
            print(f"✅ {name}")
        except ImportError as e:
            results[name] = False
            print(f"❌ {name}: {e}")
        except Exception as e:
            results[name] = False
            print(f"❌ {name}: Unexpected error - {e}")
    
    return results


def verify_functionality() -> Dict[str, bool]:
    """Test basic functionality of core components"""
    
    print("\n" + "=" * 80)
    print("FUNCTIONALITY VERIFICATION")
    print("=" * 80)
    
    results = {}
    
    try:
        from unity_implementation_intelligence import UnityImplementationEngine
        
        # Test 1: Engine initialization
        try:
            engine = UnityImplementationEngine()
            results["Engine Init"] = True
            print("✅ UnityImplementationEngine initialization")
        except Exception as e:
            results["Engine Init"] = False
            print(f"❌ UnityImplementationEngine initialization: {e}")
        
        # Test 2: CSharpGenerator
        try:
            from unity_implementation_intelligence.generators.csharp_generator import CSharpGenerator
            
            gen = CSharpGenerator()
            script = gen.generate_health_system(max_health=100)
            
            # Verify script structure
            assert script.filename == "HealthSystem.cs"
            assert "IDamageable" in script.code
            assert "UnityEvent" in script.code
            
            results["CSharpGenerator"] = True
            print("✅ CSharpGenerator functionality")
        except Exception as e:
            results["CSharpGenerator"] = False
            print(f"❌ CSharpGenerator functionality: {e}")
        
        # Test 3: ComponentMapper
        try:
            from unity_implementation_intelligence.mappers.component_mapper import ComponentMapper
            
            mapper = ComponentMapper()
            mappings = mapper.map_player_mechanics(["movement", "jump"])
            
            assert len(mappings) > 0
            assert mappings[0].mechanic_name == "Player Core"
            
            # Test architecture recommendation
            arch = mapper.recommend_architecture(game_genre="platformer", scope="medium")
            assert "core_pattern" in arch
            assert "recommended_patterns" in arch
            
            results["ComponentMapper"] = True
            print("✅ ComponentMapper functionality")
        except Exception as e:
            results["ComponentMapper"] = False
            print(f"❌ ComponentMapper functionality: {e}")
        
        # Test 4: ProjectScaffolder
        try:
            from unity_implementation_intelligence.generators.project_scaffolder import ProjectScaffolder
            
            scaffolder = ProjectScaffolder()
            # Test manifest generation
            manifest = scaffolder._generate_manifest(game_type="2D")
            
            assert "dependencies" in manifest
            assert "com.unity.inputsystem" in manifest["dependencies"]
            
            results["ProjectScaffolder"] = True
            print("✅ ProjectScaffolder functionality")
        except Exception as e:
            results["ProjectScaffolder"] = False
            print(f"❌ ProjectScaffolder functionality: {e}")
        
        # Test 5: Full workflow (without writing files)
        try:
            mechanics = engine._infer_mechanics("A platformer with jump and dash")
            assert "jump" in mechanics or "movement" in mechanics
            
            genre = engine._infer_genre("A roguelike dungeon crawler")
            assert genre in ["roguelike", "rpg", "action"]
            
            results["Workflow"] = True
            print("✅ Full workflow logic")
        except Exception as e:
            results["Workflow"] = False
            print(f"❌ Full workflow logic: {e}")
            
    except ImportError as e:
        print(f"❌ Cannot import UnityImplementationEngine: {e}")
        results["All Functionality"] = False
    
    return results


def verify_code_quality() -> Dict[str, bool]:
    """Check code quality metrics"""
    
    print("\n" + "=" * 80)
    print("CODE QUALITY VERIFICATION")
    print("=" * 80)
    
    base_path = Path(__file__).parent.parent
    results = {}
    
    python_files = [
        base_path / "engine.py",
        base_path / "generators" / "csharp_generator.py",
        base_path / "generators" / "project_scaffolder.py",
        base_path / "mappers" / "component_mapper.py",
    ]
    
    total_lines = 0
    total_docstrings = 0
    total_classes = 0
    total_functions = 0
    
    for filepath in python_files:
        if filepath.exists():
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                
                total_lines += len(lines)
                total_docstrings += content.count('"""')
                total_classes += content.count('class ')
                total_functions += content.count('def ')
    
    print(f"📊 Total Lines of Code: {total_lines}")
    print(f"📝 Total Docstrings: {total_docstrings // 2}")  # Each docstring has two """
    print(f"🏗️ Total Classes: {total_classes}")
    print(f"⚙️ Total Functions/Methods: {total_functions}")
    
    # Check for basic quality indicators
    results["Lines of Code"] = total_lines > 1500  # Expecting ~1850 lines
    results["Documentation"] = (total_docstrings // 2) > 20  # Should have docstrings
    results["Classes"] = total_classes > 5  # Multiple classes
    results["Functions"] = total_functions > 30  # Many methods
    
    print(f"\n✅ Code Quality: {'PASS' if all(results.values()) else 'NEEDS IMPROVEMENT'}")
    
    return results


def verify_integration() -> Dict[str, bool]:
    """Verify integration with other modules"""
    
    print("\n" + "=" * 80)
    print("INTEGRATION VERIFICATION")
    print("=" * 80)
    
    results = {}
    
    # Test game_design_intelligence integration (optional)
    try:
        from game_design_intelligence import GameDesignEngine
        results["game_design_intelligence"] = True
        print("✅ game_design_intelligence available (optional integration)")
    except ImportError:
        results["game_design_intelligence"] = False
        print("⚠️ game_design_intelligence not found (optional)")
    
    # Test physics_math_intelligence integration (optional)
    try:
        from physics_math_intelligence import PhysicsMathEngine
        results["physics_math_intelligence"] = True
        print("✅ physics_math_intelligence available (optional integration)")
    except ImportError:
        results["physics_math_intelligence"] = False
        print("⚠️ physics_math_intelligence not found (optional)")
    
    # Test that module works standalone
    try:
        from unity_implementation_intelligence import UnityImplementationEngine
        engine = UnityImplementationEngine()
        results["Standalone"] = True
        print("✅ Module works standalone (without optional integrations)")
    except Exception as e:
        results["Standalone"] = False
        print(f"❌ Module does not work standalone: {e}")
    
    return results


def generate_report(all_results: Dict[str, Dict[str, bool]]) -> None:
    """Generate final verification report"""
    
    print("\n" + "=" * 80)
    print("FINAL VERIFICATION REPORT")
    print("=" * 80)
    
    total_tests = 0
    passed_tests = 0
    
    for category, results in all_results.items():
        category_passed = sum(results.values())
        category_total = len(results)
        total_tests += category_total
        passed_tests += category_passed
        
        status = "✅ PASS" if category_passed == category_total else "⚠️ PARTIAL" if category_passed > 0 else "❌ FAIL"
        print(f"\n{status} {category}: {category_passed}/{category_total}")
        
        if category_passed < category_total:
            # Show failed tests
            for test_name, result in results.items():
                if not result:
                    print(f"  ❌ {test_name}")
    
    print("\n" + "=" * 80)
    success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
    print(f"OVERALL: {passed_tests}/{total_tests} tests passed ({success_rate:.1f}%)")
    print("=" * 80)
    
    if success_rate == 100:
        print("\n🎉 ALL TESTS PASSED! Module #158 is fully functional.")
        print("\n✨ Unity Implementation Intelligence is ready for use!")
        print("\n📚 Next Steps:")
        print("   1. Run examples: python examples/example_integration.py")
        print("   2. Read documentation: README.md")
        print("   3. Generate your first Unity project!")
    elif success_rate >= 80:
        print("\n✅ MOST TESTS PASSED. Module is functional with minor issues.")
        print("⚠️ Review failed tests above for details.")
    else:
        print("\n❌ CRITICAL ISSUES DETECTED. Module may not function correctly.")
        print("🔧 Please review failed tests and fix issues.")


def main():
    """Run all verification tests"""
    
    print("\n" + "=" * 80)
    print(" UNITY IMPLEMENTATION INTELLIGENCE - BUILD VERIFICATION")
    print(" Module #158")
    print("=" * 80)
    
    all_results = {}
    
    # Run all verification tests
    all_results["Directory Structure"] = verify_directory_structure()
    all_results["Core Files"] = verify_core_files()
    all_results["Imports"] = verify_imports()
    all_results["Functionality"] = verify_functionality()
    all_results["Code Quality"] = verify_code_quality()
    all_results["Integration"] = verify_integration()
    
    # Generate final report
    generate_report(all_results)
    
    print("\n" + "=" * 80)
    print("Verification Complete")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
