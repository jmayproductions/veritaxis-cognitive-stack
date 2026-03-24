# Unity Audio Intelligence

**Module #169** - Comprehensive audio systems for Unity games

## Overview

A complete audio solution for Unity games, providing everything from basic sound effect playback to advanced 3D spatial audio, dynamic music systems, and professional audio mixing.

## Features

### 🎵 Audio Management (3 systems)
- **AudioManager**: Centralized audio control with source pooling and mixer integration
- **SoundEffectPlayer**: Sound effects with random variations and cooldowns
- **AudioEmitter**: 3D looping audio sources with distance-based volume

### 🎼 Music Systems (3 systems)
- **MusicPlayer**: Track playback with crossfading and intro/loop segments
- **PlaylistManager**: Playlist management with shuffle, queue, and repeat
- **AdaptiveMusicSystem**: Dynamic multi-layer music that adapts to gameplay

### 🔊 3D Audio (4 systems)
- **AudioOcclusion**: Raycast-based audio occlusion with low-pass filtering
- **AudioReverbZone**: Custom reverb zones with preset environments
- **AudioTrigger**: Audio trigger zones for environmental sounds
- **SpatialAudioMixer**: Distance-based mixing with automatic sound culling

### 🎚️ Audio Mixing & DSP (3 systems)
- **AudioMixerController**: Mixer parameter control and snapshot transitions
- **AudioDucking**: Side-chain compression for dialogue and important sounds
- **AudioEffectsController**: DSP effects (filters, echo, distortion, reverb)

## Quick Start

### 1. Audio Management

```csharp
// Setup AudioManager (attach to GameObject)
AudioManager.Instance.PlaySFX(explosionClip, 1f, 1f);
AudioManager.Instance.PlaySFXAtPosition(footstepClip, playerPos, 0.8f);

// Volume control
AudioManager.Instance.SetMasterVolume(0.8f);
AudioManager.Instance.SetSFXVolume(0.7f);
AudioManager.Instance.SetMusicVolume(0.6f);

// Sound effects with variations
SoundEffectPlayer sfxPlayer = GetComponent<SoundEffectPlayer>();
sfxPlayer.Play("Gunshot"); // Random clip + pitch
sfxPlayer.PlayAtPosition("Explosion", explosionPos);

// 3D looping emitters
AudioEmitter emitter = GetComponent<AudioEmitter>();
emitter.Play();
emitter.FadeIn(2f);
emitter.FadeOut(2f);
```

### 2. Music Systems

```csharp
// Basic music playback
MusicPlayer musicPlayer = GetComponent<MusicPlayer>();
musicPlayer.PlayTrack("MainTheme");
musicPlayer.PlayTrackByIndex(0, immediate: false); // Crossfade

// Playlist management
PlaylistManager playlist = GetComponent<PlaylistManager>();
playlist.PlayPlaylist("CombatPlaylist");
playlist.Next();
playlist.Previous();
playlist.QueueTrack("BossMusic");
playlist.SetShuffle(true);

// Adaptive music layers
AdaptiveMusicSystem adaptive = GetComponent<AdaptiveMusicSystem>();
adaptive.SetState(MusicState.Combat);
adaptive.SetIntensity(0.8f); // 0-1
adaptive.TransitionToState(MusicState.Exploration, 3f);
```

### 3. 3D Spatial Audio

```csharp
// Audio occlusion
AudioOcclusion occlusion = GetComponent<AudioOcclusion>();
bool blocked = occlusion.IsOccluded();

// Reverb zones
AudioReverbZone reverbZone = GetComponent<AudioReverbZone>();
// Automatically applies reverb when player enters zone

// Audio triggers
AudioTrigger trigger = GetComponent<AudioTrigger>();
// Plays sound when player enters/exits trigger

// Spatial mixing with culling
SpatialAudioMixer mixer = GetComponent<SpatialAudioMixer>();
mixer.RegisterAudioSource(audioSource, priority: 5, maxDistance: 50f);
int activeCount = mixer.GetActiveSourceCount();
```

