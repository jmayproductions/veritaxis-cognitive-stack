using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Reflection probe management system
/// Creates and manages reflection probes for realistic reflections
/// </summary>
public class ReflectionProbeManager : MonoBehaviour
{
    [Header("Probe Settings")]
    public int probeResolution = 128;
    public float probeIntensity = 1f;
    public bool boxProjection = true;
    public ReflectionProbeRefreshMode refreshMode = ReflectionProbeRefreshMode.OnAwake;

    [Header("Placement")]
    public float probeSpacing = 10f;
    public Vector3 boundsMin = new Vector3(-50, 0, -50);
    public Vector3 boundsMax = new Vector3(50, 10, 50);

    private List<ReflectionProbe> managedProbes = new List<ReflectionProbe>();

    /// <summary>
    /// Generate reflection probe grid
    /// </summary>
    [ContextMenu("Generate Reflection Probes")]
    public void GenerateReflectionProbes()
    {
        // Clear existing
        ClearReflectionProbes();

        // Generate grid
        for (float x = boundsMin.x; x <= boundsMax.x; x += probeSpacing)
        {
            for (float y = boundsMin.y + 2f; y <= boundsMax.y; y += probeSpacing)
            {
                for (float z = boundsMin.z; z <= boundsMax.z; z += probeSpacing)
                {
                    Vector3 position = new Vector3(x, y, z);
                    CreateReflectionProbe(position);
                }
            }
        }

        Debug.Log($"Generated {managedProbes.Count} reflection probes");
    }

    /// <summary>
    /// Create reflection probe at position
    /// </summary>
    public ReflectionProbe CreateReflectionProbe(Vector3 position)
    {
        GameObject probeObj = new GameObject("ReflectionProbe");
        probeObj.transform.position = position;
        probeObj.transform.SetParent(transform);

        ReflectionProbe probe = probeObj.AddComponent<ReflectionProbe>();
        probe.resolution = probeResolution;
        probe.intensity = probeIntensity;
        probe.boxProjection = boxProjection;
        probe.mode = ReflectionProbeMode.Baked;
        probe.refreshMode = refreshMode;
        probe.size = Vector3.one * probeSpacing;

        managedProbes.Add(probe);

        return probe;
    }

    /// <summary>
    /// Clear all reflection probes
    /// </summary>
    [ContextMenu("Clear Reflection Probes")]
    public void ClearReflectionProbes()
    {
        foreach (var probe in managedProbes)
        {
            if (probe != null)
            {
                DestroyImmediate(probe.gameObject);
            }
        }
        managedProbes.Clear();
    }

    /// <summary>
    /// Refresh all probes
    /// </summary>
    public void RefreshAllProbes()
    {
        foreach (var probe in managedProbes)
        {
            if (probe != null)
            {
                probe.RenderProbe();
            }
        }
        Debug.Log("Refreshed all reflection probes");
    }

    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.blue;
        Vector3 center = (boundsMin + boundsMax) * 0.5f;
        Vector3 size = boundsMax - boundsMin;
        Gizmos.DrawWireCube(center, size);
    }
}
