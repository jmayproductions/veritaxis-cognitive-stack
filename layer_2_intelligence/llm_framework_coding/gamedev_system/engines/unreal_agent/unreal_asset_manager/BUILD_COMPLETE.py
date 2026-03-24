"""
Unreal Asset Manager - Complete Build Script
Module #236
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_asset_manager_engine import UnrealAssetManagerGenerator

def main():
    print("="*70)
    print(f" UNREAL_ASSET_MANAGER - MODULE #236")
    print("="*70)
    
    generator = UnrealAssetManagerGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
