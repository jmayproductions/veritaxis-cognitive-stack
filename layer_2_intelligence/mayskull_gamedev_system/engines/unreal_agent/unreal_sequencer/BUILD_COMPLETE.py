"""
Unreal Sequencer - Complete Build Script
Module #224
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_sequencer_engine import UnrealSequencerGenerator

def main():
    print("="*70)
    print(f" UNREAL_SEQUENCER - MODULE #224")
    print("="*70)
    
    generator = UnrealSequencerGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