### 4. Audio Mixing & DSP

```csharp
// Mixer control
AudioMixerController mixer = GetComponent<AudioMixerController>();
mixer.SetVolume("MusicVolume", 0.7f);
mixer.TransitionToCombat(); // Use combat snapshot
mixer.FadeParameter("LowPassCutoff", 1000f, 2f);

// Audio ducking (for dialogue)
AudioDucking ducking = GetComponent<AudioDucking>();
ducking.Duck(); // Lower music
ducking.Release(); // Restore music

// DSP effects
AudioEffectsController effects = GetComponent<AudioEffectsController>();
effects.SetLowPassCutoff(5000f);
effects.AnimateLowPassCutoff(1000f, 2f); // Smooth transition
effects.SetEchoEnabled(true);
effects.SetDistortionLevel(0.3f);
```

## System Details

### AudioManager
- **Source Pooling**: Reuses AudioSource components to avoid GC
- **Mixer Integration**: Support for AudioMixerGroups (master, music, sfx, voice, ambient)
- **Volume Persistence**: Saves settings to PlayerPrefs
- **Decibel Conversion**: Automatic conversion from 0-1 to -80dB to 0dB

### SoundEffectPlayer
- **Random Variations**: Multiple clips per effect with random selection
- **Pitch Variation**: Random pitch within min/max range
- **Cooldown System**: Prevents sound spam
- **3D Positioning**: Optional 3D spatial sound with distance attenuation

### AudioEmitter
- **Custom Distance Curves**: AnimationCurve for flexible volume falloff
- **Smooth Fading**: FadeIn/FadeOut with configurable duration
- **Distance-Based Volume**: Real-time volume adjustment based on listener distance
- **Doppler Effect**: Configurable doppler level for moving sources

### MusicPlayer
- **Intro/Loop Segments**: Support for intro clips that transition to looping sections
- **Crossfading**: Smooth transitions between tracks
- **Loop Points**: Custom loop start times
- **Per-Track Volume**: Individual track volume settings

### PlaylistManager
- **Shuffle Mode**: Randomized track order
- **Queue System**: Queue tracks to play next
- **Repeat Mode**: Loop entire playlist
- **Track Navigation**: Next/previous track control

### AdaptiveMusicSystem
- **Multi-Layer Music**: Multiple audio layers that blend dynamically
- **State-Based**: Different layers active per game state (exploration, combat, stealth)
- **Intensity Control**: Fade layers in/out based on intensity parameter (0-1)
- **Smooth Transitions**: Automatic crossfading between states

### AudioOcclusion
- **Raycast Detection**: Checks for obstacles between source and listener
- **Low-Pass Filter**: Muffles occluded sounds
- **Volume Attenuation**: Reduces volume when occluded
- **Smooth Transitions**: Gradual filter changes

### AudioReverbZone
- **Reverb Presets**: Room, Cave, Cathedral, Tunnel, Underwater, Forest, Mountains
- **Custom Parameters**: Full control over reverb parameters
- **Distance Blending**: Smooth blend when entering/exiting zones
- **Priority System**: Higher priority zones override lower ones

### AudioTrigger
- **Trigger Types**: OnEnter, OnExit, WhileInside
- **Random Variations**: Random clip and pitch selection
- **Looping Support**: Fade in/out for looping ambient sounds
- **Cooldown**: Prevent re-triggering too quickly

### SpatialAudioMixer
- **Automatic Culling**: Disables distant or low-priority sounds
- **Priority System**: Higher priority sounds play first
- **Max Simultaneous**: Limit active sound count for performance
- **Distance Sorting**: Prioritizes nearby sounds

### AudioMixerController
- **Parameter Control**: Set any exposed mixer parameter
- **Snapshot System**: Transition between mixer snapshots
- **Volume Helpers**: Easy volume control with decibel conversion
- **Parameter Fading**: Smooth parameter transitions over time

