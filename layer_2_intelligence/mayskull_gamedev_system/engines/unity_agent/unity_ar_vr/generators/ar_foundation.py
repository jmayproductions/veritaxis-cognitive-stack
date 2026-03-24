"""
AR Foundation Generator
Creates AR Foundation systems for plane detection, image tracking, and object placement
"""

class ARFoundationGenerator:
    """Generates AR Foundation systems"""
    
    def __init__(self):
        self.systems = {
            "ARPlaneDetector": self.generate_ar_plane_detector,
            "ARImageTracker": self.generate_ar_image_tracker,
            "ARObjectPlacer": self.generate_ar_object_placer
        }
    
    def generate_all(self):
        """Generate all AR Foundation systems"""
        return {name: generator() for name, generator in self.systems.items()}
    
    def generate_ar_plane_detector(self):
        """Generate AR plane detection system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using System.Collections.Generic;

namespace ARVRSystems.ARFoundation
{
    /// <summary>
    /// AR plane detection and visualization system
    /// Detects horizontal and vertical planes with boundary visualization
    /// Compatible with ARCore and ARKit
    /// 
    /// Usage:
    /// - Attach to AR Session Origin
    /// - Configure plane detection settings
    /// - Subscribe to plane events
    /// 
    /// Example:
    /// planeDetector.OnPlaneAdded += HandleNewPlane;
    /// planeDetector.SetPlaneDetectionMode(PlaneDetectionMode.Horizontal);
    /// List<ARPlane> planes = planeDetector.GetAllPlanes();
    /// </summary>
    [RequireComponent(typeof(ARPlaneManager))]
    public class ARPlaneDetector : MonoBehaviour
    {
        [Header("Detection Settings")]
        [SerializeField] private PlaneDetectionMode detectionMode = PlaneDetectionMode.Horizontal;
        [SerializeField] private bool visualizePlanes = true;
        [SerializeField] private Material planeMaterial;
        
        [Header("Filtering")]
        [SerializeField] private float minimumPlaneSize = 0.1f;
        [SerializeField] private bool mergeAdjacentPlanes = true;
        [SerializeField] private float mergeTolerance = 0.1f;
        
        [Header("Visualization")]
        [SerializeField] private GameObject planePrefab;
        [SerializeField] private bool showBoundaries = true;
        [SerializeField] private LineRenderer boundaryLineRenderer;
        
        private ARPlaneManager planeManager;
        private Dictionary<TrackableId, ARPlane> trackedPlanes = new Dictionary<TrackableId, ARPlane>();
        
        // Events
        public System.Action<ARPlane> OnPlaneAdded;
        public System.Action<ARPlane> OnPlaneUpdated;
        public System.Action<ARPlane> OnPlaneRemoved;
        
        private void Awake()
        {
            planeManager = GetComponent<ARPlaneManager>();
            InitializePlaneManager();
        }
        
        private void OnEnable()
        {
            planeManager.planesChanged += OnPlanesChanged;
        }
        
        private void OnDisable()
        {
            planeManager.planesChanged -= OnPlanesChanged;
        }
        
        private void InitializePlaneManager()
        {
            planeManager.detectionMode = detectionMode;
            
            if (planePrefab != null)
            {
                planeManager.planePrefab = planePrefab;
            }
            
            Debug.Log($"AR Plane Detector initialized with mode: {detectionMode}");
        }
        
        private void OnPlanesChanged(ARPlanesChangedEventArgs args)
        {
            // Handle added planes
            foreach (ARPlane plane in args.added)
            {
                if (plane.size.x * plane.size.y >= minimumPlaneSize)
                {
                    trackedPlanes[plane.trackableId] = plane;
                    SetupPlaneVisualization(plane);
                    OnPlaneAdded?.Invoke(plane);
                }
            }
            
            // Handle updated planes
            foreach (ARPlane plane in args.updated)
            {
                if (trackedPlanes.ContainsKey(plane.trackableId))
                {
                    UpdatePlaneVisualization(plane);
                    OnPlaneUpdated?.Invoke(plane);
                }
            }
            
            // Handle removed planes
            foreach (ARPlane plane in args.removed)
            {
                if (trackedPlanes.ContainsKey(plane.trackableId))
                {
                    trackedPlanes.Remove(plane.trackableId);
                    OnPlaneRemoved?.Invoke(plane);
                }
            }
        }
        
        private void SetupPlaneVisualization(ARPlane plane)
        {
            if (!visualizePlanes)
                return;
            
            // Apply material if specified
            if (planeMaterial != null)
            {
                MeshRenderer renderer = plane.GetComponent<MeshRenderer>();
                if (renderer != null)
                {
                    renderer.material = planeMaterial;
                }
            }
            
            // Setup boundary visualization
            if (showBoundaries)
            {
                UpdatePlaneBoundary(plane);
            }
        }
        
        private void UpdatePlaneVisualization(ARPlane plane)
        {
            if (showBoundaries)
            {
                UpdatePlaneBoundary(plane);
            }
        }
        
        private void UpdatePlaneBoundary(ARPlane plane)
        {
            if (plane.boundary == null || plane.boundary.Count == 0)
                return;
            
            LineRenderer lineRenderer = plane.GetComponent<LineRenderer>();
            if (lineRenderer == null && boundaryLineRenderer != null)
            {
                lineRenderer = plane.gameObject.AddComponent<LineRenderer>();
                lineRenderer.material = boundaryLineRenderer.material;
                lineRenderer.startWidth = boundaryLineRenderer.startWidth;
                lineRenderer.endWidth = boundaryLineRenderer.endWidth;
            }
            
            if (lineRenderer != null)
            {
                lineRenderer.positionCount = plane.boundary.Count + 1;
                for (int i = 0; i < plane.boundary.Count; i++)
                {
                    Vector3 worldPos = plane.transform.TransformPoint(plane.boundary[i]);
                    lineRenderer.SetPosition(i, worldPos);
                }
                // Close the loop
                lineRenderer.SetPosition(plane.boundary.Count, 
                    plane.transform.TransformPoint(plane.boundary[0]));
            }
        }
        
        /// <summary>
        /// Set plane detection mode (horizontal, vertical, or both)
        /// </summary>
        public void SetPlaneDetectionMode(PlaneDetectionMode mode)
        {
            detectionMode = mode;
            planeManager.detectionMode = mode;
        }
        
        /// <summary>
        /// Get all currently tracked planes
        /// </summary>
        public List<ARPlane> GetAllPlanes()
        {
            return new List<ARPlane>(trackedPlanes.Values);
        }
        
        /// <summary>
        /// Get planes of specific alignment (horizontal or vertical)
        /// </summary>
        public List<ARPlane> GetPlanesByAlignment(PlaneAlignment alignment)
        {
            List<ARPlane> result = new List<ARPlane>();
            foreach (ARPlane plane in trackedPlanes.Values)
            {
                if (plane.alignment == alignment)
                {
                    result.Add(plane);
                }
            }
            return result;
        }
        
        /// <summary>
        /// Find the largest detected plane
        /// </summary>
        public ARPlane GetLargestPlane()
        {
            ARPlane largest = null;
            float maxArea = 0f;
            
            foreach (ARPlane plane in trackedPlanes.Values)
            {
                float area = plane.size.x * plane.size.y;
                if (area > maxArea)
                {
                    maxArea = area;
                    largest = plane;
                }
            }
            
            return largest;
        }
        
        /// <summary>
        /// Find closest plane to a world position
        /// </summary>
        public ARPlane GetClosestPlane(Vector3 position)
        {
            ARPlane closest = null;
            float minDistance = float.MaxValue;
            
            foreach (ARPlane plane in trackedPlanes.Values)
            {
                float distance = Vector3.Distance(position, plane.center);
                if (distance < minDistance)
                {
                    minDistance = distance;
                    closest = plane;
                }
            }
            
            return closest;
        }
        
        /// <summary>
        /// Enable or disable plane visualization
        /// </summary>
        public void SetVisualizationEnabled(bool enabled)
        {
            visualizePlanes = enabled;
            
            foreach (ARPlane plane in trackedPlanes.Values)
            {
                MeshRenderer renderer = plane.GetComponent<MeshRenderer>();
                if (renderer != null)
                {
                    renderer.enabled = enabled;
                }
                
                LineRenderer lineRenderer = plane.GetComponent<LineRenderer>();
                if (lineRenderer != null)
                {
                    lineRenderer.enabled = enabled && showBoundaries;
                }
            }
        }
        
        /// <summary>
        /// Clear all tracked planes
        /// </summary>
        public void ClearAllPlanes()
        {
            foreach (ARPlane plane in trackedPlanes.Values)
            {
                if (plane != null)
                {
                    Destroy(plane.gameObject);
                }
            }
            trackedPlanes.Clear();
        }
        
        /// <summary>
        /// Get total number of tracked planes
        /// </summary>
        public int GetPlaneCount() => trackedPlanes.Count;
    }
}
#endif
"""
    
    def generate_ar_image_tracker(self):
        """Generate AR image tracking system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using System.Collections.Generic;

namespace ARVRSystems.ARFoundation
{
    /// <summary>
    /// AR image tracking and anchoring system
    /// Tracks reference images and triggers events when detected
    /// Supports image tracking libraries for ARCore and ARKit
    /// 
    /// Usage:
    /// - Attach to AR Session Origin
    /// - Configure reference image library
    /// - Subscribe to tracking events
    /// 
    /// Example:
    /// imageTracker.OnImageDetected += HandleImageDetected;
    /// imageTracker.OnImageLost += HandleImageLost;
    /// ARTrackedImage image = imageTracker.GetTrackedImage("MyMarker");
    /// </summary>
    [RequireComponent(typeof(ARTrackedImageManager))]
    public class ARImageTracker : MonoBehaviour
    {
        [Header("Image Library")]
        [SerializeField] private XRReferenceImageLibrary referenceLibrary;
        [SerializeField] private int maxNumberOfMovingImages = 1;
        
        [Header("Tracking Settings")]
        [SerializeField] private bool trackMultipleImages = true;
        [SerializeField] private float minimumConfidence = 0.5f;
        
        [Header("Visualization")]
        [SerializeField] private GameObject trackedImagePrefab;
        [SerializeField] private bool showTrackingFrame = true;
        [SerializeField] private Material trackingFrameMaterial;
        
        [Header("Content Anchoring")]
        [SerializeField] private bool anchorContentToImages = true;
        [SerializeField] private Dictionary<string, GameObject> imageContentMap = new Dictionary<string, GameObject>();
        
        private ARTrackedImageManager imageManager;
        private Dictionary<TrackableId, ARTrackedImage> trackedImages = new Dictionary<TrackableId, ARTrackedImage>();
        private Dictionary<string, ARTrackedImage> imagesByName = new Dictionary<string, ARTrackedImage>();
        
        // Events
        public System.Action<ARTrackedImage> OnImageDetected;
        public System.Action<ARTrackedImage> OnImageUpdated;
        public System.Action<ARTrackedImage> OnImageLost;
        
        private void Awake()
        {
            imageManager = GetComponent<ARTrackedImageManager>();
            InitializeImageManager();
        }
        
        private void OnEnable()
        {
            imageManager.trackedImagesChanged += OnTrackedImagesChanged;
        }
        
        private void OnDisable()
        {
            imageManager.trackedImagesChanged -= OnTrackedImagesChanged;
        }
        
        private void InitializeImageManager()
        {
            if (referenceLibrary != null)
            {
                imageManager.referenceLibrary = referenceLibrary;
                imageManager.maxNumberOfMovingImages = maxNumberOfMovingImages;
            }
            
            if (trackedImagePrefab != null)
            {
                imageManager.trackedImagePrefab = trackedImagePrefab;
            }
            
            Debug.Log($"AR Image Tracker initialized with {referenceLibrary?.count ?? 0} reference images");
        }
        
        private void OnTrackedImagesChanged(ARTrackedImagesChangedEventArgs args)
        {
            // Handle newly detected images
            foreach (ARTrackedImage image in args.added)
            {
                HandleImageAdded(image);
            }
            
            // Handle updated images
            foreach (ARTrackedImage image in args.updated)
            {
                HandleImageUpdated(image);
            }
            
            // Handle lost images
            foreach (ARTrackedImage image in args.removed)
            {
                HandleImageRemoved(image);
            }
        }
        
        private void HandleImageAdded(ARTrackedImage image)
        {
            if (image.trackingState == TrackingState.Tracking)
            {
                trackedImages[image.trackableId] = image;
                imagesByName[image.referenceImage.name] = image;
                
                SetupImageVisualization(image);
                AnchorContentToImage(image);
                
                OnImageDetected?.Invoke(image);
                Debug.Log($"Image detected: {image.referenceImage.name}");
            }
        }
        
        private void HandleImageUpdated(ARTrackedImage image)
        {
            if (image.trackingState == TrackingState.Tracking)
            {
                trackedImages[image.trackableId] = image;
                imagesByName[image.referenceImage.name] = image;
                UpdateImageVisualization(image);
                OnImageUpdated?.Invoke(image);
            }
            else if (image.trackingState == TrackingState.Limited || 
                     image.trackingState == TrackingState.None)
            {
                // Image tracking lost
                if (trackedImages.ContainsKey(image.trackableId))
                {
                    HandleImageRemoved(image);
                }
            }
        }
        
        private void HandleImageRemoved(ARTrackedImage image)
        {
            if (trackedImages.ContainsKey(image.trackableId))
            {
                trackedImages.Remove(image.trackableId);
                imagesByName.Remove(image.referenceImage.name);
                OnImageLost?.Invoke(image);
                Debug.Log($"Image lost: {image.referenceImage.name}");
            }
        }
        
        private void SetupImageVisualization(ARTrackedImage image)
        {
            if (!showTrackingFrame)
                return;
            
            // Create tracking frame visualization
            GameObject frame = GameObject.CreatePrimitive(PrimitiveType.Quad);
            frame.transform.SetParent(image.transform);
            frame.transform.localPosition = Vector3.zero;
            frame.transform.localRotation = Quaternion.identity;
            frame.transform.localScale = new Vector3(
                image.referenceImage.size.x,
                image.referenceImage.size.y,
                1f
            );
            
            if (trackingFrameMaterial != null)
            {
                frame.GetComponent<MeshRenderer>().material = trackingFrameMaterial;
            }
            
            // Disable collider
            Destroy(frame.GetComponent<Collider>());
        }
        
        private void UpdateImageVisualization(ARTrackedImage image)
        {
            // Update visualization if needed
            // Scale, position, or effects based on tracking quality
        }
        
        private void AnchorContentToImage(ARTrackedImage image)
        {
            if (!anchorContentToImages)
                return;
            
            string imageName = image.referenceImage.name;
            if (imageContentMap.ContainsKey(imageName))
            {
                GameObject content = imageContentMap[imageName];
                if (content != null)
                {
                    // Instantiate or move content to image position
                    GameObject instance = Instantiate(content, image.transform);
                    instance.transform.localPosition = Vector3.zero;
                    instance.transform.localRotation = Quaternion.identity;
                }
            }
        }
        
        /// <summary>
        /// Get tracked image by reference image name
        /// </summary>
        public ARTrackedImage GetTrackedImage(string imageName)
        {
            return imagesByName.ContainsKey(imageName) ? imagesByName[imageName] : null;
        }
        
        /// <summary>
        /// Get all currently tracked images
        /// </summary>
        public List<ARTrackedImage> GetAllTrackedImages()
        {
            return new List<ARTrackedImage>(trackedImages.Values);
        }
        
        /// <summary>
        /// Check if specific image is currently tracked
        /// </summary>
        public bool IsImageTracked(string imageName)
        {
            return imagesByName.ContainsKey(imageName) && 
                   imagesByName[imageName].trackingState == TrackingState.Tracking;
        }
        
        /// <summary>
        /// Register content to be anchored to specific image
        /// </summary>
        public void RegisterImageContent(string imageName, GameObject content)
        {
            imageContentMap[imageName] = content;
        }
        
        /// <summary>
        /// Unregister content for specific image
        /// </summary>
        public void UnregisterImageContent(string imageName)
        {
            imageContentMap.Remove(imageName);
        }
        
        /// <summary>
        /// Get tracking quality for specific image
        /// </summary>
        public TrackingState GetImageTrackingState(string imageName)
        {
            if (imagesByName.ContainsKey(imageName))
            {
                return imagesByName[imageName].trackingState;
            }
            return TrackingState.None;
        }
        
        /// <summary>
        /// Set maximum number of simultaneously tracked moving images
        /// </summary>
        public void SetMaxMovingImages(int max)
        {
            maxNumberOfMovingImages = max;
            imageManager.maxNumberOfMovingImages = max;
        }
        
        /// <summary>
        /// Get total number of tracked images
        /// </summary>
        public int GetTrackedImageCount() => trackedImages.Count;
        
        /// <summary>
        /// Clear all tracked images
        /// </summary>
        public void ClearTrackedImages()
        {
            trackedImages.Clear();
            imagesByName.Clear();
        }
    }
}
#endif
"""
    
    def generate_ar_object_placer(self):
        """Generate AR object placement system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using UnityEngine.EventSystems;
using System.Collections.Generic;

namespace ARVRSystems.ARFoundation
{
    /// <summary>
    /// AR object placement system with surface detection
    /// Places objects in AR world using raycasting and plane detection
    /// Supports touch input and controller-based placement
    /// 
    /// Usage:
    /// - Attach to AR Session Origin
    /// - Configure placement settings
    /// - Call PlaceObject() or use touch placement
    /// 
    /// Example:
    /// objectPlacer.SetPlacementPrefab(myPrefab);
    /// objectPlacer.OnObjectPlaced += HandleObjectPlaced;
    /// objectPlacer.PlaceObject(screenPosition);
    /// </summary>
    [RequireComponent(typeof(ARRaycastManager))]
    public class ARObjectPlacer : MonoBehaviour
    {
        [Header("Placement Settings")]
        [SerializeField] private GameObject placementPrefab;
        [SerializeField] private bool placementEnabled = true;
        [SerializeField] private LayerMask placementLayerMask = ~0;
        
        [Header("Touch Input")]
        [SerializeField] private bool enableTouchPlacement = true;
        [SerializeField] private bool requireDoubleTap = false;
        [SerializeField] private float doubleTapTime = 0.3f;
        
        [Header("Placement Constraints")]
        [SerializeField] private bool snapToSurface = true;
        [SerializeField] private float placementHeight = 0f;
        [SerializeField] private bool alignToSurfaceNormal = true;
        [SerializeField] private TrackableType allowedTrackables = TrackableType.PlaneWithinPolygon;
        
        [Header("Preview")]
        [SerializeField] private bool showPlacementPreview = true;
        [SerializeField] private GameObject previewPrefab;
        [SerializeField] private Color validPlacementColor = Color.green;
        [SerializeField] private Color invalidPlacementColor = Color.red;
        
        [Header("Placement Validation")]
        [SerializeField] private bool validatePlacement = true;
        [SerializeField] private float minPlaneSize = 0.1f;
        [SerializeField] private float maxPlacementDistance = 10f;
        
        private ARRaycastManager raycastManager;
        private List<ARRaycastHit> raycastHits = new List<ARRaycastHit>();
        private GameObject placementPreview;
        private List<GameObject> placedObjects = new List<GameObject>();
        
        // Touch tracking
        private float lastTapTime = 0f;
        private int tapCount = 0;
        
        // Events
        public System.Action<GameObject, Pose> OnObjectPlaced;
        public System.Action<GameObject> OnObjectRemoved;
        public System.Action<Pose, bool> OnPlacementValidated;
        
        private void Awake()
        {
            raycastManager = GetComponent<ARRaycastManager>();
            InitializePlacer();
        }
        
        private void InitializePlacer()
        {
            if (showPlacementPreview && previewPrefab != null)
            {
                placementPreview = Instantiate(previewPrefab);
                placementPreview.SetActive(false);
            }
            
            Debug.Log("AR Object Placer initialized");
        }
        
        private void Update()
        {
            if (!placementEnabled)
                return;
            
            if (enableTouchPlacement)
            {
                HandleTouchInput();
            }
            
            UpdatePlacementPreview();
        }
        
        private void HandleTouchInput()
        {
            if (Input.touchCount == 0)
                return;
            
            Touch touch = Input.GetTouch(0);
            
            // Ignore touches on UI
            if (EventSystem.current != null && 
                EventSystem.current.IsPointerOverGameObject(touch.fingerId))
            {
                return;
            }
            
            if (touch.phase == TouchPhase.Began)
            {
                if (requireDoubleTap)
                {
                    float timeSinceLastTap = Time.time - lastTapTime;
                    if (timeSinceLastTap < doubleTapTime)
                    {
                        tapCount++;
                        if (tapCount >= 2)
                        {
                            PlaceObject(touch.position);
                            tapCount = 0;
                        }
                    }
                    else
                    {
                        tapCount = 1;
                    }
                    lastTapTime = Time.time;
                }
                else
                {
                    PlaceObject(touch.position);
                }
            }
        }
        
        private void UpdatePlacementPreview()
        {
            if (!showPlacementPreview || placementPreview == null)
                return;
            
            Vector2 screenCenter = new Vector2(Screen.width / 2, Screen.height / 2);
            Pose? placementPose = GetPlacementPose(screenCenter);
            
            if (placementPose.HasValue)
            {
                placementPreview.SetActive(true);
                placementPreview.transform.SetPositionAndRotation(
                    placementPose.Value.position,
                    placementPose.Value.rotation
                );
                
                // Update preview color based on validation
                bool isValid = ValidatePlacement(placementPose.Value);
                UpdatePreviewColor(isValid);
            }
            else
            {
                placementPreview.SetActive(false);
            }
        }
        
        private void UpdatePreviewColor(bool isValid)
        {
            Color targetColor = isValid ? validPlacementColor : invalidPlacementColor;
            Renderer[] renderers = placementPreview.GetComponentsInChildren<Renderer>();
            foreach (Renderer renderer in renderers)
            {
                renderer.material.color = targetColor;
            }
        }
        
        /// <summary>
        /// Place object at screen position
        /// </summary>
        public bool PlaceObject(Vector2 screenPosition)
        {
            if (!placementEnabled || placementPrefab == null)
                return false;
            
            Pose? placementPose = GetPlacementPose(screenPosition);
            if (!placementPose.HasValue)
                return false;
            
            if (validatePlacement && !ValidatePlacement(placementPose.Value))
                return false;
            
            // Instantiate object
            GameObject placedObject = Instantiate(
                placementPrefab,
                placementPose.Value.position,
                placementPose.Value.rotation
            );
            
            placedObjects.Add(placedObject);
            OnObjectPlaced?.Invoke(placedObject, placementPose.Value);
            
            Debug.Log($"Object placed at {placementPose.Value.position}");
            return true;
        }
        
        /// <summary>
        /// Get placement pose from screen position
        /// </summary>
        public Pose? GetPlacementPose(Vector2 screenPosition)
        {
            if (raycastManager.Raycast(screenPosition, raycastHits, allowedTrackables))
            {
                ARRaycastHit hit = raycastHits[0];
                Pose hitPose = hit.pose;
                
                // Apply height offset
                hitPose.position += Vector3.up * placementHeight;
                
                // Align to surface normal if enabled
                if (!alignToSurfaceNormal)
                {
                    hitPose.rotation = Quaternion.identity;
                }
                
                return hitPose;
            }
            
            return null;
        }
        
        private bool ValidatePlacement(Pose pose)
        {
            // Check distance
            float distance = Vector3.Distance(Camera.main.transform.position, pose.position);
            if (distance > maxPlacementDistance)
            {
                OnPlacementValidated?.Invoke(pose, false);
                return false;
            }
            
            // Additional validation could check plane size, stability, etc.
            OnPlacementValidated?.Invoke(pose, true);
            return true;
        }
        
        /// <summary>
        /// Remove specific placed object
        /// </summary>
        public void RemoveObject(GameObject obj)
        {
            if (placedObjects.Contains(obj))
            {
                placedObjects.Remove(obj);
                OnObjectRemoved?.Invoke(obj);
                Destroy(obj);
            }
        }
        
        /// <summary>
        /// Remove last placed object
        /// </summary>
        public void RemoveLastObject()
        {
            if (placedObjects.Count > 0)
            {
                GameObject last = placedObjects[placedObjects.Count - 1];
                RemoveObject(last);
            }
        }
        
        /// <summary>
        /// Clear all placed objects
        /// </summary>
        public void ClearAllObjects()
        {
            foreach (GameObject obj in placedObjects)
            {
                if (obj != null)
                {
                    Destroy(obj);
                }
            }
            placedObjects.Clear();
        }
        
        /// <summary>
        /// Set the prefab to be placed
        /// </summary>
        public void SetPlacementPrefab(GameObject prefab)
        {
            placementPrefab = prefab;
        }
        
        /// <summary>
        /// Enable or disable placement
        /// </summary>
        public void SetPlacementEnabled(bool enabled)
        {
            placementEnabled = enabled;
        }
        
        /// <summary>
        /// Get all placed objects
        /// </summary>
        public List<GameObject> GetPlacedObjects()
        {
            return new List<GameObject>(placedObjects);
        }
        
        /// <summary>
        /// Get total count of placed objects
        /// </summary>
        public int GetPlacedObjectCount() => placedObjects.Count;
    }
}
#endif
"""
