"""
Unreal Build Automation - Complete Build Script
Module #204
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_build_automation_engine import UnrealBuildAutomationGenerator

def main():
    print("="*70)
    print(f" UNREAL_BUILD_AUTOMATION - MODULE #204")
    print("="*70)
    
    generator = UnrealBuildAutomationGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
