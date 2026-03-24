using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Light probe placement and management system
/// Automatically generates light probe groups for dynamic lighting
/// </summary>
public class LightProbeManager : MonoBehaviour
{
    [Header("Probe Settings")]
    public float probeSpacing = 5f;
    public float probeHeight = 1.5f;
    public bool placeOnNavMesh = true;
    
    [Header("Bounds")]
    public Vector3 boundsMin = new Vector3(-50, 0, -50);
    public Vector3 boundsMax = new Vector3(50, 10, 50);
    
    [Header("Advanced")]
    public bool avoidObstacles = true;
    public LayerMask obstacleLayer = -1;
    public float obstacleCheckRadius = 0.5f;

    private LightProbeGroup probeGroup;
    private List<Vector3> probePositions = new List<Vector3>();

    /// <summary>
    /// Generate light probe grid
    /// </summary>
    [ContextMenu("Generate Light Probes")]
    public void GenerateLightProbes()
    {
        probePositions.Clear();

        // Get or create probe group
        probeGroup = GetComponent<LightProbeGroup>();
        if (probeGroup == null)
        {
            probeGroup = gameObject.AddComponent<LightProbeGroup>();
        }

        // Generate grid of probes
        for (float x = boundsMin.x; x <= boundsMax.x; x += probeSpacing)
        {
            for (float y = boundsMin.y; y <= boundsMax.y; y += probeSpacing)
            {
                for (float z = boundsMin.z; z <= boundsMax.z; z += probeSpacing)
                {
                    Vector3 position = new Vector3(x, y, z);

                    // Check for obstacles
                    if (avoidObstacles)
                    {
                        if (Physics.CheckSphere(position, obstacleCheckRadius, obstacleLayer))
                        {
                            continue; // Skip if inside obstacle
                        }
                    }

                    probePositions.Add(position);
                }
            }
        }

        // Assign to probe group
        probeGroup.probePositions = probePositions.ToArray();

        Debug.Log($"Generated {probePositions.Count} light probes");
    }

    /// <summary>
    /// Clear all light probes
    /// </summary>
    [ContextMenu("Clear Light Probes")]
    public void ClearLightProbes()
    {
        if (probeGroup != null)
        {
            probeGroup.probePositions = new Vector3[0];
            probePositions.Clear();
            Debug.Log("Cleared light probes");
        }
    }

    /// <summary>
    /// Add probe at specific position
    /// </summary>
    public void AddProbe(Vector3 position)
    {
        if (probeGroup == null)
        {
            probeGroup = gameObject.AddComponent<LightProbeGroup>();
        }

        List<Vector3> currentProbes = new List<Vector3>(probeGroup.probePositions);
        currentProbes.Add(position);
        probeGroup.probePositions = currentProbes.ToArray();
    }

    /// <summary>
    /// Visualize probe bounds
    /// </summary>
    private void OnDrawGizmosSelected()
    {
        Gizmos.color = Color.yellow;
        Vector3 center = (boundsMin + boundsMax) * 0.5f;
        Vector3 size = boundsMax - boundsMin;
        Gizmos.DrawWireCube(center, size);

        // Draw probes
        Gizmos.color = Color.cyan;
        foreach (var pos in probePositions)
        {
            Gizmos.DrawWireSphere(pos, 0.2f);
        }
    }
}
