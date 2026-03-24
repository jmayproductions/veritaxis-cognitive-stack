"""
XR Interaction Generator for Unity AR/VR

Generates Unity XR interaction code for multiple platforms:
- Meta Quest (Quest 2, Quest 3, Quest Pro)
- Apple Vision Pro (visionOS)
- HTC Vive / SteamVR
- AR Foundation (iOS ARKit, Android ARCore)
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class XRPlatform(Enum):
    """Supported XR platforms"""
    QUEST = "quest"              # Meta Quest devices
    VISION_PRO = "visionos"      # Apple Vision Pro
    STEAMVR = "steamvr"          # HTC Vive, Valve Index
    AR_FOUNDATION = "ar"         # iOS ARKit + Android ARCore
    UNIVERSAL = "universal"      # Cross-platform XR Interaction Toolkit


class InteractionType(Enum):
    """XR interaction types"""
    HAND_TRACKING = "hand_tracking"
    CONTROLLER = "controller"
    GAZE = "gaze"
    GESTURE = "gesture"
    VOICE = "voice"
    SPATIAL_TOUCH = "spatial_touch"  # Vision Pro pinch


@dataclass
class XRScript:
    """Represents a Unity XR script"""
    filename: str
    namespace: str
    class_name: str
    base_class: str
    code: str
    dependencies: List[str]
    platform: XRPlatform
    
    def get_full_code(self) -> str:
        """Get complete C# code with using statements"""
        using_statements = "\n".join(f"using {dep};" for dep in self.dependencies)
        return f"{using_statements}\n\nnamespace {self.namespace}\n{{\n{self.code}\n}}"


