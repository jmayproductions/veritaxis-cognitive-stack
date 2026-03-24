using UnityEngine;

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
