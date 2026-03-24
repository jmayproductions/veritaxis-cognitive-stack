"""
Unreal Ui System - Complete Build Script
Module #213
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_ui_system_engine import UnrealUiSystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_UI_SYSTEM - MODULE #213")
    print("="*70)
    
    generator = UnrealUiSystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
