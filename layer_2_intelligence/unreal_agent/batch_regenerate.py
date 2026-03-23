"""
Batch Regenerate All Unreal Modules
Runs BUILD_COMPLETE.py for each module that has one
"""

import subprocess
import sys
from pathlib import Path
from datetime import datetime

def main():
    print("="*70)
    print(" UNREAL AGENT - BATCH REGENERATE")
    print(" Regenerating all module systems")
    print("="*70)
    print()
    
    base_dir = Path(".")
    
    # Find all modules with BUILD_COMPLETE.py
    modules = []
    for module_dir in sorted(base_dir.iterdir()):
        if module_dir.is_dir() and module_dir.name.startswith("unreal_"):
            build_script = module_dir / "BUILD_COMPLETE.py"
            if build_script.exists():
                modules.append((module_dir, build_script))
    
    print(f"Found {len(modules)} modules with BUILD_COMPLETE.py")
    print()
    
    success_count = 0
    fail_count = 0
    
    for module_dir, build_script in modules:
        print(f"Generating {module_dir.name}...", end=" ")
        
        try:
            # Run BUILD_COMPLETE.py
            result = subprocess.run(
                [sys.executable, str(build_script)],
                cwd=module_dir,
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                errors='replace'
            )
            
            if result.returncode == 0:
                print("✓ SUCCESS")
                success_count += 1
            else:
                print(f"✗ FAILED (code {result.returncode})")
                if result.stderr:
                    print(f"  Error: {result.stderr[:200]}")
                fail_count += 1
                
        except subprocess.TimeoutExpired:
            print("✗ TIMEOUT")
            fail_count += 1
        except Exception as e:
            print(f"✗ ERROR: {str(e)[:100]}")
            fail_count += 1
    
    print()
    print("="*70)
    print(" REGENERATION COMPLETE")
    print("="*70)
    print(f"Success: {success_count}")
    print(f"Failed: {fail_count}")
    print(f"Success Rate: {success_count/(success_count+fail_count)*100:.1f}%")
    print()

if __name__ == "__main__":
    main()
