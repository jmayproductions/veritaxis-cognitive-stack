"""
Unreal Inventory - Complete Build Script
Module #207
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_inventory_engine import UnrealInventoryGenerator

def main():
    print("="*70)
    print(f" UNREAL_INVENTORY - MODULE #207")
    print("="*70)
    
    generator = UnrealInventoryGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
