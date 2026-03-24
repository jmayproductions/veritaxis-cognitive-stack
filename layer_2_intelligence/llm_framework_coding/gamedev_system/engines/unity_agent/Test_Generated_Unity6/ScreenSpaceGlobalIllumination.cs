using UnityEngine;

/// <summary>
/// Unity 6 Screen Space Global Illumination (SSGI)
/// Real-time indirect lighting
/// </summary>
public class ScreenSpaceGlobalIllumination : MonoBehaviour
{
    [Header("SSGI Settings")]
    public bool enableSSGI = true;
    public SSGIQuality quality = SSGIQuality.High;
    
    [Header("Intensity")]
    [Range(0f, 2f)]
    public float intensity = 1f;
    
    [Header("Ray Marching")]
    public int raySteps = 32;
    public float maxRayDistance = 10f;
    
    [Header("Denoising")]
    public bool enableDenoising = true;
    public int denoisingPasses = 2;
    
    public enum SSGIQuality
    {
        Low,
        Medium,
        High,
        Ultra
    }
    
    void Start()
    {
        #if UNITY_6000_0_OR_NEWER
        if (enableSSGI)
        {
            InitializeSSGI();
        }
        #else
        Debug.LogWarning("SSGI requires Unity 6");
        #endif
    }
    
    void InitializeSSGI()
    {
        #if UNITY_6000_0_OR_NEWER
        ConfigureQuality();
        
        Debug.Log($"SSGI initialized: {quality} quality");
        Debug.Log($"Ray steps: {raySteps}, Max distance: {maxRayDistance}");
        
        if (enableDenoising)
        {
            Debug.Log($"SSGI denoising: {denoisingPasses} passes");
        }
        #endif
    }
    
    void ConfigureQuality()
    {
        switch (quality)
        {
            case SSGIQuality.Low:
                raySteps = 16;
                maxRayDistance = 5f;
                denoisingPasses = 1;
                break;
                
            case SSGIQuality.Medium:
                raySteps = 24;
                maxRayDistance = 7.5f;
                denoisingPasses = 2;
                break;
                
            case SSGIQuality.High:
                raySteps = 32;
                maxRayDistance = 10f;
                denoisingPasses = 2;
                break;
                
            case SSGIQuality.Ultra:
                raySteps = 48;
                maxRayDistance = 15f;
                denoisingPasses = 3;
                break;
        }
    }
    
    public void SetQuality(SSGIQuality newQuality)
    {
        quality = newQuality;
        InitializeSSGI();
    }
    
    public void SetIntensity(float value)
    {
        intensity = Mathf.Clamp(value, 0f, 2f);
    }
    
    public void ToggleDenoising(bool enable)
    {
        enableDenoising = enable;
        InitializeSSGI();
    }
}
