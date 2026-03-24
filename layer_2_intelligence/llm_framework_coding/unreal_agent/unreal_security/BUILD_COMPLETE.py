"""
Unreal Security - Complete Build Script
Module #242
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_security_engine import UnrealSecurityGenerator

def main():
    print("="*70)
    print(f" UNREAL_SECURITY - MODULE #242")
    print("="*70)
    
    generator = UnrealSecurityGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
