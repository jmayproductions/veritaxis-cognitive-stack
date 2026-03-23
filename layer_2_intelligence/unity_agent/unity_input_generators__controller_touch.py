"""
Unity Input System Intelligence - Controller & Touch Input Generators
Module #172

Generates Unity C# code for controller and touch input:
- Gamepad controller
- Touch input manager
- Virtual joystick
"""


class ControllerTouchGenerator:
    """Generate Unity C# code for controller and touch input"""
    
    def __init__(self):
        self.namespace = "Game.Input"
    
    def generate_gamepad_controller(self) -> str:
        """
        Generate GamepadController
        
        Features:
        - Gamepad rumble
        - Button prompts
        - Dead zone handling
        - Multiple gamepad support
        """
        
        return '''using UnityEngine;
using UnityEngine.InputSystem;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Advanced gamepad controller with rumble and button prompts
    /// </summary>
    public class GamepadController : MonoBehaviour
    {
        public enum GamepadButton
        {
            South, North, East, West,
            LeftShoulder, RightShoulder,
            LeftTrigger, RightTrigger,
            LeftStick, RightStick,
            Start, Select,
            DPadUp, DPadDown, DPadLeft, DPadRight
        }
        
        [Header("Settings")]
        [SerializeField] private int playerIndex = 0;
        [SerializeField] private float stickDeadZone = 0.2f;
        [SerializeField] private float triggerDeadZone = 0.1f;
        
        [Header("Rumble")]
        [SerializeField] private bool enableRumble = true;
        [SerializeField] private float rumbleMultiplier = 1f;
        
        private Gamepad currentGamepad;
        private Dictionary<GamepadButton, bool> buttonStates = new Dictionary<GamepadButton, bool>();
        private Dictionary<GamepadButton, bool> buttonDownStates = new Dictionary<GamepadButton, bool>();
        
        private float rumbleTimeRemaining = 0f;
        private float lowFrequencyRumble = 0f;
        private float highFrequencyRumble = 0f;
        
        private void Start()
        {
            UpdateCurrentGamepad();
        }
        
        private void Update()
        {
            UpdateCurrentGamepad();
            UpdateButtonStates();
            UpdateRumble();
        }
        
        private void UpdateCurrentGamepad()
        {
            if (Gamepad.all.Count == 0)
            {
                currentGamepad = null;
                return;
            }
            
            if (playerIndex >= Gamepad.all.Count)
            {
                playerIndex = 0;
            }
            
            currentGamepad = Gamepad.all[playerIndex];
        }
        
        private void UpdateButtonStates()
        {
            if (currentGamepad == null)
                return;
            
            UpdateButtonState(GamepadButton.South, currentGamepad.buttonSouth.isPressed);
            UpdateButtonState(GamepadButton.North, currentGamepad.buttonNorth.isPressed);
            UpdateButtonState(GamepadButton.East, currentGamepad.buttonEast.isPressed);
            UpdateButtonState(GamepadButton.West, currentGamepad.buttonWest.isPressed);
            UpdateButtonState(GamepadButton.LeftShoulder, currentGamepad.leftShoulder.isPressed);
            UpdateButtonState(GamepadButton.RightShoulder, currentGamepad.rightShoulder.isPressed);
            UpdateButtonState(GamepadButton.Start, currentGamepad.startButton.isPressed);
            UpdateButtonState(GamepadButton.Select, currentGamepad.selectButton.isPressed);
            UpdateButtonState(GamepadButton.LeftStick, currentGamepad.leftStickButton.isPressed);
            UpdateButtonState(GamepadButton.RightStick, currentGamepad.rightStickButton.isPressed);
            UpdateButtonState(GamepadButton.DPadUp, currentGamepad.dpad.up.isPressed);
            UpdateButtonState(GamepadButton.DPadDown, currentGamepad.dpad.down.isPressed);
            UpdateButtonState(GamepadButton.DPadLeft, currentGamepad.dpad.left.isPressed);
            UpdateButtonState(GamepadButton.DPadRight, currentGamepad.dpad.right.isPressed);
        }
        
        private void UpdateButtonState(GamepadButton button, bool isPressed)
        {
            bool wasPressed = buttonStates.ContainsKey(button) && buttonStates[button];
            buttonStates[button] = isPressed;
            buttonDownStates[button] = isPressed && !wasPressed;
        }
        
        private void UpdateRumble()
        {
            if (!enableRumble || currentGamepad == null)
                return;
            
            if (rumbleTimeRemaining > 0f)
            {
                rumbleTimeRemaining -= Time.deltaTime;
                
                if (rumbleTimeRemaining <= 0f)
                {
                    StopRumble();
                }
            }
        }
        
        /// <summary>
        /// Get button down (pressed this frame)
        /// </summary>
        public bool GetButtonDown(GamepadButton button)
        {
            return buttonDownStates.ContainsKey(button) && buttonDownStates[button];
        }
        
        /// <summary>
        /// Get button (currently held)
        /// </summary>
        public bool GetButton(GamepadButton button)
        {
            return buttonStates.ContainsKey(button) && buttonStates[button];
        }
        
        /// <summary>
        /// Get left stick with dead zone
        /// </summary>
        public Vector2 GetLeftStick()
        {
            if (currentGamepad == null)
                return Vector2.zero;
            
            Vector2 stick = currentGamepad.leftStick.ReadValue();
            return ApplyDeadZone(stick, stickDeadZone);
        }
        
        /// <summary>
        /// Get right stick with dead zone
        /// </summary>
        public Vector2 GetRightStick()
        {
            if (currentGamepad == null)
                return Vector2.zero;
            
            Vector2 stick = currentGamepad.rightStick.ReadValue();
            return ApplyDeadZone(stick, stickDeadZone);
        }
        
        /// <summary>
        /// Get left trigger with dead zone
        /// </summary>
        public float GetLeftTrigger()
        {
            if (currentGamepad == null)
                return 0f;
            
            float value = currentGamepad.leftTrigger.ReadValue();
            return value > triggerDeadZone ? value : 0f;
        }
        
        /// <summary>
        /// Get right trigger with dead zone
        /// </summary>
        public float GetRightTrigger()
        {
            if (currentGamepad == null)
                return 0f;
            
            float value = currentGamepad.rightTrigger.ReadValue();
            return value > triggerDeadZone ? value : 0f;
        }
        
        private Vector2 ApplyDeadZone(Vector2 input, float deadZone)
        {
            float magnitude = input.magnitude;
            
            if (magnitude < deadZone)
                return Vector2.zero;
            
            // Remap from deadzone to 1.0
            float adjustedMagnitude = (magnitude - deadZone) / (1f - deadZone);
            return input.normalized * adjustedMagnitude;
        }
        
        /// <summary>
        /// Rumble gamepad
        /// </summary>
        public void Rumble(float lowFrequency, float highFrequency, float duration)
        {
            if (!enableRumble || currentGamepad == null)
                return;
            
            lowFrequencyRumble = Mathf.Clamp01(lowFrequency * rumbleMultiplier);
            highFrequencyRumble = Mathf.Clamp01(highFrequency * rumbleMultiplier);
            rumbleTimeRemaining = duration;
            
            currentGamepad.SetMotorSpeeds(lowFrequencyRumble, highFrequencyRumble);
        }
        
        /// <summary>
        /// Light rumble preset
        /// </summary>
        public void RumbleLight(float duration = 0.2f)
        {
            Rumble(0.2f, 0.4f, duration);
        }
        
        /// <summary>
        /// Medium rumble preset
        /// </summary>
        public void RumbleMedium(float duration = 0.3f)
        {
            Rumble(0.5f, 0.7f, duration);
        }
        
        /// <summary>
        /// Heavy rumble preset
        /// </summary>
        public void RumbleHeavy(float duration = 0.5f)
        {
            Rumble(0.8f, 1.0f, duration);
        }
        
        /// <summary>
        /// Stop rumble
        /// </summary>
        public void StopRumble()
        {
            if (currentGamepad != null)
            {
                currentGamepad.SetMotorSpeeds(0f, 0f);
            }
            
            rumbleTimeRemaining = 0f;
            lowFrequencyRumble = 0f;
            highFrequencyRumble = 0f;
        }
        
        /// <summary>
        /// Get button prompt sprite name
        /// </summary>
        public string GetButtonPrompt(GamepadButton button)
        {
            // Return sprite name based on button
            // Can be customized per controller type
            return button.ToString();
        }
        
        /// <summary>
        /// Check if gamepad connected
        /// </summary>
        public bool IsConnected()
        {
            return currentGamepad != null;
        }
        
        private void OnDestroy()
        {
            StopRumble();
        }
    }
}'''
    
    def generate_touch_input(self) -> str:
        """
        Generate TouchInputManager
        
        Features:
        - Multi-touch support
        - Gesture recognition
        - Touch zones
        - Swipe detection
        """
        
        return '''using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.EnhancedTouch;
using System;
using System.Collections.Generic;
using Touch = UnityEngine.InputSystem.EnhancedTouch.Touch;

namespace Game.Input
{
    /// <summary>
    /// Touch input manager with gesture recognition
    /// </summary>
    public class TouchInputManager : MonoBehaviour
    {
        public enum SwipeDirection
        {
            None, Up, Down, Left, Right
        }
        
        [Header("Settings")]
        [SerializeField] private bool enableOnStart = true;
        [SerializeField] private float swipeThreshold = 50f;
        [SerializeField] private float tapMaxDuration = 0.3f;
        [SerializeField] private float doubleTapWindow = 0.3f;
        
        [Header("Pinch")]
        [SerializeField] private float pinchThreshold = 10f;
        
        // Events
        public event Action<Vector2> OnTap;
        public event Action<Vector2> OnDoubleTap;
        public event Action<Vector2, Vector2> OnSwipe;
        public event Action<SwipeDirection> OnSwipeDirection;
        public event Action<float> OnPinch;
        public event Action<Vector2, float> OnTouchHold;
        
        private Dictionary<int, TouchData> activeTouches = new Dictionary<int, TouchData>();
        private float lastTapTime = 0f;
        private Vector2 lastTapPosition;
        
        private class TouchData
        {
            public Vector2 startPosition;
            public float startTime;
            public Vector2 currentPosition;
            public bool moved;
        }
        
        private void Start()
        {
            if (enableOnStart)
            {
                EnableTouch();
            }
        }
        
        private void OnEnable()
        {
            if (enableOnStart)
            {
                EnableTouch();
            }
        }
        
        private void OnDisable()
        {
            DisableTouch();
        }
        
        /// <summary>
        /// Enable touch input
        /// </summary>
        public void EnableTouch()
        {
            EnhancedTouchSupport.Enable();
        }
        
        /// <summary>
        /// Disable touch input
        /// </summary>
        public void DisableTouch()
        {
            EnhancedTouchSupport.Disable();
        }
        
        private void Update()
        {
            ProcessTouches();
            DetectGestures();
        }
        
        private void ProcessTouches()
        {
            var touches = Touch.activeTouches;
            
            // Process active touches
            foreach (var touch in touches)
            {
                int fingerId = touch.finger.index;
                
                if (!activeTouches.ContainsKey(fingerId))
                {
                    // New touch
                    activeTouches[fingerId] = new TouchData
                    {
                        startPosition = touch.screenPosition,
                        startTime = Time.time,
                        currentPosition = touch.screenPosition,
                        moved = false
                    };
                }
                else
                {
                    // Update existing touch
                    TouchData data = activeTouches[fingerId];
                    data.currentPosition = touch.screenPosition;
                    
                    if (Vector2.Distance(data.startPosition, data.currentPosition) > 5f)
                    {
                        data.moved = true;
                    }
                }
                
                // Check for touch end
                if (touch.phase == UnityEngine.InputSystem.TouchPhase.Ended)
                {
                    HandleTouchEnd(fingerId);
                }
            }
            
            // Remove inactive touches
            List<int> toRemove = new List<int>();
            foreach (var kvp in activeTouches)
            {
                bool stillActive = false;
                foreach (var touch in touches)
                {
                    if (touch.finger.index == kvp.Key)
                    {
                        stillActive = true;
                        break;
                    }
                }
                
                if (!stillActive)
                {
                    toRemove.Add(kvp.Key);
                }
            }
            
            foreach (int id in toRemove)
            {
                activeTouches.Remove(id);
            }
        }
        
        private void HandleTouchEnd(int fingerId)
        {
            if (!activeTouches.TryGetValue(fingerId, out TouchData data))
                return;
            
            float duration = Time.time - data.startTime;
            Vector2 delta = data.currentPosition - data.startPosition;
            
            // Tap detection
            if (!data.moved && duration <= tapMaxDuration)
            {
                HandleTap(data.startPosition);
            }
            // Swipe detection
            else if (delta.magnitude >= swipeThreshold)
            {
                HandleSwipe(data.startPosition, data.currentPosition, delta);
            }
        }
        
        private void HandleTap(Vector2 position)
        {
            OnTap?.Invoke(position);
            
            // Double tap detection
            float timeSinceLastTap = Time.time - lastTapTime;
            if (timeSinceLastTap <= doubleTapWindow && 
                Vector2.Distance(position, lastTapPosition) < 50f)
            {
                OnDoubleTap?.Invoke(position);
            }
            
            lastTapTime = Time.time;
            lastTapPosition = position;
        }
        
        private void HandleSwipe(Vector2 start, Vector2 end, Vector2 delta)
        {
            OnSwipe?.Invoke(start, end);
            
            // Determine swipe direction
            SwipeDirection direction = GetSwipeDirection(delta);
            OnSwipeDirection?.Invoke(direction);
        }
        
        private SwipeDirection GetSwipeDirection(Vector2 delta)
        {
            if (Mathf.Abs(delta.x) > Mathf.Abs(delta.y))
            {
                return delta.x > 0 ? SwipeDirection.Right : SwipeDirection.Left;
            }
            else
            {
                return delta.y > 0 ? SwipeDirection.Up : SwipeDirection.Down;
            }
        }
        
        private void DetectGestures()
        {
            var touches = Touch.activeTouches;
            
            // Pinch gesture (two fingers)
            if (touches.Count == 2)
            {
                DetectPinch(touches);
            }
            
            // Hold gesture
            foreach (var touch in touches)
            {
                int fingerId = touch.finger.index;
                if (activeTouches.TryGetValue(fingerId, out TouchData data))
                {
                    float holdDuration = Time.time - data.startTime;
                    if (holdDuration > 0.5f && !data.moved)
                    {
                        OnTouchHold?.Invoke(touch.screenPosition, holdDuration);
                    }
                }
            }
        }
        
        private void DetectPinch(ReadOnlyArray<Touch> touches)
        {
            Vector2 touch0Pos = touches[0].screenPosition;
            Vector2 touch1Pos = touches[1].screenPosition;
            
            Vector2 touch0PrevPos = touches[0].screenPosition - touches[0].delta;
            Vector2 touch1PrevPos = touches[1].screenPosition - touches[1].delta;
            
            float prevDistance = Vector2.Distance(touch0PrevPos, touch1PrevPos);
            float currentDistance = Vector2.Distance(touch0Pos, touch1Pos);
            
            float delta = currentDistance - prevDistance;
            
            if (Mathf.Abs(delta) > pinchThreshold * Time.deltaTime)
            {
                OnPinch?.Invoke(delta);
            }
        }
        
        /// <summary>
        /// Get primary touch position
        /// </summary>
        public Vector2 GetPrimaryTouchPosition()
        {
            var touches = Touch.activeTouches;
            return touches.Count > 0 ? touches[0].screenPosition : Vector2.zero;
        }
        
        /// <summary>
        /// Get touch count
        /// </summary>
        public int GetTouchCount()
        {
            return Touch.activeTouches.Count;
        }
        
        /// <summary>
        /// Check if touching
        /// </summary>
        public bool IsTouching()
        {
            return Touch.activeTouches.Count > 0;
        }
    }
}'''
    
    def generate_virtual_joystick(self) -> str:
        """
        Generate VirtualJoystick
        
        Features:
        - On-screen joystick
        - Dynamic positioning
        - Visual feedback
        - Normalized output
        """
        
        return '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;

