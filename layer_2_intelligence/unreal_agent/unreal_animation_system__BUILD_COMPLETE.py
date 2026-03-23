"""
Unreal Animation System - Complete Build Script
Module #221
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_animation_system_engine import UnrealAnimationSystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_ANIMATION_SYSTEM - MODULE #221")
    print("="*70)
    
    generator = UnrealAnimationSystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
