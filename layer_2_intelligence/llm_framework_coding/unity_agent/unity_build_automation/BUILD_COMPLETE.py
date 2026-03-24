"""
Unity Build Automation - Build Verification Script
Module #195

Verifies that all build automation systems are properly generated and functional.
"""

import os
import sys
from pathlib import Path


class BuildVerifier:
    """Verification system for Unity Build Automation module"""
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.module_path = Path(__file__).parent
        self.output_dir = self.module_path / "Generated_Build_Automation"
        
    def verify_all(self) -> bool:
        """Run all verification checks"""
        print("=" * 80)
        print("Unity Build Automation Framework - Build Verification")
        print("Module #195")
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
        self.print_summary()
        
        return all_passed
    
    def verify_module_structure(self) -> bool:
        """Verify module directory structure"""
        required_files = [
            "__init__.py",
            "engine.py",
            "README.md",
            "BUILD_COMPLETE.py",
            "generators/__init__.py",
            "generators/build_pipeline.py",
            "generators/cicd.py",
            "generators/asset_bundler.py",
            "generators/deployment.py"
        ]
        
        for file_path in required_files:
            full_path = self.module_path / file_path
            if not full_path.exists():
                self.errors.append(f"Missing required file: {file_path}")
                return False
        
        return True
    
    def verify_generators(self) -> bool:
        """Verify generator files are valid Python"""
        generator_files = [
            "generators/build_pipeline.py",
            "generators/cicd.py",
            "generators/asset_bundler.py",
            "generators/deployment.py"
        ]
        
        for gen_file in generator_files:
            path = self.module_path / gen_file
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    compile(content, str(path), 'exec')
            except SyntaxError as e:
                self.errors.append(f"Syntax error in {gen_file}: {e}")
                return False
        
        return True
    
    def verify_generated_files(self) -> bool:
        """Verify output can be generated"""
        try:
            from unity_build_automation.engine import BuildAutomationEngine
            
            engine = BuildAutomationEngine(str(self.output_dir))
            generated = engine.generate_all()
            
            if len(generated) < 12:
                self.errors.append(f"Expected 12 systems, got {len(generated)}")
                return False
            
            return True
        except Exception as e:
            self.errors.append(f"Generation failed: {e}")
            return False
    
    def verify_code_quality(self) -> bool:
        """Verify generated C# code quality"""
        if not self.output_dir.exists():
            self.warnings.append("Output directory not found, run generation first")
            return True
        
        cs_files = list(self.output_dir.rglob("*.cs"))
        
        if len(cs_files) == 0:
            self.errors.append("No C# files generated")
            return False
        
        for cs_file in cs_files:
            content = cs_file.read_text(encoding='utf-8')
            
            # Check for UNITY_EDITOR guards
            if "#if UNITY_EDITOR" not in content:
                self.warnings.append(f"{cs_file.name} missing UNITY_EDITOR guard")
            
            # Check for proper namespace
            if "namespace BuildAutomation" not in content:
                self.errors.append(f"{cs_file.name} missing proper namespace")
                return False
        
        return True
    
    def verify_documentation(self) -> bool:
        """Verify documentation exists and is complete"""
        readme = self.module_path / "README.md"
        
        if not readme.exists():
            self.errors.append("README.md not found")
            return False
        
        content = readme.read_text(encoding='utf-8')
        
        required_sections = [
            "## Overview",
            "## Features",
            "## Installation",
            "## Usage",
            "Module #195"
        ]
        
        for section in required_sections:
            if section not in content:
                self.warnings.append(f"README missing section: {section}")
        
        return True
    
    def verify_system_count(self) -> bool:
        """Verify correct number of systems generated"""
        expected_systems = {
            "BuildPipeline": 3,  # BuildManager, PlatformBuilder, BuildValidator
            "CICD": 3,  # Jenkins, GitHub, GitLab
            "AssetBundles": 3,  # Builder, Analyzer, Optimizer
            "Deployment": 3  # AppStore, Steam, Itch
        }
        
        if not self.output_dir.exists():
            self.warnings.append("Output directory not found")
            return True
        
        for category, expected_count in expected_systems.items():
            category_dir = self.output_dir / category
            if category_dir.exists():
                cs_files = list(category_dir.glob("*.cs"))
                if len(cs_files) != expected_count:
                    self.warnings.append(
                        f"{category}: expected {expected_count} systems, found {len(cs_files)}"
                    )
        
        return True
    
    def print_summary(self):
        """Print verification summary"""
        print("=" * 80)
        print("VERIFICATION SUMMARY")
        print("=" * 80)
        
        if self.errors:
            print(f"\n❌ ERRORS ({len(self.errors)}):")
            for error in self.errors:
                print(f"  - {error}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        if not self.errors and not self.warnings:
            print("\n✅ ALL CHECKS PASSED!")
            print("\nModule #195 - Unity Build Automation")
            print("Status: PRODUCTION READY")
            print("\nGenerated Systems:")
            print("  • BuildManager, PlatformBuilder, BuildValidator")
            print("  • JenkinsIntegration, GitHubActions, GitLabCI")
            print("  • AssetBundleBuilder, DependencyAnalyzer, BundleOptimizer")
            print("  • AppStoreUploader, SteamUploader, ItchUploader")
        
        print("=" * 80)


def main():
    """Main entry point"""
    verifier = BuildVerifier()
    success = verifier.verify_all()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
