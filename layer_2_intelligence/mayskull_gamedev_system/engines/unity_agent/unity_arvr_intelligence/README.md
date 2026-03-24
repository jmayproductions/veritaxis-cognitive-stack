# Unity AR/VR Intelligence

**Module #161** - XR/AR/VR capabilities for Unity game development

## Overview

Unity AR/VR Intelligence extends Unity projects (Module #158) with comprehensive XR capabilities across multiple platforms:

- **Meta Quest** (Quest 2, Quest 3, Quest Pro)
- **Apple Vision Pro** (Spatial Computing)
- **SteamVR** (PC VR - Index, Vive, Rift)
- **AR Foundation** (iOS ARKit, Android ARCore)

## Features

### ✨ Core Capabilities

- **XR Rig Setup**: Pre-configured camera rigs with locomotion
- **Hand Tracking**: Gesture recognition, pinch interactions
- **Controller Support**: ActionBasedController integration
- **Spatial Audio**: 3D positional audio with occlusion
- **Room-Scale VR**: Guardian/boundary systems
- **Passthrough MR**: Mixed reality with camera passthrough
- **Comfort Settings**: Vignette, tunnel vision, anti-motion sickness

### 🎮 Interaction Systems

- **Grabbable Objects**: Physics-based object manipulation
- **VR Buttons**: Pressable buttons with haptic feedback
- **Levers & Switches**: Physical VR controls
- **AR Plane Detection**: Surface detection & object placement
- **Spatial Anchors**: Persistent world-locked objects

### 🚶 Locomotion

- **Teleportation**: Arc-based teleport with reticle
- **Continuous Movement**: Smooth locomotion
- **Snap Turn**: Comfort-mode rotation
- **Smooth Turn**: Free rotation
- **Arm Swing**: Natural arm-based movement

## Platform Comparison

| Platform | Type | Best For | Hand Tracking | Controllers | Passthrough |
|----------|------|----------|---------------|-------------|-------------|
| **Quest 3** | Standalone VR | Gaming, social VR | ✅ | ✅ | ✅ |
| **Vision Pro** | Spatial Computing | Productivity, AR | ✅ | ❌ | ✅ |
| **SteamVR** | PC VR | High-fidelity experiences | ⚠️ | ✅ | ❌ |
| **AR Foundation** | Mobile AR | iOS/Android AR apps | ❌ | ❌ | ✅ |

## Quick Start

### 1. Add VR to Existing Unity Project

```python
from unity_arvr_intelligence import UnityXREngine, XRProjectConfig, XRPlatform

# Configuration
config = XRProjectConfig(
    project_name="MyGame",
    platform=XRPlatform.QUEST,
    enable_hand_tracking=True,
    enable_controllers=True,
    enable_spatial_audio=True
)

# Add XR to existing project
engine = UnityXREngine()
result = engine.add_xr_to_project(
    base_project_path="C:/Projects/MyGame",
    config=config
)

print(f"XR integration: {result.success}")
print(f"Scripts generated: {len(result.scripts_generated)}")
```

### 2. Generate Quest VR Game

```python
from unity_arvr_intelligence import quick_quest_project

result = quick_quest_project(
    project_name="QuestAdventure",
    output_dir="C:/XRProjects"
)

# Generated project includes:
# - XR Origin with controllers & hand tracking
# - Grabbable objects
# - Teleport locomotion
# - Room-scale boundary system
# - Spatial audio
```

### 3. Generate Vision Pro Spatial App

```python
from unity_arvr_intelligence import quick_vision_pro_project

result = quick_vision_pro_project(
    project_name="VisionProWorkspace",
    output_dir="C:/XRProjects"
)

# Generated project includes:
# - Hand tracking with pinch gestures
# - Gaze interaction
# - Passthrough mixed reality
# - Spatial audio
```

### 4. Generate Mobile AR App

```python
from unity_arvr_intelligence import quick_ar_mobile_project

result = quick_ar_mobile_project(
    project_name="ARExplorer",
    output_dir="C:/XRProjects"
)

# Generated project includes:
# - AR plane detection
# - Touch-to-place objects
# - ARKit (iOS) / ARCore (Android) support
```

## Integration with Module #158

Unity AR/VR Intelligence extends projects from **Module #158** (Unity Implementation Intelligence):

```python
# Step 1: Generate base Unity project (Module #158)
from unity_implementation_intelligence import UnityImplementationEngine

unity = UnityImplementationEngine()
base_project = unity.generate_unity_project(
    game_concept="VR puzzle game",
    mechanics=["grab", "throw", "button_press"]
)

# Step 2: Add XR capabilities (Module #161)
from unity_arvr_intelligence import UnityXREngine, XRProjectConfig, XRPlatform

xr_config = XRProjectConfig(
    project_name=base_project['name'],
    platform=XRPlatform.QUEST
)

xr_engine = UnityXREngine()
xr_project = xr_engine.add_xr_to_project(
    base_project_path=base_project['project_path'],
    config=xr_config
)
```

## Architecture

```
unity_arvr_intelligence/
├── engine.py                    # Main orchestrator
├── generators/
│   └── xr_generator.py         # XR interaction code generation
├── systems/
│   └── scene_system.py         # VR/AR scene systems
├── examples/
│   └── QUICKSTART.py           # Complete examples
└── README.md                    # This file
```

## Generated Components

### XR Rig

```csharp
// XRRigSetup.cs - Complete XR camera rig
public class XRRigSetup : MonoBehaviour
{
    [SerializeField] private LocomotionType locomotion = LocomotionType.Teleport;
    [SerializeField] private bool enableHandTracking = true;
    [SerializeField] private bool enableControllers = true;
    
    // Automatically configures:
    // - XR Origin (XR Rig)
    // - Camera rig with head tracking
    // - Controller support (left/right)
    // - Hand tracking (if enabled)
    // - Locomotion system
}
```

### Grabbable Objects

```csharp
// XRGrabbableObject.cs - Physics-based grabbing
public class XRGrabbableObject : MonoBehaviour
{
    [SerializeField] private bool throwable = true;
    [SerializeField] private bool twoHandGrab = false;
    
    // Features:
    // - Dynamic attach (hand follows object)
    // - Throw mechanics with velocity tracking
    // - Haptic feedback on grab/release
    // - Visual highlighting
    // - Scale-on-grab option
}
```

### Room-Scale Setup

```csharp
// RoomScaleVRSetup.cs - Boundary system
public class RoomScaleVRSetup : MonoBehaviour
{
    [SerializeField] private float guardianDistance = 0.3f;
    [SerializeField] private bool showBoundary = true;
    
    // Features:
    // - Automatic play area detection
    // - Guardian/chaperone visualization
    // - Boundary fade when approaching
    // - Floor-level tracking origin
}
```

### Spatial Audio

```csharp
// SpatialAudioSystem.cs - 3D audio
public class SpatialAudioSystem : MonoBehaviour
{
    [SerializeField] private bool enableOcclusion = true;
    [SerializeField] private float maxDistance = 50f;
    
    // Features:
    // - Automatic 3D spatialization
    // - Audio occlusion via raycasting
    // - Distance attenuation
    // - Reverb zones
}
```

## Platform-Specific Setup

### Meta Quest

```python
config = XRProjectConfig(
    project_name="QuestGame",
    platform=XRPlatform.QUEST,
    target_quest=True,
    enable_hand_tracking=True,
    enable_controllers=True,
    enable_passthrough=True  # Quest 3 mixed reality
)
```

**Unity Setup:**
1. Install **Oculus XR Plugin** via Package Manager
2. Enable Oculus in **XR Plug-in Management**
3. Set build target to **Android**
4. Configure player settings:
   - Minimum API Level: Android 10.0 (API 29)
   - Graphics API: **Vulkan**
   - Texture Compression: **ASTC**
5. Build APK and deploy via **Meta Quest Developer Hub**

### Apple Vision Pro

```python
config = XRProjectConfig(
    project_name="VisionProApp",
    platform=XRPlatform.VISION_PRO,
    target_vision_pro=True,
    enable_hand_tracking=True,
    enable_gaze=True,
    enable_passthrough=True,  # Native passthrough
    scene_type=SceneType.MIXED_REALITY
)
```

**Unity Setup:**
1. Install **visionOS platform support** in Unity Hub
2. Install **PolySpatial** packages
3. Enable visionOS in **XR Plug-in Management**
4. Set build target to **visionOS**
5. Configure spatial computing settings
6. Build and deploy to Vision Pro via Xcode

### SteamVR

```python
config = XRProjectConfig(
    project_name="PCVRGame",
    platform=XRPlatform.STEAMVR,
    target_steamvr=True,
    enable_controllers=True,
    locomotion_modes=[LocomotionMode.CONTINUOUS, LocomotionMode.TELEPORT]
)
```

**Unity Setup:**
1. Install **OpenXR Plugin** via Package Manager
2. Enable OpenXR in **XR Plug-in Management**
3. Select **SteamVR** as interaction profile
4. Ensure **SteamVR** is installed and running
5. Build for **Windows standalone**
6. Run executable with VR headset connected

### AR Foundation (Mobile)

```python
config = XRProjectConfig(
    project_name="MobileAR",
    platform=XRPlatform.AR_FOUNDATION,
    target_ar_mobile=True,
    enable_passthrough=True,
    scene_type=SceneType.MIXED_REALITY
)
```

**Unity Setup (iOS):**
1. Install **AR Foundation** packages
2. Install **ARKit XR Plugin**
3. Enable ARKit in **XR Plug-in Management**
4. Set build target to **iOS**
5. Configure player settings:
   - Camera Usage Description: "AR experience"
   - Target iOS: 13.0+
6. Build and deploy via Xcode

**Unity Setup (Android):**
1. Install **AR Foundation** packages
2. Install **ARCore XR Plugin**
3. Enable ARCore in **XR Plug-in Management**
4. Set build target to **Android**
5. Configure player settings:
   - Minimum API Level: Android 7.0 (API 24)
   - ARCore: **Required** or **Optional**
6. Build APK and deploy to ARCore-compatible device

## Performance Optimization

### Frame Rate Targets

- **Quest 3**: 90 FPS (native) or 120 FPS (experimental)
- **Vision Pro**: 90-120 FPS
- **SteamVR**: 90 FPS (recommended)
- **Mobile AR**: 60 FPS

### Optimization Techniques

```csharp
// Enable in Unity Editor
// XR → XR Plug-in Management → OpenXR

// Single-pass stereo rendering
PlayerSettings.stereoRenderingPath = StereoRenderingPath.SinglePass;

// Fixed foveated rendering (Quest)
#if OCULUS_SDK
OVRManager.fixedFoveatedRenderingLevel = FixedFoveatedRenderingLevel.Medium;
#endif

// Draw call optimization
// - Use GPU instancing
// - Enable static batching
// - Optimize shadow cascades
```

## Comfort Best Practices

### Anti-Motion Sickness

```python
config = XRProjectConfig(
    enable_comfort_mode=True,  # Enables vignette during movement
    locomotion_modes=[
        LocomotionMode.TELEPORT,  # Safest for new VR users
        LocomotionMode.SNAP_TURN   # Avoid smooth rotation
    ]
)
```

### Comfort Guidelines

- **Maintain 90+ FPS**: Low frame rates cause nausea
- **Use teleport for beginners**: Smoother than continuous movement
- **Snap turn > smooth turn**: Reduces disorientation
- **Enable vignette**: Reduces peripheral motion
- **Avoid camera shake**: Very uncomfortable in VR
- **Respect IPD**: Use user's interpupillary distance settings

## API Reference

### UnityXREngine

```python
class UnityXREngine:
    def add_xr_to_project(
        base_project_path: str,
        config: XRProjectConfig
    ) -> XRProjectResult
    
    def generate_xr_project(
        output_dir: str,
        config: XRProjectConfig
    ) -> XRProjectResult
```

### XRProjectConfig

```python
@dataclass
class XRProjectConfig:
    project_name: str
    platform: XRPlatform
    scene_type: SceneType
    enable_hand_tracking: bool
    enable_controllers: bool
    enable_gaze: bool
    locomotion_modes: List[LocomotionMode]
    enable_spatial_audio: bool
    enable_comfort_mode: bool
    enable_passthrough: bool
    enable_boundary: bool
```

### Quick Start Functions

```python
def quick_quest_project(project_name: str, output_dir: str) -> XRProjectResult
def quick_vision_pro_project(project_name: str, output_dir: str) -> XRProjectResult
def quick_ar_mobile_project(project_name: str, output_dir: str) -> XRProjectResult
```

## Examples

See [QUICKSTART.py](QUICKSTART.py) for complete examples:

1. Add VR to existing Unity project
2. Add AR to existing Unity project
3. Generate Quest VR game from scratch
4. Generate Vision Pro spatial app
5. Generate mobile AR app
6. Custom XR configuration
7. Platform comparison

## Testing

### In Unity Editor

```bash
# Enable XR Device Simulator
Window → XR → XR Device Simulator

# Controls:
# - WASD: Move camera
# - Mouse: Rotate camera
# - Space: Grip
# - Shift: Trigger
# - Ctrl: Primary button
```

### On Device

```bash
# Quest: Via Meta Quest Developer Hub
# Vision Pro: Via Xcode
# SteamVR: Direct executable
# Mobile AR: Via USB/wireless debugging
```

## Troubleshooting

### "XR Origin not found"

```csharp
// Ensure XR Origin is in scene
GameObject.Find("XR Origin")

// Or create via script
var xrOrigin = new GameObject("XR Origin");
xrOrigin.AddComponent<XROrigin>();
```

### "Hand tracking not working"

- **Quest**: Enable hand tracking in headset settings
- **Vision Pro**: Native, should work automatically
- **SteamVR**: Requires Index controllers or compatible hand tracking

### "Controllers not detected"

- Ensure XR Interaction Toolkit is installed
- Check XR Input Actions are configured
- Verify controller bindings in Input System

## Dependencies

- **Unity 2022.3 LTS** or newer
- **XR Interaction Toolkit**: 2.5.2+
- **XR Core Utils**: 2.2.3+
- **XR Management**: 4.4.0+

**Platform-specific:**
- **Quest**: Oculus XR Plugin 4.1.2+
- **Vision Pro**: PolySpatial + visionOS support
- **SteamVR**: OpenXR Plugin 1.9.1+
- **AR Foundation**: AR Foundation 5.1.0+, ARKit/ARCore plugins

## Resources

- [Unity XR Interaction Toolkit](https://docs.unity3d.com/Packages/com.unity.xr.interaction.toolkit@2.5/manual/index.html)
- [Meta Quest Development](https://developer.oculus.com/unity/)
- [Apple visionOS Development](https://developer.apple.com/visionos/)
- [SteamVR Plugin](https://valvesoftware.github.io/steamvr_unity_plugin/)
- [AR Foundation](https://docs.unity3d.com/Packages/com.unity.xr.arfoundation@5.1/manual/index.html)

## License

Part of LLM Logic Framework - Module #161

---

**Module**: #161 Unity AR/VR Intelligence  
**Version**: 1.0.0  
**Platforms**: Quest, Vision Pro, SteamVR, AR Foundation  
**Unity**: 2022.3 LTS+
