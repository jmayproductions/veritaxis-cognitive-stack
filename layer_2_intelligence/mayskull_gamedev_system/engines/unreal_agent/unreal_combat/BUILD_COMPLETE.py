"""
Unreal Combat - Complete Build Script
Module #208
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_combat_engine import UnrealCombatGenerator

def main():
    print("="*70)
    print(f" UNREAL_COMBAT - MODULE #208")
    print("="*70)
    
    generator = UnrealCombatGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
