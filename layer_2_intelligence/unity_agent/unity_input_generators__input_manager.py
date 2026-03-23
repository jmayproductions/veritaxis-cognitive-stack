"""
Unity Input System Intelligence - Input Manager & Rebinding Generators
Module #172

Generates Unity C# code for input management systems:
- Input manager
- Input rebinding system
- Input settings manager
"""


class InputManagerGenerator:
    """Generate Unity C# code for input management"""
    
    def __init__(self):
        self.namespace = "Game.Input"
    
    def generate_input_manager(self) -> str:
        """
        Generate InputManager
        
        Features:
        - New Input System integration
        - Action-based input
        - Input device switching
        - Input enable/disable
        """
        
        return '''using UnityEngine;
using UnityEngine.InputSystem;
using System;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Central input manager using Unity's new Input System
    /// </summary>
    public class InputManager : MonoBehaviour
    {
        private static InputManager instance;
        public static InputManager Instance
        {
            get
            {
                if (instance == null)
                {
                    GameObject go = new GameObject("InputManager");
                    instance = go.AddComponent<InputManager>();
                }
                return instance;
            }
        }
        
        [Header("Input Settings")]
        [SerializeField] private InputActionAsset inputActions;
        [SerializeField] private bool enableInputOnStart = true;
        
        [Header("Device Detection")]
        [SerializeField] private bool autoSwitchControlScheme = true;
        [SerializeField] private float deviceSwitchDelay = 0.5f;
        
        private PlayerInput playerInput;
        private Dictionary<string, InputAction> actionCache = new Dictionary<string, InputAction>();
        
        // Events
        public event Action<string> OnControlSchemeChanged;
        public event Action<InputDevice> OnDeviceChanged;
        public event Action<bool> OnInputEnabled;
        
        // Current device
        private string currentControlScheme;
        private InputDevice currentDevice;
        
        private void Awake()
        {
            if (instance == null)
            {
                instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else if (instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            SetupInput();
        }
        
        private void SetupInput()
        {
            // Get or add PlayerInput component
            playerInput = GetComponent<PlayerInput>();
            if (playerInput == null && inputActions != null)
            {
                playerInput = gameObject.AddComponent<PlayerInput>();
                playerInput.actions = inputActions;
            }
            
            if (playerInput != null)
            {
                playerInput.notificationBehavior = PlayerNotifications.InvokeCSharpEvents;
                
                // Subscribe to events
                playerInput.onControlsChanged += OnControlsChanged;
                playerInput.onDeviceLost += OnDeviceLost;
                playerInput.onDeviceRegained += OnDeviceRegained;
                
                currentControlScheme = playerInput.currentControlScheme;
            }
            
            // Subscribe to device changes
            InputSystem.onDeviceChange += OnInputDeviceChange;
        }
        
        private void Start()
        {
            if (enableInputOnStart)
            {
                EnableInput();
            }
        }
        
        private void OnDestroy()
        {
            InputSystem.onDeviceChange -= OnInputDeviceChange;
            
            if (playerInput != null)
            {
                playerInput.onControlsChanged -= OnControlsChanged;
                playerInput.onDeviceLost -= OnDeviceLost;
                playerInput.onDeviceRegained -= OnDeviceRegained;
            }
        }
        
        private void OnControlsChanged(PlayerInput input)
        {
            currentControlScheme = input.currentControlScheme;
            OnControlSchemeChanged?.Invoke(currentControlScheme);
            
            Debug.Log($"Control scheme changed to: {currentControlScheme}");
        }
        
        private void OnDeviceLost(PlayerInput input)
        {
            Debug.LogWarning("Input device lost");
        }
        
        private void OnDeviceRegained(PlayerInput input)
        {
            Debug.Log("Input device regained");
        }
        
        private void OnInputDeviceChange(InputDevice device, InputDeviceChange change)
        {
            switch (change)
            {
                case InputDeviceChange.Added:
                    Debug.Log($"Device added: {device.displayName}");
                    break;
                    
                case InputDeviceChange.Removed:
                    Debug.Log($"Device removed: {device.displayName}");
                    break;
                    
                case InputDeviceChange.Reconnected:
                    Debug.Log($"Device reconnected: {device.displayName}");
                    break;
                    
                case InputDeviceChange.Disconnected:
                    Debug.LogWarning($"Device disconnected: {device.displayName}");
                    break;
            }
            
            if (autoSwitchControlScheme)
            {
                TrySwitchToDevice(device);
            }
            
            currentDevice = device;
            OnDeviceChanged?.Invoke(device);
        }
        
        private void TrySwitchToDevice(InputDevice device)
        {
            if (playerInput == null)
                return;
            
            // Determine control scheme based on device
            string targetScheme = null;
            
            if (device is Keyboard || device is Mouse)
            {
                targetScheme = "Keyboard&Mouse";
            }
            else if (device is Gamepad)
            {
                targetScheme = "Gamepad";
            }
            else if (device is Touchscreen)
            {
                targetScheme = "Touch";
            }
            
            if (!string.IsNullOrEmpty(targetScheme) && targetScheme != currentControlScheme)
            {
                playerInput.SwitchCurrentControlScheme(targetScheme, device);
            }
        }
        
        /// <summary>
        /// Get input action by name
        /// </summary>
        public InputAction GetAction(string actionName)
        {
            if (actionCache.TryGetValue(actionName, out InputAction cached))
            {
                return cached;
            }
            
            if (playerInput != null && playerInput.actions != null)
            {
                InputAction action = playerInput.actions.FindAction(actionName);
                if (action != null)
                {
                    actionCache[actionName] = action;
                    return action;
                }
            }
            
            Debug.LogWarning($"Action '{actionName}' not found");
            return null;
        }
        
        /// <summary>
        /// Get button down (pressed this frame)
        /// </summary>
        public bool GetButtonDown(string actionName)
        {
            InputAction action = GetAction(actionName);
            return action != null && action.WasPressedThisFrame();
        }
        
        /// <summary>
        /// Get button up (released this frame)
        /// </summary>
        public bool GetButtonUp(string actionName)
        {
            InputAction action = GetAction(actionName);
            return action != null && action.WasReleasedThisFrame();
        }
        
        /// <summary>
        /// Get button (currently held)
        /// </summary>
        public bool GetButton(string actionName)
        {
            InputAction action = GetAction(actionName);
            return action != null && action.IsPressed();
        }
        
        /// <summary>
        /// Get axis value (-1 to 1)
        /// </summary>
        public float GetAxis(string actionName)
        {
            InputAction action = GetAction(actionName);
            if (action != null)
            {
                return action.ReadValue<float>();
            }
            return 0f;
        }
        
        /// <summary>
        /// Get Vector2 input
        /// </summary>
        public Vector2 GetVector2(string actionName)
        {
            InputAction action = GetAction(actionName);
            if (action != null)
            {
                return action.ReadValue<Vector2>();
            }
            return Vector2.zero;
        }
        
        /// <summary>
        /// Enable all input
        /// </summary>
        public void EnableInput()
        {
            if (playerInput != null)
            {
                playerInput.ActivateInput();
                OnInputEnabled?.Invoke(true);
            }
        }
        
        /// <summary>
        /// Disable all input
        /// </summary>
        public void DisableInput()
        {
            if (playerInput != null)
            {
                playerInput.DeactivateInput();
                OnInputEnabled?.Invoke(false);
            }
        }
        
        /// <summary>
        /// Enable specific action map
        /// </summary>
        public void EnableActionMap(string mapName)
        {
            if (playerInput != null && playerInput.actions != null)
            {
                InputActionMap map = playerInput.actions.FindActionMap(mapName);
                if (map != null)
                {
                    map.Enable();
                }
            }
        }
        
        /// <summary>
        /// Disable specific action map
        /// </summary>
        public void DisableActionMap(string mapName)
        {
            if (playerInput != null && playerInput.actions != null)
            {
                InputActionMap map = playerInput.actions.FindActionMap(mapName);
                if (map != null)
                {
                    map.Disable();
                }
            }
        }
        
        /// <summary>
        /// Switch to action map
        /// </summary>
        public void SwitchActionMap(string mapName)
        {
            if (playerInput != null)
            {
                playerInput.SwitchCurrentActionMap(mapName);
            }
        }
        
        /// <summary>
        /// Get current control scheme
        /// </summary>
        public string GetCurrentControlScheme()
        {
            return currentControlScheme;
        }
        
        /// <summary>
        /// Check if using gamepad
        /// </summary>
        public bool IsUsingGamepad()
        {
            return currentControlScheme == "Gamepad";
        }
        
        /// <summary>
        /// Check if using keyboard/mouse
        /// </summary>
        public bool IsUsingKeyboardMouse()
        {
            return currentControlScheme == "Keyboard&Mouse";
        }
        
        /// <summary>
        /// Get connected gamepads
        /// </summary>
        public Gamepad[] GetConnectedGamepads()
        {
            return Gamepad.all.ToArray();
        }
        
        /// <summary>
        /// Get current gamepad
        /// </summary>
        public Gamepad GetCurrentGamepad()
        {
            return Gamepad.current;
        }
    }
}'''
    
    def generate_input_rebinding(self) -> str:
        """
        Generate InputRebinding
        
        Features:
        - Runtime key rebinding
        - Save/load bindings
        - Conflict detection
        - Rebinding UI support
        """
        
        return '''using UnityEngine;
using UnityEngine.InputSystem;
using System;
using System.Collections.Generic;

namespace Game.Input
{
    /// <summary>
    /// Input rebinding system with save/load support
    /// </summary>
    public class InputRebinding : MonoBehaviour
    {
        [System.Serializable]
        public class BindingOverride
        {
            public string actionName;
            public int bindingIndex;
            public string overridePath;
        }
        
        [Header("Settings")]
        [SerializeField] private InputActionAsset inputActions;
        [SerializeField] private bool autoSaveBindings = true;
        [SerializeField] private string saveKey = "InputBindings";
        
        [Header("Rebinding")]
        [SerializeField] private float rebindTimeout = 5f;
        [SerializeField] private bool detectConflicts = true;
        
        private InputActionRebindingExtensions.RebindingOperation currentRebind;
        private List<BindingOverride> bindingOverrides = new List<BindingOverride>();
        
        // Events
        public event Action<string, int> OnRebindStarted;
        public event Action<string, int, string> OnRebindCompleted;
        public event Action OnRebindCanceled;
        
        private void Start()
        {
            LoadBindings();
        }
        
        private void OnDestroy()
        {
            CleanupRebind();
        }
        
        /// <summary>
        /// Start rebinding for an action
        /// </summary>
        public void StartRebinding(string actionName, int bindingIndex, Action<bool> onComplete = null)
        {
            InputAction action = inputActions?.FindAction(actionName);
            if (action == null)
            {
                Debug.LogWarning($"Action '{actionName}' not found");
                onComplete?.Invoke(false);
                return;
            }
            
            if (bindingIndex < 0 || bindingIndex >= action.bindings.Count)
            {
                Debug.LogWarning($"Invalid binding index {bindingIndex}");
                onComplete?.Invoke(false);
                return;
            }
            
            // Disable action during rebind
            action.Disable();
            
            OnRebindStarted?.Invoke(actionName, bindingIndex);
            
            // Start rebinding operation
            currentRebind = action.PerformInteractiveRebinding(bindingIndex)
                .WithTimeout(rebindTimeout)
                .WithCancelingThrough("<Keyboard>/escape")
                .OnMatchWaitForAnother(0.1f)
                .OnComplete(operation =>
                {
                    string newBinding = operation.selectedControl?.path;
                    
                    if (!string.IsNullOrEmpty(newBinding))
                    {
                        // Check for conflicts
                        if (detectConflicts && HasConflict(actionName, bindingIndex, newBinding))
                        {
                            Debug.LogWarning($"Binding conflict detected for {newBinding}");
                        }
                        
                        // Save override
                        SaveBindingOverride(actionName, bindingIndex, newBinding);
                        
                        OnRebindCompleted?.Invoke(actionName, bindingIndex, newBinding);
                        onComplete?.Invoke(true);
                    }
                    else
                    {
                        onComplete?.Invoke(false);
                    }
                    
                    CleanupRebind();
                    action.Enable();
                })
                .OnCancel(operation =>
                {
                    OnRebindCanceled?.Invoke();
                    onComplete?.Invoke(false);
                    
                    CleanupRebind();
                    action.Enable();
                });
            
            currentRebind.Start();
        }
        
        /// <summary>
        /// Cancel current rebinding
        /// </summary>
        public void CancelRebinding()
        {
            currentRebind?.Cancel();
        }
        
        private void CleanupRebind()
        {
            currentRebind?.Dispose();
            currentRebind = null;
        }
        
        /// <summary>
        /// Reset binding to default
        /// </summary>
        public void ResetBinding(string actionName, int bindingIndex)
        {
            InputAction action = inputActions?.FindAction(actionName);
            if (action == null)
                return;
            
            if (bindingIndex >= 0 && bindingIndex < action.bindings.Count)
            {
                action.RemoveBindingOverride(bindingIndex);
                
                // Remove from overrides list
                bindingOverrides.RemoveAll(o => 
                    o.actionName == actionName && o.bindingIndex == bindingIndex
                );
                
                if (autoSaveBindings)
                {
                    SaveBindings();
                }
            }
        }
        
        /// <summary>
        /// Reset all bindings to defaults
        /// </summary>
        public void ResetAllBindings()
        {
            if (inputActions == null)
                return;
            
            foreach (var map in inputActions.actionMaps)
            {
                map.RemoveAllBindingOverrides();
            }
            
            bindingOverrides.Clear();
            
            if (autoSaveBindings)
            {
                SaveBindings();
            }
        }
        
        /// <summary>
        /// Get binding display string
        /// </summary>
        public string GetBindingDisplayString(string actionName, int bindingIndex)
        {
            InputAction action = inputActions?.FindAction(actionName);
            if (action == null || bindingIndex >= action.bindings.Count)
                return "";
            
            return action.GetBindingDisplayString(bindingIndex);
        }
        
        /// <summary>
        /// Get all bindings for an action
        /// </summary>
        public string[] GetActionBindings(string actionName)
        {
            InputAction action = inputActions?.FindAction(actionName);
            if (action == null)
                return new string[0];
            
            List<string> bindings = new List<string>();
            for (int i = 0; i < action.bindings.Count; i++)
            {
                if (!action.bindings[i].isComposite)
                {
                    bindings.Add(GetBindingDisplayString(actionName, i));
                }
            }
            
            return bindings.ToArray();
        }
        
        private bool HasConflict(string actionName, int bindingIndex, string newPath)
        {
            if (inputActions == null)
                return false;
            
            foreach (var map in inputActions.actionMaps)
            {
                foreach (var action in map.actions)
                {
                    for (int i = 0; i < action.bindings.Count; i++)
                    {
                        if (action.name == actionName && i == bindingIndex)
                            continue;
                        
                        if (action.bindings[i].effectivePath == newPath)
                        {
                            return true;
                        }
                    }
                }
            }
            
            return false;
        }
        
        private void SaveBindingOverride(string actionName, int bindingIndex, string path)
        {
            // Remove existing override
            bindingOverrides.RemoveAll(o => 
                o.actionName == actionName && o.bindingIndex == bindingIndex
            );
            
            // Add new override
            bindingOverrides.Add(new BindingOverride
            {
                actionName = actionName,
                bindingIndex = bindingIndex,
                overridePath = path
            });
            
            if (autoSaveBindings)
            {
                SaveBindings();
            }
        }
        
        /// <summary>
        /// Save bindings to PlayerPrefs
        /// </summary>
        public void SaveBindings()
        {
            if (inputActions == null)
                return;
            
            string json = inputActions.SaveBindingOverridesAsJson();
            PlayerPrefs.SetString(saveKey, json);
            PlayerPrefs.Save();
        }
        
        /// <summary>
        /// Load bindings from PlayerPrefs
        /// </summary>
        public void LoadBindings()
        {
            if (inputActions == null)
                return;
            
            if (PlayerPrefs.HasKey(saveKey))
            {
                string json = PlayerPrefs.GetString(saveKey);
                inputActions.LoadBindingOverridesFromJson(json);
            }
        }
    }
}'''
    
    def generate_all_input_manager_systems(self) -> dict:
        """Generate all input manager systems"""
        
        return {
            "InputManager.cs": self.generate_input_manager(),
            "InputRebinding.cs": self.generate_input_rebinding()
        }


if __name__ == "__main__":
    generator = InputManagerGenerator()
    
    print("Unity Input System Intelligence - Input Manager")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. InputManager - New Input System integration")
    print("  2. InputRebinding - Runtime key rebinding")
    print("\n" + "=" * 60)
