"""
Unreal Core Infrastructure - Complete Build Script
Module #200
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from core_infrastructure_engine import UnrealCoreInfrastructureGenerator

def main():
    print("="*70)
    print(f" UNREAL_CORE_INFRASTRUCTURE - MODULE #200")
    print("="*70)
    
    generator = UnrealCoreInfrastructureGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
