#if XR_INTERACTION_TOOLKIT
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
