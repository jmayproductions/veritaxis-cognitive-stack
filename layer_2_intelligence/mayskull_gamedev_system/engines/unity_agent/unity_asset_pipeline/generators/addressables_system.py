"""
Unity Asset Pipeline Intelligence - Addressables System
Module #165

Generates Unity Addressables integration for modern asset management:
- Addressable asset loading
- Remote content delivery
- Asset catalogs
- Memory management
- Content updates
"""


class AddressablesGenerator:
    """Generate Unity C# code for Addressables system"""
    
    def __init__(self):
        self.namespace = "Game.AssetPipeline"
    
    def generate_addressable_loader(self) -> str:
        """
        Generate AddressableLoader for async asset loading
        
        Features:
        - Async/await asset loading
        - Handle management
        - Reference counting
        - Progress tracking
        - Error handling
        """
        
        return '''using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.ResourceManagement.AsyncOperations;
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Centralized Addressable asset loader with handle management
    /// </summary>
    public class AddressableLoader : MonoBehaviour
    {
        private static AddressableLoader _instance;
        public static AddressableLoader Instance
        {
            get
            {
                if (_instance == null)
                {
                    var go = new GameObject("AddressableLoader");
                    _instance = go.AddComponent<AddressableLoader>();
                    DontDestroyOnLoad(go);
                }
                return _instance;
            }
        }
        
        // Track loaded assets and their handles
        private Dictionary<string, AsyncOperationHandle> handles = new Dictionary<string, AsyncOperationHandle>();
        private Dictionary<string, int> refCounts = new Dictionary<string, int>();
        
        /// <summary>
        /// Load asset asynchronously with automatic handle management
        /// </summary>
        public async Task<T> LoadAssetAsync<T>(string address, Action<float> onProgress = null)
        {
            // Check if already loaded
            if (handles.ContainsKey(address))
            {
                refCounts[address]++;
                return (T)handles[address].Result;
            }
            
            try
            {
                var handle = Addressables.LoadAssetAsync<T>(address);
                
                // Track progress
                while (!handle.IsDone)
                {
                    onProgress?.Invoke(handle.PercentComplete);
                    await Task.Yield();
                }
                
                if (handle.Status == AsyncOperationStatus.Succeeded)
                {
                    handles[address] = handle;
                    refCounts[address] = 1;
                    
                    Debug.Log($"Loaded asset: {address}");
                    return handle.Result;
                }
                else
                {
                    Debug.LogError($"Failed to load asset: {address} - {handle.OperationException}");
                    return default(T);
                }
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception loading asset: {address} - {ex.Message}");
                return default(T);
            }
        }
        
        /// <summary>
        /// Load asset reference asynchronously
        /// </summary>
        public async Task<T> LoadAssetAsync<T>(AssetReference assetRef, Action<float> onProgress = null)
        {
            if (assetRef == null || !assetRef.RuntimeKeyIsValid())
            {
                Debug.LogError("Invalid asset reference!");
                return default(T);
            }
            
            return await LoadAssetAsync<T>(assetRef.AssetGUID, onProgress);
        }
        
        /// <summary>
        /// Instantiate addressable prefab
        /// </summary>
        public async Task<GameObject> InstantiateAsync(string address, Transform parent = null)
        {
            try
            {
                var handle = Addressables.InstantiateAsync(address, parent);
                
                await handle.Task;
                
                if (handle.Status == AsyncOperationStatus.Succeeded)
                {
                    string key = $"instance_{handle.Result.GetInstanceID()}";
                    handles[key] = handle;
                    refCounts[key] = 1;
                    
                    Debug.Log($"Instantiated: {address}");
                    return handle.Result;
                }
                else
                {
                    Debug.LogError($"Failed to instantiate: {address}");
                    return null;
                }
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception instantiating: {address} - {ex.Message}");
                return null;
            }
        }
        
        /// <summary>
        /// Load multiple assets in parallel
        /// </summary>
        public async Task<List<T>> LoadAssetsAsync<T>(List<string> addresses, Action<float> onProgress = null)
        {
            List<Task<T>> tasks = new List<Task<T>>();
            
            foreach (string address in addresses)
            {
                tasks.Add(LoadAssetAsync<T>(address));
            }
            
            // Track overall progress
            while (!Task.WhenAll(tasks).IsCompleted)
            {
                float progress = 0f;
                foreach (var task in tasks)
                {
                    progress += task.IsCompleted ? 1f : 0f;
                }
                onProgress?.Invoke(progress / tasks.Count);
                await Task.Yield();
            }
            
            return new List<T>(await Task.WhenAll(tasks));
        }
        
        /// <summary>
        /// Release asset by address
        /// </summary>
        public void ReleaseAsset(string address)
        {
            if (!handles.ContainsKey(address))
                return;
            
            refCounts[address]--;
            
            if (refCounts[address] <= 0)
            {
                Addressables.Release(handles[address]);
                handles.Remove(address);
                refCounts.Remove(address);
                Debug.Log($"Released asset: {address}");
            }
        }
        
        /// <summary>
        /// Release instantiated object
        /// </summary>
        public void ReleaseInstance(GameObject instance)
        {
            if (instance == null)
                return;
            
            string key = $"instance_{instance.GetInstanceID()}";
            
            if (handles.ContainsKey(key))
            {
                Addressables.ReleaseInstance(instance);
                handles.Remove(key);
                refCounts.Remove(key);
                Debug.Log($"Released instance: {instance.name}");
            }
            else
            {
                Destroy(instance);
            }
        }
        
        /// <summary>
        /// Release all loaded assets
        /// </summary>
        public void ReleaseAll()
        {
            foreach (var handle in handles.Values)
            {
                Addressables.Release(handle);
            }
            
            handles.Clear();
            refCounts.Clear();
            Debug.Log("Released all addressable assets");
        }
        
        /// <summary>
        /// Get memory usage of loaded assets
        /// </summary>
        public long GetMemoryUsage()
        {
            long totalMemory = 0;
            
            foreach (var handle in handles.Values)
            {
                if (handle.Result is UnityEngine.Object obj)
                {
                    totalMemory += UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(obj);
                }
            }
            
            return totalMemory;
        }
        
        /// <summary>
        /// Get count of loaded assets
        /// </summary>
        public int GetLoadedAssetCount()
        {
            return handles.Count;
        }
        
        private void OnDestroy()
        {
            ReleaseAll();
        }
    }
}'''
    
    def generate_content_catalog_manager(self) -> str:
        """
        Generate ContentCatalogManager for remote content updates
        
        Features:
        - Catalog updates
        - Remote content delivery
        - Version checking
        - Download management
        """
        
        return '''using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.ResourceManagement.AsyncOperations;
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Manages Addressables content catalogs and remote updates
    /// </summary>
    public class ContentCatalogManager : MonoBehaviour
    {
        [Header("Catalog Settings")]
        [SerializeField] private bool checkForUpdatesOnStartup = true;
        [SerializeField] private float updateCheckInterval = 300f; // 5 minutes
        
        [Header("Events")]
        public Action<string> OnCatalogUpdated;
        public Action<long> OnDownloadSizeCalculated;
        public Action<float> OnDownloadProgress;
        public Action OnUpdateComplete;
        
        private List<string> catalogsToUpdate = new List<string>();
        private float lastUpdateCheck = 0f;
        
        private void Start()
        {
            if (checkForUpdatesOnStartup)
            {
                CheckForCatalogUpdates();
            }
        }
        
        private void Update()
        {
            // Periodic update checks
            if (Time.time - lastUpdateCheck > updateCheckInterval)
            {
                lastUpdateCheck = Time.time;
                CheckForCatalogUpdates();
            }
        }
        
        /// <summary>
        /// Check for content catalog updates
        /// </summary>
        public async void CheckForCatalogUpdates()
        {
            Debug.Log("Checking for catalog updates...");
            
            try
            {
                var checkHandle = Addressables.CheckForCatalogUpdates(false);
                await checkHandle.Task;
                
                if (checkHandle.Status == AsyncOperationStatus.Succeeded)
                {
                    catalogsToUpdate = checkHandle.Result;
                    
                    if (catalogsToUpdate.Count > 0)
                    {
                        Debug.Log($"Found {catalogsToUpdate.Count} catalog updates!");
                        
                        // Calculate download size
                        await CalculateDownloadSize();
                    }
                    else
                    {
                        Debug.Log("No catalog updates available");
                    }
                }
                else
                {
                    Debug.LogError("Failed to check for catalog updates");
                }
                
                Addressables.Release(checkHandle);
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception checking for updates: {ex.Message}");
            }
        }
        
        /// <summary>
        /// Calculate download size for updates
        /// </summary>
        private async Task CalculateDownloadSize()
        {
            if (catalogsToUpdate.Count == 0)
                return;
            
            try
            {
                var sizeHandle = Addressables.GetDownloadSizeAsync(catalogsToUpdate);
                await sizeHandle.Task;
                
                if (sizeHandle.Status == AsyncOperationStatus.Succeeded)
                {
                    long downloadSize = sizeHandle.Result;
                    Debug.Log($"Update size: {FormatBytes(downloadSize)}");
                    
                    OnDownloadSizeCalculated?.Invoke(downloadSize);
                    
                    // Auto-download if size is reasonable (< 50 MB)
                    if (downloadSize < 50 * 1024 * 1024)
                    {
                        await DownloadCatalogUpdates();
                    }
                }
                
                Addressables.Release(sizeHandle);
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception calculating download size: {ex.Message}");
            }
        }
        
        /// <summary>
        /// Download and apply catalog updates
        /// </summary>
        public async Task DownloadCatalogUpdates()
        {
            if (catalogsToUpdate.Count == 0)
            {
                Debug.Log("No updates to download");
                return;
            }
            
            Debug.Log("Downloading catalog updates...");
            
            try
            {
                // Download dependencies
                var downloadHandle = Addressables.DownloadDependenciesAsync(catalogsToUpdate, Addressables.MergeMode.Union);
                
                while (!downloadHandle.IsDone)
                {
                    float progress = downloadHandle.PercentComplete;
                    OnDownloadProgress?.Invoke(progress);
                    await Task.Yield();
                }
                
                if (downloadHandle.Status == AsyncOperationStatus.Succeeded)
                {
                    Debug.Log("Download complete, updating catalogs...");
                    
                    // Update catalogs
                    var updateHandle = Addressables.UpdateCatalogs(catalogsToUpdate, false);
                    await updateHandle.Task;
                    
                    if (updateHandle.Status == AsyncOperationStatus.Succeeded)
                    {
                        foreach (var catalog in updateHandle.Result)
                        {
                            Debug.Log($"Updated catalog: {catalog.LocatorId}");
                            OnCatalogUpdated?.Invoke(catalog.LocatorId);
                        }
                        
                        catalogsToUpdate.Clear();
                        OnUpdateComplete?.Invoke();
                        
                        Debug.Log("All catalog updates applied successfully!");
                    }
                    
                    Addressables.Release(updateHandle);
                }
                else
                {
                    Debug.LogError("Failed to download catalog updates");
                }
                
                Addressables.Release(downloadHandle);
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception downloading updates: {ex.Message}");
            }
        }
        
        /// <summary>
        /// Pre-download specific labels
        /// </summary>
        public async Task PreloadContentByLabel(string label, Action<float> onProgress = null)
        {
            Debug.Log($"Preloading content with label: {label}");
            
            try
            {
                var downloadHandle = Addressables.DownloadDependenciesAsync(label);
                
                while (!downloadHandle.IsDone)
                {
                    float progress = downloadHandle.PercentComplete;
                    onProgress?.Invoke(progress);
                    await Task.Yield();
                }
                
                if (downloadHandle.Status == AsyncOperationStatus.Succeeded)
                {
                    Debug.Log($"Preloaded content: {label}");
                }
                else
                {
                    Debug.LogError($"Failed to preload: {label}");
                }
                
                Addressables.Release(downloadHandle);
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception preloading {label}: {ex.Message}");
            }
        }
        
        /// <summary>
        /// Get download size for specific label
        /// </summary>
        public async Task<long> GetDownloadSizeForLabel(string label)
        {
            try
            {
                var sizeHandle = Addressables.GetDownloadSizeAsync(label);
                await sizeHandle.Task;
                
                long size = 0;
                if (sizeHandle.Status == AsyncOperationStatus.Succeeded)
                {
                    size = sizeHandle.Result;
                }
                
                Addressables.Release(sizeHandle);
                return size;
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception getting download size: {ex.Message}");
                return 0;
            }
        }
        
        /// <summary>
        /// Clear downloaded content cache
        /// </summary>
        public void ClearCache()
        {
            Caching.ClearCache();
            Debug.Log("Cleared Addressables cache");
        }
        
        /// <summary>
        /// Get cache size
        /// </summary>
        public long GetCacheSize()
        {
            long totalSize = 0;
            
            var caches = Caching.GetAllCachePaths();
            foreach (var cache in caches)
            {
                totalSize += Caching.defaultCache.spaceOccupied;
            }
            
            return totalSize;
        }
        
        private string FormatBytes(long bytes)
        {
            string[] sizes = { "B", "KB", "MB", "GB" };
            double len = bytes;
            int order = 0;
            
            while (len >= 1024 && order < sizes.Length - 1)
            {
                order++;
                len = len / 1024;
            }
            
            return $"{len:0.##} {sizes[order]}";
        }
    }
}'''
    
    def generate_addressable_pool(self) -> str:
        """
        Generate AddressablePool for pooling addressable objects
        
        Features:
        - Object pooling with Addressables
        - Async spawning
        - Auto-expansion
        - Cleanup
        """
        
        return '''using UnityEngine;
using UnityEngine.AddressableAssets;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Object pool for Addressable assets
    /// </summary>
    public class AddressablePool : MonoBehaviour
    {
        [Header("Pool Settings")]
        [SerializeField] private string addressableKey;
        [SerializeField] private int initialSize = 10;
        [SerializeField] private int maxSize = 100;
        [SerializeField] private bool autoExpand = true;
        
        private Queue<GameObject> pool = new Queue<GameObject>();
        private HashSet<GameObject> activeObjects = new HashSet<GameObject>();
        private GameObject prefab;
        private Transform poolRoot;
        
        private async void Start()
        {
            await Initialize();
        }
        
        /// <summary>
        /// Initialize pool with addressable prefab
        /// </summary>
        public async Task Initialize()
        {
            // Create pool root
            poolRoot = new GameObject($"Pool_{addressableKey}").transform;
            poolRoot.SetParent(transform);
            
            // Load prefab
            prefab = await AddressableLoader.Instance.LoadAssetAsync<GameObject>(addressableKey);
            
            if (prefab == null)
            {
                Debug.LogError($"Failed to load addressable: {addressableKey}");
                return;
            }
            
            // Pre-instantiate objects
            for (int i = 0; i < initialSize; i++)
            {
                CreateNewObject();
            }
            
            Debug.Log($"Initialized pool: {addressableKey} with {initialSize} objects");
        }
        
        /// <summary>
        /// Spawn object from pool
        /// </summary>
        public GameObject Spawn(Vector3 position, Quaternion rotation)
        {
            GameObject obj = null;
            
            if (pool.Count > 0)
            {
                obj = pool.Dequeue();
            }
            else if (autoExpand && activeObjects.Count < maxSize)
            {
                obj = CreateNewObject();
            }
            else
            {
                Debug.LogWarning($"Pool exhausted: {addressableKey}");
                return null;
            }
            
            obj.transform.position = position;
            obj.transform.rotation = rotation;
            obj.SetActive(true);
            
            activeObjects.Add(obj);
            
            return obj;
        }
        
        /// <summary>
        /// Spawn at position
        /// </summary>
        public GameObject Spawn(Vector3 position)
        {
            return Spawn(position, Quaternion.identity);
        }
        
        /// <summary>
        /// Spawn with default transform
        /// </summary>
        public GameObject Spawn()
        {
            return Spawn(Vector3.zero, Quaternion.identity);
        }
        
        /// <summary>
        /// Return object to pool
        /// </summary>
        public void Despawn(GameObject obj)
        {
            if (obj == null || !activeObjects.Contains(obj))
                return;
            
            obj.SetActive(false);
            obj.transform.SetParent(poolRoot);
            
            activeObjects.Remove(obj);
            pool.Enqueue(obj);
        }
        
        /// <summary>
        /// Despawn after delay
        /// </summary>
        public async void DespawnAfterDelay(GameObject obj, float delay)
        {
            await Task.Delay((int)(delay * 1000));
            Despawn(obj);
        }
        
        /// <summary>
        /// Despawn all active objects
        /// </summary>
        public void DespawnAll()
        {
            List<GameObject> toReturn = new List<GameObject>(activeObjects);
            
            foreach (var obj in toReturn)
            {
                Despawn(obj);
            }
        }
        
        /// <summary>
        /// Clear entire pool
        /// </summary>
        public void Clear()
        {
            DespawnAll();
            
            while (pool.Count > 0)
            {
                GameObject obj = pool.Dequeue();
                Destroy(obj);
            }
            
            pool.Clear();
            activeObjects.Clear();
        }
        
        private GameObject CreateNewObject()
        {
            GameObject obj = Instantiate(prefab, poolRoot);
            obj.SetActive(false);
            pool.Enqueue(obj);
            return obj;
        }
        
        /// <summary>
        /// Get pool statistics
        /// </summary>
        public PoolStats GetStats()
        {
            return new PoolStats
            {
                AddressableKey = addressableKey,
                AvailableCount = pool.Count,
                ActiveCount = activeObjects.Count,
                TotalCount = pool.Count + activeObjects.Count,
                MaxSize = maxSize
            };
        }
        
        private void OnDestroy()
        {
            Clear();
            
            if (prefab != null)
            {
                AddressableLoader.Instance.ReleaseAsset(addressableKey);
            }
        }
    }
    
    [System.Serializable]
    public struct PoolStats
    {
        public string AddressableKey;
        public int AvailableCount;
        public int ActiveCount;
        public int TotalCount;
        public int MaxSize;
        
        public override string ToString()
        {
            return $"{AddressableKey}: {ActiveCount}/{TotalCount} active (Max: {MaxSize})";
        }
    }
}'''
    
    def generate_all_addressables(self) -> dict:
        """Generate all Addressables systems"""
        
        return {
            "AddressableLoader.cs": self.generate_addressable_loader(),
            "ContentCatalogManager.cs": self.generate_content_catalog_manager(),
            "AddressablePool.cs": self.generate_addressable_pool()
        }


if __name__ == "__main__":
    generator = AddressablesGenerator()
    
    print("Unity Asset Pipeline Intelligence - Addressables System")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. AddressableLoader - Async loading with handle management")
    print("  2. ContentCatalogManager - Remote content updates")
    print("  3. AddressablePool - Object pooling for addressables")
    print("\n" + "=" * 60)
