"""
Unreal Niagara Vfx - Complete Build Script
Module #214
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_niagara_vfx_engine import UnrealNiagaraVfxGenerator

def main():
    print("="*70)
    print(f" UNREAL_NIAGARA_VFX - MODULE #214")
    print("="*70)
    
    generator = UnrealNiagaraVfxGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
