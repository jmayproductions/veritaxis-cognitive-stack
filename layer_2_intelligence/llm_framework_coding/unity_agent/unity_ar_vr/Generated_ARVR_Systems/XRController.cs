#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR;
using UnityEngine.XR.Interaction.Toolkit;
using System.Collections.Generic;

namespace ARVRSystems.XRInteraction
{
    /// <summary>
    /// Generic XR controller input handling system
    /// Supports button presses, triggers, joysticks, and haptics
    /// Compatible with OpenXR and XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to XR controller GameObjects
    /// - Subscribe to input events
    /// - Configure button mappings
    /// 
    /// Example:
    /// controller.OnTriggerPressed += HandleTrigger;
    /// controller.OnGripPressed += HandleGrip;
    /// controller.VibrateController(0.5f, 0.2f);
    /// </summary>
    public class XRController : MonoBehaviour
    {
        [Header("Controller Settings")]
        [SerializeField] private XRNode controllerNode = XRNode.RightHand;
        [SerializeField] private bool trackRotation = true;
        [SerializeField] private bool trackPosition = true;
        
        [Header("Input Thresholds")]
        [SerializeField] private float triggerThreshold = 0.1f;
        [SerializeField] private float gripThreshold = 0.1f;
        [SerializeField] private float joystickDeadzone = 0.2f;
        
        // Input devices
        private InputDevice targetDevice;
        private bool deviceConnected = false;
        
        // Button states
        private bool triggerPressed = false;
        private bool gripPressed = false;
        private bool primaryButtonPressed = false;
        private bool secondaryButtonPressed = false;
        
        // Analog values
        private float triggerValue = 0f;
        private float gripValue = 0f;
        private Vector2 joystickValue = Vector2.zero;
        
        // Events
        public System.Action<float> OnTriggerPressed;
        public System.Action OnTriggerReleased;
        public System.Action<float> OnGripPressed;
        public System.Action OnGripReleased;
        public System.Action OnPrimaryButton;
        public System.Action OnSecondaryButton;
        public System.Action<Vector2> OnJoystickMoved;
        
        private void Start()
        {
            InitializeController();
        }
        
        private void InitializeController()
        {
            List<InputDevice> devices = new List<InputDevice>();
            InputDevices.GetDevicesAtXRNode(controllerNode, devices);
            
            if (devices.Count > 0)
            {
                targetDevice = devices[0];
                deviceConnected = true;
                Debug.Log($"XR Controller connected: {targetDevice.name} at {controllerNode}");
            }
        }
        
        private void Update()
        {
            if (!deviceConnected)
            {
                InitializeController();
                return;
            }
            
            // Update tracking
            UpdateTracking();
            
            // Update input states
            UpdateTrigger();
            UpdateGrip();
            UpdateButtons();
            UpdateJoystick();
        }
        
        private void UpdateTracking()
        {
            if (trackPosition && targetDevice.TryGetFeatureValue(CommonUsages.devicePosition, out Vector3 position))
            {
                transform.localPosition = position;
            }
            
            if (trackRotation && targetDevice.TryGetFeatureValue(CommonUsages.deviceRotation, out Quaternion rotation))
            {
                transform.localRotation = rotation;
            }
        }
        
        private void UpdateTrigger()
        {
            if (targetDevice.TryGetFeatureValue(CommonUsages.trigger, out float value))
            {
                triggerValue = value;
                
                bool isPressed = value > triggerThreshold;
                if (isPressed && !triggerPressed)
                {
                    triggerPressed = true;
                    OnTriggerPressed?.Invoke(value);
                }
                else if (!isPressed && triggerPressed)
                {
                    triggerPressed = false;
                    OnTriggerReleased?.Invoke();
                }
            }
        }
        
        private void UpdateGrip()
        {
            if (targetDevice.TryGetFeatureValue(CommonUsages.grip, out float value))
            {
                gripValue = value;
                
                bool isPressed = value > gripThreshold;
                if (isPressed && !gripPressed)
                {
                    gripPressed = true;
                    OnGripPressed?.Invoke(value);
                }
                else if (!isPressed && gripPressed)
                {
                    gripPressed = false;
                    OnGripReleased?.Invoke();
                }
            }
        }
        
        private void UpdateButtons()
        {
            if (targetDevice.TryGetFeatureValue(CommonUsages.primaryButton, out bool primary))
            {
                if (primary && !primaryButtonPressed)
                {
                    primaryButtonPressed = true;
                    OnPrimaryButton?.Invoke();
                }
                else if (!primary)
                {
                    primaryButtonPressed = false;
                }
            }
            
            if (targetDevice.TryGetFeatureValue(CommonUsages.secondaryButton, out bool secondary))
            {
                if (secondary && !secondaryButtonPressed)
                {
                    secondaryButtonPressed = true;
                    OnSecondaryButton?.Invoke();
                }
                else if (!secondary)
                {
                    secondaryButtonPressed = false;
                }
            }
        }
        
        private void UpdateJoystick()
        {
            if (targetDevice.TryGetFeatureValue(CommonUsages.primary2DAxis, out Vector2 axis))
            {
                // Apply deadzone
                if (axis.magnitude < joystickDeadzone)
                {
                    axis = Vector2.zero;
                }
                
                if (axis != joystickValue)
                {
                    joystickValue = axis;
                    OnJoystickMoved?.Invoke(axis);
                }
            }
        }
        
        /// <summary>
        /// Trigger haptic feedback on the controller
        /// </summary>
        public void VibrateController(float amplitude, float duration)
        {
            if (deviceConnected)
            {
                HapticCapabilities capabilities;
                if (targetDevice.TryGetHapticCapabilities(out capabilities))
                {
                    if (capabilities.supportsImpulse)
                    {
                        targetDevice.SendHapticImpulse(0, amplitude, duration);
                    }
                }
            }
        }
        
        /// <summary>
        /// Get current trigger value (0-1)
        /// </summary>
        public float GetTriggerValue() => triggerValue;
        
        /// <summary>
        /// Get current grip value (0-1)
        /// </summary>
        public float GetGripValue() => gripValue;
        
        /// <summary>
        /// Get current joystick position (-1 to 1 on both axes)
        /// </summary>
        public Vector2 GetJoystickValue() => joystickValue;
        
        /// <summary>
        /// Check if controller is connected
        /// </summary>
        public bool IsConnected() => deviceConnected;
        
        private void OnDestroy()
        {
            // Clean up event listeners
            OnTriggerPressed = null;
            OnTriggerReleased = null;
            OnGripPressed = null;
            OnGripReleased = null;
            OnPrimaryButton = null;
            OnSecondaryButton = null;
            OnJoystickMoved = null;
        }
    }
}
#endif
