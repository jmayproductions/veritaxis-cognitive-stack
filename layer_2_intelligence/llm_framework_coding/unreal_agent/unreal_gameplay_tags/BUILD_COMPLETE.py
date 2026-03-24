"""
Unreal Gameplay Tags - Complete Build Script
Module #238
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_gameplay_tags_engine import UnrealGameplayTagsGenerator

def main():
    print("="*70)
    print(f" UNREAL_GAMEPLAY_TAGS - MODULE #238")
    print("="*70)
    
    generator = UnrealGameplayTagsGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
