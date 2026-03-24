using UnityEngine;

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
