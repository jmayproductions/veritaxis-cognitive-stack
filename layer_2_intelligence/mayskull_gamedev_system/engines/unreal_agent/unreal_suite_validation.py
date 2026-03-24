"""
Unreal Agent Suite - Validation & Hardening Tool
Validates all Unreal modules for completeness and correctness
"""

import os
import json
from pathlib import Path
from datetime import datetime

def validate_module(module_path):
    """Validate a single module"""
    issues = []
    module_name = module_path.name
    
    # Check required files
    required_files = [
        "README.md",
        "BUILD_COMPLETE.py",
        "generators/__init__.py"
    ]
    
    for file in required_files:
        file_path = module_path / file
        if not file_path.exists():
            issues.append(f"Missing {file}")
    
    # Check for engine file
    generators_dir = module_path / "generators"
    if generators_dir.exists():
        engine_files = list(generators_dir.glob("*_engine.py"))
        if len(engine_files) == 0:
            issues.append("Missing engine file (*_engine.py)")
        elif len(engine_files) > 1:
            issues.append(f"Multiple engine files found: {len(engine_files)}")
    else:
        issues.append("Missing generators directory")
    
    # Check for generated output
    generated_dirs = list(module_path.glob("Generated_*"))
    if len(generated_dirs) == 0:
        issues.append("No generated output directory found")
    
    # Check README completeness
    readme_path = module_path / "README.md"
    if readme_path.exists():
        readme_content = readme_path.read_text(encoding='utf-8')
        required_sections = ["Overview", "Installation", "Usage"]
        for section in required_sections:
            if f"## {section}" not in readme_content:
                issues.append(f"README missing '{section}' section")
    
    return issues

def main():
    print("="*70)
    print(" UNREAL AGENT SUITE - VALIDATION TOOL")
    print("="*70)
    print()
    
    base_dir = Path(".")
    
    # Find all unreal_* module directories
    modules = sorted([d for d in base_dir.iterdir() 
                     if d.is_dir() and d.name.startswith("unreal_")])
    
    print(f"Found {len(modules)} Unreal modules")
    print()
    
    results = {
        "validation_date": datetime.now().isoformat(),
        "modules_tested": len(modules),
        "modules_passed": 0,
        "modules_failed": 0,
        "total_issues": 0,
        "module_results": []
    }
    
    # Validate each module
    for module_path in modules:
        print(f"Testing: {module_path.name}...", end=" ")
        
        issues = validate_module(module_path)
        
        module_result = {
            "module": module_path.name,
            "passed": len(issues) == 0,
            "issues": issues
        }
        
        results["module_results"].append(module_result)
        
        if len(issues) == 0:
            print("✓ PASS")
            results["modules_passed"] += 1
        else:
            print(f"✗ FAIL ({len(issues)} issues)")
            results["modules_failed"] += 1
            results["total_issues"] += len(issues)
            for issue in issues:
                print(f"  - {issue}")
    
    # Summary
    print()
    print("="*70)
    print(" VALIDATION SUMMARY")
    print("="*70)
    print(f"Modules Tested: {results['modules_tested']}")
    print(f"Modules Passed: {results['modules_passed']}")
    print(f"Modules Failed: {results['modules_failed']}")
    print(f"Total Issues: {results['total_issues']}")
    print(f"Pass Rate: {results['modules_passed']/results['modules_tested']*100:.1f}%")
    print()
    
    # Save results
    report_path = Path("UNREAL_SUITE_VALIDATION.json")
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    print(f"Validation report saved: {report_path}")
    print()
    
    # Recommendations
    if results['modules_failed'] > 0:
        print("Recommendations:")
        print("1. Run batch_regenerate.py to regenerate all modules")
        print("2. Check individual module README files")
        print("3. Ensure all engine files are implemented")
        print()

if __name__ == "__main__":
    main()
