"""
Unity Input System - Device & Rebinding Generator
Module #183

Generates device handling and key rebinding systems.
"""


class InputDeviceGenerator:
    """Generator for device and rebinding systems"""
    
    def generate_gamepad_controller(self) -> str:
        """
        Generate Gamepad Controller
        
        Gamepad/controller support
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using UnityEngine.Events;

/// <summary>
/// Gamepad Controller - Gamepad/controller support
/// Part of Module #183: Unity Input System
/// </summary>
public class GamepadController : MonoBehaviour
{
    [Header("Gamepad Settings")]
    [SerializeField] private int playerIndex = 0;
    [SerializeField] private float analogDeadzone = 0.2f;
    [SerializeField] private float triggerDeadzone = 0.1f;
    
    [Header("Vibration")]
    [SerializeField] private bool enableVibration = true;
    [SerializeField] private float vibrationDuration = 0.2f;
    
    [Header("Events")]
    public UnityEvent<string> onButtonPressed;
    public UnityEvent onGamepadConnected;
    public UnityEvent onGamepadDisconnected;
    
    private bool isConnected;
    private Dictionary<string, bool> buttonStates;
    private Dictionary<string, float> axisValues;
    
    private const string LEFT_STICK_X = "LeftStickX";
    private const string LEFT_STICK_Y = "LeftStickY";
    private const string RIGHT_STICK_X = "RightStickX";
    private const string RIGHT_STICK_Y = "RightStickY";
    private const string LEFT_TRIGGER = "LeftTrigger";
    private const string RIGHT_TRIGGER = "RightTrigger";
    private const string DPAD_X = "DPadX";
    private const string DPAD_Y = "DPadY";
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Initialize()
    {
        buttonStates = new Dictionary<string, bool>();
        axisValues = new Dictionary<string, float>();
    }
    
    private void Update()
    {
        CheckConnection();
        
        if (isConnected)
        {
            UpdateInputs();
        }
    }
    
    /// <summary>
    /// Check connection
    /// </summary>
    private void CheckConnection()
    {
        string[] joysticks = Input.GetJoystickNames();
        bool wasConnected = isConnected;
        
        isConnected = joysticks.Length > playerIndex && !string.IsNullOrEmpty(joysticks[playerIndex]);
        
        if (isConnected && !wasConnected)
        {
            onGamepadConnected?.Invoke();
            Debug.Log($"[Gamepad] Connected: {joysticks[playerIndex]}");
        }
        else if (!isConnected && wasConnected)
        {
            onGamepadDisconnected?.Invoke();
            Debug.Log("[Gamepad] Disconnected");
        }
    }
    
    /// <summary>
    /// Update inputs
    /// </summary>
    private void UpdateInputs()
    {
        UpdateButtons();
        UpdateAxes();
    }
    
    /// <summary>
    /// Update buttons
    /// </summary>
    private void UpdateButtons()
    {
        string[] buttonNames = new string[]
        {
            "A", "B", "X", "Y",
            "LeftBumper", "RightBumper",
            "Start", "Select",
            "LeftStickButton", "RightStickButton"
        };
        
        int buttonOffset = (int)KeyCode.Joystick1Button0 + (playerIndex * 20);
        
        for (int i = 0; i < buttonNames.Length && i < 10; i++)
        {
            KeyCode button = (KeyCode)(buttonOffset + i);
            bool isPressed = Input.GetKey(button);
            
            if (isPressed && !buttonStates.ContainsKey(buttonNames[i]))
            {
                onButtonPressed?.Invoke(buttonNames[i]);
            }
            
            buttonStates[buttonNames[i]] = isPressed;
        }
    }
    
    /// <summary>
    /// Update axes
    /// </summary>
    private void UpdateAxes()
    {
        // Left stick
        float leftX = GetJoystickAxis(0);
        float leftY = GetJoystickAxis(1);
        axisValues[LEFT_STICK_X] = ApplyDeadzone(leftX, analogDeadzone);
        axisValues[LEFT_STICK_Y] = ApplyDeadzone(leftY, analogDeadzone);
        
        // Right stick
        float rightX = GetJoystickAxis(2);
        float rightY = GetJoystickAxis(3);
        axisValues[RIGHT_STICK_X] = ApplyDeadzone(rightX, analogDeadzone);
        axisValues[RIGHT_STICK_Y] = ApplyDeadzone(rightY, analogDeadzone);
        
        // Triggers
        float leftTrigger = GetJoystickAxis(4);
        float rightTrigger = GetJoystickAxis(5);
        axisValues[LEFT_TRIGGER] = ApplyDeadzone(leftTrigger, triggerDeadzone);
        axisValues[RIGHT_TRIGGER] = ApplyDeadzone(rightTrigger, triggerDeadzone);
        
        // D-Pad
        float dpadX = GetJoystickAxis(6);
        float dpadY = GetJoystickAxis(7);
        axisValues[DPAD_X] = dpadX;
        axisValues[DPAD_Y] = dpadY;
    }
    
    /// <summary>
    /// Get joystick axis
    /// </summary>
    private float GetJoystickAxis(int axisIndex)
    {
        try
        {
            return Input.GetAxis($"Joystick{playerIndex + 1}Axis{axisIndex + 1}");
        }
        catch
        {
            return 0f;
        }
    }
    
    /// <summary>
    /// Apply deadzone
    /// </summary>
    private float ApplyDeadzone(float value, float deadzone)
    {
        if (Mathf.Abs(value) < deadzone)
        {
            return 0f;
        }
        
        // Remap from deadzone to 1
        float sign = Mathf.Sign(value);
        float magnitude = (Mathf.Abs(value) - deadzone) / (1f - deadzone);
        return sign * magnitude;
    }
    
    /// <summary>
    /// Get button
    /// </summary>
    public bool GetButton(string buttonName)
    {
        return buttonStates.ContainsKey(buttonName) && buttonStates[buttonName];
    }
    
    /// <summary>
    /// Get axis
    /// </summary>
    public float GetAxis(string axisName)
    {
        return axisValues.ContainsKey(axisName) ? axisValues[axisName] : 0f;
    }
    
    /// <summary>
    /// Get left stick
    /// </summary>
    public Vector2 GetLeftStick()
    {
        return new Vector2(
            GetAxis(LEFT_STICK_X),
            GetAxis(LEFT_STICK_Y)
        );
    }
    
    /// <summary>
    /// Get right stick
    /// </summary>
    public Vector2 GetRightStick()
    {
        return new Vector2(
            GetAxis(RIGHT_STICK_X),
            GetAxis(RIGHT_STICK_Y)
        );
    }
    
    /// <summary>
    /// Vibrate
    /// </summary>
    public void Vibrate(float intensity = 1f, float duration = -1f)
    {
        if (!enableVibration)
        {
            return;
        }
        
        if (duration < 0f)
        {
            duration = vibrationDuration;
        }
        
        // Unity doesn't have built-in vibration, would need platform-specific implementation
        Debug.Log($"[Gamepad] Vibrate: {intensity} for {duration}s");
    }
    
    /// <summary>
    /// Is connected
    /// </summary>
    public bool IsConnected() => isConnected;
}
'''
    
    def generate_input_rebinding_system(self) -> str:
        """
        Generate Input Rebinding System
        
        Key rebinding and remapping
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using UnityEngine.Events;

