"""
Unreal Gameplay Framework - Complete Build Script
Module #202
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from gameplay_framework_engine import UnrealGameplayFrameworkGenerator

def main():
    print("="*70)
    print(f" UNREAL_GAMEPLAY_FRAMEWORK - MODULE #202")
    print("="*70)
    
    generator = UnrealGameplayFrameworkGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
