# Unity AR/VR Intelligence Module

**Module #192** - Production-ready AR/VR systems for Unity

## Overview

This module generates 12 comprehensive Unity C# systems for AR and VR development, covering:
- **XR Interaction** - Controller input, hand tracking, gaze interaction
- **AR Foundation** - Plane detection, image tracking, object placement
- **VR Systems** - Teleportation, grab interaction, UI interaction
- **Spatial Computing** - Spatial anchors, passthrough, room-scale setup

All systems are compatible with Unity's XR Interaction Toolkit, AR Foundation, and OpenXR.

## Features

### XR Interaction Systems
- **XRController** - Generic XR controller input handling
  - Button presses, triggers, joysticks
  - Haptic feedback
  - Device tracking (position and rotation)
  
- **HandTracker** - Hand tracking and gesture detection
  - Pinch and grab gestures
  - Individual finger tracking
  - Hand pose detection
  
- **GazeInteraction** - Eye tracking and gaze-based interaction
  - Eye tracking support (Quest Pro, HoloLens 2)
  - Dwell time selection
  - Gaze cursor visualization

### AR Foundation Systems
- **ARPlaneDetector** - Plane detection and visualization
  - Horizontal and vertical plane detection
  - Boundary visualization
  - Plane filtering and merging
  
- **ARImageTracker** - Image tracking and recognition
  - Reference image library support
  - Tracked image events
  - Content anchoring to images
  
- **ARObjectPlacer** - AR object placement
  - Touch-based placement
  - Surface detection
  - Placement validation

### VR Systems
- **VRTeleporter** - VR teleportation locomotion
  - Arc-based teleportation
  - Valid target detection
  - Visual feedback
  
- **VRGrabInteraction** - Object grabbing and manipulation
  - Physics-based grabbing
  - Two-hand interaction
  - Throw mechanics with velocity tracking
  
- **VRUIInteraction** - 3D UI interaction in VR
  - Canvas raycasting
  - UI pointer events
  - Haptic feedback for UI

### Spatial Computing Systems
- **SpatialAnchor** - Persistent world anchors
  - Save/load anchor data
  - Cloud anchor support
  - Anchor persistence across sessions
  
- **PassthroughManager** - AR passthrough control
  - Multiple blend modes (opaque, alpha, additive)
  - Color adjustment (brightness, contrast, saturation)
  - Edge rendering
  
- **RoomScaleSetup** - Room-scale VR boundary system
  - Play area detection
  - Boundary visualization
  - Proximity warnings

## Installation

### Prerequisites
- Unity 2021.3 LTS or newer
- XR Interaction Toolkit 2.0+
- AR Foundation 5.0+ (for AR features)
- OpenXR Plugin 1.6+

### Setup Steps

1. **Install Required Packages** (Unity Package Manager)
   ```
   com.unity.xr.interaction.toolkit
   com.unity.xr.arfoundation
   com.unity.xr.openxr
   ```

2. **Enable XR Interaction Toolkit**
   - Edit > Project Settings > XR Plug-in Management
   - Enable OpenXR for your target platforms
   - Add interaction profiles (Quest, Vive, etc.)

3. **Generate Systems**
   ```python
   from unity_ar_vr import ARVREngine
   
   engine = ARVREngine()
   engine.generate_all_systems()
   ```

4. **Add to Unity**
   - Copy generated `.cs` files to your Unity project's Scripts folder
   - Systems will compile with `#if XR_INTERACTION_TOOLKIT` directive

## Usage Examples

### XR Controller Setup

```csharp
using UnityEngine;
using ARVRSystems.XRInteraction;

public class ControllerSetup : MonoBehaviour
{
    public XRController rightController;
    
    void Start()
    {
        rightController.OnTriggerPressed += HandleTrigger;
        rightController.OnGripPressed += HandleGrip;
        rightController.OnJoystickMoved += HandleJoystick;
    }
    
    void HandleTrigger(float value)
    {
        Debug.Log($"Trigger: {value}");
        if (value > 0.9f)
        {
            rightController.VibrateController(0.5f, 0.1f);
        }
    }
    
    void HandleGrip(float value)
    {
        Debug.Log($"Grip: {value}");
    }
    
    void HandleJoystick(Vector2 axis)
    {
        Debug.Log($"Joystick: {axis}");
    }
}
```

### Hand Tracking Setup

```csharp
using UnityEngine;
using ARVRSystems.XRInteraction;

public class HandTrackingSetup : MonoBehaviour
{
    public HandTracker rightHand;
    
    void Start()
    {
        rightHand.OnPinchDetected += HandlePinch;
        rightHand.OnGrabDetected += HandleGrab;
        rightHand.OnPointing += HandlePointing;
    }
    
    void HandlePinch(float strength)
    {
        Debug.Log($"Pinch strength: {strength}");
    }
    
    void HandleGrab()
    {
        Debug.Log("Grab gesture detected");
    }
    
    void HandlePointing(Ray pointRay)
    {
        Debug.Log($"Pointing at: {pointRay.direction}");
    }
}
```

### AR Plane Detection

```csharp
using UnityEngine;
using ARVRSystems.ARFoundation;

public class ARPlaneSetup : MonoBehaviour
{
    public ARPlaneDetector planeDetector;
    
    void Start()
    {
        planeDetector.OnPlaneAdded += HandlePlaneAdded;
        planeDetector.OnPlaneUpdated += HandlePlaneUpdated;
        planeDetector.SetPlaneDetectionMode(PlaneDetectionMode.Horizontal);
    }
    
    void HandlePlaneAdded(ARPlane plane)
    {
        Debug.Log($"Plane added: {plane.alignment}, Size: {plane.size}");
    }
    
    void HandlePlaneUpdated(ARPlane plane)
    {
        Debug.Log($"Plane updated: {plane.trackableId}");
    }
}
```

