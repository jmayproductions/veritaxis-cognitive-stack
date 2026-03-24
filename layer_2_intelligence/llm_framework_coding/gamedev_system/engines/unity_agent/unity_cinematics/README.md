# Unity Cinematics Module

**Module #189** - Comprehensive cinematic storytelling and camera control systems for Unity

## Overview

The Unity Cinematics Module provides a complete suite of tools for creating cinematic sequences, managing camera systems, displaying dialogue and subtitles, and orchestrating complex storytelling sequences.

## Features

### 🎬 Timeline Systems (3 systems)
- **Timeline Controller** - Full timeline playback management
- **Signal Receiver** - Event-driven signal handling
- **Custom Track Mixer** - Gameplay event integration

### 🎥 Cinemachine Systems (3 systems)
- **Camera Controller** - Virtual camera switching
- **Camera Shake** - Dynamic shake effects
- **Dolly Controller** - Path-based camera movement

### 💬 Cutscene Systems (3 systems)
- **Cutscene Manager** - Queue and playback control
- **Dialogue System** - Character dialogue display
- **Subtitle System** - Timed subtitle display

### 🎭 Sequence Director (3 systems)
- **Sequence Director** - Multi-timeline orchestration
- **Camera Sequencer** - Shot-based camera sequencing
- **Cinematic Letterbox** - Widescreen letterbox effect

## Installation

1. Place the `unity_cinematics` folder in your project
2. Install required packages:
   - Unity Timeline (com.unity.timeline)
   - Cinemachine (com.unity.cinemachine) - Optional

## Quick Start

```python
from unity_cinematics import CinematicsEngine

# Generate all systems
engine = CinematicsEngine("MyOutputFolder")
systems = engine.generate_all()

# List available systems
engine.list_systems()
```

## System Documentation

### Timeline Systems

#### TimelineController
Manages Timeline playback with comprehensive control API.

**Usage:**
```csharp
public class CinematicController : MonoBehaviour
{
    public TimelineController timeline;
    
    void Start()
    {
        timeline.Play();
        timeline.SetPlaybackSpeed(1.5f); // Faster playback
        timeline.OnTimelineComplete.AddListener(OnCinematicDone);
    }
    
    void OnCinematicDone()
    {
        Debug.Log("Cinematic finished!");
    }
}
```

**Features:**
- Play/Pause/Resume/Stop/Restart
- Playback speed control
- Time seeking and skipping
- Loop support
- Progress tracking
- Event callbacks

#### TimelineSignalReceiver
Routes Timeline signals to UnityEvents.

**Usage:**
```csharp
public class GameplayEvents : MonoBehaviour
{
    public TimelineSignalReceiver signalReceiver;
    
    void Start()
    {
        // Add listener for specific signal
        signalReceiver.AddSignalListener("BossAppears", OnBossAppears);
    }
    
    void OnBossAppears()
    {
        // Spawn boss
    }
}
```

**Features:**
- INotificationReceiver interface
- Signal name mapping
- Dynamic listener management
- Debug logging

#### TimelineTrackMixer
Custom Timeline track for gameplay events.

**Usage:**
```csharp
// Create track in Timeline window:
// 1. Right-click → Add → Gameplay Event Track
// 2. Add clips to track
// 3. Configure event names and values

public class GameplayEventListener : MonoBehaviour
{
    void OnEnable()
    {
        GameplayEventSystem.OnGameplayEvent += HandleEvent;
    }
    
    void HandleEvent(string eventName, float value)
    {
        Debug.Log($"Event: {eventName}, Value: {value}");
    }
}
```

### Cinemachine Systems

#### CinemachineController
Manages multiple virtual cameras with priority-based switching.

**Usage:**
```csharp
public class CameraManager : MonoBehaviour
{
    public CinemachineController camController;
    
    void SwitchToCloseup()
    {
        camController.SwitchToCamera("CloseupCam");
        camController.SetBlendTime(2.0f); // Smooth 2s transition
    }
    
    void CycleCamera()
    {
        camController.NextCamera();
    }
}
```

**Features:**
- Multi-camera array management
- Switch by index or name
- Next/Previous navigation
- Priority-based activation
- Blend time control
- LookAt/Follow targeting