### AudioDucking
- **Auto-Ducking**: Automatically lowers music when dialogue plays
- **Configurable**: Adjust duck amount and speed
- **Threshold**: Only ducks when trigger source is loud enough
- **Separate Release**: Different speeds for ducking vs. releasing

### AudioEffectsController
- **Multiple Filters**: Low-pass, high-pass, echo, distortion, reverb
- **Animated Parameters**: Smooth transitions for filter parameters
- **Enable/Disable**: Toggle effects on/off at runtime
- **Preset Reverbs**: Use Unity's built-in reverb presets

## Architecture

```
unity_audio/
├── __init__.py
├── audio_engine.py              # Main orchestrator
├── generators/
│   ├── __init__.py
│   ├── audio_manager.py         # Audio management systems
│   ├── music_systems.py         # Music & playlist systems
│   ├── spatial_audio.py         # 3D audio & spatial sound
│   └── audio_mixing.py          # Audio mixing & DSP
└── README.md
```

## Use Cases

### Game Audio
```csharp
// Footsteps
sfxPlayer.Play("Footstep"); // Random variation

// Weapon fire
if (weaponFired)
    sfxPlayer.Play("Gunshot"); // With cooldown

// Ambient loops
AudioEmitter windEmitter = windSource.GetComponent<AudioEmitter>();
windEmitter.Play();
```

### Dynamic Music
```csharp
// Combat music
void OnCombatStart()
{
    adaptiveMusic.SetState(MusicState.Combat);
    adaptiveMusic.SetIntensity(0.5f);
}

void OnCombatIntensify()
{
    adaptiveMusic.SetIntensity(1.0f); // Full intensity
}

void OnCombatEnd()
{
    adaptiveMusic.TransitionToState(MusicState.Exploration, 3f);
}
```

### Environmental Audio
```csharp
// Cave reverb
AudioReverbZone caveReverb = caveZone.GetComponent<AudioReverbZone>();
// Auto-applies when player enters

// Water splash trigger
AudioTrigger waterTrigger = waterZone.GetComponent<AudioTrigger>();
// Plays splash sound when player enters

// Occluded audio
AudioOcclusion sourceOcclusion = enemyAudio.GetComponent<AudioOcclusion>();
// Automatically muffles when behind walls
```

### Dialogue System
```csharp
// Duck music for dialogue
void PlayDialogue(AudioClip dialogue)
{
    ducking.Duck(); // Lower music
    voiceSource.PlayOneShot(dialogue);
    
    StartCoroutine(ReleaseAfter(dialogue.length));
}

IEnumerator ReleaseAfter(float delay)
{
    yield return new WaitForSeconds(delay);
    ducking.Release(); // Restore music
}
```

## Performance

- **Audio Source Pooling**: Reuses sources to minimize GC allocations
- **Spatial Culling**: Disables distant sounds automatically
- **Update Intervals**: Occlusion and spatial checks use intervals, not every frame
- **Priority System**: Ensures most important sounds always play

## Integration

All systems are designed as standalone Unity components that can be mixed and matched:

1. **AudioManager**: Core system, use with everything
2. **Music Systems**: Use one of MusicPlayer, PlaylistManager, or AdaptiveMusicSystem
3. **3D Audio**: Add AudioOcclusion, AudioReverbZone, or AudioTrigger as needed
4. **Mixing**: Use AudioMixerController for global control, AudioDucking for dialogue

## Generated Code

The module generates **13 Unity C# systems** totaling **~4,000 lines of code**:
- Professional Unity component architecture
- Full inspector integration with SerializeField
- Coroutine-based smooth transitions
- Gizmos for visual debugging
- Comprehensive XML documentation

## Requirements

- Unity 2020.3+ (LTS)
- Unity Audio System
- Unity AudioMixer (for mixing features)

## License

Part of Stack Template Modules - Unity Game Development Toolkit
