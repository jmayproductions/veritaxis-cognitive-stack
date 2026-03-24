"""
Unity Performance Optimization Intelligence - Memory Optimization
Module #166

Generates Unity C# code for memory optimization:
- Memory pool manager
- Object pooling
- Asset unloading
- Garbage collection control
- Memory leak detection
"""


class MemoryOptimizationGenerator:
    """Generate Unity C# code for memory optimization"""
    
    def __init__(self):
        self.namespace = "Game.Performance"
    
    def generate_memory_manager(self) -> str:
        """
        Generate MemoryManager for memory optimization
        
        Features:
        - Memory monitoring
        - Asset unloading
        - GC control
        - Memory warnings
        """
        
        return '''using UnityEngine;
using UnityEngine.Profiling;
using System.Collections;
using System.Collections.Generic;

namespace Game.Performance
{
    /// <summary>
    /// Manages memory optimization and garbage collection
    /// </summary>
    public class MemoryManager : MonoBehaviour
    {
        [Header("Memory Settings")]
        [SerializeField] private long warningThresholdMB = 512;
        [SerializeField] private long criticalThresholdMB = 768;
        [SerializeField] private float memoryCheckInterval = 2f;
        
        [Header("GC Settings")]
        [SerializeField] private bool autoGC = true;
        [SerializeField] private float gcInterval = 60f;
        [SerializeField] private long gcMemoryThreshold = 100 * 1024 * 1024; // 100 MB
        
        [Header("Asset Unloading")]
        [SerializeField] private bool autoUnloadAssets = true;
        [SerializeField] private float unloadInterval = 120f;
        
        private static MemoryManager instance;
        public static MemoryManager Instance
        {
            get
            {
                if (instance == null)
                {
                    GameObject go = new GameObject("MemoryManager");
                    instance = go.AddComponent<MemoryManager>();
                    DontDestroyOnLoad(go);
                }
                return instance;
            }
        }
        
        private long lastTotalMemory = 0;
        private long currentTotalMemory = 0;
        private long peakMemory = 0;
        
        public System.Action<MemoryWarningLevel> OnMemoryWarning;
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
            DontDestroyOnLoad(gameObject);
        }
        
        private void Start()
        {
            StartCoroutine(MonitorMemory());
            
            if (autoGC)
                StartCoroutine(AutoGarbageCollect());
            
            if (autoUnloadAssets)
                StartCoroutine(AutoUnloadAssets());
        }
        
        private IEnumerator MonitorMemory()
        {
            while (true)
            {
                yield return new WaitForSeconds(memoryCheckInterval);
                
                lastTotalMemory = currentTotalMemory;
                currentTotalMemory = Profiler.GetTotalAllocatedMemoryLong();
                
                if (currentTotalMemory > peakMemory)
                    peakMemory = currentTotalMemory;
                
                CheckMemoryThresholds();
            }
        }
        
        private void CheckMemoryThresholds()
        {
            long memoryMB = currentTotalMemory / 1024 / 1024;
            
            if (memoryMB > criticalThresholdMB)
            {
                Debug.LogWarning($"CRITICAL memory usage: {memoryMB} MB");
                OnMemoryWarning?.Invoke(MemoryWarningLevel.Critical);
                
                // Emergency cleanup
                ForceCleanup();
            }
            else if (memoryMB > warningThresholdMB)
            {
                Debug.LogWarning($"High memory usage: {memoryMB} MB");
                OnMemoryWarning?.Invoke(MemoryWarningLevel.Warning);
            }
        }
        
        private IEnumerator AutoGarbageCollect()
        {
            while (true)
            {
                yield return new WaitForSeconds(gcInterval);
                
                long memoryDelta = currentTotalMemory - lastTotalMemory;
                
                if (memoryDelta > gcMemoryThreshold)
                {
                    Debug.Log($"Auto GC triggered (delta: {memoryDelta / 1024 / 1024} MB)");
                    ForceGarbageCollection();
                }
            }
        }
        
        private IEnumerator AutoUnloadAssets()
        {
            while (true)
            {
                yield return new WaitForSeconds(unloadInterval);
                
                Debug.Log("Auto unloading unused assets");
                UnloadUnusedAssets();
            }
        }
        
        /// <summary>
        /// Force garbage collection
        /// </summary>
        public void ForceGarbageCollection()
        {
            long beforeGC = Profiler.GetTotalAllocatedMemoryLong();
            
            System.GC.Collect();
            System.GC.WaitForPendingFinalizers();
            System.GC.Collect();
            
            long afterGC = Profiler.GetTotalAllocatedMemoryLong();
            long freed = beforeGC - afterGC;
            
            Debug.Log($"GC freed {freed / 1024 / 1024} MB");
        }
        
        /// <summary>
        /// Unload unused assets asynchronously
        /// </summary>
        public AsyncOperation UnloadUnusedAssets()
        {
            return Resources.UnloadUnusedAssets();
        }
        
        /// <summary>
        /// Force emergency cleanup
        /// </summary>
        public void ForceCleanup()
        {
            Debug.LogWarning("Forcing emergency memory cleanup!");
            
            // Unload assets
            Resources.UnloadUnusedAssets();
            
            // Clear object pools
            ObjectPool.ClearAllPools();
            
            // Force GC
            ForceGarbageCollection();
        }
        
        /// <summary>
        /// Get current memory statistics
        /// </summary>
        public MemoryStats GetMemoryStats()
        {
            return new MemoryStats
            {
                TotalMemory = Profiler.GetTotalAllocatedMemoryLong(),
                MonoMemory = Profiler.GetMonoUsedSizeLong(),
                MonoHeap = Profiler.GetMonoHeapSizeLong(),
                TempMemory = Profiler.GetTempAllocatorSize(),
                GfxMemory = Profiler.GetAllocatedMemoryForGraphicsDriver(),
                PeakMemory = peakMemory
            };
        }
        
        /// <summary>
        /// Get formatted memory report
        /// </summary>
        public string GetMemoryReport()
        {
            MemoryStats stats = GetMemoryStats();
            
            return $@"MEMORY REPORT
=============
Total:    {stats.TotalMemory / 1024 / 1024} MB
Mono:     {stats.MonoMemory / 1024 / 1024} MB
Heap:     {stats.MonoHeap / 1024 / 1024} MB
Temp:     {stats.TempMemory / 1024 / 1024} MB
GFX:      {stats.GfxMemory / 1024 / 1024} MB
Peak:     {stats.PeakMemory / 1024 / 1024} MB";
        }
    }
    
    public enum MemoryWarningLevel
    {
        Normal,
        Warning,
        Critical
    }
    
    [System.Serializable]
    public struct MemoryStats
    {
        public long TotalMemory;
        public long MonoMemory;
        public long MonoHeap;
        public long TempMemory;
        public long GfxMemory;
        public long PeakMemory;
        
        public long TotalMB => TotalMemory / 1024 / 1024;
        
        public override string ToString()
        {
            return $"Total: {TotalMB} MB, Mono: {MonoMemory / 1024 / 1024} MB, GFX: {GfxMemory / 1024 / 1024} MB";
        }
    }
}'''
    
    def generate_object_pool(self) -> str:
        """
        Generate ObjectPool for object reuse
        
        Features:
        - Generic pooling
        - Automatic expansion
        - Prewarming
        - Multiple pool management
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;

namespace Game.Performance
{
    /// <summary>
    /// Generic object pooling system to reduce allocations
    /// </summary>
    public class ObjectPool : MonoBehaviour
    {
        private static Dictionary<string, ObjectPool> pools = new Dictionary<string, ObjectPool>();
        
        [Header("Pool Settings")]
        [SerializeField] private GameObject prefab;
        [SerializeField] private int initialSize = 10;
        [SerializeField] private int maxSize = 100;
        [SerializeField] private bool autoExpand = true;
        [SerializeField] private bool prewarm = true;
        
        private Queue<GameObject> availableObjects = new Queue<GameObject>();
        private HashSet<GameObject> activeObjects = new HashSet<GameObject>();
        private Transform poolParent;
        
        private void Awake()
        {
            poolParent = new GameObject($"{prefab.name}_Pool").transform;
            poolParent.SetParent(transform);
            
            if (prewarm)
                Prewarm();
        }
        
        /// <summary>
        /// Create or get existing pool for prefab
        /// </summary>
        public static ObjectPool GetPool(GameObject prefab, int initialSize = 10)
        {
            string key = prefab.name;
            
            if (!pools.ContainsKey(key))
            {
                GameObject poolGO = new GameObject($"Pool_{prefab.name}");
                ObjectPool pool = poolGO.AddComponent<ObjectPool>();
                pool.prefab = prefab;
                pool.initialSize = initialSize;
                pools[key] = pool;
            }
            
            return pools[key];
        }
        
        /// <summary>
        /// Prewarm pool with initial objects
        /// </summary>
        public void Prewarm()
        {
            for (int i = 0; i < initialSize; i++)
            {
                GameObject obj = CreateNewObject();
                obj.SetActive(false);
                availableObjects.Enqueue(obj);
            }
            
            Debug.Log($"Prewarmed pool '{prefab.name}' with {initialSize} objects");
        }
        
        private GameObject CreateNewObject()
        {
            GameObject obj = Instantiate(prefab, poolParent);
            obj.name = $"{prefab.name}_{availableObjects.Count + activeObjects.Count}";
            
            // Add pooled object component
            PooledObject pooled = obj.GetComponent<PooledObject>();
            if (pooled == null)
                pooled = obj.AddComponent<PooledObject>();
            pooled.Pool = this;
            
            return obj;
        }
        
        /// <summary>
        /// Spawn object from pool
        /// </summary>
        public GameObject Spawn(Vector3 position, Quaternion rotation, Transform parent = null)
        {
            GameObject obj;
            
            if (availableObjects.Count > 0)
            {
                obj = availableObjects.Dequeue();
            }
            else if (autoExpand && activeObjects.Count < maxSize)
            {
                obj = CreateNewObject();
            }
            else
            {
                Debug.LogWarning($"Pool '{prefab.name}' exhausted!");
                return null;
            }
            
            obj.transform.position = position;
            obj.transform.rotation = rotation;
            obj.transform.SetParent(parent);
            obj.SetActive(true);
            
            activeObjects.Add(obj);
            
            // Notify pooled object
            PooledObject pooled = obj.GetComponent<PooledObject>();
            if (pooled != null)
                pooled.OnSpawn();
            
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
        /// Spawn at origin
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
            if (!activeObjects.Contains(obj))
            {
                Debug.LogWarning($"Object {obj.name} not from this pool!");
                return;
            }
            
            activeObjects.Remove(obj);
            
            // Notify pooled object
            PooledObject pooled = obj.GetComponent<PooledObject>();
            if (pooled != null)
                pooled.OnDespawn();
            
            obj.SetActive(false);
            obj.transform.SetParent(poolParent);
            availableObjects.Enqueue(obj);
        }
        
        /// <summary>
        /// Despawn after delay
        /// </summary>
        public void DespawnAfter(GameObject obj, float delay)
        {
            StartCoroutine(DespawnCoroutine(obj, delay));
        }
        
        private System.Collections.IEnumerator DespawnCoroutine(GameObject obj, float delay)
        {
            yield return new WaitForSeconds(delay);
            Despawn(obj);
        }
        
        /// <summary>
        /// Despawn all active objects
        /// </summary>
        public void DespawnAll()
        {
            List<GameObject> objects = new List<GameObject>(activeObjects);
            foreach (GameObject obj in objects)
            {
                Despawn(obj);
            }
        }
        
        /// <summary>
        /// Clear and destroy all pool objects
        /// </summary>
        public void Clear()
        {
            DespawnAll();
            
            while (availableObjects.Count > 0)
            {
                GameObject obj = availableObjects.Dequeue();
                Destroy(obj);
            }
            
            Debug.Log($"Cleared pool '{prefab.name}'");
        }
        
        /// <summary>
        /// Get pool statistics
        /// </summary>
        public PoolStats GetStats()
        {
            return new PoolStats
            {
                PrefabName = prefab.name,
                Available = availableObjects.Count,
                Active = activeObjects.Count,
                Total = availableObjects.Count + activeObjects.Count,
                MaxSize = maxSize
            };
        }
        
        /// <summary>
        /// Clear all pools
        /// </summary>
        public static void ClearAllPools()
        {
            foreach (var pool in pools.Values)
            {
                if (pool != null)
                    pool.Clear();
            }
            
            Debug.Log($"Cleared {pools.Count} object pools");
        }
        
        private void OnDestroy()
        {
            Clear();
            pools.Remove(prefab.name);
        }
    }
    
    /// <summary>
    /// Component attached to pooled objects
    /// </summary>
    public class PooledObject : MonoBehaviour
    {
        public ObjectPool Pool { get; set; }
        
        public System.Action OnSpawnAction;
        public System.Action OnDespawnAction;
        
        public void OnSpawn()
        {
            OnSpawnAction?.Invoke();
        }
        
        public void OnDespawn()
        {
            OnDespawnAction?.Invoke();
        }
        
        /// <summary>
        /// Return this object to its pool
        /// </summary>
        public void ReturnToPool()
        {
            if (Pool != null)
                Pool.Despawn(gameObject);
            else
                Destroy(gameObject);
        }
        
        /// <summary>
        /// Return to pool after delay
        /// </summary>
        public void ReturnToPoolAfter(float delay)
        {
            if (Pool != null)
                Pool.DespawnAfter(gameObject, delay);
            else
                Destroy(gameObject, delay);
        }
    }
    
    [System.Serializable]
    public struct PoolStats
    {
        public string PrefabName;
        public int Available;
        public int Active;
        public int Total;
        public int MaxSize;
        
        public float UsagePercent => Total > 0 ? (float)Active / Total * 100 : 0;
        
        public override string ToString()
        {
            return $"{PrefabName}: {Active}/{Total} active ({UsagePercent:F1}%)";
        }
    }
}'''
    
    def generate_leak_detector(self) -> str:
        """
        Generate LeakDetector for memory leak detection
        
        Features:
        - Object tracking
        - Reference counting
        - Leak reporting
        - Automatic cleanup
        """
        
        return '''using UnityEngine;
using System.Collections.Generic;
using System.Linq;
using System.Text;

namespace Game.Performance
{
    /// <summary>
    /// Detects memory leaks and unreleased resources
    /// </summary>
    public class LeakDetector : MonoBehaviour
    {
        [Header("Detection Settings")]
        [SerializeField] private bool autoDetect = true;
        [SerializeField] private float detectionInterval = 30f;
        [SerializeField] private int leakThreshold = 100;
        
        private Dictionary<System.Type, int> objectCounts = new Dictionary<System.Type, int>();
        private Dictionary<System.Type, int> previousCounts = new Dictionary<System.Type, int>();
        private List<LeakReport> leaks = new List<LeakReport>();
        
        public System.Action<List<LeakReport>> OnLeaksDetected;
        
        private void Start()
        {
            if (autoDetect)
                InvokeRepeating(nameof(DetectLeaks), detectionInterval, detectionInterval);
        }
        
        /// <summary>
        /// Detect memory leaks
        /// </summary>
        public void DetectLeaks()
        {
            previousCounts = new Dictionary<System.Type, int>(objectCounts);
            objectCounts.Clear();
            leaks.Clear();
            
            // Count all Unity objects
            CountObjects<GameObject>();
            CountObjects<Transform>();
            CountObjects<Texture>();
            CountObjects<Material>();
            CountObjects<Mesh>();
            CountObjects<AudioClip>();
            CountObjects<AnimationClip>();
            CountObjects<Shader>();
            
            // Compare with previous counts
            foreach (var kvp in objectCounts)
            {
                System.Type type = kvp.Key;
                int currentCount = kvp.Value;
                int previousCount = previousCounts.ContainsKey(type) ? previousCounts[type] : 0;
                int delta = currentCount - previousCount;
                
                if (delta > leakThreshold)
                {
                    LeakReport report = new LeakReport
                    {
                        Type = type.Name,
                        CurrentCount = currentCount,
                        PreviousCount = previousCount,
                        Delta = delta,
                        Severity = GetSeverity(delta)
                    };
                    
                    leaks.Add(report);
                    Debug.LogWarning($"Potential leak: {report.Type} +{delta} objects");
                }
            }
            
            if (leaks.Count > 0)
            {
                string report = GenerateReport();
                Debug.LogWarning(report);
                OnLeaksDetected?.Invoke(leaks);
            }
        }
        
        private void CountObjects<T>() where T : Object
        {
            T[] objects = Resources.FindObjectsOfTypeAll<T>();
            objectCounts[typeof(T)] = objects.Length;
        }
        
        private LeakSeverity GetSeverity(int delta)
        {
            if (delta > 500) return LeakSeverity.Critical;
            if (delta > 200) return LeakSeverity.High;
            if (delta > 100) return LeakSeverity.Medium;
            return LeakSeverity.Low;
        }
        
        private string GenerateReport()
        {
            StringBuilder sb = new StringBuilder();
            
            sb.AppendLine("=== MEMORY LEAK REPORT ===");
            sb.AppendLine($"Time: {System.DateTime.Now:yyyy-MM-dd HH:mm:ss}");
            sb.AppendLine($"Leaks Detected: {leaks.Count}");
            sb.AppendLine();
            
            var critical = leaks.Where(l => l.Severity == LeakSeverity.Critical).ToList();
            var high = leaks.Where(l => l.Severity == LeakSeverity.High).ToList();
            var medium = leaks.Where(l => l.Severity == LeakSeverity.Medium).ToList();
            var low = leaks.Where(l => l.Severity == LeakSeverity.Low).ToList();
            
            if (critical.Count > 0)
            {
                sb.AppendLine($"CRITICAL ({critical.Count}):");
                foreach (var leak in critical)
                    sb.AppendLine($"  • {leak.Type}: {leak.PreviousCount} → {leak.CurrentCount} (+{leak.Delta})");
                sb.AppendLine();
            }
            
            if (high.Count > 0)
            {
                sb.AppendLine($"HIGH ({high.Count}):");
                foreach (var leak in high)
                    sb.AppendLine($"  • {leak.Type}: {leak.PreviousCount} → {leak.CurrentCount} (+{leak.Delta})");
                sb.AppendLine();
            }
            
            if (medium.Count > 0)
            {
                sb.AppendLine($"MEDIUM ({medium.Count}):");
                foreach (var leak in medium)
                    sb.AppendLine($"  • {leak.Type}: {leak.PreviousCount} → {leak.CurrentCount} (+{leak.Delta})");
                sb.AppendLine();
            }
            
            if (low.Count > 0)
            {
                sb.AppendLine($"LOW ({low.Count}):");
                foreach (var leak in low)
                    sb.AppendLine($"  • {leak.Type}: {leak.PreviousCount} → {leak.CurrentCount} (+{leak.Delta})");
            }
            
            sb.AppendLine("\nRECOMMENDATIONS:");
            sb.AppendLine("  • Use object pooling for frequently created objects");
            sb.AppendLine("  • Explicitly unload unused assets via Resources.UnloadUnusedAssets()");
            sb.AppendLine("  • Check for circular references preventing garbage collection");
            sb.AppendLine("  • Use Addressables for better asset lifecycle management");
            
            sb.AppendLine("\n========================");
            
            return sb.ToString();
        }
        
        /// <summary>
        /// Get current object counts
        /// </summary>
        public Dictionary<System.Type, int> GetObjectCounts()
        {
            return new Dictionary<System.Type, int>(objectCounts);
        }
        
        /// <summary>
        /// Get detected leaks
        /// </summary>
        public List<LeakReport> GetLeaks()
        {
            return new List<LeakReport>(leaks);
        }
        
        /// <summary>
        /// Reset tracking
        /// </summary>
        public void Reset()
        {
            objectCounts.Clear();
            previousCounts.Clear();
            leaks.Clear();
        }
    }
    
    public enum LeakSeverity
    {
        Low,
        Medium,
        High,
        Critical
    }
    
    [System.Serializable]
    public struct LeakReport
    {
        public string Type;
        public int CurrentCount;
        public int PreviousCount;
        public int Delta;
        public LeakSeverity Severity;
        
        public override string ToString()
        {
            return $"[{Severity}] {Type}: +{Delta} objects ({PreviousCount} → {CurrentCount})";
        }
    }
}'''
    
    def generate_all_memory(self) -> dict:
        """Generate all memory optimization systems"""
        
        return {
            "MemoryManager.cs": self.generate_memory_manager(),
            "ObjectPool.cs": self.generate_object_pool(),
            "LeakDetector.cs": self.generate_leak_detector()
        }


if __name__ == "__main__":
    generator = MemoryOptimizationGenerator()
    
    print("Unity Performance Optimization Intelligence - Memory Optimization")
    print("=" * 60)
    print("\nGenerating systems:")
    print("  1. MemoryManager - Memory monitoring and GC control")
    print("  2. ObjectPool - Generic object pooling")
    print("  3. LeakDetector - Memory leak detection")
    print("\n" + "=" * 60)
