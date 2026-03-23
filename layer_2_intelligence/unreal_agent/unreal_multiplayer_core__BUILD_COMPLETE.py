"""
Unreal Multiplayer Core - Complete Build Script
Module #227
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_multiplayer_core_engine import UnrealMultiplayerCoreGenerator

def main():
    print("="*70)
    print(f" UNREAL_MULTIPLAYER_CORE - MODULE #227")
    print("="*70)
    
    generator = UnrealMultiplayerCoreGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
