"""
Unreal Save System - Complete Build Script
Module #212
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_save_system_engine import UnrealSaveSystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_SAVE_SYSTEM - MODULE #212")
    print("="*70)
    
    generator = UnrealSaveSystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
