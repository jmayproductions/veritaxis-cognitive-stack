using UnityEngine;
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
