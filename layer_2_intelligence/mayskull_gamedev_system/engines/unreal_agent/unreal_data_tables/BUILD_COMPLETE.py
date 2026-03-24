"""
Unreal Data Tables - Complete Build Script
Module #239
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_data_tables_engine import UnrealDataTablesGenerator

def main():
    print("="*70)
    print(f" UNREAL_DATA_TABLES - MODULE #239")
    print("="*70)
    
    generator = UnrealDataTablesGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
