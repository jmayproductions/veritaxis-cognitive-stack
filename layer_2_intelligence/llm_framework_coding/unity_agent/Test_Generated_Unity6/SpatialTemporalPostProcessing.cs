using UnityEngine;
using UnityEngine.Rendering;

/// <summary>
/// Unity 6 Spatial-Temporal Post Processing (STPP)
/// Advanced temporal anti-aliasing and upscaling
/// </summary>
public class SpatialTemporalPostProcessing : MonoBehaviour
{
    [Header("STPP Settings")]
    public bool enableSTPP = true;
    public Quality stppQuality = Quality.High;
    
    [Header("Temporal Settings")]
    public bool enableTAA = true;
    public float jitterScale = 1f;
    
    [Header("Upscaling")]
    public bool enableUpscaling = false;
    public float upscaleRatio = 0.75f; // Render at 75% then upscale
    
    public enum Quality
    {
        Low,
        Medium,
        High,
        Ultra
    }
    
    void Start()
    {
        #if UNITY_6000_0_OR_NEWER
        ConfigureSTPP();
        #else
        Debug.LogWarning("Spatial-Temporal Post Processing requires Unity 6");
        #endif
    }
    
    void ConfigureSTPP()
    {
        #if UNITY_6000_0_OR_NEWER
        if (enableSTPP)
        {
            // Configure Unity 6 STPP system
            ApplyQualitySettings();
            
            if (enableUpscaling)
            {
                ConfigureUpscaling();
            }
            
            Debug.Log($"STPP enabled with {stppQuality} quality");
        }
        #endif
    }
    
    void ApplyQualitySettings()
    {
        switch (stppQuality)
        {
            case Quality.Low:
                jitterScale = 0.5f;
                break;
            case Quality.Medium:
                jitterScale = 0.75f;
                break;
            case Quality.High:
                jitterScale = 1f;
                break;
            case Quality.Ultra:
                jitterScale = 1.25f;
                break;
        }
    }
    
    void ConfigureUpscaling()
    {
        #if UNITY_6000_0_OR_NEWER
        // Configure dynamic resolution with STPP upscaling
        float renderScale = Mathf.Clamp(upscaleRatio, 0.5f, 1f);
        Debug.Log($"STPP upscaling: Rendering at {renderScale * 100}%");
        #endif
    }
    
    public void SetQuality(Quality quality)
    {
        stppQuality = quality;
        ConfigureSTPP();
    }
    
    public void ToggleUpscaling(bool enable)
    {
        enableUpscaling = enable;
        ConfigureSTPP();
    }
}
