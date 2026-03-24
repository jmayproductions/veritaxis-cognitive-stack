using UnityEngine;
using System.Text;

/// <summary>
/// Device profiling and capability detection
/// </summary>
public class DeviceProfiler : MonoBehaviour
{
    [System.Serializable]
    public class DeviceProfile
    {
        public string deviceModel;
        public string operatingSystem;
        public int systemMemorySize;
        public int processorCount;
        public int graphicsMemorySize;
        public string graphicsDeviceName;
        public int maxTextureSize;
        public bool supportsComputeShaders;
        public bool supportsInstancing;
        public int screenWidth;
        public int screenHeight;
        public float screenDPI;
        public PerformanceTier tier;
    }
    
    public enum PerformanceTier
    {
        Low,
        Medium,
        High,
        VeryHigh
    }
    
    public static DeviceProfile CurrentProfile { get; private set; }
    
    [Header("Debug")]
    public bool logProfileOnStart = true;
    
    void Awake()
    {
        ProfileDevice();
        
        if (logProfileOnStart)
        {
            LogProfile();
        }
    }
    
    void ProfileDevice()
    {
        CurrentProfile = new DeviceProfile
        {
            deviceModel = SystemInfo.deviceModel,
            operatingSystem = SystemInfo.operatingSystem,
            systemMemorySize = SystemInfo.systemMemorySize,
            processorCount = SystemInfo.processorCount,
            graphicsMemorySize = SystemInfo.graphicsMemorySize,
            graphicsDeviceName = SystemInfo.graphicsDeviceName,
            maxTextureSize = SystemInfo.maxTextureSize,
            supportsComputeShaders = SystemInfo.supportsComputeShaders,
            supportsInstancing = SystemInfo.supportsInstancing,
            screenWidth = Screen.width,
            screenHeight = Screen.height,
            screenDPI = Screen.dpi,
            tier = DeterminePerformanceTier()
        };
    }
    
    PerformanceTier DeterminePerformanceTier()
    {
        int score = 0;
        
        // Memory score
        if (CurrentProfile.systemMemorySize >= 6000) score += 3;
        else if (CurrentProfile.systemMemorySize >= 4000) score += 2;
        else if (CurrentProfile.systemMemorySize >= 2000) score += 1;
        
        // Processor score
        if (CurrentProfile.processorCount >= 8) score += 3;
        else if (CurrentProfile.processorCount >= 4) score += 2;
        else if (CurrentProfile.processorCount >= 2) score += 1;
        
        // Graphics features
        if (CurrentProfile.supportsComputeShaders) score += 2;
        if (CurrentProfile.supportsInstancing) score += 1;
        
        // Resolution score
        int totalPixels = CurrentProfile.screenWidth * CurrentProfile.screenHeight;
        if (totalPixels >= 2073600) score += 2; // 1080p+
        else if (totalPixels >= 921600) score += 1; // 720p+
        
        // Determine tier
        if (score >= 10) return PerformanceTier.VeryHigh;
        else if (score >= 7) return PerformanceTier.High;
        else if (score >= 4) return PerformanceTier.Medium;
        else return PerformanceTier.Low;
    }
    
    void LogProfile()
    {
        StringBuilder sb = new StringBuilder();
        sb.AppendLine("=== DEVICE PROFILE ===");
        sb.AppendLine($"Model: {CurrentProfile.deviceModel}");
        sb.AppendLine($"OS: {CurrentProfile.operatingSystem}");
        sb.AppendLine($"Memory: {CurrentProfile.systemMemorySize} MB");
        sb.AppendLine($"Processors: {CurrentProfile.processorCount}");
        sb.AppendLine($"GPU: {CurrentProfile.graphicsDeviceName}");
        sb.AppendLine($"VRAM: {CurrentProfile.graphicsMemorySize} MB");
        sb.AppendLine($"Resolution: {CurrentProfile.screenWidth}x{CurrentProfile.screenHeight}");
        sb.AppendLine($"DPI: {CurrentProfile.screenDPI}");
        sb.AppendLine($"Performance Tier: {CurrentProfile.tier}");
        sb.AppendLine("=====================");
        
        Debug.Log(sb.ToString());
    }
    
    public static bool IsHighEndDevice()
    {
        return CurrentProfile.tier >= PerformanceTier.High;
    }
    
    public static bool IsLowEndDevice()
    {
        return CurrentProfile.tier == PerformanceTier.Low;
    }
}
