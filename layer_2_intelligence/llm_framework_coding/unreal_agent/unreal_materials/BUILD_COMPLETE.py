"""
Unreal Materials - Complete Build Script
Module #215
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_materials_engine import UnrealMaterialsGenerator

def main():
    print("="*70)
    print(f" UNREAL_MATERIALS - MODULE #215")
    print("="*70)
    
    generator = UnrealMaterialsGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
