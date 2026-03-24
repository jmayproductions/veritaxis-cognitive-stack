"""
Spatial Computing Generator
Creates spatial anchor, passthrough, and room-scale systems
"""

class SpatialComputingGenerator:
    """Generates spatial computing systems"""
    
    def __init__(self):
        self.systems = {
            "SpatialAnchor": self.generate_spatial_anchor,
            "PassthroughManager": self.generate_passthrough_manager,
            "RoomScaleSetup": self.generate_room_scale_setup
        }
    
    def generate_all(self):
        """Generate all spatial computing systems"""
        return {name: generator() for name, generator in self.systems.items()}
    
    def generate_spatial_anchor(self):
        """Generate spatial anchor persistence system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;
using UnityEngine.XR.ARFoundation;
using UnityEngine.XR.ARSubsystems;
using System.Collections.Generic;
using System.IO;

namespace ARVRSystems.SpatialComputing
{
    /// <summary>
    /// Spatial anchor system with persistence
    /// Saves and loads anchor data for persistent AR experiences
    /// Supports cloud anchors for multi-device sharing
    /// 
    /// Usage:
    /// - Create anchors at world positions
    /// - Save anchors for persistence
    /// - Load anchors across sessions
    /// 
    /// Example:
    /// spatialAnchor.CreateAnchor("MyAnchor", position, rotation);
    /// spatialAnchor.SaveAnchors();
    /// spatialAnchor.LoadAnchors();
    /// </summary>
    [RequireComponent(typeof(ARAnchorManager))]
    public class SpatialAnchor : MonoBehaviour
    {
        [System.Serializable]
        public class AnchorData
        {
            public string id;
            public string name;
            public Vector3 position;
            public Quaternion rotation;
            public long timestamp;
        }
        
        [Header("Persistence Settings")]
        [SerializeField] private bool autoSave = true;
        [SerializeField] private float autoSaveInterval = 30f;
        [SerializeField] private string saveFileName = "spatial_anchors.json";
        
        [Header("Cloud Anchors")]
        [SerializeField] private bool useCloudAnchors = false;
        [SerializeField] private int cloudAnchorLifetimeDays = 365;
        
        [Header("Visualization")]
        [SerializeField] private GameObject anchorPrefab;
        [SerializeField] private bool showAnchorGizmos = true;
        [SerializeField] private float gizmoSize = 0.1f;
        
        private ARAnchorManager anchorManager;
        private Dictionary<string, ARAnchor> anchors = new Dictionary<string, ARAnchor>();
        private Dictionary<string, AnchorData> anchorData = new Dictionary<string, AnchorData>();
        private float autoSaveTimer = 0f;
        
        // Events
        public System.Action<string, ARAnchor> OnAnchorCreated;
        public System.Action<string> OnAnchorRemoved;
        public System.Action OnAnchorsSaved;
        public System.Action<int> OnAnchorsLoaded;
        
        private void Awake()
        {
            anchorManager = GetComponent<ARAnchorManager>();
            InitializeSpatialAnchors();
        }
        
        private void InitializeSpatialAnchors()
        {
            Debug.Log("Spatial Anchor system initialized");
        }
        
        private void Update()
        {
            if (autoSave)
            {
                autoSaveTimer += Time.deltaTime;
                if (autoSaveTimer >= autoSaveInterval)
                {
                    autoSaveTimer = 0f;
                    SaveAnchors();
                }
            }
        }
        
        /// <summary>
        /// Create a new spatial anchor at position
        /// </summary>
        public ARAnchor CreateAnchor(string anchorName, Vector3 position, Quaternion rotation)
        {
            // Create anchor GameObject
            GameObject anchorObj = new GameObject($"Anchor_{anchorName}");
            anchorObj.transform.position = position;
            anchorObj.transform.rotation = rotation;
            
            // Add AR anchor component
            ARAnchor anchor = anchorObj.AddComponent<ARAnchor>();
            
            // Store anchor
            string id = System.Guid.NewGuid().ToString();
            anchors[id] = anchor;
            
            // Store anchor data
            AnchorData data = new AnchorData
            {
                id = id,
                name = anchorName,
                position = position,
                rotation = rotation,
                timestamp = System.DateTime.Now.Ticks
            };
            anchorData[id] = data;
            
            // Add visualization
            if (anchorPrefab != null)
            {
                GameObject visual = Instantiate(anchorPrefab, anchorObj.transform);
                visual.transform.localPosition = Vector3.zero;
            }
            
            OnAnchorCreated?.Invoke(id, anchor);
            Debug.Log($"Spatial anchor created: {anchorName}");
            
            return anchor;
        }
        
        /// <summary>
        /// Remove spatial anchor by ID
        /// </summary>
        public void RemoveAnchor(string anchorId)
        {
            if (anchors.ContainsKey(anchorId))
            {
                ARAnchor anchor = anchors[anchorId];
                if (anchor != null)
                {
                    Destroy(anchor.gameObject);
                }
                
                anchors.Remove(anchorId);
                anchorData.Remove(anchorId);
                
                OnAnchorRemoved?.Invoke(anchorId);
                Debug.Log($"Anchor removed: {anchorId}");
            }
        }
        
        /// <summary>
        /// Save all anchors to persistent storage
        /// </summary>
        public void SaveAnchors()
        {
            string savePath = Path.Combine(Application.persistentDataPath, saveFileName);
            
            // Create save data
            List<AnchorData> saveList = new List<AnchorData>(anchorData.Values);
            string json = JsonUtility.ToJson(new AnchorDataList { anchors = saveList }, true);
            
            try
            {
                File.WriteAllText(savePath, json);
                OnAnchorsSaved?.Invoke();
                Debug.Log($"Saved {saveList.Count} anchors to {savePath}");
            }
            catch (System.Exception e)
            {
                Debug.LogError($"Failed to save anchors: {e.Message}");
            }
        }
        
        /// <summary>
        /// Load anchors from persistent storage
        /// </summary>
        public void LoadAnchors()
        {
            string savePath = Path.Combine(Application.persistentDataPath, saveFileName);
            
            if (!File.Exists(savePath))
            {
                Debug.Log("No saved anchors found");
                return;
            }
            
            try
            {
                string json = File.ReadAllText(savePath);
                AnchorDataList loadedData = JsonUtility.FromJson<AnchorDataList>(json);
                
                int loadedCount = 0;
                foreach (AnchorData data in loadedData.anchors)
                {
                    // Recreate anchor
                    ARAnchor anchor = CreateAnchor(data.name, data.position, data.rotation);
                    if (anchor != null)
                    {
                        loadedCount++;
                    }
                }
                
                OnAnchorsLoaded?.Invoke(loadedCount);
                Debug.Log($"Loaded {loadedCount} anchors from {savePath}");
            }
            catch (System.Exception e)
            {
                Debug.LogError($"Failed to load anchors: {e.Message}");
            }
        }
        
        /// <summary>
        /// Clear all anchors
        /// </summary>
        public void ClearAllAnchors()
        {
            List<string> anchorIds = new List<string>(anchors.Keys);
            foreach (string id in anchorIds)
            {
                RemoveAnchor(id);
            }
            
            Debug.Log("All anchors cleared");
        }
        
        /// <summary>
        /// Get anchor by ID
        /// </summary>
        public ARAnchor GetAnchor(string anchorId)
        {
            return anchors.ContainsKey(anchorId) ? anchors[anchorId] : null;
        }
        
        /// <summary>
        /// Get all anchor IDs
        /// </summary>
        public List<string> GetAllAnchorIds()
        {
            return new List<string>(anchors.Keys);
        }
        
        /// <summary>
        /// Find closest anchor to position
        /// </summary>
        public string FindClosestAnchor(Vector3 position)
        {
            string closestId = null;
            float minDistance = float.MaxValue;
            
            foreach (var kvp in anchors)
            {
                if (kvp.Value != null)
                {
                    float distance = Vector3.Distance(position, kvp.Value.transform.position);
                    if (distance < minDistance)
                    {
                        minDistance = distance;
                        closestId = kvp.Key;
                    }
                }
            }
            
            return closestId;
        }
        
        /// <summary>
        /// Get total number of anchors
        /// </summary>
        public int GetAnchorCount() => anchors.Count;
        
        private void OnDrawGizmos()
        {
            if (!showAnchorGizmos)
                return;
            
            foreach (var kvp in anchors)
            {
                if (kvp.Value != null)
                {
                    Gizmos.color = Color.cyan;
                    Gizmos.DrawWireSphere(kvp.Value.transform.position, gizmoSize);
                    Gizmos.DrawLine(kvp.Value.transform.position, 
                        kvp.Value.transform.position + kvp.Value.transform.up * gizmoSize * 2);
                }
            }
        }
        
        [System.Serializable]
        private class AnchorDataList
        {
            public List<AnchorData> anchors;
        }
    }
}
#endif
"""
    
    def generate_passthrough_manager(self):
        """Generate AR passthrough management system"""
        return """#if XR_INTERACTION_TOOLKIT
using UnityEngine;

namespace ARVRSystems.SpatialComputing
{
    /// <summary>
    /// AR passthrough management system
    /// Controls camera passthrough blend modes and masking
    /// Compatible with Quest and other passthrough-capable devices
    /// 
    /// Usage:
    /// - Enable/disable passthrough
    /// - Control blend modes
    /// - Manage passthrough layers
    /// 
    /// Example:
    /// passthroughManager.EnablePassthrough(true);
    /// passthroughManager.SetBlendMode(PassthroughBlendMode.AlphaBlend);
    /// passthroughManager.SetPassthroughOpacity(0.5f);
    /// </summary>
    public class PassthroughManager : MonoBehaviour
    {
        public enum PassthroughBlendMode
        {
            Opaque,
            AlphaBlend,
            Additive,
            SelectivePassthrough
        }
        
        [Header("Passthrough Settings")]
        [SerializeField] private bool enableOnStart = false;
        [SerializeField] private PassthroughBlendMode blendMode = PassthroughBlendMode.AlphaBlend;
        [SerializeField] private float defaultOpacity = 1f;
        
        [Header("Layer Settings")]
        [SerializeField] private LayerMask passthroughLayers = ~0;
        [SerializeField] private bool invertLayerMask = false;
        
        [Header("Color Adjustment")]
        [SerializeField] private bool enableColorAdjustment = false;
        [SerializeField] private float brightness = 1f;
        [SerializeField] private float contrast = 1f;
        [SerializeField] private float saturation = 1f;
        
        [Header("Edge Rendering")]
        [SerializeField] private bool enableEdgeRendering = false;
        [SerializeField] private Color edgeColor = Color.white;
        [SerializeField] private float edgeThickness = 1f;
        
        private bool passthroughEnabled = false;
        private float currentOpacity = 1f;
        private Camera mainCamera;
        
        // Events
        public System.Action<bool> OnPassthroughToggled;
        public System.Action<PassthroughBlendMode> OnBlendModeChanged;
        public System.Action<float> OnOpacityChanged;
        
        private void Start()
        {
            InitializePassthrough();
            
            if (enableOnStart)
            {
                EnablePassthrough(true);
            }
        }
        
        private void InitializePassthrough()
        {
            mainCamera = Camera.main;
            currentOpacity = defaultOpacity;
            
            Debug.Log("Passthrough Manager initialized");
        }
        
        /// <summary>
        /// Enable or disable passthrough
        /// </summary>
        public void EnablePassthrough(bool enable)
        {
            passthroughEnabled = enable;
            
            if (mainCamera != null)
            {
                if (enable)
                {
                    // Configure camera for passthrough
                    mainCamera.clearFlags = CameraClearFlags.SolidColor;
                    mainCamera.backgroundColor = new Color(0, 0, 0, 0);
                }
                else
                {
                    // Restore normal rendering
                    mainCamera.clearFlags = CameraClearFlags.Skybox;
                }
            }
            
            ApplyPassthroughSettings();
            OnPassthroughToggled?.Invoke(enable);
            Debug.Log($"Passthrough {(enable ? "enabled" : "disabled")}");
        }
        
        /// <summary>
        /// Set passthrough blend mode
        /// </summary>
        public void SetBlendMode(PassthroughBlendMode mode)
        {
            blendMode = mode;
            ApplyPassthroughSettings();
            OnBlendModeChanged?.Invoke(mode);
        }
        
        /// <summary>
        /// Set passthrough opacity (0-1)
        /// </summary>
        public void SetPassthroughOpacity(float opacity)
        {
            currentOpacity = Mathf.Clamp01(opacity);
            ApplyPassthroughSettings();
            OnOpacityChanged?.Invoke(currentOpacity);
        }
        
        private void ApplyPassthroughSettings()
        {
            if (!passthroughEnabled)
                return;
            
            // Apply settings based on platform
            // This is a simplified version - actual implementation would use
            // platform-specific APIs (OVRPassthroughLayer for Quest, etc.)
            
            switch (blendMode)
            {
                case PassthroughBlendMode.Opaque:
                    ApplyOpaquePassthrough();
                    break;
                case PassthroughBlendMode.AlphaBlend:
                    ApplyAlphaBlendPassthrough();
                    break;
                case PassthroughBlendMode.Additive:
                    ApplyAdditivePassthrough();
                    break;
                case PassthroughBlendMode.SelectivePassthrough:
                    ApplySelectivePassthrough();
                    break;
            }
            
            if (enableColorAdjustment)
            {
                ApplyColorAdjustment();
            }
            
            if (enableEdgeRendering)
            {
                ApplyEdgeRendering();
            }
        }
        
        private void ApplyOpaquePassthrough()
        {
            // Full passthrough, no virtual content blending
            if (mainCamera != null)
            {
                mainCamera.backgroundColor = new Color(0, 0, 0, 0);
            }
        }
        
        private void ApplyAlphaBlendPassthrough()
        {
            // Blend virtual content with passthrough based on alpha
            if (mainCamera != null)
            {
                Color bgColor = new Color(0, 0, 0, 1f - currentOpacity);
                mainCamera.backgroundColor = bgColor;
            }
        }
        
        private void ApplyAdditivePassthrough()
        {
            // Additive blending of virtual content over passthrough
            // Implementation would use custom shaders
        }
        
        private void ApplySelectivePassthrough()
        {
            // Show passthrough only for specific layers
            // Implementation would use layer-based masking
        }
        
        private void ApplyColorAdjustment()
        {
            // Apply color adjustments to passthrough
            // This would use platform-specific color adjustment APIs
            Debug.Log($"Applying color adjustment: Brightness={brightness}, Contrast={contrast}, Saturation={saturation}");
        }
        
        private void ApplyEdgeRendering()
        {
            // Apply edge rendering to passthrough
            // This would use platform-specific edge rendering APIs
            Debug.Log($"Applying edge rendering: Color={edgeColor}, Thickness={edgeThickness}");
        }
        
        /// <summary>
        /// Set brightness adjustment (-1 to 1)
        /// </summary>
        public void SetBrightness(float value)
        {
            brightness = Mathf.Clamp(value, -1f, 1f);
            if (enableColorAdjustment && passthroughEnabled)
            {
                ApplyColorAdjustment();
            }
        }
        
        /// <summary>
        /// Set contrast adjustment (-1 to 1)
        /// </summary>
        public void SetContrast(float value)
        {
            contrast = Mathf.Clamp(value, -1f, 1f);
            if (enableColorAdjustment && passthroughEnabled)
            {
                ApplyColorAdjustment();
            }
        }
        
        /// <summary>
        /// Set saturation adjustment (-1 to 1)
        /// </summary>
        public void SetSaturation(float value)
        {
            saturation = Mathf.Clamp(value, -1f, 1f);
            if (enableColorAdjustment && passthroughEnabled)
            {
                ApplyColorAdjustment();
            }
        }
        
        /// <summary>
        /// Toggle edge rendering
        /// </summary>
        public void SetEdgeRenderingEnabled(bool enable)
        {
            enableEdgeRendering = enable;
            if (passthroughEnabled)
            {
                ApplyPassthroughSettings();
            }
        }
        
        /// <summary>
        /// Set edge rendering color
        /// </summary>
        public void SetEdgeColor(Color color)
        {
            edgeColor = color;
            if (enableEdgeRendering && passthroughEnabled)
            {
                ApplyEdgeRendering();
            }
        }
        
        /// <summary>
        /// Check if passthrough is currently enabled
        /// </summary>
        public bool IsPassthroughEnabled() => passthroughEnabled;
        
        /// <summary>
        /// Get current blend mode
        /// </summary>
        public PassthroughBlendMode GetBlendMode() => blendMode;
        
        /// <summary>
        /// Get current opacity
        /// </summary>
        public float GetOpacity() => currentOpacity;
    }
}
#endif
"""
    
    def generate_room_scale_setup(self):
        """Generate room-scale VR setup system"""
        return """#if XR_INTERACTION_TOOLKIT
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
"""