namespace Game.Input
{
    /// <summary>
    /// Virtual joystick for mobile devices
    /// </summary>
    public class VirtualJoystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        [Header("References")]
        [SerializeField] private RectTransform background;
        [SerializeField] private RectTransform handle;
        
        [Header("Settings")]
        [SerializeField] private float handleRange = 50f;
        [SerializeField] private float deadZone = 0.1f;
        [SerializeField] private bool dynamicPosition = true;
        [SerializeField] private bool snapBack = true;
        [SerializeField] private float snapSpeed = 10f;
        
        [Header("Visual")]
        [SerializeField] private bool hideWhenReleased = true;
        [SerializeField] private float fadeSpeed = 5f;
        
        private Vector2 input = Vector2.zero;
        private Vector2 centerPosition;
        private bool isPressed = false;
        
        private CanvasGroup canvasGroup;
        private Canvas parentCanvas;
        
        private void Start()
        {
            centerPosition = background.anchoredPosition;
            
            canvasGroup = GetComponent<CanvasGroup>();
            if (canvasGroup == null)
            {
                canvasGroup = gameObject.AddComponent<CanvasGroup>();
            }
            
            parentCanvas = GetComponentInParent<Canvas>();
            
            if (hideWhenReleased)
            {
                canvasGroup.alpha = 0f;
            }
        }
        
