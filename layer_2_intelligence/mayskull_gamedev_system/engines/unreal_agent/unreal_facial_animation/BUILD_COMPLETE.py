"""
Unreal Facial Animation - Complete Build Script
Module #226
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_facial_animation_engine import UnrealFacialAnimationGenerator

def main():
    print("="*70)
    print(f" UNREAL_FACIAL_ANIMATION - MODULE #226")
    print("="*70)
    
    generator = UnrealFacialAnimationGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
