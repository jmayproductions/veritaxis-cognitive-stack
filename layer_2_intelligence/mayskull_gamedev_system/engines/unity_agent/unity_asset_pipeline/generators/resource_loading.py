"""
Unity Asset Pipeline Intelligence - Resource Loading & Streaming
Module #165

Generates Unity resource management and streaming systems:
- Smart resource loading
- Asset streaming with LOD
- Memory-aware loading
- Background loading
- Priority queues
"""


class ResourceLoadingGenerator:
    """Generate Unity C# code for resource loading strategies"""
    
    def __init__(self):
        self.namespace = "Game.AssetPipeline"
    
    def generate_smart_resource_loader(self) -> str:
        """
        Generate SmartResourceLoader for intelligent asset loading
        
        Features:
        - Priority-based loading
        - Memory-aware loading
        - Background loading
        - Load queue management
        """
        
        return '''using UnityEngine;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Smart resource loader with priority queues and memory management
    /// </summary>
    public class SmartResourceLoader : MonoBehaviour
    {
        [Header("Loading Settings")]
        [SerializeField] private int maxConcurrentLoads = 3;
        [SerializeField] private long maxMemoryUsage = 1024 * 1024 * 1024; // 1 GB
        [SerializeField] private float loadTimeSlice = 0.016f; // 16ms per frame
        
        private static SmartResourceLoader _instance;
        public static SmartResourceLoader Instance
        {
            get
            {
                if (_instance == null)
                {
                    var go = new GameObject("SmartResourceLoader");
                    _instance = go.AddComponent<SmartResourceLoader>();
                    DontDestroyOnLoad(go);
                }
                return _instance;
            }
        }
        
        private PriorityQueue<LoadRequest> loadQueue = new PriorityQueue<LoadRequest>();
        private List<LoadRequest> activeLoads = new List<LoadRequest>();
        private Dictionary<string, UnityEngine.Object> loadedAssets = new Dictionary<string, UnityEngine.Object>();
        
        public enum LoadPriority
        {
            Critical = 0,   // UI, player character
            High = 1,       // Nearby enemies, important objects
            Normal = 2,     // Standard gameplay objects
            Low = 3,        // Background objects
            Background = 4  // Preloading, optional content
        }
        
        private void Update()
        {
            ProcessLoadQueue();
        }
        
        /// <summary>
        /// Load asset with priority
        /// </summary>
        public async Task<T> LoadAsync<T>(string path, LoadPriority priority = LoadPriority.Normal) where T : UnityEngine.Object
        {
            // Check if already loaded
            if (loadedAssets.ContainsKey(path))
            {
                return loadedAssets[path] as T;
            }
            
            // Create load request
            LoadRequest request = new LoadRequest
            {
                Path = path,
                Type = typeof(T),
                Priority = priority,
                Callback = null
            };
            
            // Check memory before loading
            if (!CanLoadAsset())
            {
                await WaitForMemory();
            }
            
            // Add to queue
            loadQueue.Enqueue(request, (int)priority);
            
            // Wait for load completion
            while (!request.IsComplete)
            {
                await Task.Yield();
            }
            
            return request.LoadedAsset as T;
        }
        
        /// <summary>
        /// Load asset with callback
        /// </summary>
        public void LoadAsync<T>(string path, Action<T> onComplete, LoadPriority priority = LoadPriority.Normal) where T : UnityEngine.Object
        {
            LoadRequest request = new LoadRequest
            {
                Path = path,
                Type = typeof(T),
                Priority = priority,
                Callback = (obj) => onComplete?.Invoke(obj as T)
            };
            
            loadQueue.Enqueue(request, (int)priority);
        }
        
        /// <summary>
        /// Preload assets in background
        /// </summary>
        public void PreloadAssets(List<string> paths)
        {
            foreach (string path in paths)
            {
                LoadAsync<UnityEngine.Object>(path, null, LoadPriority.Background);
            }
        }
        
        /// <summary>
        /// Unload asset
        /// </summary>
        public void UnloadAsset(string path)
        {
            if (loadedAssets.ContainsKey(path))
            {
                Resources.UnloadAsset(loadedAssets[path]);
                loadedAssets.Remove(path);
                Debug.Log($"Unloaded: {path}");
            }
        }
        
        /// <summary>
        /// Unload unused assets
        /// </summary>
        public async void UnloadUnusedAssets()
        {
            Debug.Log("Unloading unused assets...");
            await Resources.UnloadUnusedAssets();
            GC.Collect();
            Debug.Log("Cleanup complete");
        }
        
        private void ProcessLoadQueue()
        {
            // Start new loads if slots available
            while (activeLoads.Count < maxConcurrentLoads && loadQueue.Count > 0)
            {
                LoadRequest request = loadQueue.Dequeue();
                activeLoads.Add(request);
                StartCoroutine(LoadAssetCoroutine(request));
            }
        }
        
        private IEnumerator LoadAssetCoroutine(LoadRequest request)
        {
            float startTime = Time.realtimeSinceStartup;
            
            ResourceRequest resourceRequest = Resources.LoadAsync(request.Path, request.Type);
            
            while (!resourceRequest.isDone)
            {
                // Time slice loading
                if (Time.realtimeSinceStartup - startTime > loadTimeSlice)
                {
                    yield return null;
                    startTime = Time.realtimeSinceStartup;
                }
                else
                {
                    yield return null;
                }
            }
            
            if (resourceRequest.asset != null)
            {
                loadedAssets[request.Path] = resourceRequest.asset;
                request.LoadedAsset = resourceRequest.asset;
                request.Callback?.Invoke(resourceRequest.asset);
                Debug.Log($"Loaded: {request.Path} (Priority: {request.Priority})");
            }
            else
            {
                Debug.LogError($"Failed to load: {request.Path}");
            }
            
            request.IsComplete = true;
            activeLoads.Remove(request);
        }
        
        private bool CanLoadAsset()
        {
            long currentMemory = UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong();
            return currentMemory < maxMemoryUsage;
        }
        
        private async Task WaitForMemory()
        {
            Debug.Log("Waiting for memory...");
            
            while (!CanLoadAsset())
            {
                await Task.Delay(100);
            }
        }
        
        /// <summary>
        /// Get loader statistics
        /// </summary>
        public LoaderStats GetStats()
        {
            return new LoaderStats
            {
                QueuedLoads = loadQueue.Count,
                ActiveLoads = activeLoads.Count,
                LoadedAssets = loadedAssets.Count,
                MemoryUsage = UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong()
            };
        }
        
        private class LoadRequest
        {
            public string Path;
            public Type Type;
            public LoadPriority Priority;
            public Action<UnityEngine.Object> Callback;
            public UnityEngine.Object LoadedAsset;
            public bool IsComplete;
        }
    }
    
    public struct LoaderStats
    {
        public int QueuedLoads;
        public int ActiveLoads;
        public int LoadedAssets;
        public long MemoryUsage;
        
        public override string ToString()
        {
            return $"Queue: {QueuedLoads}, Active: {ActiveLoads}, Loaded: {LoadedAssets}, Memory: {MemoryUsage / 1024 / 1024} MB";
        }
    }
    
    /// <summary>
    /// Simple priority queue implementation
    /// </summary>
    public class PriorityQueue<T>
    {
        private SortedDictionary<int, Queue<T>> queues = new SortedDictionary<int, Queue<T>>();
        
        public int Count
        {
            get
            {
                int total = 0;
                foreach (var queue in queues.Values)
                    total += queue.Count;
                return total;
            }
        }
        
        public void Enqueue(T item, int priority)
        {
            if (!queues.ContainsKey(priority))
                queues[priority] = new Queue<T>();
            
            queues[priority].Enqueue(item);
        }
        
        public T Dequeue()
        {
            foreach (var queue in queues.Values)
            {
                if (queue.Count > 0)
                    return queue.Dequeue();
            }
            
            throw new InvalidOperationException("Queue is empty");
        }
    }
}'''
    
    def generate_lod_streaming_system(self) -> str:
        """
        Generate LODStreamingSystem for level-of-detail streaming
        
        Features:
        - Distance-based LOD
        - Dynamic LOD switching
        - Async texture/mesh loading
        - Memory optimization
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Streams LOD assets based on distance and memory constraints
    /// </summary>
    public class LODStreamingSystem : MonoBehaviour
    {
        [Header("LOD Settings")]
        [SerializeField] private float updateInterval = 0.5f;
        [SerializeField] private float highLODDistance = 50f;
        [SerializeField] private float mediumLODDistance = 100f;
        [SerializeField] private float lowLODDistance = 200f;
        
        [Header("Streaming")]
        [SerializeField] private bool enableStreaming = true;
        [SerializeField] private int maxStreamingObjects = 50;
        
        private Transform player;
        private List<StreamableLOD> streamableObjects = new List<StreamableLOD>();
        private float lastUpdateTime = 0f;
        
        private void Start()
        {
            player = Camera.main.transform;
            
            // Find all streamable objects
            streamableObjects.AddRange(FindObjectsOfType<StreamableLOD>());
            
            Debug.Log($"Found {streamableObjects.Count} streamable LOD objects");
        }
        
        private void Update()
        {
            if (!enableStreaming)
                return;
            
            if (Time.time - lastUpdateTime > updateInterval)
            {
                lastUpdateTime = Time.time;
                UpdateLODLevels();
            }
        }
        
        private void UpdateLODLevels()
        {
            // Sort by distance
            streamableObjects.Sort((a, b) =>
            {
                float distA = Vector3.Distance(player.position, a.transform.position);
                float distB = Vector3.Distance(player.position, b.transform.position);
                return distA.CompareTo(distB);
            });
            
            // Update LOD levels for closest objects
            int processedCount = 0;
            
            foreach (var obj in streamableObjects)
            {
                if (processedCount >= maxStreamingObjects)
                    break;
                
                float distance = Vector3.Distance(player.position, obj.transform.position);
                LODLevel targetLOD = GetLODLevel(distance);
                
                if (obj.CurrentLOD != targetLOD)
                {
                    obj.SetLODLevel(targetLOD);
                    processedCount++;
                }
            }
        }
        
        private LODLevel GetLODLevel(float distance)
        {
            if (distance < highLODDistance)
                return LODLevel.High;
            else if (distance < mediumLODDistance)
                return LODLevel.Medium;
            else if (distance < lowLODDistance)
                return LODLevel.Low;
            else
                return LODLevel.VeryLow;
        }
        
        /// <summary>
        /// Register streamable object
        /// </summary>
        public void RegisterStreamable(StreamableLOD obj)
        {
            if (!streamableObjects.Contains(obj))
            {
                streamableObjects.Add(obj);
            }
        }
        
        /// <summary>
        /// Unregister streamable object
        /// </summary>
        public void UnregisterStreamable(StreamableLOD obj)
        {
            streamableObjects.Remove(obj);
        }
    }
    
    public enum LODLevel
    {
        High = 0,
        Medium = 1,
        Low = 2,
        VeryLow = 3
    }
    
    /// <summary>
    /// Component for objects with streamable LOD assets
    /// </summary>
    public class StreamableLOD : MonoBehaviour
    {
        [Header("LOD Assets")]
        [SerializeField] private string highLODPath;
        [SerializeField] private string mediumLODPath;
        [SerializeField] private string lowLODPath;
        [SerializeField] private string veryLowLODPath;
        
        [Header("Components")]
        [SerializeField] private MeshFilter meshFilter;
        [SerializeField] private MeshRenderer meshRenderer;
        
        public LODLevel CurrentLOD { get; private set; } = LODLevel.VeryLow;
        
        private Dictionary<LODLevel, Mesh> cachedMeshes = new Dictionary<LODLevel, Mesh>();
        private Dictionary<LODLevel, Material> cachedMaterials = new Dictionary<LODLevel, Material>();
        
        private void Start()
        {
            if (meshFilter == null)
                meshFilter = GetComponent<MeshFilter>();
            
            if (meshRenderer == null)
                meshRenderer = GetComponent<MeshRenderer>();
            
            // Start with lowest LOD
            SetLODLevel(LODLevel.VeryLow);
        }
        
        /// <summary>
        /// Set LOD level and load appropriate assets
        /// </summary>
        public async void SetLODLevel(LODLevel level)
        {
            if (CurrentLOD == level)
                return;
            
            CurrentLOD = level;
            
            string meshPath = GetMeshPath(level);
            
            if (string.IsNullOrEmpty(meshPath))
                return;
            
            // Load mesh if not cached
            if (!cachedMeshes.ContainsKey(level))
            {
                Mesh mesh = await SmartResourceLoader.Instance.LoadAsync<Mesh>(
                    meshPath,
                    GetLoadPriority(level)
                );
                
                if (mesh != null)
                {
                    cachedMeshes[level] = mesh;
                }
            }
            
            // Apply mesh
            if (cachedMeshes.ContainsKey(level))
            {
                meshFilter.sharedMesh = cachedMeshes[level];
                Debug.Log($"{gameObject.name}: Switched to LOD {level}");
            }
        }
        
        private string GetMeshPath(LODLevel level)
        {
            switch (level)
            {
                case LODLevel.High: return highLODPath;
                case LODLevel.Medium: return mediumLODPath;
                case LODLevel.Low: return lowLODPath;
                case LODLevel.VeryLow: return veryLowLODPath;
                default: return veryLowLODPath;
            }
        }
        
        private SmartResourceLoader.LoadPriority GetLoadPriority(LODLevel level)
        {
            switch (level)
            {
                case LODLevel.High: return SmartResourceLoader.LoadPriority.High;
                case LODLevel.Medium: return SmartResourceLoader.LoadPriority.Normal;
                case LODLevel.Low: return SmartResourceLoader.LoadPriority.Low;
                case LODLevel.VeryLow: return SmartResourceLoader.LoadPriority.Background;
                default: return SmartResourceLoader.LoadPriority.Normal;
            }
        }
        
        /// <summary>
        /// Unload cached LOD assets
        /// </summary>
        public void UnloadCache()
        {
            foreach (var mesh in cachedMeshes.Values)
            {
                if (mesh != null)
                    Resources.UnloadAsset(mesh);
            }
            
            cachedMeshes.Clear();
            cachedMaterials.Clear();
        }
        
        private void OnDestroy()
        {
            UnloadCache();
        }
    }
}'''
    
    def generate_background_loader(self) -> str:
        """
        Generate BackgroundLoader for non-blocking asset loading
        
        Features:
        - Thread-safe loading
        - Progress tracking
        - Batch operations
        - Scene preloading
        """
        
        return '''using UnityEngine;
using UnityEngine.SceneManagement;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Loads assets in background without blocking main thread
    /// </summary>
    public class BackgroundLoader : MonoBehaviour
    {
        public static BackgroundLoader Instance { get; private set; }
        
        [Header("Progress")]
        public float TotalProgress { get; private set; }
        public string CurrentTask { get; private set; }
        
        public event Action<float> OnProgressChanged;
        public event Action OnLoadingComplete;
        
        private Queue<LoadTask> taskQueue = new Queue<LoadTask>();
        private bool isLoading = false;
        
        private void Awake()
        {
            if (Instance == null)
            {
                Instance = this;
                DontDestroyOnLoad(gameObject);
            }
            else
            {
                Destroy(gameObject);
            }
        }
        
        /// <summary>
        /// Queue asset for background loading
        /// </summary>
        public void QueueAsset<T>(string path, Action<T> onComplete) where T : UnityEngine.Object
        {
            taskQueue.Enqueue(new LoadTask
            {
                Type = LoadTaskType.Asset,
                Path = path,
                AssetType = typeof(T),
                Callback = (obj) => onComplete?.Invoke(obj as T)
            });
        }
        
        /// <summary>
        /// Queue scene for background loading
        /// </summary>
        public void QueueScene(string sceneName, LoadSceneMode mode, Action onComplete)
        {
            taskQueue.Enqueue(new LoadTask
            {
                Type = LoadTaskType.Scene,
                Path = sceneName,
                SceneMode = mode,
                Callback = (obj) => onComplete?.Invoke()
            });
        }
        
        /// <summary>
        /// Start processing load queue
        /// </summary>
        public void StartLoading()
        {
            if (isLoading)
            {
                Debug.LogWarning("Already loading!");
                return;
            }
            
            StartCoroutine(ProcessLoadQueue());
        }
        
        private IEnumerator ProcessLoadQueue()
        {
            isLoading = true;
            TotalProgress = 0f;
            
            int totalTasks = taskQueue.Count;
            int completedTasks = 0;
            
            while (taskQueue.Count > 0)
            {
                LoadTask task = taskQueue.Dequeue();
                
                CurrentTask = $"Loading: {task.Path}";
                
                if (task.Type == LoadTaskType.Asset)
                {
                    yield return LoadAssetAsync(task);
                }
                else if (task.Type == LoadTaskType.Scene)
                {
                    yield return LoadSceneAsync(task);
                }
                
                completedTasks++;
                TotalProgress = (float)completedTasks / totalTasks;
                OnProgressChanged?.Invoke(TotalProgress);
                
                // Yield every few frames to prevent stuttering
                yield return null;
            }
            
            CurrentTask = "Complete";
            TotalProgress = 1f;
            isLoading = false;
            
            OnLoadingComplete?.Invoke();
            Debug.Log("Background loading complete!");
        }
        
        private IEnumerator LoadAssetAsync(LoadTask task)
        {
            ResourceRequest request = Resources.LoadAsync(task.Path, task.AssetType);
            
            while (!request.isDone)
            {
                yield return null;
            }
            
            if (request.asset != null)
            {
                task.Callback?.Invoke(request.asset);
                Debug.Log($"Loaded asset: {task.Path}");
            }
            else
            {
                Debug.LogError($"Failed to load asset: {task.Path}");
            }
        }
        
        private IEnumerator LoadSceneAsync(LoadTask task)
        {
            AsyncOperation operation = SceneManager.LoadSceneAsync(task.Path, task.SceneMode);
            operation.allowSceneActivation = true;
            
            while (!operation.isDone)
            {
                float progress = Mathf.Clamp01(operation.progress / 0.9f);
                yield return null;
            }
            
            task.Callback?.Invoke(null);
            Debug.Log($"Loaded scene: {task.Path}");
        }
        
        /// <summary>
        /// Clear load queue
        /// </summary>
        public void ClearQueue()
        {
            taskQueue.Clear();
            Debug.Log("Cleared load queue");
        }
        
        /// <summary>
        /// Get queue size
        /// </summary>
        public int GetQueueSize()
        {
            return taskQueue.Count;
        }
        
        private enum LoadTaskType
        {
            Asset,
            Scene
        }
        
        private class LoadTask
        {
            public LoadTaskType Type;
            public string Path;
            public Type AssetType;
            public LoadSceneMode SceneMode;
            public Action<UnityEngine.Object> Callback;
        }
    }
}'''
    
    def generate_all_resource_loading(self) -> dict:
        """Generate all resource loading systems"""
        
        return {
            "SmartResourceLoader.cs": self.generate_smart_resource_loader(),
            "LODStreamingSystem.cs": self.generate_lod_streaming_system(),
            "BackgroundLoader.cs": self.generate_background_loader()
        }


if __name__ == "__main__":
    generator = ResourceLoadingGenerator()
    
    print("Unity Asset Pipeline Intelligence - Resource Loading & Streaming")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. SmartResourceLoader - Priority-based loading")
    print("  2. LODStreamingSystem - Dynamic LOD streaming")
    print("  3. BackgroundLoader - Non-blocking asset loading")
    print("\n" + "=" * 60)
