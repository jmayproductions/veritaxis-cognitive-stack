"""
Build Completion and Verification Script for Unity Localization Module
Module #190
"""

import os
import sys
from pathlib import Path


class LocalizationModuleVerifier:
    """Verifies Unity Localization Module build completion"""
    
    def __init__(self):
        self.module_dir = Path(__file__).parent
        self.generators_dir = self.module_dir / 'generators'
        self.errors = []
        self.warnings = []
        
    def verify_all(self):
        """Run all verification checks"""
        print("=" * 70)
        print("UNITY LOCALIZATION MODULE - BUILD VERIFICATION")
        print("Module #190")
        print("=" * 70)
        print()
        
        self.check_directory_structure()
        self.check_generator_files()
        self.check_engine_file()
        self.check_documentation()
        self.test_generation()
        
        self.print_summary()
        
        return len(self.errors) == 0
    
    def check_directory_structure(self):
        """Verify directory structure"""
        print("📁 Checking Directory Structure...")
        
        required_dirs = [
            self.generators_dir
        ]
        
        for dir_path in required_dirs:
            if dir_path.exists():
                print(f"  ✓ {dir_path.name}/")
            else:
                self.errors.append(f"Missing directory: {dir_path}")
                print(f"  ✗ {dir_path.name}/ - MISSING")
        
        print()
    
    def check_generator_files(self):
        """Verify all generator files exist"""
        print("🔧 Checking Generator Files...")
        
        required_generators = [
            'language_manager.py',
            'localized_text.py',
            'asset_localization.py',
            'locale_systems.py',
            '__init__.py'
        ]
        
        for gen_file in required_generators:
            file_path = self.generators_dir / gen_file
            if file_path.exists():
                size = file_path.stat().st_size
                print(f"  ✓ {gen_file} ({size:,} bytes)")
            else:
                self.errors.append(f"Missing generator: {gen_file}")
                print(f"  ✗ {gen_file} - MISSING")
        
        print()
    
    def check_engine_file(self):
        """Verify main engine file"""
        print("⚙️  Checking Engine File...")
        
        engine_file = self.module_dir / 'localization_engine.py'
        
        if engine_file.exists():
            size = engine_file.stat().st_size
            print(f"  ✓ localization_engine.py ({size:,} bytes)")
            
            # Check for required imports
            content = engine_file.read_text(encoding='utf-8')
            required_imports = [
                'LanguageManagerGenerator',
                'LocalizedTextGenerator',
                'AssetLocalizationGenerator',
                'LocaleSystemGenerator'
            ]
            
            for imp in required_imports:
                if imp in content:
                    print(f"    ✓ Imports {imp}")
                else:
                    self.warnings.append(f"Missing import: {imp}")
                    print(f"    ⚠ Missing import: {imp}")
        else:
            self.errors.append("Missing localization_engine.py")
            print("  ✗ localization_engine.py - MISSING")
        
        print()
    
    def check_documentation(self):
        """Verify documentation files"""
        print("📖 Checking Documentation...")
        
        docs = [
            ('README.md', 5000),
            ('__init__.py', 100)
        ]
        
        for doc_file, min_size in docs:
            file_path = self.module_dir / doc_file
            if file_path.exists():
                size = file_path.stat().st_size
                if size >= min_size:
                    print(f"  ✓ {doc_file} ({size:,} bytes)")
                else:
                    self.warnings.append(f"{doc_file} seems incomplete ({size} bytes)")
                    print(f"  ⚠ {doc_file} ({size} bytes) - seems small")
            else:
                self.errors.append(f"Missing documentation: {doc_file}")
                print(f"  ✗ {doc_file} - MISSING")
        
        print()
    
    def test_generation(self):
        """Test system generation"""
        print("🧪 Testing System Generation...")
        
        try:
            # Add current directory to path
            sys.path.insert(0, str(self.module_dir))
            sys.path.insert(0, str(self.generators_dir))
            
            # Import generators
            from language_manager import LanguageManagerGenerator
            from localized_text import LocalizedTextGenerator
            from asset_localization import AssetLocalizationGenerator
            from locale_systems import LocaleSystemGenerator
            
            generators = [
                ('Language Manager', LanguageManagerGenerator, 3),
                ('Localized Text', LocalizedTextGenerator, 3),
                ('Asset Localization', AssetLocalizationGenerator, 3),
                ('Locale Systems', LocaleSystemGenerator, 3)
            ]
            
            total_systems = 0
            
            for name, generator_class, expected_count in generators:
                try:
                    systems = generator_class.generate_all()
                    count = len(systems)
                    total_systems += count
                    
                    if count == expected_count:
                        print(f"  ✓ {name}: {count} systems")
                        for system_name in systems.keys():
                            print(f"    - {system_name}")
                    else:
                        self.warnings.append(
                            f"{name} generated {count} systems, expected {expected_count}"
                        )
                        print(f"  ⚠ {name}: {count} systems (expected {expected_count})")
                except Exception as e:
                    self.errors.append(f"Failed to generate {name}: {str(e)}")
                    print(f"  ✗ {name}: FAILED - {str(e)}")
            
            print(f"\n  Total systems generated: {total_systems}")
            
            if total_systems == 12:
                print("  ✓ All 12 systems generated successfully!")
            else:
                self.warnings.append(
                    f"Expected 12 total systems, got {total_systems}"
                )
        
        except Exception as e:
            self.errors.append(f"Generation test failed: {str(e)}")
            print(f"  ✗ Generation test failed: {str(e)}")
        
        print()
    
    def print_summary(self):
        """Print verification summary"""
        print("=" * 70)
        print("VERIFICATION SUMMARY")
        print("=" * 70)
        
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
            print("\n🎉 Unity Localization Module #190 build is COMPLETE!")
            print("\nModule includes:")
            print("  - 4 generator categories")
            print("  - 12 localization systems")
            print("  - Language management")
            print("  - Text localization with formatting")
            print("  - Asset localization (audio, sprites)")
            print("  - Cultural formatting (dates, currency)")
            print("  - Complete documentation")
            print("\nUsage:")
            print("  python localization_engine.py")
        elif not self.errors:
            print("\n✅ BUILD COMPLETE (with warnings)")
        else:
            print("\n❌ BUILD INCOMPLETE - Please fix errors")
        
        print("\n" + "=" * 70)
    
    def get_module_info(self):
        """Get module information"""
        info = {
            'module_number': 190,
            'module_name': 'Unity Localization',
            'version': '1.0.0',
            'categories': [
                'Language Manager (3 systems)',
                'Localized Text (3 systems)',
                'Asset Localization (3 systems)',
                'Locale Systems (3 systems)'
            ],
            'total_systems': 12,
            'features': [
                'Multi-language support',
                'Text translation with parameters',
                'Asset localization (audio, sprites)',
                'Cultural formatting',
                'Auto-language detection',
                'CSV/JSON data loading',
                'RTL language support'
            ]
        }
        return info


def main():
    """Main verification function"""
    verifier = LocalizationModuleVerifier()
    success = verifier.verify_all()
    
    if success:
        print("\n📊 Module Information:")
        info = verifier.get_module_info()
        print(f"  Module: #{info['module_number']} - {info['module_name']}")
        print(f"  Version: {info['version']}")
        print(f"  Total Systems: {info['total_systems']}")
        print(f"\n  Categories:")
        for category in info['categories']:
            print(f"    - {category}")
        print(f"\n  Key Features:")
        for feature in info['features']:
            print(f"    - {feature}")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
