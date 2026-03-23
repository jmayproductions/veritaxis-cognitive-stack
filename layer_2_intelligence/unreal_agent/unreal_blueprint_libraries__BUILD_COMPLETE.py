"""
Unreal Blueprint Libraries - Complete Build Script
Module #233
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_blueprint_libraries_engine import UnrealBlueprintLibrariesGenerator

def main():
    print("="*70)
    print(f" UNREAL_BLUEPRINT_LIBRARIES - MODULE #233")
    print("="*70)
    
    generator = UnrealBlueprintLibrariesGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
