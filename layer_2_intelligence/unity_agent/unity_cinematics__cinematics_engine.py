"""
Unity Cinematics Module - Timeline, Cinemachine, Cutscenes & Sequencing
Module #189 - Cinematic storytelling and camera control systems
"""

import os
import sys

# Add generators to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generators'))

from timeline_systems import TimelineSystemGenerator
from cinemachine_systems import CinemachineSystemGenerator
from cutscene_systems import CutsceneSystemGenerator
from sequence_director import SequenceDirectorGenerator


class CinematicsEngine:
    """Main engine for generating Unity cinematics systems"""
    
    def __init__(self, output_dir="Generated_Cinematics_Systems"):
        self.output_dir = output_dir
        self.generators = {
            'Timeline Systems': TimelineSystemGenerator,
            'Cinemachine Systems': CinemachineSystemGenerator,
            'Cutscene Systems': CutsceneSystemGenerator,
            'Sequence Director': SequenceDirectorGenerator
        }
    
    def generate_all(self):
        """Generate all cinematics systems"""
        os.makedirs(self.output_dir, exist_ok=True)
        
        all_systems = {}
        
        print("=" * 60)
        print("Unity Cinematics System Generator")
        print("Module #189 - Cinematic Storytelling & Camera Control")
        print("=" * 60)
        print()
        
        for category, generator in self.generators.items():
            print(f"Generating {category}...")
            systems = generator.generate_all()
            
            for filename, code in systems.items():
                filepath = os.path.join(self.output_dir, filename)
                with open(filepath, 'w') as f:
                    f.write(code)
                print(f"  ✓ {filename}")
                all_systems[filename] = code
            
            print()
        
        self._generate_summary(all_systems)
        
        print("=" * 60)
        print(f"Generated {len(all_systems)} cinematics systems")
        print(f"Output directory: {self.output_dir}")
        print("=" * 60)
        
        return all_systems
    
    def _generate_summary(self, systems):
        """Generate summary documentation"""
        summary = """# Unity Cinematics Systems - Generation Summary

## Module Information
- **Module Number**: #189
- **Category**: Unity Cinematics
- **Systems Generated**: {count}
- **Focus**: Timeline, Cinemachine, Cutscenes, Sequencing

## System Categories

### Timeline Systems (3 systems)
1. **TimelineController** - Timeline playback management
   - Play/Pause/Resume/Stop controls
   - Playback speed adjustment
   - Time seeking and loop support
   - Progress tracking and events

2. **TimelineSignalReceiver** - Signal handling
   - INotificationReceiver implementation
   - Signal-to-event routing
   - Dynamic listener management
   - Debug logging

3. **TimelineTrackMixer** - Custom tracks
   - GameplayEventTrack custom track
   - Event trigger system
   - Weight-based processing
   - Custom playable behavior

### Cinemachine Systems (3 systems)
1. **CinemachineController** - Virtual camera management
   - Multi-camera switching
   - Priority-based activation
   - LookAt/Follow target control
   - Blend time configuration

2. **CinemachineShake** - Camera shake effects
   - Singleton shake system
   - Intensity and duration control
   - Smooth decay
   - Impulse shake support

3. **CinemachineDollyController** - Dolly track movement
   - Path-based camera movement
   - Auto-move with loop support
   - Smooth position transitions
   - Manual position control

### Cutscene Systems (3 systems)
1. **CutsceneManager** - Cutscene orchestration
   - Queue-based playback
   - Skip support
   - Game pause control
   - Multiple cutscene management

2. **DialogueSystem** - Dialogue display
   - Typewriter text effect
   - Character names and portraits
   - Voice audio integration
   - Auto-advance with skip

3. **SubtitleSystem** - Subtitle display
   - Timed subtitle display
   - Fade in/out animations
   - Custom styling
   - Enable/disable control

### Sequence Director (3 systems)
1. **SequenceDirector** - Multi-timeline orchestration
   - Sequential timeline playback
   - Delay support between sequences
   - Wait for completion control
   - Loop support

2. **CameraSequencer** - Camera shot sequencing
   - Multiple camera shots
   - Smooth shot transitions
   - Look-at target support
   - Custom transition curves

3. **CinematicLetterbox** - Letterbox effect
   - Animated black bars
   - Smooth show/hide
   - Custom animation curves
   - Singleton pattern

## Usage Examples

### Timeline Control
```csharp
// Play timeline
TimelineController controller = GetComponent<TimelineController>();
controller.Play();
controller.SetPlaybackSpeed(2.0f); // Double speed

// Listen for events
controller.OnTimelineComplete.AddListener(() => Debug.Log("Timeline finished!"));
```

### Cinemachine Camera Switching
```csharp
// Switch between virtual cameras
CinemachineController camControl = GetComponent<CinemachineController>();
camControl.SwitchToCamera(1); // By index
camControl.NextCamera(); // Cycle through cameras
camControl.SetBlendTime(2.0f); // Smooth transition
```

### Camera Shake
```csharp
// Trigger camera shake
CinemachineShake.Instance.Shake(1.5f, 0.5f); // Intensity, duration

// Or use impulse
CinemachineShake.Instance.ImpulseShake(Vector3.up, 2.0f);
```

### Cutscene Playback
```csharp
// Play cutscene
CutsceneManager.Instance.PlayCutscene("IntroScene");

// Listen for completion
CutsceneManager.Instance.OnCutsceneEnd.AddListener(() => StartGameplay());
```

### Dialogue System
```csharp
// Show dialogue
DialogueSystem dialogue = GetComponent<DialogueSystem>();
var lines = new List<DialogueSystem.DialogueLine> 
{{
    new DialogueSystem.DialogueLine 
    {{ 
        characterName = "Hero",
        text = "It's time to begin our quest!",
        duration = 3f
    }}
}};
dialogue.StartDialogue(lines);
```

### Sequence Direction
```csharp
// Play cinematic sequence
SequenceDirector director = GetComponent<SequenceDirector>();
director.PlaySequence(); // Plays all configured sequences in order
```

### Letterbox Effect
```csharp
// Show cinematic bars
CinematicLetterbox.Instance.Show();

// Hide after cutscene
CinematicLetterbox.Instance.Hide();
```

## Integration Notes

### Timeline Requirements
- Unity Timeline package required
- Create Timeline assets in project
- Configure PlayableDirector components
- Add Timeline signals as needed

### Cinemachine Requirements
- Cinemachine package required
- All systems include conditional compilation guards
- Warning messages when package not installed
- Setup virtual cameras in scene

### UI Requirements
- Canvas setup for dialogue/subtitles
- UI elements for text display
- Letterbox RectTransforms
- CanvasGroup for fade effects

### Audio Requirements
- AudioSource for dialogue voice
- Audio clips for voice lines
- Cinemachine Impulse listener for shake

## Best Practices

### Timeline
- Use signals for gameplay events
- Create custom tracks for complex logic
- Monitor playback progress
- Handle completion events

### Cinemachine
- Set up camera priority hierarchy
- Use smooth blends between cameras
- Configure appropriate follow/look targets
- Test shake intensities for game feel

### Cutscenes
- Make cutscenes skippable when appropriate
- Pause gameplay during important scenes
- Queue cutscenes to avoid overlap
- Handle interruptions gracefully

### Sequences
- Break complex scenes into sequences
- Use delays for pacing
- Configure wait conditions properly
- Loop only when intended

## Performance Considerations
- Timeline evaluation is relatively lightweight
- Cinemachine cameras update once per frame
- Dialogue typewriter effect is coroutine-based
- Letterbox animation uses canvas group alpha
- Subtitle fade uses smooth interpolation

## Dependencies
- **UnityEngine.Playables** - Timeline core
- **UnityEngine.Timeline** - Timeline features
- **Cinemachine** (optional) - Camera systems
- **UnityEngine.UI** - Dialogue/subtitle UI
- **System.Collections** - Coroutines

## Generated Files
{file_list}

---
**Total Systems**: {count}
**Generation Date**: Auto-generated
**Module**: Unity Cinematics (#189)
"""
        
        file_list = "\n".join([f"- {filename}" for filename in sorted(systems.keys())])
        summary = summary.format(count=len(systems), file_list=file_list)
        
        summary_path = os.path.join(self.output_dir, "GENERATION_SUMMARY.md")
        with open(summary_path, 'w') as f:
            f.write(summary)
        
        print(f"  ✓ GENERATION_SUMMARY.md")
    
    def list_systems(self):
        """List all available systems"""
        print("\nAvailable Cinematics Systems:")
        print("=" * 60)
        
        for category, generator in self.generators.items():
            print(f"\n{category}:")
            systems = generator.generate_all()
            for filename in systems.keys():
                system_name = filename.replace('.cs', '')
                print(f"  - {system_name}")
        
        print("\n" + "=" * 60)


def main():
    """Main entry point"""
    engine = CinematicsEngine()
    engine.generate_all()


if __name__ == "__main__":
    main()
