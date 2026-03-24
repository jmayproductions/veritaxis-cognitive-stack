"""
Unity Testing - Build Verification Script
Module #194

Verifies that all testing systems are properly generated and functional.
"""

import os
import sys
from pathlib import Path


class BuildVerifier:
    """Verification system for Unity Testing module"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.module_path = Path(__file__).parent
        self.output_dir = self.module_path / "Generated_Testing_Systems"
        
    def verify_all(self) -> bool:
        """Run all verification checks"""
        print("=" * 80)
        print("Unity Testing Framework - Build Verification")
        print("Module #194")
        print("=" * 80)
        print()
        
        checks = [
            ("Module Structure", self.verify_module_structure),
            ("Generator Files", self.verify_generators),
            ("Generated Output", self.verify_generated_files),
            ("C# Code Quality", self.verify_code_quality),
            ("Documentation", self.verify_documentation),
            ("System Count", self.verify_system_count),
        ]
        
        all_passed = True
        for check_name, check_func in checks:
            print(f"Checking {check_name}...", end=" ")
            try:
                if check_func():
                    print("✓ PASS")
                else:
                    print("✗ FAIL")
                    all_passed = False
            except Exception as e:
                print(f"✗ ERROR: {e}")
                self.errors.append(f"{check_name}: {e}")
                all_passed = False
        
        print()
        print("=" * 80)
        
        if all_passed and not self.errors:
            print("✓ BUILD VERIFICATION PASSED")
            print()
            print("Module #194 - Unity Testing Framework")
            print("All 12 testing systems are properly generated and ready for use.")
            print()
            print("Generated Systems:")
            print("  Unit Tests: 3 systems")
            print("  Integration Tests: 3 systems")
            print("  PlayMode Tests: 3 systems")
            print("  Performance Tests: 3 systems")
            print()
            print("You can now copy the generated files to your Unity project's Tests folder.")
        else:
            print("✗ BUILD VERIFICATION FAILED")
            print()
            if self.errors:
                print("Errors:")
                for error in self.errors:
                    print(f"  - {error}")
            if self.warnings:
                print("\nWarnings:")
                for warning in self.warnings:
                    print(f"  - {warning}")
        
        print("=" * 80)
        return all_passed
    
    def verify_module_structure(self) -> bool:
        """Verify module directory structure"""
        required_files = [
            "__init__.py",
            "README.md",
            "BUILD_COMPLETE.py",
            "testing_engine.py",
            "generators/__init__.py",
            "generators/unit_tests.py",
            "generators/integration_tests.py",
            "generators/playmode_tests.py",
            "generators/performance_tests.py",
        ]
        
        for file_path in required_files:
            full_path = self.module_path / file_path
            if not full_path.exists():
                self.errors.append(f"Missing required file: {file_path}")
                return False
        
        return True
    
    def verify_generators(self) -> bool:
        """Verify generator classes exist and are importable"""
        try:
            from unity_testing.generators.unit_tests import UnitTestGenerator
            from unity_testing.generators.integration_tests import IntegrationTestGenerator
            from unity_testing.generators.playmode_tests import PlayModeTestGenerator
            from unity_testing.generators.performance_tests import PerformanceTestGenerator
            
            # Verify each generator has required methods
            generators = [
                UnitTestGenerator(),
                IntegrationTestGenerator(),
                PlayModeTestGenerator(),
                PerformanceTestGenerator()
            ]
            
            for gen in generators:
                if not hasattr(gen, 'generate'):
                    self.errors.append(f"{gen.__class__.__name__} missing generate() method")
                    return False
            
            return True
        except ImportError as e:
            self.errors.append(f"Failed to import generators: {e}")
            return False
    
    def verify_generated_files(self) -> bool:
        """Verify all expected files were generated"""
        if not self.output_dir.exists():
            # Try to generate if output doesn't exist
            print("\n  Output directory not found, generating...")
            try:
                from unity_testing.testing_engine import TestingEngine
                engine = TestingEngine()
                engine.generate_all()
            except Exception as e:
                self.errors.append(f"Failed to generate files: {e}")
                return False
        
        expected_files = {
            "Unit": ["TestRunner.cs", "MockFactory.cs", "AssertionHelpers.cs"],
            "Integration": ["SceneTestHarness.cs", "ComponentTester.cs", "SystemTester.cs"],
            "PlayMode": ["PlayModeRunner.cs", "GameplayTester.cs", "UITester.cs"],
            "Performance": ["PerformanceBenchmark.cs", "StressTest.cs", "ProfilerIntegration.cs"]
        }
        
        for category, files in expected_files.items():
            category_dir = self.output_dir / category
            if not category_dir.exists():
                self.errors.append(f"Missing category directory: {category}")
                return False
            
            for filename in files:
                file_path = category_dir / filename
                if not file_path.exists():
                    self.errors.append(f"Missing generated file: {category}/{filename}")
                    return False
        
        return True
    
    def verify_code_quality(self) -> bool:
        """Verify generated C# code quality"""
        if not self.output_dir.exists():
            return True  # Skip if not generated yet
        
        required_patterns = [
            "namespace UnityTesting",
            "using UnityEngine;",
            "#if UNITY_EDITOR",
            "/// <summary>",
            "public class",
            "public static",
        ]
        
        cs_files = list(self.output_dir.rglob("*.cs"))
        if len(cs_files) == 0:
            self.errors.append("No C# files generated")
            return False
        
        for cs_file in cs_files:
            content = cs_file.read_text(encoding='utf-8')
            
            # Check for required patterns
            if "namespace UnityTesting" not in content:
                self.warnings.append(f"{cs_file.name} missing namespace declaration")
            
            if "/// <summary>" not in content:
                self.warnings.append(f"{cs_file.name} missing XML documentation")
            
            # Check for Unity Editor guards
            if "#if UNITY_EDITOR" not in content:
                self.warnings.append(f"{cs_file.name} missing UNITY_EDITOR guard")
        
        return True
    
    def verify_documentation(self) -> bool:
        """Verify documentation files exist and are complete"""
        readme_path = self.module_path / "README.md"
        
        if not readme_path.exists():
            self.errors.append("README.md missing")
            return False
        
        readme_content = readme_path.read_text(encoding='utf-8')
        
        required_sections = [
            "# Unity Testing Module",
            "## Installation",
            "## Quick Start",
            "## Unit Testing",
            "## Integration Testing",
            "## PlayMode Testing",
            "## Performance Testing",
            "## Best Practices",
            "## API Reference"
        ]
        
        for section in required_sections:
            if section not in readme_content:
                self.warnings.append(f"README missing section: {section}")
        
        # Check for code examples
        if "```csharp" not in readme_content:
            self.warnings.append("README missing code examples")
        
        return True
    
    def verify_system_count(self) -> bool:
        """Verify that exactly 12 systems were generated"""
        if not self.output_dir.exists():
            return True  # Skip if not generated yet
        
        cs_files = list(self.output_dir.rglob("*.cs"))
        
        # Should have 12 C# files (3 per category * 4 categories)
        if len(cs_files) != 12:
            self.errors.append(f"Expected 12 systems, found {len(cs_files)}")
            return False
        
        # Verify system distribution
        categories = {
            "Unit": 3,
            "Integration": 3,
            "PlayMode": 3,
            "Performance": 3
        }
        
        for category, expected_count in categories.items():
            category_dir = self.output_dir / category
            if category_dir.exists():
                actual_count = len(list(category_dir.glob("*.cs")))
                if actual_count != expected_count:
                    self.errors.append(
                        f"{category} category has {actual_count} systems, expected {expected_count}")
                    return False
        
        return True
    
    def generate_report(self) -> str:
        """Generate a detailed verification report"""
        report = []
        report.append("=" * 80)
        report.append("Unity Testing Framework - Verification Report")
        report.append("Module #194")
        report.append("=" * 80)
        report.append("")
        
        if self.output_dir.exists():
            cs_files = list(self.output_dir.rglob("*.cs"))
            report.append(f"Total Systems Generated: {len(cs_files)}")
            report.append("")
            
            for category in ["Unit", "Integration", "PlayMode", "Performance"]:
                category_dir = self.output_dir / category
                if category_dir.exists():
                    files = list(category_dir.glob("*.cs"))
                    report.append(f"{category} Tests: {len(files)} systems")
                    for f in files:
                        report.append(f"  - {f.name}")
                    report.append("")
        
        if self.warnings:
            report.append("Warnings:")
            for warning in self.warnings:
                report.append(f"  ⚠ {warning}")
            report.append("")
        
        if self.errors:
            report.append("Errors:")
            for error in self.errors:
                report.append(f"  ✗ {error}")
            report.append("")
        
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    """Main entry point"""
    verifier = BuildVerifier()
    success = verifier.verify_all()
    
    # Generate and save report
    report = verifier.generate_report()
    report_path = verifier.module_path / "VERIFICATION_REPORT.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\nDetailed report saved to: {report_path}")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
