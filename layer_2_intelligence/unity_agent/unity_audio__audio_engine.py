"""
Unity Audio Intelligence - Main Engine
Module #169

Orchestrates all audio systems and provides unified API
"""

import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from generators.audio_manager import AudioManagerGenerator
from generators.music_systems import MusicSystemGenerator
from generators.spatial_audio import SpatialAudioGenerator
from generators.audio_mixing import AudioMixingGenerator


class UnityAudioEngine:
    """Main engine for Unity Audio Intelligence"""
    
    def __init__(self):
        self.audio_manager_gen = AudioManagerGenerator()
        self.music_gen = MusicSystemGenerator()
        self.spatial_gen = SpatialAudioGenerator()
        self.mixing_gen = AudioMixingGenerator()
    
    def generate_all_systems(self) -> dict:
        """Generate all Unity audio systems"""
        
        systems = {}
        
        print("Generating Unity Audio Systems...")
        print("=" * 60)
        
        # Audio management
        print("\n[1/4] Audio Management Systems...")
        audio_mgmt = self.audio_manager_gen.generate_all_audio_manager_systems()
        systems.update(audio_mgmt)
        print(f"  ✓ Generated {len(audio_mgmt)} audio management systems")
        
        # Music systems
        print("\n[2/4] Music & Playlist Systems...")
        music = self.music_gen.generate_all_music_systems()
        systems.update(music)
        print(f"  ✓ Generated {len(music)} music systems")
        
        # Spatial audio
        print("\n[3/4] 3D Audio & Spatial Sound...")
        spatial = self.spatial_gen.generate_all_spatial_systems()
        systems.update(spatial)
        print(f"  ✓ Generated {len(spatial)} spatial audio systems")
        
        # Audio mixing & DSP
        print("\n[4/4] Audio Mixing & DSP...")
        mixing = self.mixing_gen.generate_all_mixing_systems()
        systems.update(mixing)
        print(f"  ✓ Generated {len(mixing)} mixing systems")
        
        print("\n" + "=" * 60)
        print(f"Total Systems Generated: {len(systems)}")
        print("=" * 60)
        
        return systems
    
    def generate_init_file(self) -> str:
        """Generate __init__.py for package"""
        
        return '''"""
Unity Audio Intelligence
Module #169

Comprehensive audio systems for Unity games:
- Audio management & pooling
- Music & playlists
- 3D spatial audio
- Audio mixing & DSP
"""

__version__ = "1.0.0"
__author__ = "Unity Audio Intelligence"

from .audio_engine import UnityAudioEngine

__all__ = ['UnityAudioEngine']
'''
    
    def get_system_summary(self) -> dict:
        """Get summary of all systems"""
        
        return {
            "module": "unity_audio",
            "version": "1.0.0",
            "total_systems": 13,
            "categories": {
                "Audio Management": {
                    "count": 3,
                    "systems": [
                        "AudioManager - Centralized audio control with pooling",
                        "SoundEffectPlayer - Sound effects with variations",
                        "AudioEmitter - 3D looping audio sources"
                    ]
                },
                "Music Systems": {
                    "count": 3,
                    "systems": [
                        "MusicPlayer - Music playback with crossfading",
                        "PlaylistManager - Playlist management with shuffle",
                        "AdaptiveMusicSystem - Dynamic multi-layer music"
                    ]
                },
                "3D Audio": {
                    "count": 4,
                    "systems": [
                        "AudioOcclusion - Raycast-based audio occlusion",
                        "AudioReverbZone - Custom reverb zones",
                        "AudioTrigger - Audio trigger zones",
                        "SpatialAudioMixer - Distance-based mixing & culling"
                    ]
                },
                "Audio Mixing & DSP": {
                    "count": 3,
                    "systems": [
                        "AudioMixerController - Mixer parameter control",
                        "AudioDucking - Side-chain compression",
                        "AudioEffectsController - DSP effects management"
                    ]
                }
            }
        }


def main():
    """Generate all Unity audio systems"""
    
    engine = UnityAudioEngine()
    
    # Generate all systems
    systems = engine.generate_all_systems()
    
    # Print summary
    summary = engine.get_system_summary()
    print(f"\n\nModule: {summary['module']}")
    print(f"Version: {summary['version']}")
    print(f"Total Systems: {summary['total_systems']}")
    print("\nCategories:")
    for category, info in summary['categories'].items():
        print(f"\n  {category} ({info['count']} systems):")
        for system in info['systems']:
            print(f"    • {system}")
    
    return systems


if __name__ == "__main__":
    main()
