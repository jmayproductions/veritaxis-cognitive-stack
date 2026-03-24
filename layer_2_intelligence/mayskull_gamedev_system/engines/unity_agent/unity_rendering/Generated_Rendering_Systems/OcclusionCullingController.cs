using UnityEngine;

/// <summary>
/// Occlusion culling controller
/// </summary>
public class OcclusionCullingController : MonoBehaviour
{
    [Header("Culling Settings")]
    public bool enableOcclusionCulling = true;
    public float cullingDistance = 100f;

    private void Start()
    {
        Camera.main.useOcclusionCulling = enableOcclusionCulling;
        Camera.main.farClipPlane = cullingDistance;
    }

    public void SetOcclusionCulling(bool enabled)
    {
        enableOcclusionCulling = enabled;
        Camera.main.useOcclusionCulling = enabled;
    }
}
