"""
Unity Asset Pipeline Intelligence - Asset Bundle Management
Module #165

Generates Unity AssetBundle systems for traditional asset management:
- AssetBundle loading
- Bundle caching
- Dependency management
- Version control
- Memory optimization
"""


class AssetBundleGenerator:
    """Generate Unity C# code for AssetBundle management"""
    
    def __init__(self):
        self.namespace = "Game.AssetPipeline"
    
    def generate_bundle_loader(self) -> str:
        """
        Generate BundleLoader for AssetBundle management
        
        Features:
        - Load bundles from disk/web
        - Dependency resolution
        - Caching
        - Async loading
        - Memory management
        """
        
        return '''using UnityEngine;
using UnityEngine.Networking;
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;

namespace Game.AssetPipeline
{
    /// <summary>
    /// AssetBundle loader with dependency management and caching
    /// </summary>
    public class BundleLoader : MonoBehaviour
    {
        [Header("Bundle Settings")]
        [SerializeField] private string bundleServerURL = "https://yourgame.com/bundles/";
        [SerializeField] private string localBundlePath = "";
        [SerializeField] private bool useCache = true;
        [SerializeField] private int cacheVersion = 1;
        
        private static BundleLoader _instance;
        public static BundleLoader Instance
        {
            get
            {
                if (_instance == null)
                {
                    var go = new GameObject("BundleLoader");
                    _instance = go.AddComponent<BundleLoader>();
                    DontDestroyOnLoad(go);
                }
                return _instance;
            }
        }
        
        private Dictionary<string, AssetBundle> loadedBundles = new Dictionary<string, AssetBundle>();
        private Dictionary<string, int> bundleRefCounts = new Dictionary<string, int>();
        private AssetBundleManifest manifest;
        
        private void Awake()
        {
            if (string.IsNullOrEmpty(localBundlePath))
            {
                localBundlePath = Application.streamingAssetsPath + "/Bundles/";
            }
        }
        
        /// <summary>
        /// Load manifest bundle
        /// </summary>
        public async Task<bool> LoadManifest(string platform = "StandaloneWindows64")
        {
            try
            {
                string manifestPath = Path.Combine(localBundlePath, platform);
                
                AssetBundle manifestBundle = await LoadBundleFromPath(manifestPath);
                
                if (manifestBundle != null)
                {
                    manifest = manifestBundle.LoadAsset<AssetBundleManifest>("AssetBundleManifest");
                    manifestBundle.Unload(false);
                    
                    Debug.Log("Loaded AssetBundle manifest");
                    return true;
                }
                
                Debug.LogError("Failed to load manifest");
                return false;
            }
            catch (Exception ex)
            {
                Debug.LogError($"Exception loading manifest: {ex.Message}");
                return false;
            }
        }
        
        /// <summary>
        /// Load AssetBundle with dependencies
        /// </summary>
        public async Task<AssetBundle> LoadBundleAsync(string bundleName, bool loadDependencies = true)
        {
            // Already loaded
            if (loadedBundles.ContainsKey(bundleName))
            {
                bundleRefCounts[bundleName]++;
                return loadedBundles[bundleName];
            }
            
            // Load dependencies first
            if (loadDependencies && manifest != null)
            {
                string[] dependencies = manifest.GetAllDependencies(bundleName);
                
                foreach (string dependency in dependencies)
                {
                    await LoadBundleAsync(dependency, false);
                }
            }
            
            // Load bundle
            string bundlePath = Path.Combine(localBundlePath, bundleName);
            AssetBundle bundle = null;
            
            if (File.Exists(bundlePath))
            {
                bundle = await LoadBundleFromPath(bundlePath);
            }
            else
            {
                // Try loading from server
                bundle = await LoadBundleFromWeb(bundleName);
            }
            
            if (bundle != null)
            {
                loadedBundles[bundleName] = bundle;
                bundleRefCounts[bundleName] = 1;
                Debug.Log($"Loaded bundle: {bundleName}");
            }
            else
            {
                Debug.LogError($"Failed to load bundle: {bundleName}");
            }
            
            return bundle;
        }
        
        /// <summary>
        /// Load bundle from local path
        /// </summary>
        private async Task<AssetBundle> LoadBundleFromPath(string path)
        {
            var request = AssetBundle.LoadFromFileAsync(path);
            
            while (!request.isDone)
            {
                await Task.Yield();
            }
            
            return request.assetBundle;
        }
        
        /// <summary>
        /// Load bundle from web with caching
        /// </summary>
        private async Task<AssetBundle> LoadBundleFromWeb(string bundleName)
        {
            string url = bundleServerURL + bundleName;
            
            UnityWebRequest request;
            
            if (useCache)
            {
                request = UnityWebRequestAssetBundle.GetAssetBundle(url, (uint)cacheVersion, 0);
            }
            else
            {
                request = UnityWebRequestAssetBundle.GetAssetBundle(url);
            }
            
            var operation = request.SendWebRequest();
            
            while (!operation.isDone)
            {
                await Task.Yield();
            }
            
            if (request.result == UnityWebRequest.Result.Success)
            {
                return DownloadHandlerAssetBundle.GetContent(request);
            }
            else
            {
                Debug.LogError($"Failed to download bundle: {bundleName} - {request.error}");
                return null;
            }
        }
        
        /// <summary>
        /// Load asset from bundle
        /// </summary>
        public async Task<T> LoadAssetAsync<T>(string bundleName, string assetName) where T : UnityEngine.Object
        {
            AssetBundle bundle = await LoadBundleAsync(bundleName);
            
            if (bundle == null)
                return null;
            
            var request = bundle.LoadAssetAsync<T>(assetName);
            
            while (!request.isDone)
            {
                await Task.Yield();
            }
            
            return request.asset as T;
        }
        
        /// <summary>
        /// Load all assets from bundle
        /// </summary>
        public async Task<T[]> LoadAllAssetsAsync<T>(string bundleName) where T : UnityEngine.Object
        {
            AssetBundle bundle = await LoadBundleAsync(bundleName);
            
            if (bundle == null)
                return null;
            
            var request = bundle.LoadAllAssetsAsync<T>();
            
            while (!request.isDone)
            {
                await Task.Yield();
            }
            
            T[] assets = new T[request.allAssets.Length];
            for (int i = 0; i < request.allAssets.Length; i++)
            {
                assets[i] = request.allAssets[i] as T;
            }
            
            return assets;
        }
        
        /// <summary>
        /// Unload bundle
        /// </summary>
        public void UnloadBundle(string bundleName, bool unloadAllLoadedObjects = false)
        {
            if (!loadedBundles.ContainsKey(bundleName))
                return;
            
            bundleRefCounts[bundleName]--;
            
            if (bundleRefCounts[bundleName] <= 0)
            {
                loadedBundles[bundleName].Unload(unloadAllLoadedObjects);
                loadedBundles.Remove(bundleName);
                bundleRefCounts.Remove(bundleName);
                
                Debug.Log($"Unloaded bundle: {bundleName}");
            }
        }
        
        /// <summary>
        /// Unload all bundles
        /// </summary>
        public void UnloadAllBundles(bool unloadAllLoadedObjects = false)
        {
            foreach (var bundle in loadedBundles.Values)
            {
                bundle.Unload(unloadAllLoadedObjects);
            }
            
            loadedBundles.Clear();
            bundleRefCounts.Clear();
            
            Debug.Log("Unloaded all bundles");
        }
        
        /// <summary>
        /// Get loaded bundle count
        /// </summary>
        public int GetLoadedBundleCount()
        {
            return loadedBundles.Count;
        }
        
        /// <summary>
        /// Get memory usage
        /// </summary>
        public long GetMemoryUsage()
        {
            long totalMemory = 0;
            
            foreach (var bundle in loadedBundles.Values)
            {
                // Estimate from loaded assets
                foreach (var obj in bundle.LoadAllAssets())
                {
                    if (obj is UnityEngine.Object unityObj)
                    {
                        totalMemory += UnityEngine.Profiling.Profiler.GetRuntimeMemorySizeLong(unityObj);
                    }
                }
            }
            
            return totalMemory;
        }
        
        private void OnDestroy()
        {
            UnloadAllBundles(true);
        }
    }
}'''
    
    def generate_bundle_builder(self) -> str:
        """
        Generate BundleBuilder editor script for creating bundles
        
        Features:
        - Build bundles for multiple platforms
        - Compression options
        - Dependency tracking
        - Build reports
        """
        
        return '''#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System.IO;

namespace Game.AssetPipeline.Editor
{
    /// <summary>
    /// Editor tool for building AssetBundles
    /// </summary>
    public class BundleBuilder : EditorWindow
    {
        private BuildTarget buildTarget = BuildTarget.StandaloneWindows64;
        private BuildAssetBundleOptions buildOptions = BuildAssetBundleOptions.None;
        private string outputPath = "AssetBundles";
        
        [MenuItem("Tools/Asset Pipeline/Bundle Builder")]
        public static void ShowWindow()
        {
            var window = GetWindow<BundleBuilder>("Bundle Builder");
            window.minSize = new Vector2(400, 300);
        }
        
        private void OnGUI()
        {
            EditorGUILayout.LabelField("AssetBundle Builder", EditorStyles.boldLabel);
            EditorGUILayout.Space();
            
            // Build target
            buildTarget = (BuildTarget)EditorGUILayout.EnumPopup("Build Target", buildTarget);
            
            EditorGUILayout.Space();
            
            // Build options
            EditorGUILayout.LabelField("Build Options", EditorStyles.boldLabel);
            
            bool chunkBased = (buildOptions & BuildAssetBundleOptions.ChunkBasedCompression) != 0;
            chunkBased = EditorGUILayout.Toggle("Chunk Based Compression", chunkBased);
            SetOption(ref buildOptions, BuildAssetBundleOptions.ChunkBasedCompression, chunkBased);
            
            bool forceRebuild = (buildOptions & BuildAssetBundleOptions.ForceRebuildAssetBundle) != 0;
            forceRebuild = EditorGUILayout.Toggle("Force Rebuild", forceRebuild);
            SetOption(ref buildOptions, BuildAssetBundleOptions.ForceRebuildAssetBundle, forceRebuild);
            
            bool strictMode = (buildOptions & BuildAssetBundleOptions.StrictMode) != 0;
            strictMode = EditorGUILayout.Toggle("Strict Mode", strictMode);
            SetOption(ref buildOptions, BuildAssetBundleOptions.StrictMode, strictMode);
            
            bool dryRun = (buildOptions & BuildAssetBundleOptions.DryRunBuild) != 0;
            dryRun = EditorGUILayout.Toggle("Dry Run", dryRun);
            SetOption(ref buildOptions, BuildAssetBundleOptions.DryRunBuild, dryRun);
            
            EditorGUILayout.Space();
            
            // Output path
            EditorGUILayout.BeginHorizontal();
            outputPath = EditorGUILayout.TextField("Output Path", outputPath);
            if (GUILayout.Button("Browse", GUILayout.Width(60)))
            {
                string path = EditorUtility.OpenFolderPanel("Select Output Folder", outputPath, "");
                if (!string.IsNullOrEmpty(path))
                {
                    outputPath = path;
                }
            }
            EditorGUILayout.EndHorizontal();
            
            EditorGUILayout.Space(10);
            
            // Build button
            if (GUILayout.Button("Build AssetBundles", GUILayout.Height(40)))
            {
                BuildBundles();
            }
            
            EditorGUILayout.Space();
            
            if (GUILayout.Button("Clear Cache"))
            {
                Caching.ClearCache();
                Debug.Log("Cleared AssetBundle cache");
            }
        }
        
        private void BuildBundles()
        {
            // Create output directory
            string fullPath = Path.Combine(Application.dataPath, "../" + outputPath, buildTarget.ToString());
            
            if (!Directory.Exists(fullPath))
            {
                Directory.CreateDirectory(fullPath);
            }
            
            Debug.Log($"Building AssetBundles for {buildTarget}...");
            
            // Build bundles
            AssetBundleManifest manifest = BuildPipeline.BuildAssetBundles(
                fullPath,
                buildOptions,
                buildTarget
            );
            
            if (manifest != null)
            {
                string[] bundles = manifest.GetAllAssetBundles();
                
                Debug.Log($"Build complete! Created {bundles.Length} bundles:");
                foreach (string bundle in bundles)
                {
                    string bundlePath = Path.Combine(fullPath, bundle);
                    FileInfo info = new FileInfo(bundlePath);
                    Debug.Log($"  - {bundle} ({FormatBytes(info.Length)})");
                }
                
                EditorUtility.DisplayDialog(
                    "Build Complete",
                    $"Successfully built {bundles.Length} AssetBundles!\\nOutput: {fullPath}",
                    "OK"
                );
            }
            else
            {
                Debug.LogError("AssetBundle build failed!");
                EditorUtility.DisplayDialog("Build Failed", "Failed to build AssetBundles. Check console for errors.", "OK");
            }
        }
        
        private void SetOption(ref BuildAssetBundleOptions options, BuildAssetBundleOptions flag, bool value)
        {
            if (value)
                options |= flag;
            else
                options &= ~flag;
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
}
#endif'''
    
    def generate_bundle_cache_manager(self) -> str:
        """
        Generate BundleCacheManager for cache control
        
        Features:
        - Cache management
        - Version control
        - Cache size limits
        - Cleanup utilities
        """
        
        return '''using UnityEngine;
using System;
using System.Collections;
using System.IO;

namespace Game.AssetPipeline
{
    /// <summary>
    /// Manages AssetBundle caching and versioning
    /// </summary>
    public class BundleCacheManager : MonoBehaviour
    {
        [Header("Cache Settings")]
        [SerializeField] private long maxCacheSize = 500 * 1024 * 1024; // 500 MB
        [SerializeField] private bool autoCleanup = true;
        [SerializeField] private float cleanupInterval = 300f; // 5 minutes
        
        private float lastCleanupTime = 0f;
        
        private void Start()
        {
            // Configure cache settings
            Caching.compressionEnabled = true;
            
            if (autoCleanup)
            {
                StartCoroutine(AutoCleanupRoutine());
            }
        }
        
        private IEnumerator AutoCleanupRoutine()
        {
            while (true)
            {
                yield return new WaitForSeconds(cleanupInterval);
                
                if (GetCacheSize() > maxCacheSize)
                {
                    CleanOldestCachedBundles();
                }
            }
        }
        
        /// <summary>
        /// Get total cache size
        /// </summary>
        public long GetCacheSize()
        {
            return Caching.defaultCache.spaceOccupied;
        }
        
        /// <summary>
        /// Get cache usage percentage
        /// </summary>
        public float GetCacheUsagePercent()
        {
            long size = GetCacheSize();
            return (float)size / maxCacheSize * 100f;
        }
        
        /// <summary>
        /// Clear all cached bundles
        /// </summary>
        public void ClearCache()
        {
            Caching.ClearCache();
            Debug.Log("Cleared AssetBundle cache");
        }
        
        /// <summary>
        /// Clear cache for specific bundle
        /// </summary>
        public bool ClearCachedVersion(string bundleName, Hash128 hash)
        {
            return Caching.ClearCachedVersion(bundleName, hash);
        }
        
        /// <summary>
        /// Clean oldest cached bundles to free space
        /// </summary>
        public void CleanOldestCachedBundles()
        {
            Debug.Log("Cleaning oldest cached bundles...");
            
            long targetSize = maxCacheSize * 3 / 4; // Clean to 75% capacity
            long currentSize = GetCacheSize();
            
            if (currentSize <= targetSize)
            {
                Debug.Log("Cache within limits");
                return;
            }
            
            // Unity's cache doesn't provide direct access to cached items by age
            // In production, you'd track this yourself or use Addressables
            Caching.ClearCache();
            
            Debug.Log($"Cleared cache to free space");
        }
        
        /// <summary>
        /// Check if bundle is cached
        /// </summary>
        public bool IsCached(string bundleName, Hash128 hash)
        {
            return Caching.IsVersionCached(bundleName, hash);
        }
        
        /// <summary>
        /// Get all cache paths
        /// </summary>
        public void LogCacheInfo()
        {
            Debug.Log("Cache Information:");
            Debug.Log($"  Size: {FormatBytes(GetCacheSize())}");
            Debug.Log($"  Max: {FormatBytes(maxCacheSize)}");
            Debug.Log($"  Usage: {GetCacheUsagePercent():F1}%");
            Debug.Log($"  Compression: {Caching.compressionEnabled}");
            Debug.Log($"  Ready: {Caching.ready}");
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
    
    def generate_all_asset_bundles(self) -> dict:
        """Generate all AssetBundle systems"""
        
        return {
            "BundleLoader.cs": self.generate_bundle_loader(),
            "BundleBuilder.cs": self.generate_bundle_builder(),
            "BundleCacheManager.cs": self.generate_bundle_cache_manager()
        }


if __name__ == "__main__":
    generator = AssetBundleGenerator()
    
    print("Unity Asset Pipeline Intelligence - AssetBundle Management")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. BundleLoader - Load bundles with dependencies")
    print("  2. BundleBuilder - Editor tool for building bundles")
    print("  3. BundleCacheManager - Cache management and cleanup")
    print("\n" + "=" * 60)
