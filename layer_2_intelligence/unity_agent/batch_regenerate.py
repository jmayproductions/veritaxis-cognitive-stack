"""
Batch regenerate all Unity module systems
"""

import os
import sys
import subprocess
from pathlib import Path

def regenerate_modules():
    """Regenerate systems for all modules"""
    modules_dir = Path("S:\\Stack Template\\Modules")
    python_exe = "S:/Stack Template/Modules/.venv/Scripts/python.exe"
    
    # Find all unity modules with engine files
    modules_with_engines = []
    
    for module_dir in modules_dir.glob("unity_*"):
        if not module_dir.is_dir():
            continue
        
        # Find engine file
        engine_files = list(module_dir.glob("*_engine.py"))
        if engine_files:
            modules_with_engines.append((module_dir, engine_files[0]))
    
    print(f"Found {len(modules_with_engines)} modules with engines")
    print()
    
    success_count = 0
    fail_count = 0
    
    for module_dir, engine_file in modules_with_engines:
        module_name = module_dir.name
        print(f"Generating {module_name}...", end=" ")
        
        try:
            result = subprocess.run(
                [python_exe, str(engine_file)],
                cwd=str(module_dir),
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print("SUCCESS")
                success_count += 1
            else:
                print(f"FAILED (code {result.returncode})")
                fail_count += 1
        except Exception as e:
            print(f"ERROR: {e}")
            fail_count += 1
    
    print()
    print("=" * 60)
    print(f"Regeneration Complete: {success_count} success, {fail_count} failed")
    print("=" * 60)
    
    return fail_count == 0

if __name__ == "__main__":
    success = regenerate_modules()
    sys.exit(0 if success else 1)
