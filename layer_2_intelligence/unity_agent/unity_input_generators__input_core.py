"""
Unity Input System - Core Input Generator
Module #183

Generates core input management systems.
"""


class InputCoreGenerator:
    """Generator for core input systems"""
    
    def generate_input_manager(self) -> str:
        """
        Generate Input Manager
        
        Central input management system
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using UnityEngine.Events;

/// <summary>
/// Input Manager - Central input management
/// Part of Module #183: Unity Input System
/// </summary>
public class InputManager : MonoBehaviour
{
    private static InputManager instance;
    public static InputManager Instance => instance;
    
    [Header("Input Settings")]
    [SerializeField] private bool enableInput = true;
    [SerializeField] private float deadzone = 0.2f;
    [SerializeField] private InputMode inputMode = InputMode.KeyboardMouse;
    
    [Header("Input Buffering")]
    [SerializeField] private bool enableBuffering = true;
    [SerializeField] private float bufferTime = 0.2f;
    [SerializeField] private int maxBufferSize = 5;
    
    [Header("Events")]
    public UnityEvent<string> onInputAction;
    public UnityEvent<InputMode> onInputModeChanged;
    
    private Dictionary<string, KeyCode> keyBindings;
    private Dictionary<string, List<KeyCode>> compositeBindings;
    private Dictionary<string, float> axisValues;
    private Dictionary<string, bool> buttonStates;
    private Queue<InputBufferEntry> inputBuffer;
    private float lastInputTime;
    
    public enum InputMode
    {
        KeyboardMouse,
        Gamepad,
        Touch,
        Custom
    }
    
    [System.Serializable]
    public class InputBufferEntry
    {
        public string actionName;
        public float timestamp;
        public bool consumed;
    }
    
    private void Awake()
    {
        if (instance == null)
        {
            instance = this;
            DontDestroyOnLoad(gameObject);
            Initialize();
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    private void Initialize()
    {
        keyBindings = new Dictionary<string, KeyCode>();
        compositeBindings = new Dictionary<string, List<KeyCode>>();
        axisValues = new Dictionary<string, float>();
        buttonStates = new Dictionary<string, bool>();
        inputBuffer = new Queue<InputBufferEntry>();
        
        // Setup default bindings
        SetupDefaultBindings();
    }
    
    private void Update()
    {
        if (!enableInput)
        {
            return;
        }
        
        UpdateInputs();
        UpdateInputBuffer();
        DetectInputMode();
    }
    
    /// <summary>
    /// Setup default bindings
    /// </summary>
    private void SetupDefaultBindings()
    {
        // Movement
        BindKey("MoveForward", KeyCode.W);
        BindKey("MoveBackward", KeyCode.S);
        BindKey("MoveLeft", KeyCode.A);
        BindKey("MoveRight", KeyCode.D);
        
        // Actions
        BindKey("Jump", KeyCode.Space);
        BindKey("Run", KeyCode.LeftShift);
        BindKey("Crouch", KeyCode.LeftControl);
        BindKey("Interact", KeyCode.E);
        
        // Combat
        BindKey("Fire", KeyCode.Mouse0);
        BindKey("AltFire", KeyCode.Mouse1);
        BindKey("Reload", KeyCode.R);
        
        // UI
        BindKey("Pause", KeyCode.Escape);
        BindKey("Inventory", KeyCode.Tab);
    }
    
    /// <summary>
    /// Update inputs
    /// </summary>
    private void UpdateInputs()
    {
        // Update button states
        foreach (var binding in keyBindings)
        {
            bool wasPressed = buttonStates.ContainsKey(binding.Key) && buttonStates[binding.Key];
            bool isPressed = Input.GetKey(binding.Value);
            
            buttonStates[binding.Key] = isPressed;
            
            // Trigger on button down
            if (isPressed && !wasPressed)
            {
                OnInputAction(binding.Key);
                
                if (enableBuffering)
                {
                    BufferInput(binding.Key);
                }
            }
        }
        
        // Update axes
        UpdateAxes();
    }
    
    /// <summary>
    /// Update axes
    /// </summary>
    private void UpdateAxes()
    {
        // Horizontal axis
        float horizontal = 0f;
        if (GetButton("MoveRight")) horizontal += 1f;
        if (GetButton("MoveLeft")) horizontal -= 1f;
        axisValues["Horizontal"] = ApplyDeadzone(horizontal);
        
        // Vertical axis
        float vertical = 0f;
        if (GetButton("MoveForward")) vertical += 1f;
        if (GetButton("MoveBackward")) vertical -= 1f;
        axisValues["Vertical"] = ApplyDeadzone(vertical);
        
        // Mouse axes
        axisValues["MouseX"] = Input.GetAxis("Mouse X");
        axisValues["MouseY"] = Input.GetAxis("Mouse Y");
    }
    
    /// <summary>
    /// Apply deadzone
    /// </summary>
    private float ApplyDeadzone(float value)
    {
        if (Mathf.Abs(value) < deadzone)
        {
            return 0f;
        }
        return value;
    }
    
    /// <summary>
    /// Buffer input
    /// </summary>
    private void BufferInput(string actionName)
    {
        if (inputBuffer.Count >= maxBufferSize)
        {
            inputBuffer.Dequeue();
        }
        
        inputBuffer.Enqueue(new InputBufferEntry
        {
            actionName = actionName,
            timestamp = Time.time,
            consumed = false
        });
        
        lastInputTime = Time.time;
    }
    
    /// <summary>
    /// Update input buffer
    /// </summary>
    private void UpdateInputBuffer()
    {
        if (inputBuffer.Count == 0)
        {
            return;
        }
        
        // Remove old entries
        while (inputBuffer.Count > 0)
        {
            InputBufferEntry entry = inputBuffer.Peek();
            
            if (Time.time - entry.timestamp > bufferTime || entry.consumed)
            {
                inputBuffer.Dequeue();
            }
            else
            {
                break;
            }
        }
    }
    
    /// <summary>
    /// Detect input mode
    /// </summary>
    private void DetectInputMode()
    {
        InputMode newMode = inputMode;
        
        // Check for keyboard/mouse input
        if (Input.anyKey || Input.GetAxis("Mouse X") != 0 || Input.GetAxis("Mouse Y") != 0)
        {
            newMode = InputMode.KeyboardMouse;
        }
        
        // Check for gamepad input
        string[] joystickNames = Input.GetJoystickNames();
        if (joystickNames.Length > 0)
        {
            for (int i = 0; i < 20; i++)
            {
                if (Input.GetKey((KeyCode)((int)KeyCode.JoystickButton0 + i)))
                {
                    newMode = InputMode.Gamepad;
                    break;
                }
            }
        }
        
        // Check for touch input
        if (Input.touchCount > 0)
        {
            newMode = InputMode.Touch;
        }
        
        if (newMode != inputMode)
        {
            inputMode = newMode;
            onInputModeChanged?.Invoke(inputMode);
        }
    }
    
    /// <summary>
    /// Bind key
    /// </summary>
    public void BindKey(string actionName, KeyCode key)
    {
        keyBindings[actionName] = key;
    }
    
    /// <summary>
    /// Get button
    /// </summary>
    public bool GetButton(string actionName)
    {
        if (keyBindings.ContainsKey(actionName))
        {
            return Input.GetKey(keyBindings[actionName]);
        }
        return false;
    }
    
    /// <summary>
    /// Get button down
    /// </summary>
    public bool GetButtonDown(string actionName)
    {
        if (keyBindings.ContainsKey(actionName))
        {
            return Input.GetKeyDown(keyBindings[actionName]);
        }
        return false;
    }
    
    /// <summary>
    /// Get button up
    /// </summary>
    public bool GetButtonUp(string actionName)
    {
        if (keyBindings.ContainsKey(actionName))
        {
            return Input.GetKeyUp(keyBindings[actionName]);
        }
        return false;
    }
    
    /// <summary>
    /// Get axis
    /// </summary>
    public float GetAxis(string axisName)
    {
        if (axisValues.ContainsKey(axisName))
        {
            return axisValues[axisName];
        }
        return 0f;
    }
    
    /// <summary>
    /// Get buffered input
    /// </summary>
    public bool ConsumeBufferedInput(string actionName)
    {
        foreach (var entry in inputBuffer)
        {
            if (entry.actionName == actionName && !entry.consumed)
            {
                entry.consumed = true;
                return true;
            }
        }
        return false;
    }
    
    /// <summary>
    /// On input action
    /// </summary>
    private void OnInputAction(string actionName)
    {
        onInputAction?.Invoke(actionName);
    }
    
    /// <summary>
    /// Enable/disable input
    /// </summary>
    public void SetInputEnabled(bool enabled)
    {
        enableInput = enabled;
    }
    
    /// <summary>
    /// Get input mode
    /// </summary>
    public InputMode GetInputMode() => inputMode;
    
    /// <summary>
    /// Set deadzone
    /// </summary>
    public void SetDeadzone(float value)
    {
        deadzone = Mathf.Clamp01(value);
    }
}
'''
    
    def generate_input_action_system(self) -> str:
        """
        Generate Input Action System
        
        Action-based input with callbacks
        """
        return '''using UnityEngine;
using System.Collections.Generic;
using System;

/// <summary>
/// Input Action System - Action-based input with callbacks
/// Part of Module #183: Unity Input System
/// </summary>
public class InputActionSystem : MonoBehaviour
{
    [Header("Action Settings")]
    [SerializeField] private List<InputAction> actions = new List<InputAction>();
    [SerializeField] private bool enableActionSets = true;
    [SerializeField] private string currentActionSet = "Default";
    
    [Header("Hold Settings")]
    [SerializeField] private float holdThreshold = 0.5f;
    [SerializeField] private bool enableHoldActions = true;
    
    private Dictionary<string, InputAction> actionMap;
    private Dictionary<string, HashSet<string>> actionSets;
    private Dictionary<string, float> holdTimers;
    
    [System.Serializable]
    public class InputAction
    {
        public string actionName;
        public List<KeyCode> keys = new List<KeyCode>();
        public ActionType actionType = ActionType.Button;
        public string actionSet = "Default";
        public bool enabled = true;
        
        [Header("Callbacks")]
        public Action onStarted;
        public Action onPerformed;
        public Action onCanceled;
        public Action<float> onHold;
    }
    
    public enum ActionType
    {
        Button,
        Axis,
        Hold,
        DoubleTap,
        Combo
    }
    
    private void Awake()
    {
        Initialize();
    }
    
    private void Initialize()
    {
        actionMap = new Dictionary<string, InputAction>();
        actionSets = new Dictionary<string, HashSet<string>>();
        holdTimers = new Dictionary<string, float>();
        
        // Build action map
        foreach (var action in actions)
        {
            actionMap[action.actionName] = action;
            
            // Add to action set
            if (!actionSets.ContainsKey(action.actionSet))
            {
                actionSets[action.actionSet] = new HashSet<string>();
            }
            actionSets[action.actionSet].Add(action.actionName);
        }
    }
    
    private void Update()
    {
        ProcessActions();
    }
    
    /// <summary>
    /// Process actions
    /// </summary>
    private void ProcessActions()
    {
        foreach (var action in actions)
        {
            if (!action.enabled)
            {
                continue;
            }
            
            // Check action set
            if (enableActionSets && action.actionSet != currentActionSet)
            {
                continue;
            }
            
            switch (action.actionType)
            {
                case ActionType.Button:
                    ProcessButtonAction(action);
                    break;
                    
                case ActionType.Hold:
                    ProcessHoldAction(action);
                    break;
                    
                case ActionType.DoubleTap:
                    ProcessDoubleTapAction(action);
                    break;
            }
        }
    }
    
    /// <summary>
    /// Process button action
    /// </summary>
    private void ProcessButtonAction(InputAction action)
    {
        bool anyPressed = false;
        bool anyDown = false;
        bool anyUp = false;
        
        foreach (var key in action.keys)
        {
            if (Input.GetKey(key))
            {
                anyPressed = true;
            }
            
            if (Input.GetKeyDown(key))
            {
                anyDown = true;
                action.onStarted?.Invoke();
            }
            
            if (Input.GetKeyUp(key))
            {
                anyUp = true;
                action.onCanceled?.Invoke();
            }
        }
        
        if (anyPressed)
        {
            action.onPerformed?.Invoke();
        }
    }
    
    /// <summary>
    /// Process hold action
    /// </summary>
    private void ProcessHoldAction(InputAction action)
    {
        if (!enableHoldActions)
        {
            return;
        }
        
        bool isPressed = false;
        
        foreach (var key in action.keys)
        {
            if (Input.GetKey(key))
            {
                isPressed = true;
                break;
            }
        }
        
        if (isPressed)
        {
            if (!holdTimers.ContainsKey(action.actionName))
            {
                holdTimers[action.actionName] = 0f;
                action.onStarted?.Invoke();
            }
            
            holdTimers[action.actionName] += Time.deltaTime;
            
            if (holdTimers[action.actionName] >= holdThreshold)
            {
                action.onPerformed?.Invoke();
                action.onHold?.Invoke(holdTimers[action.actionName]);
            }
        }
        else
        {
            if (holdTimers.ContainsKey(action.actionName))
            {
                if (holdTimers[action.actionName] < holdThreshold)
                {
                    action.onCanceled?.Invoke();
                }
                
                holdTimers.Remove(action.actionName);
            }
        }
    }
    
    /// <summary>
    /// Process double tap action
    /// </summary>
    private void ProcessDoubleTapAction(InputAction action)
    {
        // Simplified double tap detection
        foreach (var key in action.keys)
        {
            if (Input.GetKeyDown(key))
            {
                action.onStarted?.Invoke();
            }
        }
    }
    
    /// <summary>
    /// Register action
    /// </summary>
    public void RegisterAction(string actionName, KeyCode key, Action onPerformed)
    {
        InputAction action = new InputAction
        {
            actionName = actionName,
            keys = new List<KeyCode> { key },
            actionType = ActionType.Button,
            onPerformed = onPerformed
        };
        
        actions.Add(action);
        actionMap[actionName] = action;
    }
    
    /// <summary>
    /// Enable action
    /// </summary>
    public void EnableAction(string actionName, bool enable)
    {
        if (actionMap.ContainsKey(actionName))
        {
            actionMap[actionName].enabled = enable;
        }
    }
    
    /// <summary>
    /// Set action set
    /// </summary>
    public void SetActionSet(string actionSetName)
    {
        currentActionSet = actionSetName;
    }
    
    /// <summary>
    /// Get action
    /// </summary>
    public InputAction GetAction(string actionName)
    {
        return actionMap.ContainsKey(actionName) ? actionMap[actionName] : null;
    }
}
'''
    
    def generate_all_input_core_systems(self) -> dict:
        """Generate all core input systems"""
        return {
            "InputManager.cs": self.generate_input_manager(),
            "InputActionSystem.cs": self.generate_input_action_system(),
        }
