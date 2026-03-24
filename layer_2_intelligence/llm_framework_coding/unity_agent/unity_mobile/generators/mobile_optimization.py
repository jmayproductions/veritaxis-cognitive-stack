"""
Mobile Optimization System Generators for Unity
"""


class MobileOptimizationGenerator:
    """Generates mobile performance optimization systems"""
    
    @staticmethod
    def generate_graphics_optimizer():
        """Generate GraphicsOptimizer - dynamic graphics quality adjustment"""
        return """using UnityEngine;

/// <summary>
/// Automatic graphics quality adjustment for mobile performance
/// </summary>
public class GraphicsOptimizer : MonoBehaviour
{
    [Header("Performance Targets")]
    public int targetFPS = 60;
    public int minFPS = 30;
    
    [Header("Quality Settings")]
    public int maxQualityLevel = 5;
    public int minQualityLevel = 0;
    
    [Header("Monitoring")]
    public float checkInterval = 2f;
    public int sampleSize = 30;
    
    private float[] fpsSamples;
    private int sampleIndex;
    private float nextCheckTime;
    private int currentQualityLevel;
    
    void Start()
    {
        fpsSamples = new float[sampleSize];
        currentQualityLevel = QualitySettings.GetQualityLevel();
        Application.targetFrameRate = targetFPS;
        
        // Mobile-specific optimizations
        OptimizeForMobile();
    }
    
    void Update()
    {
        // Collect FPS samples
        fpsSamples[sampleIndex] = 1f / Time.unscaledDeltaTime;
        sampleIndex = (sampleIndex + 1) % sampleSize;
        
        // Check performance periodically
        if (Time.time >= nextCheckTime)
        {
            AdjustQuality();
            nextCheckTime = Time.time + checkInterval;
        }
    }
    
    void AdjustQuality()
    {
        float avgFPS = CalculateAverageFPS();
        
        if (avgFPS < minFPS && currentQualityLevel > minQualityLevel)
        {
            // Decrease quality
            currentQualityLevel--;
            QualitySettings.SetQualityLevel(currentQualityLevel);
            Debug.Log($"Quality decreased to {currentQualityLevel} (FPS: {avgFPS:F1})");
        }
        else if (avgFPS > targetFPS * 1.2f && currentQualityLevel < maxQualityLevel)
        {
            // Increase quality
            currentQualityLevel++;
            QualitySettings.SetQualityLevel(currentQualityLevel);
            Debug.Log($"Quality increased to {currentQualityLevel} (FPS: {avgFPS:F1})");
        }
    }
    
    float CalculateAverageFPS()
    {
        float sum = 0f;
        foreach (float fps in fpsSamples)
            sum += fps;
        return sum / fpsSamples.Length;
    }
    
    void OptimizeForMobile()
    {
        // Disable unnecessary features
        QualitySettings.vSyncCount = 0;
        Screen.sleepTimeout = SleepTimeout.NeverSleep;
        
        // Shadow optimization
        QualitySettings.shadowDistance = 20f;
        QualitySettings.shadowResolution = ShadowResolution.Low;
        
        // Reduce pixel light count
        QualitySettings.pixelLightCount = 1;
        
        // Disable real-time reflection probes
        QualitySettings.realtimeReflectionProbes = false;
    }
    
    public void SetQualityLevel(int level)
    {
        currentQualityLevel = Mathf.Clamp(level, minQualityLevel, maxQualityLevel);
        QualitySettings.SetQualityLevel(currentQualityLevel);
    }
}
"""
    
    @staticmethod
    def generate_object_pooler():
        """Generate ObjectPooler - efficient object pooling for mobile"""
        return """using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Object pooling system for mobile performance
/// </summary>
public class ObjectPooler : MonoBehaviour
{
    public static ObjectPooler Instance { get; private set; }
    
    [System.Serializable]
    public class Pool
    {
        public string tag;
        public GameObject prefab;
        public int size;
        public bool expandable = true;
    }
    
    [Header("Pools")]
    public List<Pool> pools;
    
    private Dictionary<string, Queue<GameObject>> poolDictionary;
    private Dictionary<string, Pool> poolSettings;
    
    void Awake()
    {
        if (Instance == null) Instance = this;
        else { Destroy(gameObject); return; }
        
        poolDictionary = new Dictionary<string, Queue<GameObject>>();
        poolSettings = new Dictionary<string, Pool>();
        
        foreach (Pool pool in pools)
        {
            Queue<GameObject> objectPool = new Queue<GameObject>();
            poolSettings[pool.tag] = pool;
            
            for (int i = 0; i < pool.size; i++)
            {
                GameObject obj = Instantiate(pool.prefab);
                obj.SetActive(false);
                obj.transform.SetParent(transform);
                objectPool.Enqueue(obj);
            }
            
            poolDictionary.Add(pool.tag, objectPool);
        }
    }
    
    public GameObject SpawnFromPool(string tag, Vector3 position, Quaternion rotation)
    {
        if (!poolDictionary.ContainsKey(tag))
        {
            Debug.LogWarning($"Pool with tag {tag} doesn't exist.");
            return null;
        }
        
        GameObject objectToSpawn;
        
        if (poolDictionary[tag].Count == 0)
        {
            // Pool is empty
            if (poolSettings[tag].expandable)
            {
                // Create new object
                objectToSpawn = Instantiate(poolSettings[tag].prefab);
                objectToSpawn.transform.SetParent(transform);
            }
            else
            {
                Debug.LogWarning($"Pool {tag} is empty and not expandable.");
                return null;
            }
        }
        else
        {
            objectToSpawn = poolDictionary[tag].Dequeue();
        }
        
        objectToSpawn.transform.position = position;
        objectToSpawn.transform.rotation = rotation;
        objectToSpawn.SetActive(true);
        
        return objectToSpawn;
    }
    
    public void ReturnToPool(string tag, GameObject obj)
    {
        if (!poolDictionary.ContainsKey(tag))
        {
            Debug.LogWarning($"Pool with tag {tag} doesn't exist.");
            Destroy(obj);
            return;
        }
        
        obj.SetActive(false);
        obj.transform.SetParent(transform);
        poolDictionary[tag].Enqueue(obj);
    }
    
    public void ClearPool(string tag)
    {
        if (!poolDictionary.ContainsKey(tag)) return;
        
        while (poolDictionary[tag].Count > 0)
        {
            GameObject obj = poolDictionary[tag].Dequeue();
            Destroy(obj);
        }
    }
    
    public void ClearAllPools()
    {
        foreach (var key in poolDictionary.Keys)
        {
            ClearPool(key);
        }
    }
}
"""
    
    @staticmethod
    def generate_memory_manager():
        """Generate MemoryManager - memory optimization for mobile"""
        return """using UnityEngine;
using System.Collections;

/// <summary>
/// Memory management and garbage collection optimization
/// </summary>
public class MemoryManager : MonoBehaviour
{
    public static MemoryManager Instance { get; private set; }
    
    [Header("Settings")]
    public bool autoGarbageCollection = true;
    public float gcInterval = 30f;
    public float memoryThreshold = 0.8f; // 80% memory usage
    
    [Header("Monitoring")]
    public bool showMemoryStats = true;
    
    private float nextGCTime;
    private long lastTotalMemory;
    
    void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }
    
    void Start()
    {
        if (autoGarbageCollection)
        {
            StartCoroutine(AutoGarbageCollect());
        }
    }
    
    void Update()
    {
        if (showMemoryStats)
        {
            CheckMemoryUsage();
        }
    }
    
    IEnumerator AutoGarbageCollect()
    {
        while (true)
        {
            yield return new WaitForSeconds(gcInterval);
            
            float memoryUsage = GetMemoryUsagePercentage();
            
            if (memoryUsage > memoryThreshold)
            {
                ForceGarbageCollection();
            }
        }
    }
    
    public void ForceGarbageCollection()
    {
        Debug.Log("Forcing garbage collection...");
        System.GC.Collect();
        Resources.UnloadUnusedAssets();
    }
    
    float GetMemoryUsagePercentage()
    {
        long totalMemory = System.GC.GetTotalMemory(false);
        long maxMemory = SystemInfo.systemMemorySize * 1024L * 1024L;
        return (float)totalMemory / maxMemory;
    }
    
    void CheckMemoryUsage()
    {
        long currentMemory = System.GC.GetTotalMemory(false);
        
        if (Time.frameCount % 60 == 0) // Log every 60 frames
        {
            float memoryMB = currentMemory / (1024f * 1024f);
            float deltaMemory = (currentMemory - lastTotalMemory) / (1024f * 1024f);
            
            Debug.Log($"Memory: {memoryMB:F2} MB (Delta: {deltaMemory:F2} MB)");
            lastTotalMemory = currentMemory;
        }
    }
    
    public void UnloadUnusedAssets()
    {
        Resources.UnloadUnusedAssets();
        Debug.Log("Unloaded unused assets");
    }
    
    void OnApplicationPause(bool pause)
    {
        if (pause)
        {
            // Clean up when app goes to background
            ForceGarbageCollection();
        }
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all mobile optimization systems"""
        return {
            'GraphicsOptimizer.cs': MobileOptimizationGenerator.generate_graphics_optimizer(),
            'ObjectPooler.cs': MobileOptimizationGenerator.generate_object_pooler(),
            'MemoryManager.cs': MobileOptimizationGenerator.generate_memory_manager(),
        }
