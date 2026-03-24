"""
Unreal Analytics - Complete Build Script
Module #241
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_analytics_engine import UnrealAnalyticsGenerator

def main():
    print("="*70)
    print(f" UNREAL_ANALYTICS - MODULE #241")
    print("="*70)
    
    generator = UnrealAnalyticsGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
