#if XR_INTERACTION_TOOLKIT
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
