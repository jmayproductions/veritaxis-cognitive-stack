"""
VR Systems Generator
Creates VR locomotion and interaction systems
"""

class VRSystemsGenerator:
    """Generates VR-specific systems"""
    
    def __init__(self):
        self.systems = {
            "VRTeleporter": self.generate_vr_teleporter,
            "VRGrabInteraction": self.generate_vr_grab_interaction,
            "VRUIInteraction": self.generate_vr_ui_interaction
        }
    
    def generate_all(self):
        """Generate all VR systems"""
        return {name: generator() for name, generator in self.systems.items()}
    
    def generate_vr_teleporter(self):
        """Generate VR teleportation locomotion system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using System.Collections;

namespace ARVRSystems.VRSystems
{
    /// <summary>
    /// VR teleportation locomotion system
    /// Arc visualization with valid target detection
    /// Compatible with XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to XR Rig
    /// - Configure teleport areas
    /// - Bind to controller input
    /// 
    /// Example:
    /// teleporter.OnTeleportStart += HandleTeleportStart;
    /// teleporter.OnTeleportComplete += HandleTeleportComplete;
    /// teleporter.RequestTeleport(targetPosition);
    /// </summary>
    public class VRTeleporter : MonoBehaviour
    {
        [Header("Teleport Settings")]
        [SerializeField] private Transform xrRig;
        [SerializeField] private float teleportCooldown = 0.5f;
        [SerializeField] private LayerMask teleportLayerMask = ~0;
        
        [Header("Arc Settings")]
        [SerializeField] private LineRenderer arcRenderer;
        [SerializeField] private int arcResolution = 20;
        [SerializeField] private float arcVelocity = 10f;
        [SerializeField] private float arcGravity = 9.81f;
        [SerializeField] private float maxArcDistance = 10f;
        
        [Header("Visual Feedback")]
        [SerializeField] private GameObject targetIndicator;
        [SerializeField] private Color validTargetColor = Color.green;
        [SerializeField] private Color invalidTargetColor = Color.red;
        [SerializeField] private GameObject teleportEffectPrefab;
        
        [Header("Validation")]
        [SerializeField] private bool requireTeleportAreas = false;
        [SerializeField] private float minTeleportDistance = 1f;
        [SerializeField] private float maxTeleportDistance = 20f;
        [SerializeField] private float groundCheckRadius = 0.5f;
        
        private bool isTeleporting = false;
        private bool canTeleport = true;
        private Vector3 targetPosition;
        private Quaternion targetRotation;
        private bool validTarget = false;
        
        // Events
        public System.Action OnTeleportStart;
        public System.Action<Vector3> OnTeleportComplete;
        public System.Action OnTeleportCancelled;
        public System.Action<Vector3, bool> OnTargetValidated;
        
        private void Start()
        {
            InitializeTeleporter();
        }
        
        private void InitializeTeleporter()
        {
            if (xrRig == null)
            {
                xrRig = transform.root;
            }
            
            if (arcRenderer != null)
            {
                arcRenderer.positionCount = arcResolution;
                arcRenderer.enabled = false;
            }
            
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(false);
            }
            
            Debug.Log("VR Teleporter initialized");
        }
        
        private void Update()
        {
            if (isTeleporting)
            {
                UpdateTeleportArc();
            }
        }
        
        /// <summary>
        /// Start showing teleport arc
        /// </summary>
        public void StartTeleport(Vector3 origin, Vector3 direction)
        {
            if (!canTeleport)
                return;
            
            isTeleporting = true;
            if (arcRenderer != null)
            {
                arcRenderer.enabled = true;
            }
            
            OnTeleportStart?.Invoke();
        }
        
        /// <summary>
        /// Complete teleport to current target
        /// </summary>
        public void CompleteTeleport()
        {
            if (!isTeleporting || !validTarget)
            {
                CancelTeleport();
                return;
            }
            
            isTeleporting = false;
            if (arcRenderer != null)
            {
                arcRenderer.enabled = false;
            }
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(false);
            }
            
            // Perform teleport
            PerformTeleport(targetPosition, targetRotation);
        }
        
        /// <summary>
        /// Cancel teleport operation
        /// </summary>
        public void CancelTeleport()
        {
            isTeleporting = false;
            if (arcRenderer != null)
            {
                arcRenderer.enabled = false;
            }
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(false);
            }
            
            OnTeleportCancelled?.Invoke();
        }
        
        private void UpdateTeleportArc()
        {
            // Calculate arc trajectory
            Vector3 origin = transform.position;
            Vector3 direction = transform.forward;
            
            RaycastHit hit;
            validTarget = CalculateArcHit(origin, direction, out hit);
            
            if (validTarget)
            {
                targetPosition = hit.point;
                targetRotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(direction, Vector3.up));
                
                // Validate target
                validTarget = ValidateTeleportTarget(hit);
            }
            
            // Update arc visualization
            DrawTeleportArc(origin, direction, validTarget ? hit.point : origin + direction * maxArcDistance);
            
            // Update target indicator
            if (targetIndicator != null)
            {
                targetIndicator.SetActive(validTarget);
                if (validTarget)
                {
                    targetIndicator.transform.position = targetPosition;
                    targetIndicator.transform.rotation = targetRotation;
                }
            }
            
            // Update colors
            UpdateVisualFeedback(validTarget);
            OnTargetValidated?.Invoke(targetPosition, validTarget);
        }
        
        private bool CalculateArcHit(Vector3 origin, Vector3 direction, out RaycastHit hit)
        {
            Vector3 velocity = direction * arcVelocity;
            
            for (int i = 0; i < arcResolution - 1; i++)
            {
                float t = (float)i / arcResolution;
                float nextT = (float)(i + 1) / arcResolution;
                
                Vector3 point1 = CalculateArcPoint(origin, velocity, t);
                Vector3 point2 = CalculateArcPoint(origin, velocity, nextT);
                
                if (Physics.Raycast(point1, (point2 - point1).normalized, out hit,
                    Vector3.Distance(point1, point2), teleportLayerMask))
                {
                    return true;
                }
            }
            
            hit = new RaycastHit();
            return false;
        }
        
        private Vector3 CalculateArcPoint(Vector3 origin, Vector3 velocity, float time)
        {
            float actualTime = time * (maxArcDistance / arcVelocity);
            return origin + velocity * actualTime - 0.5f * Vector3.up * arcGravity * actualTime * actualTime;
        }
        
        private void DrawTeleportArc(Vector3 origin, Vector3 direction, Vector3 endpoint)
        {
            if (arcRenderer == null)
                return;
            
            Vector3 velocity = direction * arcVelocity;
            
            for (int i = 0; i < arcResolution; i++)
            {
                float t = (float)i / (arcResolution - 1);
                Vector3 point = CalculateArcPoint(origin, velocity, t);
                
                // Stop arc at endpoint
                if (Vector3.Distance(origin, point) > Vector3.Distance(origin, endpoint))
                {
                    point = endpoint;
                }
                
                arcRenderer.SetPosition(i, point);
            }
        }
        
        private bool ValidateTeleportTarget(RaycastHit hit)
        {
            // Check distance
            float distance = Vector3.Distance(xrRig.position, hit.point);
            if (distance < minTeleportDistance || distance > maxTeleportDistance)
            {
                return false;
            }
            
            // Check if requires teleport area
            if (requireTeleportAreas)
            {
                TeleportationArea area = hit.collider.GetComponent<TeleportationArea>();
                if (area == null)
                {
                    return false;
                }
            }
            
            // Check ground stability
            if (!CheckGroundStability(hit.point))
            {
                return false;
            }
            
            return true;
        }
        
        private bool CheckGroundStability(Vector3 position)
        {
            // Check if there's stable ground at the position
            return Physics.CheckSphere(position, groundCheckRadius, teleportLayerMask);
        }
        
        private void UpdateVisualFeedback(bool valid)
        {
            Color targetColor = valid ? validTargetColor : invalidTargetColor;
            
            if (arcRenderer != null)
            {
                arcRenderer.startColor = targetColor;
                arcRenderer.endColor = targetColor;
            }
            
            if (targetIndicator != null)
            {
                Renderer[] renderers = targetIndicator.GetComponentsInChildren<Renderer>();
                foreach (Renderer renderer in renderers)
                {
                    renderer.material.color = targetColor;
                }
            }
        }
        
        private void PerformTeleport(Vector3 position, Quaternion rotation)
        {
            if (xrRig == null)
                return;
            
            // Play teleport effect
            if (teleportEffectPrefab != null)
            {
                Instantiate(teleportEffectPrefab, xrRig.position, Quaternion.identity);
                Instantiate(teleportEffectPrefab, position, Quaternion.identity);
            }
            
            // Move XR rig
            xrRig.position = position;
            
            OnTeleportComplete?.Invoke(position);
            
            // Start cooldown
            StartCoroutine(TeleportCooldown());
        }
        
        private IEnumerator TeleportCooldown()
        {
            canTeleport = false;
            yield return new WaitForSeconds(teleportCooldown);
            canTeleport = true;
        }
        
        /// <summary>
        /// Request immediate teleport to position
        /// </summary>
        public bool RequestTeleport(Vector3 position)
        {
            if (!canTeleport)
                return false;
            
            RaycastHit hit;
            if (Physics.Raycast(position + Vector3.up * 2f, Vector3.down, out hit, 3f, teleportLayerMask))
            {
                if (ValidateTeleportTarget(hit))
                {
                    targetPosition = hit.point;
                    targetRotation = xrRig.rotation;
                    validTarget = true;
                    PerformTeleport(targetPosition, targetRotation);
                    return true;
                }
            }
            
            return false;
        }
        
        /// <summary>
        /// Check if teleporter is ready
        /// </summary>
        public bool CanTeleport() => canTeleport && !isTeleporting;
        
        /// <summary>
        /// Check if currently showing teleport arc
        /// </summary>
        public bool IsTeleporting() => isTeleporting;
    }
}
#endif
"""
    
    def generate_vr_grab_interaction(self):
        """Generate VR grab and manipulation system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;

namespace ARVRSystems.VRSystems
{
    /// <summary>
    /// VR grab and object manipulation system
    /// Supports physics-based grabs and snap points
    /// Compatible with XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to grabbable objects
    /// - Configure grab settings
    /// - Works with XR controllers
    /// 
    /// Example:
    /// grabInteraction.OnGrabbed += HandleObjectGrabbed;
    /// grabInteraction.OnReleased += HandleObjectReleased;
    /// grabInteraction.SetGrabType(GrabType.Physics);
    /// </summary>
    [RequireComponent(typeof(Rigidbody))]
    public class VRGrabInteraction : MonoBehaviour
    {
        public enum GrabType { Kinematic, Physics, Distance }
        
        [Header("Grab Settings")]
        [SerializeField] private GrabType grabType = GrabType.Physics;
        [SerializeField] private bool twoHandGrab = false;
        [SerializeField] private Transform grabPoint;
        
        [Header("Physics Settings")]
        [SerializeField] private float throwVelocityScale = 1.5f;
        [SerializeField] private float throwAngularVelocityScale = 1f;
        [SerializeField] private float grabDamping = 5f;
        
        [Header("Snap Points")]
        [SerializeField] private bool useSnapPoints = false;
        [SerializeField] private Transform[] snapPoints;
        [SerializeField] private float snapDistance = 0.2f;
        
        [Header("Hand Poses")]
        [SerializeField] private bool useCustomHandPose = false;
        [SerializeField] private HandPoseData leftHandPose;
        [SerializeField] private HandPoseData rightHandPose;
        
        private Rigidbody rb;
        private bool isGrabbed = false;
        private Transform grabbingHand;
        private Transform secondaryHand;
        private Vector3 previousPosition;
        private Quaternion previousRotation;
        private Vector3 velocityTracker;
        private Vector3 angularVelocityTracker;
        
        // Events
        public System.Action<Transform> OnGrabbed;
        public System.Action<Transform> OnReleased;
        public System.Action<Transform> OnSecondHandGrab;
        public System.Action<Transform> OnSecondHandRelease;
        
        [System.Serializable]
        public class HandPoseData
        {
            public Vector3 position;
            public Quaternion rotation;
        }
        
        private void Awake()
        {
            rb = GetComponent<Rigidbody>();
            InitializeGrabInteraction();
        }
        
        private void InitializeGrabInteraction()
        {
            if (grabPoint == null)
            {
                grabPoint = transform;
            }
            
            previousPosition = transform.position;
            previousRotation = transform.rotation;
        }
        
        private void FixedUpdate()
        {
            if (isGrabbed && grabType == GrabType.Physics)
            {
                UpdatePhysicsGrab();
            }
            
            UpdateVelocityTracking();
        }
        
        private void UpdatePhysicsGrab()
        {
            if (grabbingHand == null)
                return;
            
            // Calculate target position
            Vector3 targetPosition = grabbingHand.position;
            if (grabPoint != transform)
            {
                targetPosition = grabbingHand.position - (grabPoint.position - transform.position);
            }
            
            // Apply physics-based movement
            Vector3 positionDelta = targetPosition - rb.position;
            Vector3 velocity = positionDelta / Time.fixedDeltaTime;
            rb.velocity = Vector3.Lerp(rb.velocity, velocity, grabDamping * Time.fixedDeltaTime);
            
            // Apply rotation
            Quaternion targetRotation = grabbingHand.rotation;
            if (grabPoint != transform)
            {
                targetRotation *= Quaternion.Inverse(grabPoint.localRotation);
            }
            
            Quaternion rotationDelta = targetRotation * Quaternion.Inverse(rb.rotation);
            rotationDelta.ToAngleAxis(out float angle, out Vector3 axis);
            if (angle > 180f) angle -= 360f;
            
            Vector3 angularVelocity = axis * (angle * Mathf.Deg2Rad) / Time.fixedDeltaTime;
            rb.angularVelocity = Vector3.Lerp(rb.angularVelocity, angularVelocity, grabDamping * Time.fixedDeltaTime);
        }
        
        private void UpdateVelocityTracking()
        {
            // Track velocity for throwing
            velocityTracker = (transform.position - previousPosition) / Time.fixedDeltaTime;
            
            Quaternion deltaRotation = transform.rotation * Quaternion.Inverse(previousRotation);
            deltaRotation.ToAngleAxis(out float angle, out Vector3 axis);
            if (angle > 180f) angle -= 360f;
            angularVelocityTracker = axis * (angle * Mathf.Deg2Rad) / Time.fixedDeltaTime;
            
            previousPosition = transform.position;
            previousRotation = transform.rotation;
        }
        
        /// <summary>
        /// Grab the object with specified hand
        /// </summary>
        public void Grab(Transform hand)
        {
            if (isGrabbed)
            {
                // Two-hand grab
                if (twoHandGrab && secondaryHand == null && hand != grabbingHand)
                {
                    secondaryHand = hand;
                    OnSecondHandGrab?.Invoke(hand);
                }
                return;
            }
            
            isGrabbed = true;
            grabbingHand = hand;
            
            // Configure rigidbody based on grab type
            if (grabType == GrabType.Kinematic)
            {
                rb.isKinematic = true;
                transform.SetParent(hand);
            }
            else if (grabType == GrabType.Physics)
            {
                rb.useGravity = false;
            }
            
            OnGrabbed?.Invoke(hand);
        }
        
        /// <summary>
        /// Release the object from specified hand
        /// </summary>
        public void Release(Transform hand)
        {
            if (hand == secondaryHand)
            {
                // Release secondary hand
                secondaryHand = null;
                OnSecondHandRelease?.Invoke(hand);
                return;
            }
            
            if (hand != grabbingHand)
                return;
            
            isGrabbed = false;
            
            // Release object
            if (grabType == GrabType.Kinematic)
            {
                transform.SetParent(null);
                rb.isKinematic = false;
            }
            
            rb.useGravity = true;
            
            // Apply throw velocity
            rb.velocity = velocityTracker * throwVelocityScale;
            rb.angularVelocity = angularVelocityTracker * throwAngularVelocityScale;
            
            grabbingHand = null;
            secondaryHand = null;
            
            OnReleased?.Invoke(hand);
        }
        
        /// <summary>
        /// Check for nearby snap points
        /// </summary>
        public Transform FindNearestSnapPoint(Vector3 position)
        {
            if (!useSnapPoints || snapPoints == null || snapPoints.Length == 0)
                return null;
            
            Transform nearest = null;
            float minDistance = snapDistance;
            
            foreach (Transform snap in snapPoints)
            {
                float distance = Vector3.Distance(position, snap.position);
                if (distance < minDistance)
                {
                    minDistance = distance;
                    nearest = snap;
                }
            }
            
            return nearest;
        }
        
        /// <summary>
        /// Snap object to specific snap point
        /// </summary>
        public void SnapToPoint(Transform snapPoint)
        {
            transform.position = snapPoint.position;
            transform.rotation = snapPoint.rotation;
            rb.velocity = Vector3.zero;
            rb.angularVelocity = Vector3.zero;
        }
        
        /// <summary>
        /// Check if object is currently grabbed
        /// </summary>
        public bool IsGrabbed() => isGrabbed;
        
        /// <summary>
        /// Check if object is grabbed with two hands
        /// </summary>
        public bool IsTwoHandGrab() => isGrabbed && secondaryHand != null;
        
        /// <summary>
        /// Get the hand currently grabbing the object
        /// </summary>
        public Transform GetGrabbingHand() => grabbingHand;
        
        /// <summary>
        /// Set grab type
        /// </summary>
        public void SetGrabType(GrabType type)
        {
            grabType = type;
        }
    }
}
#endif
"""
    
    def generate_vr_ui_interaction(self):
        """Generate VR UI interaction system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using System.Collections.Generic;

namespace ARVRSystems.VRSystems
{
    /// <summary>
    /// VR 3D UI interaction system
    /// Handles canvas raycasting and pointer events
    /// Compatible with Unity UI and XR Interaction Toolkit
    /// 
    /// Usage:
    /// - Attach to XR controller
    /// - Configure UI canvas
    /// - Handles button clicks and UI interaction
    /// 
    /// Example:
    /// uiInteraction.OnUIElementHovered += HandleHover;
    /// uiInteraction.OnUIElementClicked += HandleClick;
    /// uiInteraction.SetUILayerMask(uiLayer);
    /// </summary>
    public class VRUIInteraction : MonoBehaviour
    {
        [Header("UI Settings")]
        [SerializeField] private LayerMask uiLayerMask = 1 << 5; // UI layer
        [SerializeField] private float maxUIDistance = 10f;
        [SerializeField] private bool autoSelectCanvas = true;
        
        [Header("Pointer Visual")]
        [SerializeField] private LineRenderer pointerLine;
        [SerializeField] private GameObject pointerDot;
        [SerializeField] private Color normalColor = Color.white;
        [SerializeField] private Color hoverColor = Color.cyan;
        [SerializeField] private Color pressedColor = Color.green;
        
        [Header("Input")]
        [SerializeField] private string clickButton = "Fire1";
        [SerializeField] private bool useControllerTrigger = true;
        
        [Header("Haptic Feedback")]
        [SerializeField] private bool enableHaptics = true;
        [SerializeField] private float hoverHapticIntensity = 0.1f;
        [SerializeField] private float clickHapticIntensity = 0.3f;
        [SerializeField] private float hapticDuration = 0.1f;
        
        private Canvas currentCanvas;
        private GraphicRaycaster currentRaycaster;
        private EventSystem eventSystem;
        private PointerEventData pointerEventData;
        
        private GameObject currentHoverTarget;
        private bool isPointerDown = false;
        private XRController xrController;
        
        // Events
        public System.Action<GameObject> OnUIElementHovered;
        public System.Action<GameObject> OnUIElementUnhovered;
        public System.Action<GameObject> OnUIElementClicked;
        public System.Action<GameObject> OnUIElementPressed;
        public System.Action<GameObject> OnUIElementReleased;
        
        private void Start()
        {
            InitializeUIInteraction();
        }
        
        private void InitializeUIInteraction()
        {
            // Get or create EventSystem
            eventSystem = FindObjectOfType<EventSystem>();
            if (eventSystem == null)
            {
                GameObject eventSystemObj = new GameObject("EventSystem");
                eventSystem = eventSystemObj.AddComponent<EventSystem>();
                eventSystemObj.AddComponent<StandaloneInputModule>();
            }
            
            pointerEventData = new PointerEventData(eventSystem);
            
            // Try to get XR controller component
            xrController = GetComponent<XRController>();
            
            // Initialize pointer visuals
            if (pointerLine != null)
            {
                pointerLine.startColor = normalColor;
                pointerLine.endColor = normalColor;
            }
            
            if (pointerDot != null)
            {
                pointerDot.SetActive(false);
            }
            
            // Find canvas if auto-select
            if (autoSelectCanvas)
            {
                Canvas[] canvases = FindObjectsOfType<Canvas>();
                foreach (Canvas canvas in canvases)
                {
                    if (canvas.renderMode == RenderMode.WorldSpace)
                    {
                        SetTargetCanvas(canvas);
                        break;
                    }
                }
            }
            
            Debug.Log("VR UI Interaction initialized");
        }
        
        private void Update()
        {
            UpdateUIRaycast();
            HandleInput();
            UpdatePointerVisuals();
        }
        
        private void UpdateUIRaycast()
        {
            if (currentCanvas == null || currentRaycaster == null)
                return;
            
            // Perform raycast
            Ray ray = new Ray(transform.position, transform.forward);
            RaycastHit hit;
            
            GameObject newHoverTarget = null;
            
            if (Physics.Raycast(ray, out hit, maxUIDistance, uiLayerMask))
            {
                // Check if hit a UI element
                Vector2 localPoint;
                RectTransformUtility.ScreenPointToLocalPointInRectangle(
                    currentCanvas.transform as RectTransform,
                    RectTransformUtility.WorldToScreenPoint(currentCanvas.worldCamera ?? Camera.main, hit.point),
                    currentCanvas.worldCamera ?? Camera.main,
                    out localPoint
                );
                
                pointerEventData.position = RectTransformUtility.WorldToScreenPoint(
                    currentCanvas.worldCamera ?? Camera.main,
                    hit.point
                );
                
                // Raycast UI
                List<RaycastResult> results = new List<RaycastResult>();
                currentRaycaster.Raycast(pointerEventData, results);
                
                if (results.Count > 0)
                {
                    newHoverTarget = results[0].gameObject;
                }
            }
            
            // Update hover state
            if (newHoverTarget != currentHoverTarget)
            {
                // Unhover previous
                if (currentHoverTarget != null)
                {
                    ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerExitHandler);
                    OnUIElementUnhovered?.Invoke(currentHoverTarget);
                }
                
                // Hover new
                currentHoverTarget = newHoverTarget;
                if (currentHoverTarget != null)
                {
                    ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerEnterHandler);
                    OnUIElementHovered?.Invoke(currentHoverTarget);
                    TriggerHaptic(hoverHapticIntensity);
                }
            }
        }
        
        private void HandleInput()
        {
            bool clickInput = false;
            
            if (useControllerTrigger && xrController != null)
            {
                // Use XR controller trigger
                clickInput = xrController.selectInteractionState.activatedThisFrame;
            }
            else
            {
                // Use standard input
                clickInput = Input.GetButtonDown(clickButton);
            }
            
            if (clickInput && currentHoverTarget != null)
            {
                // Pointer down
                if (!isPointerDown)
                {
                    isPointerDown = true;
                    ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerDownHandler);
                    OnUIElementPressed?.Invoke(currentHoverTarget);
                    TriggerHaptic(clickHapticIntensity);
                }
            }
            
            // Check for release
            if (useControllerTrigger && xrController != null)
            {
                if (xrController.selectInteractionState.deactivatedThisFrame && isPointerDown)
                {
                    HandlePointerRelease();
                }
            }
            else if (Input.GetButtonUp(clickButton) && isPointerDown)
            {
                HandlePointerRelease();
            }
        }
        
        private void HandlePointerRelease()
        {
            if (currentHoverTarget != null)
            {
                ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerUpHandler);
                ExecuteEvents.Execute(currentHoverTarget, pointerEventData, ExecuteEvents.pointerClickHandler);
                OnUIElementReleased?.Invoke(currentHoverTarget);
                OnUIElementClicked?.Invoke(currentHoverTarget);
            }
            isPointerDown = false;
        }
        
        private void UpdatePointerVisuals()
        {
            // Update pointer line
            if (pointerLine != null)
            {
                pointerLine.SetPosition(0, transform.position);
                
                Vector3 endPoint = transform.position + transform.forward * maxUIDistance;
                if (currentHoverTarget != null)
                {
                    // Point to hovered UI element
                    RaycastHit hit;
                    if (Physics.Raycast(transform.position, transform.forward, out hit, maxUIDistance, uiLayerMask))
                    {
                        endPoint = hit.point;
                    }
                }
                
                pointerLine.SetPosition(1, endPoint);
                
                // Update color based on state
                Color targetColor = normalColor;
                if (isPointerDown)
                {
                    targetColor = pressedColor;
                }
                else if (currentHoverTarget != null)
                {
                    targetColor = hoverColor;
                }
                
                pointerLine.startColor = targetColor;
                pointerLine.endColor = targetColor;
            }
            
            // Update pointer dot
            if (pointerDot != null)
            {
                if (currentHoverTarget != null)
                {
                    pointerDot.SetActive(true);
                    RaycastHit hit;
                    if (Physics.Raycast(transform.position, transform.forward, out hit, maxUIDistance, uiLayerMask))
                    {
                        pointerDot.transform.position = hit.point;
                    }
                }
                else
                {
                    pointerDot.SetActive(false);
                }
            }
        }
        
        private void TriggerHaptic(float intensity)
        {
            if (!enableHaptics || xrController == null)
                return;
            
            xrController.SendHapticImpulse(intensity, hapticDuration);
        }
        
        /// <summary>
        /// Set the target UI canvas
        /// </summary>
        public void SetTargetCanvas(Canvas canvas)
        {
            currentCanvas = canvas;
            currentRaycaster = canvas.GetComponent<GraphicRaycaster>();
            
            if (currentRaycaster == null)
            {
                currentRaycaster = canvas.gameObject.AddComponent<GraphicRaycaster>();
            }
        }
        
        /// <summary>
        /// Get currently hovered UI element
        /// </summary>
        public GameObject GetHoveredElement() => currentHoverTarget;
        
        /// <summary>
        /// Check if pointer is currently pressing
        /// </summary>
        public bool IsPointerDown() => isPointerDown;
        
        /// <summary>
        /// Set UI layer mask
        /// </summary>
        public void SetUILayerMask(LayerMask mask)
        {
            uiLayerMask = mask;
        }
        
        /// <summary>
        /// Enable or disable pointer visuals
        /// </summary>
        public void SetPointerVisualsEnabled(bool enabled)
        {
            if (pointerLine != null)
            {
                pointerLine.enabled = enabled;
            }
            if (pointerDot != null)
            {
                pointerDot.SetActive(enabled && currentHoverTarget != null);
            }
        }
    }
}
#endif
"""
