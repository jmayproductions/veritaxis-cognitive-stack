"""
XR Interaction Generator
Creates XR input and interaction systems
"""

class XRInteractionGenerator:
    """Generates XR interaction and input systems"""
    
    def __init__(self):
        self.systems = {
            "XRController": self.generate_xr_controller,
            "HandTracker": self.generate_hand_tracker,
            "GazeInteraction": self.generate_gaze_interaction
        }
    
    def generate_all(self):
        """Generate all XR interaction systems"""
        return {name: generator() for name, generator in self.systems.items()}
    
    def generate_xr_controller(self):
        """Generate generic XR controller input system"""
        return """#if XR_INTERACTION_TOOLKIT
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
"""
    
    def generate_hand_tracker(self):
        """Generate hand tracking system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR;
using UnityEngine.XR.Hands;
using System.Collections.Generic;

namespace ARVRSystems.XRInteraction
{
    /// <summary>
    /// Hand tracking system for detecting gestures and finger positions
    /// Supports pinch, grab gestures, and individual finger tracking
    /// Compatible with hand tracking on Quest, HoloLens, and other devices
    /// 
    /// Usage:
    /// - Attach to hand tracking GameObjects
    /// - Subscribe to gesture events
    /// - Access finger joint positions
    /// 
    /// Example:
    /// handTracker.OnPinchDetected += HandlePinch;
    /// handTracker.OnGrabDetected += HandleGrab;
    /// Vector3 indexTip = handTracker.GetFingerTipPosition(FingerType.Index);
    /// </summary>
    public class HandTracker : MonoBehaviour
    {
        public enum HandType { Left, Right }
        public enum FingerType { Thumb, Index, Middle, Ring, Pinky }
        
        [Header("Hand Settings")]
        [SerializeField] private HandType handType = HandType.Right;
        [SerializeField] private bool visualizeHand = true;
        
        [Header("Gesture Thresholds")]
        [SerializeField] private float pinchThreshold = 0.8f;
        [SerializeField] private float grabThreshold = 0.7f;
        [SerializeField] private float pointingThreshold = 0.3f;
        
        [Header("Visual Feedback")]
        [SerializeField] private GameObject handModel;
        [SerializeField] private LineRenderer fingerRay;
        
        // Hand tracking state
        private bool handTracked = false;
        private Dictionary<FingerType, Vector3> fingerTips = new Dictionary<FingerType, Vector3>();
        private Dictionary<FingerType, float> fingerCurls = new Dictionary<FingerType, float>();
        
        // Gesture states
        private bool isPinching = false;
        private bool isGrabbing = false;
        private bool isPointing = false;
        
        // Events
        public System.Action<float> OnPinchDetected;
        public System.Action OnPinchReleased;
        public System.Action OnGrabDetected;
        public System.Action OnGrabReleased;
        public System.Action<Ray> OnPointing;
        public System.Action OnHandLost;
        public System.Action OnHandFound;
        
        private void Start()
        {
            InitializeHandTracking();
        }
        
        private void InitializeHandTracking()
        {
            // Initialize finger tracking dictionaries
            foreach (FingerType finger in System.Enum.GetValues(typeof(FingerType)))
            {
                fingerTips[finger] = Vector3.zero;
                fingerCurls[finger] = 0f;
            }
            
            Debug.Log($"Hand tracker initialized for {handType} hand");
        }
        
        private void Update()
        {
            UpdateHandTracking();
            
            if (handTracked)
            {
                UpdateGestures();
                UpdateVisualization();
            }
        }
        
        private void UpdateHandTracking()
        {
            // Simulated hand tracking - replace with actual XR Hands API
            // In production, use XRHandSubsystem and hand joint data
            
            bool previouslyTracked = handTracked;
            handTracked = CheckHandTracking();
            
            if (handTracked && !previouslyTracked)
            {
                OnHandFound?.Invoke();
            }
            else if (!handTracked && previouslyTracked)
            {
                OnHandLost?.Invoke();
            }
            
            if (handTracked)
            {
                UpdateFingerPositions();
                UpdateFingerCurls();
            }
        }
        
        private bool CheckHandTracking()
        {
            // Check if hand tracking is active
            // This would use actual XR Hands API in production
            return true; // Placeholder
        }
        
        private void UpdateFingerPositions()
        {
            // Update finger tip positions from hand tracking data
            // In production, use XRHand.GetJoint() for each finger tip
            
            // Placeholder implementation
            foreach (FingerType finger in System.Enum.GetValues(typeof(FingerType)))
            {
                fingerTips[finger] = transform.position + transform.right * ((int)finger * 0.02f);
            }
        }
        
        private void UpdateFingerCurls()
        {
            // Calculate how much each finger is curled (0 = extended, 1 = fully curled)
            // In production, calculate from joint angles
            
            // Placeholder implementation
            foreach (FingerType finger in System.Enum.GetValues(typeof(FingerType)))
            {
                fingerCurls[finger] = 0f;
            }
        }
        
        private void UpdateGestures()
        {
            DetectPinch();
            DetectGrab();
            DetectPointing();
        }
        
        private void DetectPinch()
        {
            // Detect pinch gesture (thumb and index finger touching)
            float thumbIndexDistance = Vector3.Distance(
                fingerTips[FingerType.Thumb],
                fingerTips[FingerType.Index]
            );
            
            float pinchStrength = 1f - Mathf.Clamp01(thumbIndexDistance / 0.05f);
            
            if (pinchStrength > pinchThreshold && !isPinching)
            {
                isPinching = true;
                OnPinchDetected?.Invoke(pinchStrength);
            }
            else if (pinchStrength < pinchThreshold * 0.8f && isPinching)
            {
                isPinching = false;
                OnPinchReleased?.Invoke();
            }
        }
        
        private void DetectGrab()
        {
            // Detect grab gesture (all fingers curled)
            float averageCurl = 0f;
            foreach (var curl in fingerCurls.Values)
            {
                averageCurl += curl;
            }
            averageCurl /= fingerCurls.Count;
            
            if (averageCurl > grabThreshold && !isGrabbing)
            {
                isGrabbing = true;
                OnGrabDetected?.Invoke();
            }
            else if (averageCurl < grabThreshold * 0.8f && isGrabbing)
            {
                isGrabbing = false;
                OnGrabReleased?.Invoke();
            }
        }
        
        private void DetectPointing()
        {
            // Detect pointing gesture (index extended, others curled)
            bool indexExtended = fingerCurls[FingerType.Index] < pointingThreshold;
            bool othersCurled = fingerCurls[FingerType.Middle] > 0.5f &&
                               fingerCurls[FingerType.Ring] > 0.5f &&
                               fingerCurls[FingerType.Pinky] > 0.5f;
            
            bool pointing = indexExtended && othersCurled;
            
            if (pointing)
            {
                Vector3 pointDirection = (fingerTips[FingerType.Index] - transform.position).normalized;
                Ray pointRay = new Ray(transform.position, pointDirection);
                OnPointing?.Invoke(pointRay);
                isPointing = true;
            }
            else
            {
                isPointing = false;
            }
        }
        
        private void UpdateVisualization()
        {
            if (handModel != null && visualizeHand)
            {
                handModel.SetActive(handTracked);
            }
            
            if (fingerRay != null && isPointing)
            {
                fingerRay.enabled = true;
                fingerRay.SetPosition(0, fingerTips[FingerType.Index]);
                fingerRay.SetPosition(1, fingerTips[FingerType.Index] + 
                    (fingerTips[FingerType.Index] - transform.position).normalized * 5f);
            }
            else if (fingerRay != null)
            {
                fingerRay.enabled = false;
            }
        }
        
        /// <summary>
        /// Get the world position of a finger tip
        /// </summary>
        public Vector3 GetFingerTipPosition(FingerType finger)
        {
            return fingerTips.ContainsKey(finger) ? fingerTips[finger] : Vector3.zero;
        }
        
        /// <summary>
        /// Get how curled a finger is (0 = extended, 1 = fully curled)
        /// </summary>
        public float GetFingerCurl(FingerType finger)
        {
            return fingerCurls.ContainsKey(finger) ? fingerCurls[finger] : 0f;
        }
        
        /// <summary>
        /// Check if hand is currently tracked
        /// </summary>
        public bool IsHandTracked() => handTracked;
        
        /// <summary>
        /// Check if currently pinching
        /// </summary>
        public bool IsPinching() => isPinching;
        
        /// <summary>
        /// Check if currently grabbing
        /// </summary>
        public bool IsGrabbing() => isGrabbing;
        
        /// <summary>
        /// Check if currently pointing
        /// </summary>
        public bool IsPointing() => isPointing;
    }
}
#endif
"""
    
    def generate_gaze_interaction(self):
        """Generate gaze-based interaction system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR;
using UnityEngine.Events;
using System.Collections;

namespace ARVRSystems.XRInteraction
{
    /// <summary>
    /// Gaze-based interaction system with eye tracking support
    /// Includes dwell time selection and gaze cursor visualization
    /// Compatible with devices supporting eye tracking (Quest Pro, HoloLens 2, etc.)
    /// 
    /// Usage:
    /// - Attach to XR camera
    /// - Configure dwell time and raycast settings
    /// - Objects need GazeInteractable component
    /// 
    /// Example:
    /// gazeInteraction.OnGazeEnter += HandleGazeEnter;
    /// gazeInteraction.OnGazeSelect += HandleGazeSelect;
    /// gazeInteraction.SetDwellTime(2.0f);
    /// </summary>
    public class GazeInteraction : MonoBehaviour
    {
        [Header("Gaze Settings")]
        [SerializeField] private bool useEyeTracking = true;
        [SerializeField] private float maxGazeDistance = 10f;
        [SerializeField] private LayerMask gazeLayerMask = ~0;
        
        [Header("Dwell Selection")]
        [SerializeField] private bool enableDwellSelection = true;
        [SerializeField] private float dwellTime = 2f;
        [SerializeField] private bool requireStableGaze = true;
        [SerializeField] private float gazeStabilityRadius = 0.05f;
        
        [Header("Visual Feedback")]
        [SerializeField] private GameObject gazeCursor;
        [SerializeField] private float cursorDistance = 2f;
        [SerializeField] private bool showDwellProgress = true;
        [SerializeField] private UnityEngine.UI.Image dwellProgressImage;
        
        [Header("Audio Feedback")]
        [SerializeField] private AudioClip gazeEnterSound;
        [SerializeField] private AudioClip gazeSelectSound;
        [SerializeField] private AudioSource audioSource;
        
        // Gaze state
        private bool eyeTrackingAvailable = false;
        private Ray gazeRay;
        private RaycastHit currentHit;
        private GameObject currentGazeTarget;
        private GameObject lastGazeTarget;
        
        // Dwell state
        private float currentDwellTime = 0f;
        private bool isDwelling = false;
        private Vector3 dwellStartPosition;
        
        // Events
        public UnityEvent<GameObject> OnGazeEnter;
        public UnityEvent<GameObject> OnGazeExit;
        public UnityEvent<GameObject> OnGazeSelect;
        public UnityEvent<float> OnDwellProgress;
        
        private void Start()
        {
            InitializeGazeTracking();
            InitializeVisuals();
        }
        
        private void InitializeGazeTracking()
        {
            // Check for eye tracking support
            eyeTrackingAvailable = CheckEyeTrackingSupport();
            
            if (useEyeTracking && !eyeTrackingAvailable)
            {
                Debug.LogWarning("Eye tracking not available, falling back to head gaze");
                useEyeTracking = false;
            }
            
            if (audioSource == null)
            {
                audioSource = gameObject.AddComponent<AudioSource>();
            }
        }
        
        private void InitializeVisuals()
        {
            if (gazeCursor != null)
            {
                gazeCursor.SetActive(true);
            }
            
            if (dwellProgressImage != null)
            {
                dwellProgressImage.fillAmount = 0f;
                dwellProgressImage.gameObject.SetActive(false);
            }
        }
        
        private bool CheckEyeTrackingSupport()
        {
            // Check if eye tracking is supported on this device
            // This would use actual XR eye tracking API in production
            return false; // Placeholder
        }
        
        private void Update()
        {
            UpdateGazeRay();
            UpdateGazeTarget();
            UpdateDwellSelection();
            UpdateVisuals();
        }
        
        private void UpdateGazeRay()
        {
            if (useEyeTracking && eyeTrackingAvailable)
            {
                // Get eye gaze ray from XR eye tracking
                // In production, use InputDevices with eye tracking characteristics
                gazeRay = new Ray(transform.position, transform.forward);
            }
            else
            {
                // Use head gaze (camera forward)
                gazeRay = new Ray(transform.position, transform.forward);
            }
        }
        
        private void UpdateGazeTarget()
        {
            GameObject newTarget = null;
            
            if (Physics.Raycast(gazeRay, out currentHit, maxGazeDistance, gazeLayerMask))
            {
                newTarget = currentHit.collider.gameObject;
            }
            
            // Check if gaze target changed
            if (newTarget != currentGazeTarget)
            {
                // Exit previous target
                if (currentGazeTarget != null)
                {
                    OnGazeExit?.Invoke(currentGazeTarget);
                    PlaySound(gazeEnterSound);
                    ResetDwellSelection();
                }
                
                // Enter new target
                currentGazeTarget = newTarget;
                if (currentGazeTarget != null)
                {
                    OnGazeEnter?.Invoke(currentGazeTarget);
                    PlaySound(gazeEnterSound);
                    StartDwellSelection();
                }
                
                lastGazeTarget = currentGazeTarget;
            }
        }
        
        private void UpdateDwellSelection()
        {
            if (!enableDwellSelection || currentGazeTarget == null)
            {
                return;
            }
            
            if (isDwelling)
            {
                // Check gaze stability if required
                if (requireStableGaze)
                {
                    float gazeMovement = Vector3.Distance(currentHit.point, dwellStartPosition);
                    if (gazeMovement > gazeStabilityRadius)
                    {
                        // Gaze moved too much, restart dwell
                        ResetDwellSelection();
                        StartDwellSelection();
                        return;
                    }
                }
                
                // Update dwell progress
                currentDwellTime += Time.deltaTime;
                float progress = currentDwellTime / dwellTime;
                OnDwellProgress?.Invoke(progress);
                
                // Check if dwell completed
                if (currentDwellTime >= dwellTime)
                {
                    CompleteDwellSelection();
                }
            }
        }
        
        private void StartDwellSelection()
        {
            isDwelling = true;
            currentDwellTime = 0f;
            dwellStartPosition = currentHit.point;
            
            if (dwellProgressImage != null)
            {
                dwellProgressImage.gameObject.SetActive(true);
            }
        }
        
        private void ResetDwellSelection()
        {
            isDwelling = false;
            currentDwellTime = 0f;
            
            if (dwellProgressImage != null)
            {
                dwellProgressImage.fillAmount = 0f;
                dwellProgressImage.gameObject.SetActive(false);
            }
        }
        
        private void CompleteDwellSelection()
        {
            OnGazeSelect?.Invoke(currentGazeTarget);
            PlaySound(gazeSelectSound);
            ResetDwellSelection();
        }
        
        private void UpdateVisuals()
        {
            // Update gaze cursor position
            if (gazeCursor != null)
            {
                if (currentGazeTarget != null)
                {
                    gazeCursor.transform.position = currentHit.point;
                    gazeCursor.transform.rotation = Quaternion.LookRotation(currentHit.normal);
                }
                else
                {
                    gazeCursor.transform.position = gazeRay.origin + gazeRay.direction * cursorDistance;
                    gazeCursor.transform.rotation = Quaternion.LookRotation(-gazeRay.direction);
                }
            }
            
            // Update dwell progress visual
            if (dwellProgressImage != null && showDwellProgress && isDwelling)
            {
                dwellProgressImage.fillAmount = currentDwellTime / dwellTime;
            }
        }
        
        private void PlaySound(AudioClip clip)
        {
            if (audioSource != null && clip != null)
            {
                audioSource.PlayOneShot(clip);
            }
        }
        
        /// <summary>
        /// Get current gaze ray
        /// </summary>
        public Ray GetGazeRay() => gazeRay;
        
        /// <summary>
        /// Get current gaze target GameObject
        /// </summary>
        public GameObject GetGazeTarget() => currentGazeTarget;
        
        /// <summary>
        /// Get current gaze hit info
        /// </summary>
        public RaycastHit GetGazeHit() => currentHit;
        
        /// <summary>
        /// Check if eye tracking is being used
        /// </summary>
        public bool IsUsingEyeTracking() => useEyeTracking && eyeTrackingAvailable;
        
        /// <summary>
        /// Set dwell time for selection
        /// </summary>
        public void SetDwellTime(float time)
        {
            dwellTime = Mathf.Max(0.1f, time);
        }
        
        /// <summary>
        /// Get current dwell progress (0-1)
        /// </summary>
        public float GetDwellProgress()
        {
            return isDwelling ? (currentDwellTime / dwellTime) : 0f;
        }
        
        /// <summary>
        /// Enable or disable dwell selection
        /// </summary>
        public void SetDwellSelectionEnabled(bool enabled)
        {
            enableDwellSelection = enabled;
            if (!enabled)
            {
                ResetDwellSelection();
            }
        }
    }
}
#endif
"""