### VR Teleportation

```csharp
using UnityEngine;
using ARVRSystems.VRSystems;

public class TeleportSetup : MonoBehaviour
{
    public VRTeleporter teleporter;
    public XRController controller;
    
    void Update()
    {
        // Hold trigger to show arc
        if (controller.GetTriggerValue() > 0.5f)
        {
            teleporter.StartTeleport(
                controller.transform.position,
                controller.transform.forward
            );
        }
        // Release to teleport
        else if (teleporter.IsTeleporting())
        {
            teleporter.CompleteTeleport();
        }
    }
}
```

### Spatial Anchors

```csharp
using UnityEngine;
using ARVRSystems.SpatialComputing;

public class AnchorSetup : MonoBehaviour
{
    public SpatialAnchor spatialAnchor;
    
    void Start()
    {
        // Load saved anchors
        spatialAnchor.LoadAnchors();
        
        spatialAnchor.OnAnchorCreated += (id, anchor) => {
            Debug.Log($"Anchor created: {id}");
        };
    }
    
    public void CreateAnchorAtPosition(Vector3 position)
    {
        spatialAnchor.CreateAnchor("MyAnchor", position, Quaternion.identity);
        spatialAnchor.SaveAnchors();
    }
}
```

## Platform-Specific Configuration

### Meta Quest (Quest 2, Quest 3, Quest Pro)
- Enable hand tracking in Oculus settings
- Configure passthrough permissions
- Use Oculus Touch controller profile

### HoloLens 2
- Enable hand tracking and eye gaze
- Configure spatial mapping
- Use Microsoft Mixed Reality profile

### ARKit (iOS)
- Enable ARKit in XR Plug-in Management
- Configure camera permissions
- Use LiDAR for enhanced tracking (iPhone 12 Pro+)

### ARCore (Android)
- Enable ARCore in XR Plug-in Management
- Configure camera permissions
- Test on ARCore-compatible devices

### SteamVR / PC VR
- Install SteamVR
- Configure room-scale boundaries
- Use Vive or Index controller profiles

## OpenXR Configuration

All systems support OpenXR for cross-platform compatibility:

1. **Enable OpenXR**
   - Edit > Project Settings > XR Plug-in Management
   - Select OpenXR as the plug-in provider

2. **Add Interaction Profiles**
   - OpenXR > Interaction Profiles
   - Add: Oculus Touch, Vive Controller, Index Controller, etc.

3. **Enable Features**
   - Hand Tracking Subsystem
   - Eye Gaze Interaction
   - Plane Detection
   - Image Tracking
   - Anchor Subsystem

## Best Practices

### Performance
- Maintain 72Hz+ for VR (90Hz recommended)
- Use object pooling for AR content
- Optimize draw calls and batching
- Profile on target hardware

### User Comfort
- Implement smooth locomotion
- Provide comfort options (snap turning, vignettes)
- Follow platform-specific comfort guidelines
- Test with various users

### Interaction Design
- Provide multiple interaction methods
- Clear visual feedback
- Haptic confirmation
- Accessibility considerations

### Testing
- Test on actual hardware (not just editor)
- Test various hand sizes and tracking conditions
- Test in different lighting (for AR)
- Test boundary violations

## API Reference

### Events

All systems provide events for key actions:
- `OnSystemInitialized` - System ready
- `OnInteractionDetected` - User interaction
- `OnStateChanged` - State transitions
- `OnError` - Error conditions

### Common Methods

- `Initialize()` - Setup system
- `Enable(bool)` - Enable/disable system
- `Reset()` - Reset to default state
- `GetState()` - Query current state

## Troubleshooting

### Systems Not Compiling
- Ensure XR Interaction Toolkit is installed
- Check scripting define symbols include `XR_INTERACTION_TOOLKIT`
- Verify Unity version compatibility

### Hand Tracking Not Working
- Enable hand tracking in device settings
- Check camera permissions
- Ensure proper lighting conditions
- Verify hand tracking subsystem is enabled

### AR Tracking Issues
- Ensure sufficient lighting
- Look for textured surfaces
- Allow time for environment scanning
- Check camera permissions

### VR Performance Issues
- Reduce draw calls
- Optimize shaders
- Use single-pass rendering
- Profile GPU/CPU usage

## Module Information

- **Version**: 1.0.0
- **Module Number**: 192
- **Systems Generated**: 12
- **Target Unity Version**: 2021.3 LTS+
- **License**: Production-ready, fully customizable

## Generated Files

- `XRController.cs` - XR controller input
- `HandTracker.cs` - Hand tracking
- `GazeInteraction.cs` - Gaze interaction
- `ARPlaneDetector.cs` - Plane detection
- `ARImageTracker.cs` - Image tracking
- `ARObjectPlacer.cs` - Object placement
- `VRTeleporter.cs` - Teleportation
- `VRGrabInteraction.cs` - Grab interaction
- `VRUIInteraction.cs` - UI interaction
- `SpatialAnchor.cs` - Spatial anchors
- `PassthroughManager.cs` - Passthrough
- `RoomScaleSetup.cs` - Room-scale

## Support

For issues or questions:
1. Check GENERATION_SUMMARY.md for examples
2. Review Unity XR documentation
3. Test on target hardware
4. Check platform-specific settings

---

**Unity AR/VR Intelligence Module #192**  
Production-ready AR/VR systems for Unity XR development
