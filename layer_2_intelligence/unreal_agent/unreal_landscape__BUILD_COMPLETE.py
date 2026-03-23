"""
Unreal Landscape - Complete Build Script
Module #219
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_landscape_engine import UnrealLandscapeGenerator

def main():
    print("="*70)
    print(f" UNREAL_LANDSCAPE - MODULE #219")
    print("="*70)
    
    generator = UnrealLandscapeGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