class XRGenerator:
    """Generates Unity XR interaction code"""
    
    def __init__(self, platform: XRPlatform = XRPlatform.UNIVERSAL):
        self.platform = platform
    
    def generate_xr_rig(self, project_name: str, interactions: List[InteractionType]) -> XRScript:
        """
        Generate XR rig with camera and interaction setup
        
        Args:
            project_name: Name of the project
            interactions: List of interaction types to support
            
        Returns:
            XRScript with XR rig setup code
        """
        
        if self.platform == XRPlatform.UNIVERSAL:
            return self._generate_universal_xr_rig(project_name, interactions)
        elif self.platform == XRPlatform.QUEST:
            return self._generate_quest_xr_rig(project_name, interactions)
        elif self.platform == XRPlatform.VISION_PRO:
            return self._generate_visionpro_xr_rig(project_name, interactions)
        elif self.platform == XRPlatform.AR_FOUNDATION:
            return self._generate_ar_rig(project_name, interactions)
        else:
            return self._generate_universal_xr_rig(project_name, interactions)
    
    def _generate_universal_xr_rig(self, project_name: str, interactions: List[InteractionType]) -> XRScript:
        """Generate universal XR rig using XR Interaction Toolkit"""
        
        has_hands = InteractionType.HAND_TRACKING in interactions
        has_controllers = InteractionType.CONTROLLER in interactions
        has_gaze = InteractionType.GAZE in interactions
        
        code = f'''    public class XRRigSetup : MonoBehaviour
    {{
        [Header("XR Origin")]
        [SerializeField] private XROrigin xrOrigin;
        [SerializeField] private Camera xrCamera;
        
        [Header("Controllers")]
        [SerializeField] private bool enableControllers = {str(has_controllers).lower()};
        [SerializeField] private ActionBasedController leftController;
        [SerializeField] private ActionBasedController rightController;
        
        [Header("Hand Tracking")]
        [SerializeField] private bool enableHandTracking = {str(has_hands).lower()};
        [SerializeField] private XRHandSkeletonDriver leftHandDriver;
        [SerializeField] private XRHandSkeletonDriver rightHandDriver;
        
        [Header("Gaze Interaction")]
        [SerializeField] private bool enableGaze = {str(has_gaze).lower()};
        [SerializeField] private GazeInteractor gazeInteractor;
        
        [Header("Locomotion")]
        [SerializeField] private ActionBasedContinuousMoveProvider moveProvider;
        [SerializeField] private ActionBasedSnapTurnProvider turnProvider;
        [SerializeField] private TeleportationProvider teleportProvider;
        
        private void Start()
        {{
            SetupXRRig();
            SetupInteractions();
            SetupLocomotion();
        }}
        
        private void SetupXRRig()
        {{
            if (xrOrigin == null)
            {{
                Debug.LogError("XROrigin not assigned!");
                return;
            }}
            
            // Ensure camera is properly configured
            if (xrCamera == null)
            {{
                xrCamera = xrOrigin.Camera;
            }}
            
            // Set tracking origin mode
            xrOrigin.RequestedTrackingOriginMode = XROrigin.TrackingOriginMode.Floor;
            
            Debug.Log("XR Rig initialized");
        }}
        
        private void SetupInteractions()
        {{
'''
        
        if has_controllers:
            code += '''            // Setup controller interactions
            if (enableControllers)
            {{
                SetupControllers();
            }}
            
'''
        
        if has_hands:
            code += '''            // Setup hand tracking
            if (enableHandTracking)
            {{
                SetupHandTracking();
            }}
            
'''
        
        if has_gaze:
            code += '''            // Setup gaze interaction
            if (enableGaze)
            {{
                SetupGazeInteraction();
            }}
            
'''
        
        code += '''        }}
        
'''
        
        if has_controllers:
            code += '''        private void SetupControllers()
        {{
            if (leftController != null)
            {{
                leftController.enableInputActions = true;
                Debug.Log("Left controller enabled");
            }}
            
            if (rightController != null)
            {{
                rightController.enableInputActions = true;
                Debug.Log("Right controller enabled");
            }}
        }}
        
'''
        
        if has_hands:
            code += '''        private void SetupHandTracking()
        {{
            if (leftHandDriver != null)
            {{
                leftHandDriver.enabled = true;
                Debug.Log("Left hand tracking enabled");
            }}
            
            if (rightHandDriver != null)
            {{
                rightHandDriver.enabled = true;
                Debug.Log("Right hand tracking enabled");
            }}
        }}
        
'''
        
        if has_gaze:
            code += '''        private void SetupGazeInteraction()
        {{
            if (gazeInteractor != null)
            {{
                gazeInteractor.enabled = true;
                Debug.Log("Gaze interaction enabled");
            }}
        }}
        
'''
        
        code += '''        private void SetupLocomotion()
        {{
            // Setup continuous movement
            if (moveProvider != null)
            {{
                moveProvider.enabled = true;
            }}
            
            // Setup snap turning
            if (turnProvider != null)
            {{
                turnProvider.enabled = true;
            }}
            
            // Setup teleportation
            if (teleportProvider != null)
            {{
                teleportProvider.enabled = true;
            }}
            
            Debug.Log("Locomotion systems initialized");
        }}
        
        public void EnableHandTracking(bool enable)
        {{
            enableHandTracking = enable;
            
            if (leftHandDriver != null)
                leftHandDriver.enabled = enable;
            
            if (rightHandDriver != null)
                rightHandDriver.enabled = enable;
        }}
        
        public void EnableControllers(bool enable)
        {{
            enableControllers = enable;
            
            if (leftController != null)
                leftController.enableInputActions = enable;
            
            if (rightController != null)
                rightController.enableInputActions = enable;
        }}
        
        public void SetLocomotionType(string type)
        {{
            switch (type.ToLower())
            {{
                case "continuous":
                    moveProvider.enabled = true;
                    teleportProvider.enabled = false;
                    break;
                    
                case "teleport":
                    moveProvider.enabled = false;
                    teleportProvider.enabled = true;
                    break;
                    
                case "both":
                    moveProvider.enabled = true;
                    teleportProvider.enabled = true;
                    break;
            }}
        }}
    }}'''
        
        return XRScript(
            filename="XRRigSetup.cs",
            namespace=f"{project_name}.XR",
            class_name="XRRigSetup",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR.Interaction.Toolkit",
                "UnityEngine.XR",
                "Unity.XR.CoreUtils"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def generate_interactable_object(self, project_name: str, object_type: str = "grabbable") -> XRScript:
        """Generate XR interactable object (grabbable, button, lever, etc.)"""
        
        if object_type == "grabbable":
            return self._generate_grabbable_object(project_name)
        elif object_type == "button":
            return self._generate_button_object(project_name)
        elif object_type == "lever":
            return self._generate_lever_object(project_name)
        else:
            return self._generate_grabbable_object(project_name)
    
    def _generate_grabbable_object(self, project_name: str) -> XRScript:
        """Generate grabbable XR object"""
        
        code = '''    [RequireComponent(typeof(XRGrabInteractable))]
    [RequireComponent(typeof(Rigidbody))]
    public class XRGrabbableObject : MonoBehaviour
    {
        [Header("Grab Settings")]
        [SerializeField] private bool useDynamicAttach = true;
        [SerializeField] private bool smoothVelocityTracking = true;
        [SerializeField] private float throwVelocityScale = 1.5f;
        [SerializeField] private float throwAngularVelocityScale = 1.0f;
        
        [Header("Physics")]
        [SerializeField] private bool useGravity = true;
        [SerializeField] private float mass = 1f;
        
        [Header("Visual Feedback")]
        [SerializeField] private Material highlightMaterial;
        [SerializeField] private bool scaleOnGrab = false;
        [SerializeField] private float grabScale = 1.1f;
        
        [Header("Audio")]
        [SerializeField] private AudioClip grabSound;
        [SerializeField] private AudioClip releaseSound;
        
        private XRGrabInteractable grabInteractable;
        private Rigidbody rb;
        private MeshRenderer meshRenderer;
        private Material originalMaterial;
        private Vector3 originalScale;
        private AudioSource audioSource;
        
        private void Awake()
        {
            grabInteractable = GetComponent<XRGrabInteractable>();
            rb = GetComponent<Rigidbody>();
            meshRenderer = GetComponent<MeshRenderer>();
            audioSource = GetComponent<AudioSource>();
            
            if (audioSource == null)
            {
                audioSource = gameObject.AddComponent<AudioSource>();
                audioSource.playOnAwake = false;
            }
            
            // Store original values
            if (meshRenderer != null)
            {
                originalMaterial = meshRenderer.material;
            }
            originalScale = transform.localScale;
            
            // Configure rigidbody
            rb.useGravity = useGravity;
            rb.mass = mass;
            
            // Configure grab interactable
            grabInteractable.useDynamicAttach = useDynamicAttach;
            grabInteractable.throwOnDetach = true;
            grabInteractable.throwSmoothingDuration = 0.25f;
            grabInteractable.throwVelocityScale = throwVelocityScale;
            grabInteractable.throwAngularVelocityScale = throwAngularVelocityScale;
            
            // Subscribe to events
            grabInteractable.selectEntered.AddListener(OnGrabbed);
            grabInteractable.selectExited.AddListener(OnReleased);
            grabInteractable.hoverEntered.AddListener(OnHoverEnter);
            grabInteractable.hoverExited.AddListener(OnHoverExit);
        }
        
        private void OnDestroy()
        {
            if (grabInteractable != null)
            {
                grabInteractable.selectEntered.RemoveListener(OnGrabbed);
                grabInteractable.selectExited.RemoveListener(OnReleased);
                grabInteractable.hoverEntered.RemoveListener(OnHoverEnter);
                grabInteractable.hoverExited.RemoveListener(OnHoverExit);
            }
        }
        
        private void OnGrabbed(SelectEnterEventArgs args)
        {
            Debug.Log($"{gameObject.name} grabbed by {args.interactorObject.transform.name}");
            
            // Play grab sound
            if (grabSound != null && audioSource != null)
            {
                audioSource.PlayOneShot(grabSound);
            }
            
            // Scale up slightly
            if (scaleOnGrab)
            {
                transform.localScale = originalScale * grabScale;
            }
            
            // Haptic feedback
            SendHapticFeedback(args.interactorObject, 0.3f, 0.1f);
        }
        
        private void OnReleased(SelectExitEventArgs args)
        {
            Debug.Log($"{gameObject.name} released");
            
            // Play release sound
            if (releaseSound != null && audioSource != null)
            {
                audioSource.PlayOneShot(releaseSound);
            }
            
            // Restore original scale
            if (scaleOnGrab)
            {
                transform.localScale = originalScale;
            }
            
            // Remove highlight
            if (meshRenderer != null && originalMaterial != null)
            {
                meshRenderer.material = originalMaterial;
            }
            
            // Haptic feedback
            SendHapticFeedback(args.interactorObject, 0.2f, 0.05f);
        }
        
        private void OnHoverEnter(HoverEnterEventArgs args)
        {
            Debug.Log($"{gameObject.name} hover started");
            
            // Apply highlight material
            if (highlightMaterial != null && meshRenderer != null)
            {
                meshRenderer.material = highlightMaterial;
            }
            
            // Subtle haptic feedback
            SendHapticFeedback(args.interactorObject, 0.1f, 0.05f);
        }
        
        private void OnHoverExit(HoverExitEventArgs args)
        {
            // Remove highlight if not grabbed
            if (!grabInteractable.isSelected && meshRenderer != null && originalMaterial != null)
            {
                meshRenderer.material = originalMaterial;
            }
        }
        
        private void SendHapticFeedback(IXRInteractor interactor, float amplitude, float duration)
        {
            if (interactor is XRBaseControllerInteractor controllerInteractor)
            {
                var controller = controllerInteractor.xrController;
                if (controller != null)
                {
                    controller.SendHapticImpulse(amplitude, duration);
                }
            }
        }
        
        // Public API
        public void SetGrabbable(bool grabbable)
        {
            grabInteractable.enabled = grabbable;
        }
        
        public bool IsGrabbed()
        {
            return grabInteractable.isSelected;
        }
        
        public void ForceRelease()
        {
            if (grabInteractable.isSelected)
            {
                grabInteractable.interactionManager.SelectExit(
                    grabInteractable.firstInteractorSelecting,
                    grabInteractable
                );
            }
        }
    }'''
        
        return XRScript(
            filename="XRGrabbableObject.cs",
            namespace=f"{project_name}.XR",
            class_name="XRGrabbableObject",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR.Interaction.Toolkit"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def _generate_button_object(self, project_name: str) -> XRScript:
        """Generate XR button that can be pressed"""
        
        code = '''    [RequireComponent(typeof(XRSimpleInteractable))]
    public class XRButton : MonoBehaviour
    {
        [Header("Button Settings")]
        [SerializeField] private float pressDepth = 0.01f;
        [SerializeField] private float pressSpeed = 10f;
        [SerializeField] private bool requirePress = true;  // vs touch
        
        [Header("Visual Feedback")]
        [SerializeField] private Material pressedMaterial;
        [SerializeField] private Color pressedColor = Color.green;
        
        [Header("Audio")]
        [SerializeField] private AudioClip pressSound;
        [SerializeField] private AudioClip releaseSound;
        
        [Header("Events")]
        public UnityEvent onPressed;
        public UnityEvent onReleased;
        
        private XRSimpleInteractable interactable;
        private MeshRenderer meshRenderer;
        private Material originalMaterial;
        private Vector3 originalPosition;
        private Vector3 pressedPosition;
        private bool isPressed = false;
        private AudioSource audioSource;
        
        private void Awake()
        {
            interactable = GetComponent<XRSimpleInteractable>();
            meshRenderer = GetComponent<MeshRenderer>();
            audioSource = GetComponent<AudioSource>();
            
            if (audioSource == null)
            {
                audioSource = gameObject.AddComponent<AudioSource>();
            }
            
            originalPosition = transform.localPosition;
            pressedPosition = originalPosition - transform.forward * pressDepth;
            
            if (meshRenderer != null)
            {
                originalMaterial = meshRenderer.material;
            }
            
            // Subscribe to interaction events
            if (requirePress)
            {
                interactable.selectEntered.AddListener(OnPressed);
                interactable.selectExited.AddListener(OnReleased);
            }
            else
            {
                interactable.hoverEntered.AddListener(OnTouched);
                interactable.hoverExited.AddListener(OnUntouched);
            }
        }
        
        private void Update()
        {
            // Animate button position
            Vector3 targetPos = isPressed ? pressedPosition : originalPosition;
            transform.localPosition = Vector3.Lerp(
                transform.localPosition,
                targetPos,
                pressSpeed * Time.deltaTime
            );
        }
        
        private void OnPressed(SelectEnterEventArgs args)
        {
            Press();
        }
        
        private void OnReleased(SelectExitEventArgs args)
        {
            Release();
        }
        
        private void OnTouched(HoverEnterEventArgs args)
        {
            Press();
        }
        
        private void OnUntouched(HoverExitEventArgs args)
        {
            Release();
        }
        
        public void Press()
        {
            if (isPressed) return;
            
            isPressed = true;
            
            // Visual feedback
            if (pressedMaterial != null && meshRenderer != null)
            {
                meshRenderer.material = pressedMaterial;
            }
            else if (meshRenderer != null)
            {
                meshRenderer.material.color = pressedColor;
            }
            
            // Audio feedback
            if (pressSound != null && audioSource != null)
            {
                audioSource.PlayOneShot(pressSound);
            }
            
            // Invoke event
            onPressed?.Invoke();
            
            Debug.Log($"Button {gameObject.name} pressed");
        }
        
        public void Release()
        {
            if (!isPressed) return;
            
            isPressed = false;
            
            // Restore visual
            if (originalMaterial != null && meshRenderer != null)
            {
                meshRenderer.material = originalMaterial;
            }
            
            // Audio feedback
            if (releaseSound != null && audioSource != null)
            {
                audioSource.PlayOneShot(releaseSound);
            }
            
            // Invoke event
            onReleased?.Invoke();
            
            Debug.Log($"Button {gameObject.name} released");
        }
    }'''
        
        return XRScript(
            filename="XRButton.cs",
            namespace=f"{project_name}.XR",
            class_name="XRButton",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR.Interaction.Toolkit",
                "UnityEngine.Events"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def generate_hand_interaction(self, project_name: str) -> XRScript:
        """Generate hand tracking interaction system"""
        
        code = '''    public class HandInteractionManager : MonoBehaviour
    {
        [Header("Hand References")]
        [SerializeField] private XRHand leftHand;
        [SerializeField] private XRHand rightHand;
        
        [Header("Gesture Recognition")]
        [SerializeField] private bool enableGestures = true;
        [SerializeField] private float gestureThreshold = 0.8f;
        
        [Header("Pinch Settings")]
        [SerializeField] private float pinchThreshold = 0.7f;
        [SerializeField] private bool enablePinchInteraction = true;
        
        private bool leftPinching = false;
        private bool rightPinching = false;
        
        private void Update()
        {
            if (leftHand != null)
            {
                UpdateHandGestures(leftHand, ref leftPinching, "Left");
            }
            
            if (rightHand != null)
            {
                UpdateHandGestures(rightHand, ref rightPinching, "Right");
            }
        }
        
        private void UpdateHandGestures(XRHand hand, ref bool wasPinching, string handName)
        {
            if (!enableGestures) return;
            
            // Check for pinch gesture
            if (enablePinchInteraction)
            {
                bool isPinching = IsPinching(hand);
                
                if (isPinching && !wasPinching)
                {
                    OnPinchStart(hand, handName);
                }
                else if (!isPinching && wasPinching)
                {
                    OnPinchEnd(hand, handName);
                }
                
                wasPinching = isPinching;
            }
        }
        
        private bool IsPinching(XRHand hand)
        {
            // Check distance between thumb tip and index tip
            if (hand.GetJoint(XRHandJointID.ThumbTip).TryGetPose(out Pose thumbPose) &&
                hand.GetJoint(XRHandJointID.IndexTip).TryGetPose(out Pose indexPose))
            {
                float distance = Vector3.Distance(thumbPose.position, indexPose.position);
                return distance < pinchThreshold * 0.05f;  // ~5cm when pinched
            }
            
            return false;
        }
        
        private void OnPinchStart(XRHand hand, string handName)
        {
            Debug.Log($"{handName} hand pinch started");
            
            // Raycast from pinch point
            if (hand.GetJoint(XRHandJointID.IndexTip).TryGetPose(out Pose pose))
            {
                RaycastHit hit;
                if (Physics.Raycast(pose.position, pose.forward, out hit, 10f))
                {
                    var interactable = hit.collider.GetComponent<IXRInteractable>();
                    if (interactable != null)
                    {
                        Debug.Log($"Pinch interacting with {hit.collider.name}");
                    }
                }
            }
        }
        
        private void OnPinchEnd(XRHand hand, string handName)
        {
            Debug.Log($"{handName} hand pinch ended");
        }
        
        // Public API
        public bool IsLeftPinching() => leftPinching;
        public bool IsRightPinching() => rightPinching;
        
        public Vector3 GetLeftHandPosition()
        {
            if (leftHand != null && leftHand.GetJoint(XRHandJointID.Wrist).TryGetPose(out Pose pose))
            {
                return pose.position;
            }
            return Vector3.zero;
        }
        
        public Vector3 GetRightHandPosition()
        {
            if (rightHand != null && rightHand.GetJoint(XRHandJointID.Wrist).TryGetPose(out Pose pose))
            {
                return pose.position;
            }
            return Vector3.zero;
        }
    }'''
        
        return XRScript(
            filename="HandInteractionManager.cs",
            namespace=f"{project_name}.XR",
            class_name="HandInteractionManager",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR.Hands",
                "UnityEngine.XR.Interaction.Toolkit"
            ],
            platform=XRPlatform.UNIVERSAL
        )
    
    def generate_ar_plane_detection(self, project_name: str) -> XRScript:
        """Generate AR plane detection system"""
        
        code = '''    [RequireComponent(typeof(ARPlaneManager))]
    [RequireComponent(typeof(ARRaycastManager))]
    public class ARPlaneDetection : MonoBehaviour
    {
        [Header("Plane Detection")]
        [SerializeField] private ARPlaneManager planeManager;
        [SerializeField] private ARRaycastManager raycastManager;
        
        [Header("Plane Visualization")]
        [SerializeField] private Material planeMaterial;
        [SerializeField] private bool showPlanes = true;
        
        [Header("Object Placement")]
        [SerializeField] private GameObject placementPrefab;
        [SerializeField] private bool allowMultiplePlacements = true;
        
        private List<ARRaycastHit> raycastHits = new List<ARRaycastHit>();
        private List<GameObject> placedObjects = new List<GameObject>();
        
        private void Awake()
        {
            if (planeManager == null)
                planeManager = GetComponent<ARPlaneManager>();
            
            if (raycastManager == null)
                raycastManager = GetComponent<ARRaycastManager>();
        }
        
        private void OnEnable()
        {
            planeManager.planesChanged += OnPlanesChanged;
        }
        
        private void OnDisable()
        {
            planeManager.planesChanged -= OnPlanesChanged;
        }
        
        private void Update()
        {
            // Handle touch input for object placement
            if (Input.touchCount > 0)
            {
                Touch touch = Input.GetTouch(0);
                
                if (touch.phase == TouchPhase.Began)
                {
                    TryPlaceObject(touch.position);
                }
            }
        }
        
        private void OnPlanesChanged(ARPlanesChangedEventArgs args)
        {
            // New planes detected
            foreach (var plane in args.added)
            {
                Debug.Log($"New plane detected: {plane.trackableId}");
                SetupPlaneVisualization(plane);
            }
            
            // Planes updated
            foreach (var plane in args.updated)
            {
                // Plane boundary updated
            }
            
            // Planes removed
            foreach (var plane in args.removed)
            {
                Debug.Log($"Plane removed: {plane.trackableId}");
            }
        }
        
        private void SetupPlaneVisualization(ARPlane plane)
        {
            var meshRenderer = plane.GetComponent<MeshRenderer>();
            if (meshRenderer != null && planeMaterial != null)
            {
                meshRenderer.material = planeMaterial;
            }
            
            meshRenderer.enabled = showPlanes;
        }
        
        private void TryPlaceObject(Vector2 screenPosition)
        {
            if (placementPrefab == null)
            {
                Debug.LogWarning("No placement prefab assigned");
                return;
            }
            
            // Raycast against detected planes
            if (raycastManager.Raycast(screenPosition, raycastHits, TrackableType.PlaneWithinPolygon))
            {
                // Get hit pose
                Pose hitPose = raycastHits[0].pose;
                
                // Clear previous objects if not allowing multiple
                if (!allowMultiplePlacements)
                {
                    ClearPlacedObjects();
                }
                
                // Instantiate object at hit position
                GameObject placedObject = Instantiate(placementPrefab, hitPose.position, hitPose.rotation);
                placedObjects.Add(placedObject);
                
                Debug.Log($"Placed object at {hitPose.position}");
            }
        }
        
        public void ClearPlacedObjects()
        {
            foreach (var obj in placedObjects)
            {
                if (obj != null)
                {
                    Destroy(obj);
                }
            }
            placedObjects.Clear();
        }
        
        public void SetPlaneVisualization(bool visible)
        {
            showPlanes = visible;
            
            foreach (var plane in planeManager.trackables)
            {
                var meshRenderer = plane.GetComponent<MeshRenderer>();
                if (meshRenderer != null)
                {
                    meshRenderer.enabled = visible;
                }
            }
        }
        
        public int GetDetectedPlaneCount()
        {
            return planeManager.trackables.count;
        }
    }'''
        
        return XRScript(
            filename="ARPlaneDetection.cs",
            namespace=f"{project_name}.AR",
            class_name="ARPlaneDetection",
            base_class="MonoBehaviour",
            code=code,
            dependencies=[
                "UnityEngine",
                "UnityEngine.XR.ARFoundation",
                "UnityEngine.XR.ARSubsystems",
                "System.Collections.Generic"
            ],
            platform=XRPlatform.AR_FOUNDATION
        )
