"""
Unreal Matchmaking - Complete Build Script
Module #231
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_matchmaking_engine import UnrealMatchmakingGenerator

def main():
    print("="*70)
    print(f" UNREAL_MATCHMAKING - MODULE #231")
    print("="*70)
    
    generator = UnrealMatchmakingGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
