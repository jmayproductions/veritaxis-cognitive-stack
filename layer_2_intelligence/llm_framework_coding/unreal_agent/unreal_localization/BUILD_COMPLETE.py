"""
Unreal Localization - Complete Build Script
Module #240
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_localization_engine import UnrealLocalizationGenerator

def main():
    print("="*70)
    print(f" UNREAL_LOCALIZATION - MODULE #240")
    print("="*70)
    
    generator = UnrealLocalizationGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
