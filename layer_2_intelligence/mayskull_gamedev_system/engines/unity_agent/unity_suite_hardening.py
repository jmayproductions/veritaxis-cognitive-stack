"""
Unity Suite Hardening & Final Validation
Comprehensive test suite for all 35 Unity modules
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

class UnitySuiteHardening:
    def __init__(self, modules_dir="S:\\Stack Template\\Modules"):
        self.modules_dir = modules_dir
        self.results = {
            'modules_tested': 0,
            'modules_passed': 0,
            'modules_failed': 0,
            'total_systems': 0,
            'issues_found': [],
            'recommendations': [],
            'timestamp': datetime.now().isoformat()
        }
        
    def find_unity_modules(self):
        """Find all unity_* modules"""
        modules = []
        for item in Path(self.modules_dir).iterdir():
            if item.is_dir() and item.name.startswith('unity_'):
                modules.append(item)
        return sorted(modules)
    
    def check_module_structure(self, module_path):
        """Check if module has required files"""
        required_files = [
            '__init__.py',
            'README.md',
            'BUILD_COMPLETE.py'
        ]
        
        required_dirs = ['generators']
        
        issues = []
        
        for file in required_files:
            if not (module_path / file).exists():
                issues.append(f"Missing {file}")
        
        for dir in required_dirs:
            if not (module_path / dir).is_dir():
                issues.append(f"Missing {dir}/ directory")
        
        # Check for engine file
        engine_files = list(module_path.glob('*_engine.py'))
        if not engine_files:
            issues.append("Missing engine file (*_engine.py)")
        
        return issues
    
    def check_generator_files(self, module_path):
        """Check generator files exist and are valid"""
        generators_dir = module_path / 'generators'
        if not generators_dir.exists():
            return ["Generators directory missing"]
        
        issues = []
        
        # Check __init__.py
        init_file = generators_dir / '__init__.py'
        if not init_file.exists():
            issues.append("Missing generators/__init__.py")
        
        # Count generator files
        generator_files = [f for f in generators_dir.glob('*.py') 
                          if f.name != '__init__.py' and not f.name.startswith('_')]
        
        if len(generator_files) < 3:
            issues.append(f"Only {len(generator_files)} generator files found (expected 3-4)")
        
        return issues
    
    def check_generated_output(self, module_path):
        """Check if module can generate systems"""
        output_dirs = list(module_path.glob('*Generated*')) + list(module_path.glob('*_Output'))
        
        if not output_dirs:
            return ["No generated output directory found"]
        
        issues = []
        for output_dir in output_dirs:
            cs_files = list(output_dir.glob('*.cs'))
            if len(cs_files) < 9:
                issues.append(f"Only {len(cs_files)} C# files in {output_dir.name} (expected 9-15)")
        
        return issues
    
    def check_documentation(self, module_path):
        """Check documentation completeness"""
        readme = module_path / 'README.md'
        if not readme.exists():
            return ["README.md missing"]
        
        issues = []
        
        try:
            content = readme.read_text(encoding='utf-8')
            
            # Check for key sections
            required_sections = [
                'Overview',
                'Features',
                'Installation',
                'Usage',
                'Systems'
            ]
            
            for section in required_sections:
                if section.lower() not in content.lower():
                    issues.append(f"README missing '{section}' section")
            
            # Check length
            if len(content) < 1000:
                issues.append(f"README is too short ({len(content)} chars, expected 1000+)")
        
        except Exception as e:
            issues.append(f"Error reading README: {str(e)}")
        
        return issues
    
    def check_module_metadata(self, module_path):
        """Check module __init__.py for metadata"""
        init_file = module_path / '__init__.py'
        if not init_file.exists():
            return ["__init__.py missing"]
        
        issues = []
        
        try:
            content = init_file.read_text(encoding='utf-8')
            
            # Check for version
            if '__version__' not in content and 'version' not in content.lower():
                issues.append("Missing version information")
            
            # Check for module number
            if 'module' not in content.lower() and '#' not in content:
                issues.append("Missing module number")
            
        except Exception as e:
            issues.append(f"Error reading __init__.py: {str(e)}")
        
        return issues
    
    def run_hardening_pass(self):
        """Run comprehensive hardening checks"""
        print("=" * 80)
        print("UNITY SUITE HARDENING & VALIDATION")
        print("=" * 80)
        print()
        
        modules = self.find_unity_modules()
        print(f"Found {len(modules)} Unity modules")
        print()
        
        for module_path in modules:
            self.results['modules_tested'] += 1
            module_name = module_path.name
            
            print(f"Testing: {module_name}...", end=" ")
            
            all_issues = []
            
            # Run all checks
            all_issues.extend(self.check_module_structure(module_path))
            all_issues.extend(self.check_generator_files(module_path))
            all_issues.extend(self.check_generated_output(module_path))
            all_issues.extend(self.check_documentation(module_path))
            all_issues.extend(self.check_module_metadata(module_path))
            
            if all_issues:
                print(f"ISSUES ({len(all_issues)})")
                self.results['modules_failed'] += 1
                self.results['issues_found'].append({
                    'module': module_name,
                    'issues': all_issues
                })
                for issue in all_issues:
                    print(f"  - {issue}")
            else:
                print("PASS")
                self.results['modules_passed'] += 1
        
        print()
        print("=" * 80)
        print("HARDENING SUMMARY")
        print("=" * 80)
        print(f"Modules Tested: {self.results['modules_tested']}")
        print(f"Modules Passed: {self.results['modules_passed']}")
        print(f"Modules Failed: {self.results['modules_failed']}")
        print(f"Pass Rate: {self.results['modules_passed']/self.results['modules_tested']*100:.1f}%")
        print()
        
        # Generate recommendations
        self.generate_recommendations()
        
        # Save results
        self.save_results()
        
        return self.results['modules_failed'] == 0
    
    def generate_recommendations(self):
        """Generate recommendations based on issues found"""
        if not self.results['issues_found']:
            self.results['recommendations'].append("All modules passed validation!")
            self.results['recommendations'].append("Suite is ready for production use")
            return
        
        # Analyze common issues
        all_issues_text = []
        for item in self.results['issues_found']:
            all_issues_text.extend(item['issues'])
        
        if any('README' in issue for issue in all_issues_text):
            self.results['recommendations'].append(
                "Update README files to include all required sections"
            )
        
        if any('generator' in issue.lower() for issue in all_issues_text):
            self.results['recommendations'].append(
                "Ensure all modules have 3-4 generator files"
            )
        
        if any('Generated' in issue for issue in all_issues_text):
            self.results['recommendations'].append(
                "Run BUILD_COMPLETE.py for modules with missing output"
            )
    
    def save_results(self):
        """Save validation results"""
        output_file = Path(self.modules_dir) / "UNITY_SUITE_VALIDATION.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2)
        
        print(f"Results saved to: {output_file}")


def main():
    hardener = UnitySuiteHardening()
    passed = hardener.run_hardening_pass()
    
    if passed:
        print()
        print("=" * 80)
        print("VALIDATION PASSED - READY FOR DOCUMENTATION GENERATION")
        print("=" * 80)
        return 0
    else:
        print()
        print("=" * 80)
        print("VALIDATION FAILED - FIX ISSUES BEFORE PROCEEDING")
        print("=" * 80)
        return 1


if __name__ == "__main__":
    sys.exit(main())
