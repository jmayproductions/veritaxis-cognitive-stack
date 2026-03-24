#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using System.Collections.Generic;

namespace ARVRSystems.SpatialComputing
{
    /// <summary>
    /// Room-scale VR setup and boundary system
    /// Manages play area boundaries and guardian walls
    /// Compatible with SteamVR, Oculus, and OpenXR
    /// 
    /// Usage:
    /// - Detect play area size
    /// - Visualize boundaries
    /// - Handle boundary violations
    /// 
    /// Example:
    /// roomScale.OnBoundaryWarning += HandleBoundaryWarning;
    /// Vector2 playAreaSize = roomScale.GetPlayAreaSize();
    /// roomScale.SetBoundaryVisualizationEnabled(true);
    /// </summary>
    public class RoomScaleSetup : MonoBehaviour
    {
        public enum PlayAreaType
        {
            Stationary,
            RoomScale,
            Unknown
        }
        
        [Header("Boundary Settings")]
        [SerializeField] private bool showBoundaries = true;
        [SerializeField] private float boundaryHeight = 2f;
        [SerializeField] private Color boundaryColor = new Color(0, 1, 1, 0.5f);
        [SerializeField] private float boundaryFadeDistance = 0.5f;
        
        [Header("Warning Settings")]
        [SerializeField] private bool enableWarnings = true;
        [SerializeField] private float warningDistance = 0.3f;
        [SerializeField] private Color warningColor = new Color(1, 0.5f, 0, 0.8f);
        
        [Header("Chaperone Settings")]
        [SerializeField] private bool enableChaperone = true;
        [SerializeField] private float chaperoneOpacity = 0.7f;
        [SerializeField] private bool hapticWarnings = true;
        
        [Header("Recenter")]
        [SerializeField] private KeyCode recenterKey = KeyCode.R;
        [SerializeField] private bool allowRecenter = true;
        
        private PlayAreaType playAreaType = PlayAreaType.Unknown;
        private Vector2 playAreaSize = Vector2.zero;
        private List<Vector3> boundaryPoints = new List<Vector3>();
        private GameObject boundaryVisualization;
        private LineRenderer boundaryRenderer;
        private bool isNearBoundary = false;
        private Transform xrCamera;
        
        // Events
        public System.Action OnPlayAreaDetected;
        public System.Action OnBoundaryWarning;
        public System.Action OnBoundaryExit;
        public System.Action OnRecenter;
        
        private void Start()
        {
            InitializeRoomScale();
            DetectPlayArea();
            CreateBoundaryVisualization();
        }
        
        private void InitializeRoomScale()
        {
            xrCamera = Camera.main?.transform;
            Debug.Log("Room Scale Setup initialized");
        }
        
        private void DetectPlayArea()
        {
            // Detect play area from XR system
            // This would use actual XR APIs (OVRManager, OpenXR, etc.)
            
            // Placeholder detection
            playAreaType = PlayAreaType.RoomScale;
            playAreaSize = new Vector2(3f, 3f); // Default 3x3m play area
            
            // Generate boundary points (rectangle for now)
            GenerateBoundaryPoints();
            
            OnPlayAreaDetected?.Invoke();
            Debug.Log($"Play area detected: {playAreaType}, Size: {playAreaSize}");
        }
        
        private void GenerateBoundaryPoints()
        {
            boundaryPoints.Clear();
            
            float halfWidth = playAreaSize.x / 2f;
            float halfDepth = playAreaSize.y / 2f;
            
            boundaryPoints.Add(new Vector3(-halfWidth, 0, -halfDepth));
            boundaryPoints.Add(new Vector3(halfWidth, 0, -halfDepth));
            boundaryPoints.Add(new Vector3(halfWidth, 0, halfDepth));
            boundaryPoints.Add(new Vector3(-halfWidth, 0, halfDepth));
        }
        
        private void CreateBoundaryVisualization()
        {
            if (!showBoundaries || boundaryPoints.Count == 0)
                return;
            
            boundaryVisualization = new GameObject("BoundaryVisualization");
            boundaryRenderer = boundaryVisualization.AddComponent<LineRenderer>();
            
            // Configure line renderer
            boundaryRenderer.positionCount = boundaryPoints.Count + 1;
            boundaryRenderer.startWidth = 0.02f;
            boundaryRenderer.endWidth = 0.02f;
            boundaryRenderer.material = new Material(Shader.Find("Sprites/Default"));
            boundaryRenderer.startColor = boundaryColor;
            boundaryRenderer.endColor = boundaryColor;
            boundaryRenderer.useWorldSpace = true;
            
            // Set boundary positions
            for (int i = 0; i < boundaryPoints.Count; i++)
            {
                boundaryRenderer.SetPosition(i, boundaryPoints[i]);
            }
            // Close the loop
            boundaryRenderer.SetPosition(boundaryPoints.Count, boundaryPoints[0]);
        }
        
        private void Update()
        {
            CheckBoundaryProximity();
            
            if (allowRecenter && Input.GetKeyDown(recenterKey))
            {
                RecenterPlayArea();
            }
            
            UpdateBoundaryVisualization();
        }
        
