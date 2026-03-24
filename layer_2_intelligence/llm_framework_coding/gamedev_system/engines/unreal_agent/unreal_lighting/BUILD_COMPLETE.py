"""
Unreal Lighting - Complete Build Script
Module #220
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_lighting_engine import UnrealLightingGenerator

def main():
    print("="*70)
    print(f" UNREAL_LIGHTING - MODULE #220")
    print("="*70)
    
    generator = UnrealLightingGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
