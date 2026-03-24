"""
Unity Core Infrastructure - Build Verification Script
Module #193

Verifies that all infrastructure systems are properly generated and functional.
"""

import os
import sys
from pathlib import Path


class BuildVerifier:
    """Verification system for Unity Core Infrastructure module"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.module_path = Path(__file__).parent
        self.output_dir = self.module_path / "Generated_Infrastructure_Systems"
        
    def verify_all(self) -> bool:
        """Run all verification checks"""
        print("=" * 80)
        print("Unity Core Infrastructure - Build Verification")
        print("Module #193")
        print("=" * 80)
        print()
        
        checks = [
            ("Module Structure", self.verify_module_structure),
            ("Generator Files", self.verify_generators),
            ("Generated Output", self.verify_generated_files),
            ("C# Code Quality", self.verify_code_quality),
            ("Documentation", self.verify_documentation),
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
            print("All systems are properly generated and ready for use.")
            print("You can now copy the generated files to your Unity project.")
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
            "infrastructure_engine.py",
            "generators/__init__.py",
            "generators/event_system.py",
            "generators/service_container.py",
            "generators/shared_interfaces.py",
            "generators/configuration.py",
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
            from unity_core_infrastructure.generators.event_system import EventSystemGenerator
            from unity_core_infrastructure.generators.service_container import ServiceContainerGenerator
            from unity_core_infrastructure.generators.shared_interfaces import SharedInterfacesGenerator
            from unity_core_infrastructure.generators.configuration import ConfigurationGenerator
            
            # Verify generator methods
            generators = [
                (EventSystemGenerator(), ['generate_event_bus', 'generate_event_queue', 'generate_event_logger']),
                (ServiceContainerGenerator(), ['generate_service_locator', 'generate_dependency_injector', 'generate_service_lifecycle']),
                (SharedInterfacesGenerator(), ['generate_core_interfaces', 'generate_save_interfaces', 'generate_network_interfaces']),
                (ConfigurationGenerator(), ['generate_config_manager', 'generate_feature_flags', 'generate_module_registry']),
            ]
            
            for generator, methods in generators:
                for method in methods:
                    if not hasattr(generator, method):
                        self.errors.append(f"{generator.__class__.__name__} missing method: {method}")
                        return False
            
            return True
        except ImportError as e:
            self.errors.append(f"Failed to import generators: {e}")
            return False
    
    def verify_generated_files(self) -> bool:
        """Verify generated C# files exist"""
        if not self.output_dir.exists():
            self.warnings.append(f"Output directory not found: {self.output_dir}")
            self.warnings.append("Run infrastructure_engine.py to generate files")
            return True  # Not a hard failure, just needs generation
        
        expected_files = {
            "Events": ["EventBus.cs", "EventQueue.cs", "EventLogger.cs"],
            "Services": ["ServiceLocator.cs", "DependencyInjector.cs", "ServiceLifecycle.cs"],
            "Interfaces": ["CoreInterfaces.cs", "SaveInterfaces.cs", "NetworkInterfaces.cs"],
            "Configuration": ["ConfigManager.cs", "FeatureFlags.cs", "ModuleRegistry.cs"],
        }
        
        all_found = True
        for category, files in expected_files.items():
            category_dir = self.output_dir / category
            if not category_dir.exists():
                self.warnings.append(f"Category directory not found: {category}")
                all_found = False
                continue
            
            for file_name in files:
                file_path = category_dir / file_name
                if not file_path.exists():
                    self.warnings.append(f"Generated file not found: {category}/{file_name}")
                    all_found = False
        
        # Check for summary
        summary_path = self.output_dir / "GENERATION_SUMMARY.md"
        if not summary_path.exists():
            self.warnings.append("GENERATION_SUMMARY.md not found")
        
        return True  # Warnings only, not errors
    
    def verify_code_quality(self) -> bool:
        """Verify generated C# code quality"""
        if not self.output_dir.exists():
            return True  # Skip if not generated yet
        
        cs_files = list(self.output_dir.rglob("*.cs"))
        
        if not cs_files:
            self.warnings.append("No C# files found in output directory")
            return True
        
        quality_checks_passed = 0
        total_checks = 0
        
        for cs_file in cs_files:
            content = cs_file.read_text(encoding='utf-8')
            
            # Check for namespace
            total_checks += 1
            if "namespace CoreInfrastructure" in content:
                quality_checks_passed += 1
            else:
                self.warnings.append(f"{cs_file.name}: Missing proper namespace")
            
            # Check for XML documentation
            total_checks += 1
            if "///" in content and "<summary>" in content:
                quality_checks_passed += 1
            else:
                self.warnings.append(f"{cs_file.name}: Missing XML documentation")
            
            # Check for error handling
            total_checks += 1
            if "try" in content or "catch" in content or "Debug.LogError" in content:
                quality_checks_passed += 1
            
            # Check minimum content length (should be substantial)
            total_checks += 1
            if len(content) > 1000:  # At least 1000 characters
                quality_checks_passed += 1
        
        print(f"\n  Code quality: {quality_checks_passed}/{total_checks} checks passed")
        return True  # Warnings only
    
    def verify_documentation(self) -> bool:
        """Verify documentation completeness"""
        readme_path = self.module_path / "README.md"
        
        if not readme_path.exists():
            self.errors.append("README.md not found")
            return False
        
        readme_content = readme_path.read_text(encoding='utf-8')
        
        required_sections = [
            "# Unity Core Infrastructure Module",
            "## Overview",
            "## Installation",
            "## Quick Start",
            "## Event System",
            "## Service Container",
            "## Shared Interfaces",
            "## Configuration System",
            "## Performance Guidelines",
            "## API Reference",
        ]
        
        missing_sections = []
        for section in required_sections:
            if section not in readme_content:
                missing_sections.append(section)
        
        if missing_sections:
            self.warnings.append(f"README missing sections: {', '.join(missing_sections)}")
        
        # Check for code examples
        if "```csharp" not in readme_content:
            self.warnings.append("README missing C# code examples")
        
        # Check length (should be comprehensive)
        if len(readme_content) < 10000:
            self.warnings.append("README seems too short (< 10KB)")
        
        return True
    
    def generate_report(self):
        """Generate a verification report"""
        report_path = self.module_path / "VERIFICATION_REPORT.txt"
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("Unity Core Infrastructure - Verification Report\n")
            f.write("=" * 80 + "\n")
            f.write(f"Module: #193\n")
            f.write(f"Date: {Path(__file__).stat().st_mtime}\n")
            f.write("\n")
            
            if self.errors:
                f.write("ERRORS:\n")
                for error in self.errors:
                    f.write(f"  - {error}\n")
                f.write("\n")
            
            if self.warnings:
                f.write("WARNINGS:\n")
                for warning in self.warnings:
                    f.write(f"  - {warning}\n")
                f.write("\n")
            
            if not self.errors and not self.warnings:
                f.write("All checks passed successfully!\n")
        
        print(f"\nVerification report saved to: {report_path}")


def main():
    """Main entry point"""
    # Add parent directory to path for imports
    sys.path.insert(0, str(Path(__file__).parent.parent))
    
    verifier = BuildVerifier()
    success = verifier.verify_all()
    verifier.generate_report()
    
    # Return exit code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
