#if XR_INTERACTION_TOOLKIT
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
