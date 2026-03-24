"""
Unreal Dedicated Server - Complete Build Script
Module #229
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_dedicated_server_engine import UnrealDedicatedServerGenerator

def main():
    print("="*70)
    print(f" UNREAL_DEDICATED_SERVER - MODULE #229")
    print("="*70)
    
    generator = UnrealDedicatedServerGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
