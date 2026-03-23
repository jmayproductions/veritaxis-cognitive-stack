"""
Unreal Gameplay Ability System - Complete Build Script
Module #206
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from gameplay_ability_system_engine import UnrealGameplayAbilitySystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_GAMEPLAY_ABILITY_SYSTEM - MODULE #206")
    print("="*70)
    
    generator = UnrealGameplayAbilitySystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
