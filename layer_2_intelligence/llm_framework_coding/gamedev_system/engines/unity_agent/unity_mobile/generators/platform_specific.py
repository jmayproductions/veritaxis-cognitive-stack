"""
Platform-Specific System Generators for Unity Mobile
"""


class PlatformSpecificGenerator:
    """Generates platform-specific mobile systems"""
    
    @staticmethod
    def generate_platform_manager():
        """Generate PlatformManager - platform detection and specific features"""
        return """using UnityEngine;

/// <summary>
/// Platform detection and platform-specific functionality
/// </summary>
public class PlatformManager : MonoBehaviour
{
    public static PlatformManager Instance { get; private set; }
    
    public enum MobilePlatform
    {
        Android,
        iOS,
        Unknown
    }
    
    [Header("Platform Info")]
    public MobilePlatform CurrentPlatform { get; private set; }
    public string DeviceModel { get; private set; }
    public int SystemMemorySize { get; private set; }
    public int ProcessorCount { get; private set; }
    
    [Header("Features")]
    public bool supportsGyroscope;
    public bool supportsAccelerometer;
    public bool supportsVibration;
    public bool supportsLocationService;
    
    void Awake()
    {
        if (Instance == null) Instance = this;
        else { Destroy(gameObject); return; }
        
        DetectPlatform();
        DetectFeatures();
        GetDeviceInfo();
    }
    
    void DetectPlatform()
    {
        #if UNITY_ANDROID
        CurrentPlatform = MobilePlatform.Android;
        #elif UNITY_IOS
        CurrentPlatform = MobilePlatform.iOS;
        #else
        CurrentPlatform = MobilePlatform.Unknown;
        #endif
    }
    
    void DetectFeatures()
    {
        supportsGyroscope = SystemInfo.supportsGyroscope;
        supportsAccelerometer = SystemInfo.supportsAccelerometer;
        supportsVibration = SystemInfo.supportsVibration;
        supportsLocationService = SystemInfo.supportsLocationService;
    }
    
    void GetDeviceInfo()
    {
        DeviceModel = SystemInfo.deviceModel;
        SystemMemorySize = SystemInfo.systemMemorySize;
        ProcessorCount = SystemInfo.processorCount;
        
        Debug.Log($"Platform: {CurrentPlatform}");
        Debug.Log($"Device: {DeviceModel}");
        Debug.Log($"Memory: {SystemMemorySize} MB");
        Debug.Log($"Processors: {ProcessorCount}");
    }
    
    public bool IsAndroid()
    {
        return CurrentPlatform == MobilePlatform.Android;
    }
    
    public bool IsIOS()
    {
        return CurrentPlatform == MobilePlatform.iOS;
    }
    
    public void Vibrate()
    {
        if (supportsVibration)
        {
            Handheld.Vibrate();
        }
    }
    
    public void RequestNotificationPermission()
    {
        #if UNITY_IOS
        UnityEngine.iOS.NotificationServices.RegisterForNotifications(
            UnityEngine.iOS.NotificationType.Alert | 
            UnityEngine.iOS.NotificationType.Badge | 
            UnityEngine.iOS.NotificationType.Sound
        );
        #endif
    }
    
    public void SetScreenOrientation(ScreenOrientation orientation)
    {
        Screen.orientation = orientation;
    }
    
    public void SetScreenAlwaysOn(bool alwaysOn)
    {
        Screen.sleepTimeout = alwaysOn ? SleepTimeout.NeverSleep : SleepTimeout.SystemSetting;
    }
}
"""
    
    @staticmethod
    def generate_safe_area_handler():
        """Generate SafeAreaHandler - notch/safe area handling"""
        return """using UnityEngine;

/// <summary>
/// Handles safe area for devices with notches (iPhone X, etc.)
/// </summary>
[RequireComponent(typeof(RectTransform))]
public class SafeAreaHandler : MonoBehaviour
{
    [Header("Settings")]
    public bool conformX = true;
    public bool conformY = true;
    
    [Header("Debug")]
    public bool logDebugInfo = true;
    
    private RectTransform rectTransform;
    private Rect lastSafeArea;
    
    void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        ApplySafeArea();
    }
    
    void Update()
    {
        // Check if safe area changed (orientation change, etc.)
        if (lastSafeArea != Screen.safeArea)
        {
            ApplySafeArea();
        }
    }
    
    void ApplySafeArea()
    {
        Rect safeArea = Screen.safeArea;
        lastSafeArea = safeArea;
        
        Vector2 anchorMin = safeArea.position;
        Vector2 anchorMax = safeArea.position + safeArea.size;
        
        anchorMin.x /= Screen.width;
        anchorMin.y /= Screen.height;
        anchorMax.x /= Screen.width;
        anchorMax.y /= Screen.height;
        
        if (conformX)
        {
            rectTransform.anchorMin = new Vector2(anchorMin.x, rectTransform.anchorMin.y);
            rectTransform.anchorMax = new Vector2(anchorMax.x, rectTransform.anchorMax.y);
        }
        
        if (conformY)
        {
            rectTransform.anchorMin = new Vector2(rectTransform.anchorMin.x, anchorMin.y);
            rectTransform.anchorMax = new Vector2(rectTransform.anchorMax.x, anchorMax.y);
        }
        
        if (logDebugInfo)
        {
            Debug.Log($"Safe Area Applied: {safeArea}");
        }
    }
}
"""
    
    @staticmethod
    def generate_device_profile():
        """Generate DeviceProfiler - device capabilities profiling"""
        return """using UnityEngine;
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
"""
    
    @staticmethod
    def generate_all():
        """Generate all platform-specific systems"""
        return {
            'PlatformManager.cs': PlatformSpecificGenerator.generate_platform_manager(),
            'SafeAreaHandler.cs': PlatformSpecificGenerator.generate_safe_area_handler(),
            'DeviceProfiler.cs': PlatformSpecificGenerator.generate_device_profile(),
        }
