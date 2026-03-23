"""
Unreal Replication - Complete Build Script
Module #228
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_replication_engine import UnrealReplicationGenerator

def main():
    print("="*70)
    print(f" UNREAL_REPLICATION - MODULE #228")
    print("="*70)
    
    generator = UnrealReplicationGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