        private void CheckBoundaryProximity()
        {
            if (!enableWarnings || xrCamera == null)
                return;
            
            Vector3 cameraPos = xrCamera.position;
            cameraPos.y = 0; // Project to ground plane
            
            float minDistance = float.MaxValue;
            
            // Check distance to each boundary edge
            for (int i = 0; i < boundaryPoints.Count; i++)
            {
                Vector3 p1 = boundaryPoints[i];
                Vector3 p2 = boundaryPoints[(i + 1) % boundaryPoints.Count];
                
                float distance = DistanceToLineSegment(cameraPos, p1, p2);
                minDistance = Mathf.Min(minDistance, distance);
            }
            
            bool wasNearBoundary = isNearBoundary;
            isNearBoundary = minDistance < warningDistance;
            
            if (isNearBoundary && !wasNearBoundary)
            {
                OnBoundaryWarning?.Invoke();
                
                if (hapticWarnings)
                {
                    TriggerBoundaryHaptics();
                }
            }
            else if (!isNearBoundary && wasNearBoundary)
            {
                OnBoundaryExit?.Invoke();
            }
        }
        
        private float DistanceToLineSegment(Vector3 point, Vector3 lineStart, Vector3 lineEnd)
        {
            Vector3 line = lineEnd - lineStart;
            float lineLength = line.magnitude;
            line.Normalize();
            
            Vector3 v = point - lineStart;
            float d = Vector3.Dot(v, line);
            d = Mathf.Clamp(d, 0f, lineLength);
            
            Vector3 closestPoint = lineStart + line * d;
            return Vector3.Distance(point, closestPoint);
        }
        
        private void UpdateBoundaryVisualization()
        {
            if (boundaryRenderer == null)
                return;
            
            // Fade boundary based on proximity
            Color targetColor = isNearBoundary ? warningColor : boundaryColor;
            boundaryRenderer.startColor = targetColor;
            boundaryRenderer.endColor = targetColor;
            
            // Show/hide based on settings
            boundaryRenderer.enabled = showBoundaries;
        }
        
        private void TriggerBoundaryHaptics()
        {
            // Trigger haptic feedback on controllers
            // This would use actual XR controller APIs
            Debug.Log("Boundary haptic warning triggered");
        }
        
        /// <summary>
        /// Recenter the play area to current position
        /// </summary>
        public void RecenterPlayArea()
        {
            if (xrCamera != null)
            {
                // Recenter logic - implementation depends on XR system
                Debug.Log("Play area recentered");
                OnRecenter?.Invoke();
            }
        }
        
        /// <summary>
        /// Get play area type
        /// </summary>
        public PlayAreaType GetPlayAreaType() => playAreaType;
        
        /// <summary>
        /// Get play area size (width x depth in meters)
        /// </summary>
        public Vector2 GetPlayAreaSize() => playAreaSize;
        
        /// <summary>
        /// Get boundary points in world space
        /// </summary>
        public List<Vector3> GetBoundaryPoints() => new List<Vector3>(boundaryPoints);
        
        /// <summary>
        /// Check if position is within play area
        /// </summary>
        public bool IsPositionInPlayArea(Vector3 position)
        {
            if (boundaryPoints.Count < 3)
                return false;
            
            // Project position to ground plane
            Vector2 pos2D = new Vector2(position.x, position.z);
            
            // Check if point is inside polygon
            return IsPointInPolygon(pos2D, boundaryPoints);
        }
        
        private bool IsPointInPolygon(Vector2 point, List<Vector3> polygon)
        {
            bool inside = false;
            for (int i = 0, j = polygon.Count - 1; i < polygon.Count; j = i++)
            {
                Vector2 pi = new Vector2(polygon[i].x, polygon[i].z);
                Vector2 pj = new Vector2(polygon[j].x, polygon[j].z);
                
                if ((pi.y > point.y) != (pj.y > point.y) &&
                    point.x < (pj.x - pi.x) * (point.y - pi.y) / (pj.y - pi.y) + pi.x)
                {
                    inside = !inside;
                }
            }
            return inside;
        }
        
        /// <summary>
        /// Enable or disable boundary visualization
        /// </summary>
        public void SetBoundaryVisualizationEnabled(bool enabled)
        {
            showBoundaries = enabled;
        }
        
        /// <summary>
        /// Check if user is near boundary
        /// </summary>
        public bool IsNearBoundary() => isNearBoundary;
        
        /// <summary>
        /// Get distance to nearest boundary edge
        /// </summary>
        public float GetDistanceToBoundary()
        {
            if (xrCamera == null)
                return float.MaxValue;
            
            Vector3 cameraPos = xrCamera.position;
            cameraPos.y = 0;
            
            float minDistance = float.MaxValue;
            for (int i = 0; i < boundaryPoints.Count; i++)
            {
                Vector3 p1 = boundaryPoints[i];
                Vector3 p2 = boundaryPoints[(i + 1) % boundaryPoints.Count];
                
                float distance = DistanceToLineSegment(cameraPos, p1, p2);
                minDistance = Mathf.Min(minDistance, distance);
            }
            
            return minDistance;
        }
    }
}
#endif
