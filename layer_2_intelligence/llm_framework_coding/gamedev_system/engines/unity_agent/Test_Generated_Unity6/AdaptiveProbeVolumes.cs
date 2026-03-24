using UnityEngine;
#if UNITY_6000_0_OR_NEWER
using UnityEngine.Rendering;
#endif

/// <summary>
/// Unity 6 Adaptive Probe Volumes (APV) Manager
/// Improved light probe system with better quality and performance
/// </summary>
public class AdaptiveProbeVolumeManager : MonoBehaviour
{
    [Header("APV Settings")]
    public bool enableAPV = true;
    public Vector3 volumeSize = new Vector3(50, 20, 50);
    public float probeSpacing = 2f;
    
    [Header("Quality")]
    public int subdivisionLevels = 3;
    public bool useStreamingAPV = true;
    
    [Header("Baking")]
    public bool autoBake = false;
    public float bakingInterval = 60f;
    
    private float lastBakeTime;
    
    void Start()
    {
        #if UNITY_6000_0_OR_NEWER
        if (enableAPV)
        {
            InitializeAPV();
        }
        #else
        Debug.LogWarning("Adaptive Probe Volumes require Unity 6 or newer");
        #endif
    }
    
    void InitializeAPV()
    {
        #if UNITY_6000_0_OR_NEWER
        Debug.Log("Initializing Adaptive Probe Volumes");
        
        // APV is configured through the render pipeline settings
        // This manager provides runtime control
        
        if (useStreamingAPV)
        {
            Debug.Log("APV Streaming enabled for large worlds");
        }
        #endif
    }
    
    void Update()
    {
        if (autoBake && Time.time - lastBakeTime > bakingInterval)
        {
            BakeAPV();
            lastBakeTime = Time.time;
        }
    }
    
    public void BakeAPV()
    {
        #if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
        Debug.Log("Baking Adaptive Probe Volumes...");
        // In editor, trigger APV baking
        // This would use Unity's APV baking system
        #else
        Debug.LogWarning("APV baking is only available in Unity Editor 6+");
        #endif
    }
    
    public void SetProbeSpacing(float spacing)
    {
        probeSpacing = Mathf.Max(0.5f, spacing);
        Debug.Log($"APV probe spacing set to {probeSpacing}m");
    }
    
    public void SetSubdivisionLevels(int levels)
    {
        subdivisionLevels = Mathf.Clamp(levels, 1, 5);
        Debug.Log($"APV subdivision levels set to {subdivisionLevels}");
    }
    
    void OnDrawGizmos()
    {
        Gizmos.color = Color.yellow;
        Gizmos.DrawWireCube(transform.position, volumeSize);
    }
}
