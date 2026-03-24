# Unity Input System Intelligence - Module #172

Comprehensive input management system using Unity's new Input System with 12 complete systems.

## Overview

This module generates production-ready Unity C# code for modern input management including rebinding, controller support, touch input, combos, and input recording. All systems use Unity's new Input System package.

## Systems Included

### Input Manager (2)
1. **InputManager** - Central input management with New Input System integration
2. **InputRebinding** - Runtime key rebinding with save/load

### Controller & Touch (3)
3. **GamepadController** - Gamepad support with rumble and dead zones
4. **TouchInputManager** - Multi-touch with gesture recognition
5. **VirtualJoystick** - On-screen joystick for mobile

### Input Buffer & Combos (4)
6. **InputBuffer** - Frame-perfect input buffering
7. **ComboSystem** - Fighting game style combo detection
8. **InputSequenceDetector** - Advanced pattern matching
9. **ActionQueue** - Priority-based action queue

### Input Recording (3)
10. **InputRecorder** - Record input sequences with timestamps
11. **InputPlayback** - Playback recordings with speed control
12. **InputMacro** - Automated input macros with hotkeys

## Installation

```bash
cd unity_input
python input_engine.py
```

This generates all 12 C# files. Copy them to your Unity project's `Assets/Scripts/Input/` folder.

**Required Package:** Unity Input System (com.unity.inputsystem)

## Quick Start

### Input Manager

```csharp
// Get input
InputManager input = InputManager.Instance;
bool jump = input.GetButtonDown("Jump");
Vector2 movement = input.GetVector2("Movement");

// Switch action maps
input.SwitchActionMap("Gameplay");
input.DisableActionMap("UI");

// Check device
if (input.IsUsingGamepad())
{
    // Show controller prompts
}
```

### Input Rebinding

```csharp
// Rebind key
InputRebinding rebinding = GetComponent<InputRebinding>();
rebinding.StartRebinding("Jump", 0, success =>
{
    if (success)
    {
        Debug.Log("Rebound successfully");
    }
});

// Reset bindings
rebinding.ResetAllBindings();

// Save/Load
rebinding.SaveBindings();
rebinding.LoadBindings();
```

### Gamepad Controller

```csharp
// Gamepad input
GamepadController gamepad = GetComponent<GamepadController>();
Vector2 leftStick = gamepad.GetLeftStick();
float rightTrigger = gamepad.GetRightTrigger();

// Rumble
gamepad.RumbleHeavy(0.5f);
gamepad.Rumble(0.8f, 0.5f, 1f);
```

### Touch Input

```csharp
// Touch gestures
TouchInputManager touch = GetComponent<TouchInputManager>();

touch.OnTap += (pos) => Debug.Log("Tap at " + pos);
touch.OnSwipeDirection += (dir) => Debug.Log("Swipe " + dir);
touch.OnPinch += (delta) => Zoom(delta);
```

## Usage Examples

### Example 1: Complete Player Controller

```csharp
public class PlayerController : MonoBehaviour
{
    private InputManager input;
    private InputBuffer buffer;
    
    void Start()
    {
        input = InputManager.Instance;
        buffer = GetComponent<InputBuffer>();
    }
    
    void Update()
    {
        // Movement
        Vector2 move = input.GetVector2("Movement");
        transform.Translate(move * speed * Time.deltaTime);
        
        // Jump with input buffering
        if (input.GetButtonDown("Jump"))
        {
            buffer.BufferInput("Jump");
        }
        
        if (IsGrounded() && buffer.ConsumeInput("Jump"))
        {
            Jump();
        }
        
        // Attack
        if (input.GetButtonDown("Attack"))
        {
            Attack();
        }
    }
}
```

### Example 2: Combo System

```csharp
public class FighterController : MonoBehaviour
{
    private ComboSystem combos;
    
    void Start()
    {
        combos = GetComponent<ComboSystem>();
        combos.OnComboExecuted += OnCombo;
    }
    
    void Update()
    {
        // Register inputs
        if (Input.GetKeyDown(KeyCode.A)) combos.RegisterInput("A");
        if (Input.GetKeyDown(KeyCode.B)) combos.RegisterInput("B");
        if (Input.GetKeyDown(KeyCode.C)) combos.RegisterInput("C");
    }
    
    void OnCombo(string comboName)
    {
        switch (comboName)
        {
            case "SuperCombo":
                ExecuteSuperMove();
                break;
        }
    }
}
```

### Example 3: Mobile Touch Controls

```csharp
public class MobileController : MonoBehaviour
{
    private VirtualJoystick joystick;
    private TouchInputManager touch;
    
    void Start()
    {
        joystick = FindObjectOfType<VirtualJoystick>();
        touch = GetComponent<TouchInputManager>();
        
        touch.OnTap += OnTap;
        touch.OnSwipe += OnSwipe;
    }
    
    void Update()
    {
        // Movement from virtual joystick
        Vector2 input = joystick.GetInput();
        Move(input);
    }
    
    void OnTap(Vector2 position)
    {
        // Tap to jump
        Jump();
    }
    
    void OnSwipe(Vector2 start, Vector2 end)
    {
        // Swipe to dash
        Dash(end - start);
    }
}
```

### Example 4: Input Recording

