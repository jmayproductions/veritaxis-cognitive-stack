"""
Unreal Procedural - Complete Build Script
Module #218
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_procedural_engine import UnrealProceduralGenerator

def main():
    print("="*70)
    print(f" UNREAL_PROCEDURAL - MODULE #218")
    print("="*70)
    
    generator = UnrealProceduralGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
