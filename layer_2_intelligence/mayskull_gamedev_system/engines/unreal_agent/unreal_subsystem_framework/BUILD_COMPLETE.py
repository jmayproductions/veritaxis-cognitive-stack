"""
Unreal Subsystem Framework - Complete Build Script
Module #201
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_subsystem_framework_engine import UnrealSubsystemFrameworkGenerator

def main():
    print("="*70)
    print(f" UNREAL_SUBSYSTEM_FRAMEWORK - MODULE #201")
    print("="*70)
    
    generator = UnrealSubsystemFrameworkGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
