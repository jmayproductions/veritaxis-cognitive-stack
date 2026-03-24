"""
Unreal Online Subsystem - Complete Build Script
Module #230
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_online_subsystem_engine import UnrealOnlineSubsystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_ONLINE_SUBSYSTEM - MODULE #230")
    print("="*70)
    
    generator = UnrealOnlineSubsystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
