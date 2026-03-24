"""
Unreal Voice Chat - Complete Build Script
Module #232
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "generators"))

from unreal_voice_chat_engine import UnrealVoiceChatGenerator

def main():
    print("="*70)
    print(f" UNREAL_VOICE_CHAT - MODULE #232")
    print("="*70)
    
    generator = UnrealVoiceChatGenerator()
    generator.generate_all()
    
    print("\nBUILD COMPLETE!")
    
if __name__ == "__main__":
    main()