/// <summary>
/// Input Rebinding System - Key rebinding and remapping
/// Part of Module #183: Unity Input System
/// </summary>
public class InputRebindingSystem : MonoBehaviour
{
    [Header("Rebinding Settings")]
    [SerializeField] private bool allowRebinding = true;
    [SerializeField] private float rebindTimeout = 5f;
    [SerializeField] private bool saveBindings = true;
    
    [Header("Events")]
    public UnityEvent<string, KeyCode> onBindingChanged;
    public UnityEvent onRebindStarted;
    public UnityEvent onRebindCompleted;
    public UnityEvent onRebindCanceled;
    
    private Dictionary<string, KeyCode> defaultBindings;
    private Dictionary<string, KeyCode> currentBindings;
    private bool isRebinding;
    private string currentRebindAction;
    private float rebindStartTime;
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Initialize()
    {
        defaultBindings = new Dictionary<string, KeyCode>();
        currentBindings = new Dictionary<string, KeyCode>();
        
        LoadDefaultBindings();
        
        if (saveBindings)
        {
            LoadBindings();
        }
    }
    
    private void Update()
    {
        if (isRebinding)
        {
            UpdateRebinding();
        }
    }
    
    /// <summary>
    /// Load default bindings
    /// </summary>
    private void LoadDefaultBindings()
    {
        // Movement
        defaultBindings["MoveForward"] = KeyCode.W;
        defaultBindings["MoveBackward"] = KeyCode.S;
        defaultBindings["MoveLeft"] = KeyCode.A;
        defaultBindings["MoveRight"] = KeyCode.D;
        
        // Actions
        defaultBindings["Jump"] = KeyCode.Space;
        defaultBindings["Run"] = KeyCode.LeftShift;
        defaultBindings["Crouch"] = KeyCode.LeftControl;
        defaultBindings["Interact"] = KeyCode.E;
        
        // Combat
        defaultBindings["Fire"] = KeyCode.Mouse0;
        defaultBindings["AltFire"] = KeyCode.Mouse1;
        defaultBindings["Reload"] = KeyCode.R;
        
        // UI
        defaultBindings["Pause"] = KeyCode.Escape;
        defaultBindings["Inventory"] = KeyCode.Tab;
        
        // Copy to current
        foreach (var binding in defaultBindings)
        {
            currentBindings[binding.Key] = binding.Value;
        }
    }
    
