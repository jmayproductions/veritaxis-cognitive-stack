"""
Unreal Plugin System - Complete Build Script
Module #205
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_plugin_system_engine import UnrealPluginSystemGenerator

def main():
    print("="*70)
    print(f" UNREAL_PLUGIN_SYSTEM - MODULE #205")
    print("="*70)
    
    generator = UnrealPluginSystemGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
