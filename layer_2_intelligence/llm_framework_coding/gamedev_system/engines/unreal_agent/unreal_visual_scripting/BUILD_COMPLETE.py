"""
Unreal Visual Scripting - Complete Build Script
Module #234
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_visual_scripting_engine import UnrealVisualScriptingGenerator

def main():
    print("="*70)
    print(f" UNREAL_VISUAL_SCRIPTING - MODULE #234")
    print("="*70)
    
    generator = UnrealVisualScriptingGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
