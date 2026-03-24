using UnityEngine;
using UnityEngine.Profiling;
using System.Text;

/// <summary>
/// Comprehensive performance monitoring for mobile
/// </summary>
public class PerformanceMonitor : MonoBehaviour
{
    public static PerformanceMonitor Instance { get; private set; }
    
    [Header("Settings")]
    public bool trackFPS = true;
    public bool trackMemory = true;
    public bool trackBattery = true;
    public float updateInterval = 1f;
    
    [Header("Performance Data")]
    public float CurrentFPS { get; private set; }
    public long TotalMemoryMB { get; private set; }
    public long UsedMemoryMB { get; private set; }
    public float BatteryLevel { get; private set; }
    public BatteryStatus BatteryStatus { get; private set; }
    
    [Header("Thresholds")]
    public int lowFPSThreshold = 30;
    public long highMemoryThreshold = 1024; // MB
    public float lowBatteryThreshold = 0.2f;
    
    private float nextUpdateTime;
    private float[] fpsSamples = new float[60];
    private int sampleIndex;
    
    void Awake()
    {
        if (Instance == null) Instance = this;
        else Destroy(gameObject);
    }
    
    void Update()
    {
        // Collect FPS samples
        if (trackFPS)
        {
            fpsSamples[sampleIndex] = 1f / Time.unscaledDeltaTime;
            sampleIndex = (sampleIndex + 1) % fpsSamples.Length;
        }
        
        // Update metrics periodically
        if (Time.time >= nextUpdateTime)
        {
            UpdateMetrics();
            CheckPerformanceWarnings();
            nextUpdateTime = Time.time + updateInterval;
        }
    }
    
    void UpdateMetrics()
    {
        if (trackFPS)
        {
            CurrentFPS = CalculateAverageFPS();
        }
        
        if (trackMemory)
        {
            TotalMemoryMB = Profiler.GetTotalReservedMemoryLong() / (1024 * 1024);
            UsedMemoryMB = Profiler.GetTotalAllocatedMemoryLong() / (1024 * 1024);
        }
        
        if (trackBattery)
        {
            BatteryLevel = SystemInfo.batteryLevel;
            BatteryStatus = SystemInfo.batteryStatus;
        }
    }
    
    float CalculateAverageFPS()
    {
        float sum = 0f;
        foreach (float fps in fpsSamples)
            sum += fps;
        return sum / fpsSamples.Length;
    }
    
    void CheckPerformanceWarnings()
    {
        if (trackFPS && CurrentFPS < lowFPSThreshold)
        {
            Debug.LogWarning($"Low FPS detected: {CurrentFPS:F1}");
        }
        
        if (trackMemory && UsedMemoryMB > highMemoryThreshold)
        {
            Debug.LogWarning($"High memory usage: {UsedMemoryMB} MB");
        }
        
        if (trackBattery && BatteryLevel < lowBatteryThreshold && BatteryStatus != BatteryStatus.Charging)
        {
            Debug.LogWarning($"Low battery: {BatteryLevel * 100:F0}%");
        }
    }
    
    public string GetPerformanceReport()
    {
        StringBuilder sb = new StringBuilder();
        sb.AppendLine("=== PERFORMANCE REPORT ===");
        
        if (trackFPS)
            sb.AppendLine($"FPS: {CurrentFPS:F1}");
        
        if (trackMemory)
            sb.AppendLine($"Memory: {UsedMemoryMB}/{TotalMemoryMB} MB");
        
        if (trackBattery)
            sb.AppendLine($"Battery: {BatteryLevel * 100:F0}% ({BatteryStatus})");
        
        sb.AppendLine("========================");
        return sb.ToString();
    }
    
    public bool IsPerformanceGood()
    {
        return CurrentFPS >= lowFPSThreshold && 
               UsedMemoryMB < highMemoryThreshold;
    }
}
