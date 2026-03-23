"""
Unreal Quest System - Complete Build Script
Module #209
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_quest_system_engine import UnrealQuestSystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_QUEST_SYSTEM - MODULE #209")
    print("="*70)
    
    generator = UnrealQuestSystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
