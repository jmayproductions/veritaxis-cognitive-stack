"""
Unreal Performance - Complete Build Script
Module #243
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_performance_engine import UnrealPerformanceGenerator

def main():
    print("="*70)
    print(f" UNREAL_PERFORMANCE - MODULE #243")
    print("="*70)
    
    generator = UnrealPerformanceGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
