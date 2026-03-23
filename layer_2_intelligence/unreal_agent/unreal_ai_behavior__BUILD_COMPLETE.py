"""
Unreal Ai Behavior - Complete Build Script
Module #211
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_ai_behavior_engine import UnrealAiBehaviorGenerator

def main():
    print("="*70)
    print(f" UNREAL_AI_BEHAVIOR - MODULE #211")
    print("="*70)
    
    generator = UnrealAiBehaviorGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