        private void Update()
        {
            // Snap back to center
            if (!isPressed && snapBack)
            {
                handle.anchoredPosition = Vector2.Lerp(
                    handle.anchoredPosition,
                    Vector2.zero,
                    Time.deltaTime * snapSpeed
                );
                
                input = Vector2.Lerp(input, Vector2.zero, Time.deltaTime * snapSpeed);
            }
            
            // Fade in/out
            if (hideWhenReleased)
            {
                float targetAlpha = isPressed ? 1f : 0f;
                canvasGroup.alpha = Mathf.Lerp(canvasGroup.alpha, targetAlpha, Time.deltaTime * fadeSpeed);
            }
        }
        
        public void OnPointerDown(PointerEventData eventData)
        {
            isPressed = true;
            
            if (dynamicPosition)
            {
                Vector2 localPoint;
                RectTransformUtility.ScreenPointToLocalPointInRectangle(
                    parentCanvas.transform as RectTransform,
                    eventData.position,
                    eventData.pressEventCamera,
                    out localPoint
                );
                
                background.anchoredPosition = localPoint;
            }
            
            OnDrag(eventData);
        }
        
        public void OnDrag(PointerEventData eventData)
        {
            Vector2 position;
            if (RectTransformUtility.ScreenPointToLocalPointInRectangle(
                background,
                eventData.position,
                eventData.pressEventCamera,
                out position))
            {
                // Clamp to handle range
                position = Vector2.ClampMagnitude(position, handleRange);
                handle.anchoredPosition = position;
                
                // Calculate normalized input
                input = position / handleRange;
                
                // Apply dead zone
                if (input.magnitude < deadZone)
                {
                    input = Vector2.zero;
                }
                else
                {
                    // Remap from deadzone to 1.0
                    float magnitude = input.magnitude;
                    float adjustedMagnitude = (magnitude - deadZone) / (1f - deadZone);
                    input = input.normalized * adjustedMagnitude;
                }
            }
        }
        
