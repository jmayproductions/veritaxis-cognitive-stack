"""
Unreal Dialogue - Complete Build Script
Module #210
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_dialogue_engine import UnrealDialogueGenerator

def main():
    print("="*70)
    print(f" UNREAL_DIALOGUE - MODULE #210")
    print("="*70)
    
    generator = UnrealDialogueGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
