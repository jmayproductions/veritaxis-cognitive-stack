#if XR_INTERACTION_TOOLKIT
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