        public void OnPointerUp(PointerEventData eventData)
        {
            isPressed = false;
            
            if (dynamicPosition)
            {
                background.anchoredPosition = centerPosition;
            }
        }
        
        /// <summary>
        /// Get input value (-1 to 1)
        /// </summary>
        public Vector2 GetInput()
        {
            return input;
        }
        
        /// <summary>
        /// Get horizontal input
        /// </summary>
        public float GetHorizontal()
        {
            return input.x;
        }
        
        /// <summary>
        /// Get vertical input
        /// </summary>
        public float GetVertical()
        {
            return input.y;
        }
        
        /// <summary>
        /// Check if joystick is being used
        /// </summary>
        public bool IsPressed()
        {
            return isPressed;
        }
        
        /// <summary>
        /// Reset joystick
        /// </summary>
        public void Reset()
        {
            input = Vector2.zero;
            handle.anchoredPosition = Vector2.zero;
            isPressed = false;
        }
    }
}'''
    
    def generate_all_controller_touch_systems(self) -> dict:
        """Generate all controller and touch input systems"""
        
        return {
            "GamepadController.cs": self.generate_gamepad_controller(),
            "TouchInputManager.cs": self.generate_touch_input(),
            "VirtualJoystick.cs": self.generate_virtual_joystick()
        }


if __name__ == "__main__":
    generator = ControllerTouchGenerator()
    
    print("Unity Input System Intelligence - Controller & Touch")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. GamepadController - Gamepad with rumble support")
    print("  2. TouchInputManager - Multi-touch with gestures")
    print("  3. VirtualJoystick - On-screen joystick")
    print("\n" + "=" * 60)
