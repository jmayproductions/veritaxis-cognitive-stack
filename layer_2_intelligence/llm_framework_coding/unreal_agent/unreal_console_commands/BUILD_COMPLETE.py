"""
Unreal Console Commands - Complete Build Script
Module #237
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_console_commands_engine import UnrealConsoleCommandsGenerator

def main():
    print("="*70)
    print(f" UNREAL_CONSOLE_COMMANDS - MODULE #237")
    print("="*70)
    
    generator = UnrealConsoleCommandsGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
