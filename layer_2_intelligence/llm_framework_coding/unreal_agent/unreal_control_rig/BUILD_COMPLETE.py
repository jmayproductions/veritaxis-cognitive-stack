"""
Unreal Control Rig - Complete Build Script
Module #222
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_control_rig_engine import UnrealControlRigGenerator

def main():
    print("="*70)
    print(f" UNREAL_CONTROL_RIG - MODULE #222")
    print("="*70)
    
    generator = UnrealControlRigGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
