"""
Unreal Data Assets - Complete Build Script
Module #235
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_data_assets_engine import UnrealDataAssetsGenerator

def main():
    print("="*70)
    print(f" UNREAL_DATA_ASSETS - MODULE #235")
    print("="*70)
    
    generator = UnrealDataAssetsGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
