"""
Unreal Character Movement - Complete Build Script
Module #225
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_character_movement_engine import UnrealCharacterMovementGenerator

def main():
    print("="*70)
    print(f" UNREAL_CHARACTER_MOVEMENT - MODULE #225")
    print("="*70)
    
    generator = UnrealCharacterMovementGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
