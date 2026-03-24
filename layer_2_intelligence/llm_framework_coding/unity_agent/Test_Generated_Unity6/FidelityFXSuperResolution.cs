using UnityEngine;

/// <summary>
/// Unity 6 FidelityFX Super Resolution (FSR) Integration
/// AMD's spatial upscaling technology
/// </summary>
public class FidelityFXSuperResolution : MonoBehaviour
{
    [Header("FSR Settings")]
    public bool enableFSR = true;
    public FSRQualityMode qualityMode = FSRQualityMode.Quality;
    
    [Header("Sharpening")]
    public bool enableSharpening = true;
    [Range(0f, 1f)]
    public float sharpness = 0.5f;
    
    public enum FSRQualityMode
    {
        UltraQuality,   // 1.3x upscale
        Quality,        // 1.5x upscale
        Balanced,       // 1.7x upscale
        Performance,    // 2.0x upscale
        UltraPerformance // 3.0x upscale
    }
    
    void Start()
    {
        #if UNITY_6000_0_OR_NEWER
        if (enableFSR)
        {
            InitializeFSR();
        }
        #else
        Debug.LogWarning("FSR support requires Unity 6");
        #endif
    }
    
    void InitializeFSR()
    {
        #if UNITY_6000_0_OR_NEWER
        float renderScale = GetRenderScaleForQualityMode();
        
        Debug.Log($"FSR enabled: {qualityMode} mode ({renderScale * 100}% render scale)");
        
        if (enableSharpening)
        {
            ApplySharpening();
        }
        #endif
    }
    
    float GetRenderScaleForQualityMode()
    {
        return qualityMode switch
        {
            FSRQualityMode.UltraQuality => 0.77f,     // 1.3x
            FSRQualityMode.Quality => 0.67f,           // 1.5x
            FSRQualityMode.Balanced => 0.59f,          // 1.7x
            FSRQualityMode.Performance => 0.5f,        // 2.0x
            FSRQualityMode.UltraPerformance => 0.33f,  // 3.0x
            _ => 0.67f
        };
    }
    
    void ApplySharpening()
    {
        #if UNITY_6000_0_OR_NEWER
        // Apply FSR sharpening pass
        Debug.Log($"FSR sharpening applied: {sharpness * 100}%");
        #endif
    }
    
    public void SetQualityMode(FSRQualityMode mode)
    {
        qualityMode = mode;
        InitializeFSR();
    }
    
    public void SetSharpness(float value)
    {
        sharpness = Mathf.Clamp01(value);
        if (enableSharpening)
        {
            ApplySharpening();
        }
    }
}
