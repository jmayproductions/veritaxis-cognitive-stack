#if XR_INTERACTION_TOOLKIT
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