    /// <summary>
    /// Update rebinding
    /// </summary>
    private void UpdateRebinding()
    {
        // Check for timeout
        if (Time.time - rebindStartTime > rebindTimeout)
        {
            CancelRebind();
            return;
        }
        
        // Check for cancel (Escape)
        if (Input.GetKeyDown(KeyCode.Escape))
        {
            CancelRebind();
            return;
        }
        
        // Check for any key press
        foreach (KeyCode key in System.Enum.GetValues(typeof(KeyCode)))
        {
            if (Input.GetKeyDown(key) && key != KeyCode.Escape)
            {
                CompleteRebind(key);
                return;
            }
        }
    }
    
    /// <summary>
    /// Start rebind
    /// </summary>
    public void StartRebind(string actionName)
    {
        if (!allowRebinding)
        {
            return;
        }
        
        if (!currentBindings.ContainsKey(actionName))
        {
            Debug.LogWarning($"[Rebind] Action not found: {actionName}");
            return;
        }
        
        isRebinding = true;
        currentRebindAction = actionName;
        rebindStartTime = Time.time;
        
        onRebindStarted?.Invoke();
        
        Debug.Log($"[Rebind] Press any key for: {actionName}");
    }
    
    /// <summary>
    /// Complete rebind
    /// </summary>
    private void CompleteRebind(KeyCode newKey)
    {
        // Check if key is already bound
        foreach (var binding in currentBindings)
        {
            if (binding.Value == newKey && binding.Key != currentRebindAction)
            {
                Debug.LogWarning($"[Rebind] Key already bound to: {binding.Key}");
                // Swap bindings
                currentBindings[binding.Key] = currentBindings[currentRebindAction];
                break;
            }
        }
        
        // Update binding
        currentBindings[currentRebindAction] = newKey;
        
        onBindingChanged?.Invoke(currentRebindAction, newKey);
        onRebindCompleted?.Invoke();
        
        if (saveBindings)
        {
            SaveBindings();
        }
        
        Debug.Log($"[Rebind] {currentRebindAction} bound to {newKey}");
        
        isRebinding = false;
        currentRebindAction = null;
    }
    
    /// <summary>
    /// Cancel rebind
    /// </summary>
    public void CancelRebind()
    {
        isRebinding = false;
        currentRebindAction = null;
        
        onRebindCanceled?.Invoke();
        
        Debug.Log("[Rebind] Canceled");
    }
    
    /// <summary>
    /// Reset to defaults
    /// </summary>
    public void ResetToDefaults()
    {
        currentBindings.Clear();
        
        foreach (var binding in defaultBindings)
        {
            currentBindings[binding.Key] = binding.Value;
            onBindingChanged?.Invoke(binding.Key, binding.Value);
        }
        
        if (saveBindings)
        {
            SaveBindings();
        }
        
        Debug.Log("[Rebind] Reset to defaults");
    }
    
    /// <summary>
    /// Get binding
    /// </summary>
    public KeyCode GetBinding(string actionName)
    {
        return currentBindings.ContainsKey(actionName) ? currentBindings[actionName] : KeyCode.None;
    }
    
    /// <summary>
    /// Set binding
    /// </summary>
    public void SetBinding(string actionName, KeyCode key)
    {
        if (currentBindings.ContainsKey(actionName))
        {
            currentBindings[actionName] = key;
            onBindingChanged?.Invoke(actionName, key);
            
            if (saveBindings)
            {
                SaveBindings();
            }
        }
    }
    
    /// <summary>
    /// Save bindings
    /// </summary>
    private void SaveBindings()
    {
        foreach (var binding in currentBindings)
        {
            PlayerPrefs.SetInt($"Binding_{binding.Key}", (int)binding.Value);
        }
        
        PlayerPrefs.Save();
    }
    
    /// <summary>
    /// Load bindings
    /// </summary>
    private void LoadBindings()
    {
        foreach (var binding in defaultBindings)
        {
            if (PlayerPrefs.HasKey($"Binding_{binding.Key}"))
            {
                int keyValue = PlayerPrefs.GetInt($"Binding_{binding.Key}");
                currentBindings[binding.Key] = (KeyCode)keyValue;
            }
        }
    }
    
    /// <summary>
    /// Get all bindings
    /// </summary>
    public Dictionary<string, KeyCode> GetAllBindings()
    {
        return new Dictionary<string, KeyCode>(currentBindings);
    }
    
    /// <summary>
    /// Is rebinding
    /// </summary>
    public bool IsRebinding() => isRebinding;
}
'''
    
    def generate_all_input_device_systems(self) -> dict:
        """Generate all device and rebinding systems"""
        return {
            "GamepadController.cs": self.generate_gamepad_controller(),
            "InputRebindingSystem.cs": self.generate_input_rebinding_system(),
        }
