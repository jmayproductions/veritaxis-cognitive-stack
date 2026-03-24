"""
Unreal Post Process - Complete Build Script
Module #217
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_post_process_engine import UnrealPostProcessGenerator

def main():
    print("="*70)
    print(f" UNREAL_POST_PROCESS - MODULE #217")
    print("="*70)
    
    generator = UnrealPostProcessGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
