# Unity AR/VR Module #192 - Quick Reference

## Quick Start
```python
from unity_ar_vr import ARVREngine

engine = ARVREngine()
engine.generate_all_systems()
```

## Generated Systems (12)

### XR Interaction
| System | Purpose | Key Features |
|--------|---------|--------------|
| **XRController** | Controller input | Buttons, triggers, joysticks, haptics |
| **HandTracker** | Hand tracking | Pinch, grab, pointing gestures |
| **GazeInteraction** | Eye tracking | Dwell selection, gaze cursor |

### AR Foundation
| System | Purpose | Key Features |
|--------|---------|--------------|
| **ARPlaneDetector** | Plane detection | Horizontal/vertical, boundaries |
| **ARImageTracker** | Image tracking | Reference library, anchoring |
| **ARObjectPlacer** | Object placement | Touch placement, validation |

### VR Systems
| System | Purpose | Key Features |
|--------|---------|--------------|
| **VRTeleporter** | Teleportation | Arc visualization, validation |
| **VRGrabInteraction** | Grab objects | Physics grabs, two-hand |
| **VRUIInteraction** | UI interaction | Canvas raycast, haptics |

### Spatial Computing
| System | Purpose | Key Features |
|--------|---------|--------------|
| **SpatialAnchor** | Persistent anchors | Save/load, cloud anchors |
| **PassthroughManager** | AR passthrough | Blend modes, color adjust |
| **RoomScaleSetup** | Room boundaries | Play area, warnings |

## Common Usage Patterns

### Controller Input
```csharp
xrController.OnTriggerPressed += (value) => {
    Debug.Log($"Trigger: {value}");
    xrController.VibrateController(0.5f, 0.1f);
};
```

### Hand Tracking
```csharp
handTracker.OnPinchDetected += (strength) => {
    Debug.Log($"Pinch: {strength}");
};
handTracker.OnGrabDetected += () => {
    Debug.Log("Grab gesture");
};
```

### AR Plane Detection
```csharp
planeDetector.OnPlaneAdded += (plane) => {
    Debug.Log($"Plane: {plane.alignment}");
};
```

### VR Teleportation
```csharp
if (triggerPressed) {
    teleporter.StartTeleport(pos, dir);
} else if (teleporter.IsTeleporting()) {
    teleporter.CompleteTeleport();
}
```

### Spatial Anchors
```csharp
spatialAnchor.CreateAnchor("Marker", position, rotation);
spatialAnchor.SaveAnchors();
spatialAnchor.LoadAnchors();
```

## Platform Support
- ✅ Meta Quest (2, 3, Pro)
- ✅ HoloLens 2
- ✅ ARKit (iOS)
- ✅ ARCore (Android)
- ✅ SteamVR
- ✅ OpenXR

## Requirements
- Unity 2021.3 LTS+
- XR Interaction Toolkit 2.0+
- AR Foundation 5.0+
- OpenXR Plugin 1.6+

## Key Features
- ✨ XR Interaction Toolkit integration
- ✨ AR Foundation support
- ✨ OpenXR compatible
- ✨ Event-driven architecture
- ✨ Production-ready code
- ✨ Complete documentation

## Module Info
- **Module**: #192
- **Version**: 1.0.0
- **Status**: ✅ Complete
- **Systems**: 12
- **Generators**: 4