#### CinemachineShake
Singleton camera shake system with smooth decay.

**Usage:**
```csharp
public class ExplosionEffect : MonoBehaviour
{
    void Explode()
    {
        // Standard shake
        CinemachineShake.Instance.Shake(2.0f, 0.5f); // Intensity, duration
        
        // Or impulse shake
        CinemachineShake.Instance.ImpulseShake(transform.up, 1.5f);
    }
}
```

**Features:**
- Singleton pattern
- Intensity and duration control
- Smooth lerp decay
- Impulse shake support
- Auto-stop when complete

#### CinemachineDollyController
Camera movement along predefined paths.

**Usage:**
```csharp
public class DollyManager : MonoBehaviour
{
    public CinemachineDollyController dolly;
    
    void StartTracking()
    {
        dolly.autoMove = true;
        dolly.moveSpeed = 5f;
        dolly.loopPath = true;
    }
    
    void MoveToEnd()
    {
        StartCoroutine(dolly.MoveToPosition(1.0f, 3.0f)); // Position, duration
    }
}
```

**Features:**
- CinemachinePath integration
- Auto-move with speed control
- Loop mode
- Normalized position (0-1)
- Smooth transitions

### Cutscene Systems

#### CutsceneManager
Manages cutscene playback with queue support.

**Usage:**
```csharp
public class StoryManager : MonoBehaviour
{
    void Start()
    {
        CutsceneManager.Instance.OnCutsceneStart.AddListener(() => 
        {
            // Pause gameplay
            Time.timeScale = 0f;
        });
        
        CutsceneManager.Instance.OnCutsceneEnd.AddListener(() =>
        {
            // Resume gameplay
            Time.timeScale = 1f;
        });
        
        CutsceneManager.Instance.PlayCutscene("Intro");
    }
}
```

**Features:**
- Queue-based playback
- Skip support
- Game pause control
- Multiple cutscene management
- Event callbacks

#### DialogueSystem
Displays character dialogue with typewriter effect.

**Usage:**
```csharp
public class Conversation : MonoBehaviour
{
    public DialogueSystem dialogue;
    
    void StartConversation()
    {
        var lines = new List<DialogueSystem.DialogueLine>
        {
            new DialogueSystem.DialogueLine
            {
                characterName = "Hero",
                text = "I must find the ancient artifact!",
                duration = 3f,
                voiceClip = heroVoice1
            },
            new DialogueSystem.DialogueLine
            {
                characterName = "Sage",
                text = "Be careful, young one. Many have tried...",
                duration = 4f,
                voiceClip = sageVoice1
            }
        };
        
        dialogue.StartDialogue(lines);
    }
}
```

**Features:**
- Typewriter text effect
- Character names
- Voice audio integration
- Auto-advance
- Skip support

#### SubtitleSystem
Displays timed subtitles with smooth fading.

**Usage:**
```csharp
public class SubtitleTrigger : MonoBehaviour
{
    void ShowSubtitle()
    {
        SubtitleSystem.Instance.ShowSubtitle("The adventure begins...", 3.0f);
    }
    
    void ToggleSubtitles(bool enabled)
    {
        SubtitleSystem.Instance.SetSubtitlesEnabled(enabled);
    }
}
```

**Features:**
- Timed display
- Fade in/out animations
- Custom styling
- Enable/disable control
- Singleton pattern

### Sequence Director

#### SequenceDirector
Orchestrates multiple Timeline sequences.

**Usage:**
```csharp
public class OpeningSequence : MonoBehaviour
{
    public SequenceDirector director;
    
    void Start()
    {
        director.OnSequenceComplete.AddListener(() =>
        {
            LoadGameplayScene();
        });
        
        director.PlaySequence();
    }
}
```

**Features:**
- Sequential timeline playback
- Delay support
- Wait for completion
- Loop support
- Event callbacks

#### CameraSequencer
Creates cinematic camera shot sequences.

**Usage:**
```csharp
public class IntroSequence : MonoBehaviour
{
    public CameraSequencer sequencer;
    
    void PlayIntro()
    {
        sequencer.PlaySequence(); // Plays all configured shots
    }
    
    void SkipToShot(int shotIndex)
    {
        sequencer.JumpToShot(shotIndex);
    }
}
```

