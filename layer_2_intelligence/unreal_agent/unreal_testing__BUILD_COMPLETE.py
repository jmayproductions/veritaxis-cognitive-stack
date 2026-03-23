"""
Unreal Testing - Complete Build Script
Module #203
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_testing_engine import UnrealTestingGenerator

def main():
    print("="*70)
    print(f" UNREAL_TESTING - MODULE #203")
    print("="*70)
    
    generator = UnrealTestingGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
