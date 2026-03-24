"""
Unreal Rendering - Complete Build Script
Module #216
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_rendering_engine import UnrealRenderingGenerator

def main():
    print("="*70)
    print(f" UNREAL_RENDERING - MODULE #216")
    print("="*70)
    
    generator = UnrealRenderingGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