**Features:**
- Multiple camera shots
- Smooth transitions
- Look-at targets
- Custom transition curves
- Manual shot jumping

#### CinematicLetterbox
Animated widescreen letterbox effect.

**Usage:**
```csharp
public class CinematicController : MonoBehaviour
{
    void StartCinematic()
    {
        CinematicLetterbox.Instance.Show();
    }
    
    void EndCinematic()
    {
        CinematicLetterbox.Instance.Hide();
    }
}
```

**Features:**
- Animated black bars
- Smooth show/hide
- Custom animation curves
- Toggle support
- Singleton pattern

## Complete Example

Here's a complete example combining multiple systems:

```csharp
using UnityEngine;
using System.Collections;

public class CompleteIntroSequence : MonoBehaviour
{
    public SequenceDirector sequenceDirector;
    public CameraSequencer cameraSequencer;
    public DialogueSystem dialogueSystem;
    
    void Start()
    {
        StartCoroutine(PlayIntroSequence());
    }
    
    IEnumerator PlayIntroSequence()
    {
        // Show letterbox
        CinematicLetterbox.Instance.Show();
        yield return new WaitForSeconds(1f);
        
        // Play camera sequence
        cameraSequencer.PlaySequence();
        yield return new WaitForSeconds(5f);
        
        // Show dialogue
        var lines = new List<DialogueSystem.DialogueLine>
        {
            new DialogueSystem.DialogueLine
            {
                characterName = "Narrator",
                text = "In a world torn by conflict...",
                duration = 3f
            }
        };
        dialogueSystem.StartDialogue(lines);
        yield return new WaitForSeconds(4f);
        
        // Play main timeline sequence
        sequenceDirector.PlaySequence();
        
        // Wait for completion
        while (sequenceDirector.IsPlaying)
        {
            yield return null;
        }
        
        // Hide letterbox
        CinematicLetterbox.Instance.Hide();
        
        // Start gameplay
        Debug.Log("Intro complete - starting game");
    }
}
```

## Configuration

### Timeline Setup
1. Create Timeline asset in project
2. Add PlayableDirector to GameObject
3. Assign Timeline asset
4. Add TimelineController component
5. Configure events

### Cinemachine Setup
1. Install Cinemachine package
2. Create virtual cameras in scene
3. Add CinemachineBrain to main camera
4. Configure camera priorities
5. Add controller component

### UI Setup
1. Create Canvas with CanvasScaler
2. Add dialogue panel with Text components
3. Add subtitle panel with fade support
4. Create letterbox RectTransforms
5. Assign references

## Best Practices

### Timeline
- Use signals for gameplay events
- Keep timelines modular
- Monitor playback progress
- Handle completion properly

### Cinemachine
- Set appropriate priorities
- Use smooth blend times
- Configure follow/look targets
- Test shake intensities

### Cutscenes
- Make cutscenes skippable
- Queue properly to avoid overlap
- Handle interruptions
- Provide feedback

### Sequences
- Break complex scenes into sequences
- Use appropriate delays
- Configure wait conditions
- Test pacing

## Performance Notes

- Timeline evaluation is lightweight
- Cinemachine updates once per frame
- UI updates use Canvas batching
- Coroutines for smooth animations
- Singleton patterns prevent duplication

## Requirements

### Unity Packages
- **Unity Timeline** - Required for Timeline systems
- **Cinemachine** - Optional (conditional compilation guards included)

### Unity Version
- Unity 2021.3 or newer recommended
- Timeline 1.6.0+
- Cinemachine 2.8.0+

### Platform Support
- All platforms supported
- Mobile-optimized UI
- Consoles supported

## Module Information

- **Module Number**: #189
- **Total Systems**: 12
- **Categories**: 4
- **Code Generated**: ~2,000+ lines
- **Language**: C# for Unity

## License

Part of the Stack Template Modules collection.

## Support

For issues or questions about the Unity Cinematics Module, refer to the generated GENERATION_SUMMARY.md file or review the individual system implementations.