```csharp
public class ReplaySystem : MonoBehaviour
{
    private InputRecorder recorder;
    private InputPlayback playback;
    
    void Start()
    {
        recorder = GetComponent<InputRecorder>();
        playback = GetComponent<InputPlayback>();
    }
    
    void Update()
    {
        // Start recording
        if (Input.GetKeyDown(KeyCode.F5))
        {
            recorder.StartRecording("GameRecording");
        }
        
        // Stop and save
        if (Input.GetKeyDown(KeyCode.F6))
        {
            var recording = recorder.StopRecording();
            recorder.SaveRecording(recording, "replay.json");
        }
        
        // Playback
        if (Input.GetKeyDown(KeyCode.F7))
        {
            var recording = recorder.LoadRecording("replay.json");
            playback.StartPlayback(recording);
        }
        
        // Record inputs while recording
        if (recorder.IsRecording())
        {
            if (Input.GetKeyDown(KeyCode.Space))
            {
                recorder.RecordButton("Jump", true);
            }
        }
    }
}
```

## API Reference

### InputManager
- `GetButtonDown(string actionName)` - Button pressed this frame
- `GetButton(string actionName)` - Button currently held
- `GetAxis(string actionName)` - Get axis value
- `GetVector2(string actionName)` - Get Vector2 input
- `EnableInput() / DisableInput()` - Enable/disable all input
- `SwitchActionMap(string mapName)` - Switch input context
- `IsUsingGamepad()` - Check if using gamepad
- `GetCurrentGamepad()` - Get current gamepad device

### InputRebinding
- `StartRebinding(string action, int index, Action<bool> callback)` - Start rebind
- `ResetBinding(string action, int index)` - Reset to default
- `ResetAllBindings()` - Reset all to defaults
- `SaveBindings() / LoadBindings()` - Persist bindings

### GamepadController
- `GetLeftStick() / GetRightStick()` - Get stick input with dead zone
- `GetLeftTrigger() / GetRightTrigger()` - Get trigger values
- `Rumble(float low, float high, float duration)` - Custom rumble
- `RumbleLight/Medium/Heavy()` - Preset rumbles
- `GetButtonDown(GamepadButton button)` - Button pressed

### TouchInputManager
- `OnTap` - Single tap event
- `OnDoubleTap` - Double tap event
- `OnSwipe` - Swipe event with start/end positions
- `OnSwipeDirection` - Swipe direction (Up/Down/Left/Right)
- `OnPinch` - Pinch gesture (zoom)
- `OnTouchHold` - Long press event
- `GetTouchCount()` - Active touch count

### InputBuffer
- `BufferInput(string action)` - Buffer an input
- `ConsumeInput(string action)` - Check and consume buffered input
- `HasInput(string action)` - Check without consuming
- `GetInputAge(string action)` - Time since buffered
- `ClearAll()` - Clear buffer

### ComboSystem
- `RegisterInput(string input)` - Register input for combo detection
- `OnComboExecuted` - Event when combo completed
- `OnComboProgress` - Event for partial combo progress
- `ResetCombo()` - Clear current sequence

### InputRecorder
- `StartRecording(string name)` - Start recording
- `StopRecording()` - Stop and get recording
- `RecordButton/Axis/Vector2()` - Record specific input types
- `SaveRecording(Recording, string path)` - Save to file
- `LoadRecording(string path)` - Load from file

### InputPlayback
- `StartPlayback(Recording)` - Play recording
- `StopPlayback()` - Stop playback
- `SetPlaybackSpeed(float speed)` - Adjust speed (0.1-10x)
- `SetLoopPlayback(bool loop)` - Enable looping
- `GetPlaybackProgress()` - Progress (0-1)

## Features

### Input Manager
- New Input System integration with PlayerInput
- Automatic device switching (keyboard/gamepad/touch)
- Action map management
- Input enable/disable
- Control scheme detection
- Event-driven input handling

### Rebinding
- Runtime key rebinding
- Conflict detection
- Save/load to PlayerPrefs
- Reset to defaults
- Display string generation
- Composite binding support

### Controller
- Full gamepad support (Xbox, PlayStation, generic)
- Analog stick dead zones
- Trigger dead zones
- Motor rumble with presets
- Button state tracking
- Button prompt helpers

### Touch
- Multi-touch support
- Gesture recognition (tap, double-tap, swipe, pinch, hold)
- Swipe direction detection
- Touch zones
- Dynamic virtual joystick
- Mobile-optimized

### Input Buffer
- Frame-perfect input window
- Input consumption system
- Buffer timeout
- Auto-cleanup
- Multiple buffered inputs

### Combos
- Fighting game combos
- Timing windows
- Partial match detection
- Combo chains
- Event callbacks

### Recording
- Timestamped input recording
- Save/load to JSON
- Playback with speed control
- Loop playback
- Input macros with hotkeys

## Integration Notes

- Requires **Unity Input System** package
- Works with Input Action Assets
- Supports multiple control schemes
- Compatible with Unity 2021.3+
- All systems are singleton or component-based
- Events for extensibility

## Performance Considerations

- Input buffering uses lightweight lists
- Dead zone calculation optimized
- Touch gesture detection cached
- Recording with configurable max length
- Auto-cleanup of expired inputs
- Efficient pattern matching

---

**Module #172 - Unity Input System Intelligence**  
*12 systems for comprehensive input management*
