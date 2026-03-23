"""
Unreal Motion Matching - Complete Build Script
Module #223
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_motion_matching_engine import UnrealMotionMatchingGenerator

def main():
    print("="*70)
    print(f" UNREAL_MOTION_MATCHING - MODULE #223")
    print("="*70)
    
    generator = UnrealMotionMatchingGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
