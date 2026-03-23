"""
Lighting System Generator - Module #185
Generates advanced lighting systems with real-time, baked, and mixed lighting
"""

class LightingSystemGenerator:
    """Generates Unity lighting systems"""
    
    @staticmethod
    def generate_lighting_manager():
        """Generate lighting management system"""
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Advanced lighting management system
/// Controls real-time, baked, and mixed lighting with dynamic switching
/// </summary>
public class LightingManager : MonoBehaviour
{
    public static LightingManager Instance { get; private set; }

    [Header("Lighting Configuration")]
    public LightingPreset[] presets;
    public LightingPreset currentPreset;
    
    [Header("Dynamic Lighting")]
    public bool enableDynamicLighting = true;
    public float transitionDuration = 2f;
    
    [Header("Light Probe Settings")]
    public bool autoGenerateLightProbes = true;
    public float probeSpacing = 5f;
    
    [System.Serializable]
    public class LightingPreset
    {
        public string presetName;
        public Color ambientColor = Color.gray;
        public float ambientIntensity = 1f;
        public Color fogColor = Color.gray;
        public float fogDensity = 0.01f;
        public bool enableFog = true;
        public Material skyboxMaterial;
        public float reflectionIntensity = 1f;
    }

    private Dictionary<string, LightingPreset> presetCache = new Dictionary<string, LightingPreset>();
    private List<Light> managedLights = new List<Light>();
    private Coroutine transitionCoroutine;

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
            InitializeLightingSystem();
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void InitializeLightingSystem()
    {
        // Cache presets
        foreach (var preset in presets)
        {
            if (!string.IsNullOrEmpty(preset.presetName))
            {
                presetCache[preset.presetName] = preset;
            }
        }

        // Find all lights in scene
        RefreshManagedLights();

        Debug.Log($"LightingManager initialized with {presets.Length} presets and {managedLights.Count} lights");
    }

    /// <summary>
    /// Refresh list of managed lights
    /// </summary>
    public void RefreshManagedLights()
    {
        managedLights.Clear();
        managedLights.AddRange(FindObjectsOfType<Light>());
        Debug.Log($"Found {managedLights.Count} lights in scene");
    }

    /// <summary>
    /// Apply lighting preset
    /// </summary>
    public void ApplyPreset(string presetName, bool instant = false)
    {
        if (presetCache.TryGetValue(presetName, out LightingPreset preset))
        {
            if (instant)
            {
                ApplyPresetImmediate(preset);
            }
            else
            {
                if (transitionCoroutine != null)
                {
                    StopCoroutine(transitionCoroutine);
                }
                transitionCoroutine = StartCoroutine(TransitionToPreset(preset));
            }
            currentPreset = preset;
        }
        else
        {
            Debug.LogWarning($"Lighting preset '{presetName}' not found");
        }
    }

    private void ApplyPresetImmediate(LightingPreset preset)
    {
        // Ambient light
        RenderSettings.ambientLight = preset.ambientColor;
        RenderSettings.ambientIntensity = preset.ambientIntensity;

        // Fog
        RenderSettings.fog = preset.enableFog;
        RenderSettings.fogColor = preset.fogColor;
        RenderSettings.fogDensity = preset.fogDensity;

        // Skybox
        if (preset.skyboxMaterial != null)
        {
            RenderSettings.skybox = preset.skyboxMaterial;
        }

        // Reflection
        RenderSettings.reflectionIntensity = preset.reflectionIntensity;

        Debug.Log($"Applied lighting preset: {preset.presetName}");
    }

    private System.Collections.IEnumerator TransitionToPreset(LightingPreset targetPreset)
    {
        LightingPreset startPreset = new LightingPreset
        {
            ambientColor = RenderSettings.ambientLight,
            ambientIntensity = RenderSettings.ambientIntensity,
            fogColor = RenderSettings.fogColor,
            fogDensity = RenderSettings.fogDensity,
            enableFog = RenderSettings.fog,
            reflectionIntensity = RenderSettings.reflectionIntensity
        };

        float elapsed = 0f;

        while (elapsed < transitionDuration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / transitionDuration;

            // Interpolate ambient light
            RenderSettings.ambientLight = Color.Lerp(startPreset.ambientColor, targetPreset.ambientColor, t);
            RenderSettings.ambientIntensity = Mathf.Lerp(startPreset.ambientIntensity, targetPreset.ambientIntensity, t);

            // Interpolate fog
            RenderSettings.fogColor = Color.Lerp(startPreset.fogColor, targetPreset.fogColor, t);
            RenderSettings.fogDensity = Mathf.Lerp(startPreset.fogDensity, targetPreset.fogDensity, t);

            // Interpolate reflection
            RenderSettings.reflectionIntensity = Mathf.Lerp(startPreset.reflectionIntensity, targetPreset.reflectionIntensity, t);

            yield return null;
        }

        // Final application
        ApplyPresetImmediate(targetPreset);
        transitionCoroutine = null;
    }

    /// <summary>
    /// Set ambient light color
    /// </summary>
    public void SetAmbientLight(Color color, float intensity)
    {
        RenderSettings.ambientLight = color;
        RenderSettings.ambientIntensity = intensity;
    }

    /// <summary>
    /// Enable/disable fog
    /// </summary>
    public void SetFog(bool enabled, Color color, float density)
    {
        RenderSettings.fog = enabled;
        RenderSettings.fogColor = color;
        RenderSettings.fogDensity = density;
    }

    /// <summary>
    /// Set skybox material
    /// </summary>
    public void SetSkybox(Material skyboxMaterial)
    {
        if (skyboxMaterial != null)
        {
            RenderSettings.skybox = skyboxMaterial;
            DynamicGI.UpdateEnvironment();
        }
    }

    /// <summary>
    /// Enable/disable all managed lights
    /// </summary>
    public void SetAllLights(bool enabled)
    {
        foreach (var light in managedLights)
        {
            if (light != null)
            {
                light.enabled = enabled;
            }
        }
    }

    /// <summary>
    /// Set intensity multiplier for all lights
    /// </summary>
    public void SetGlobalLightIntensity(float multiplier)
    {
        foreach (var light in managedLights)
        {
            if (light != null)
            {
                light.intensity *= multiplier;
            }
        }
    }

    /// <summary>
    /// Get lights by type
    /// </summary>
    public List<Light> GetLightsByType(LightType lightType)
    {
        List<Light> lights = new List<Light>();
        foreach (var light in managedLights)
        {
            if (light != null && light.type == lightType)
            {
                lights.Add(light);
            }
        }
        return lights;
    }

    /// <summary>
    /// Create dynamic light
    /// </summary>
    public Light CreateDynamicLight(Vector3 position, Color color, float intensity, float range, LightType lightType = LightType.Point)
    {
        GameObject lightObj = new GameObject($"DynamicLight_{lightType}");
        lightObj.transform.position = position;
        
        Light light = lightObj.AddComponent<Light>();
        light.type = lightType;
        light.color = color;
        light.intensity = intensity;
        light.range = range;
        light.shadows = LightShadows.Soft;

        managedLights.Add(light);

        return light;
    }

    /// <summary>
    /// Bake lighting (Editor only)
    /// </summary>
    public void BakeLighting()
    {
        #if UNITY_EDITOR
        UnityEditor.Lightmapping.BakeAsync();
        Debug.Log("Started lighting bake");
        #else
        Debug.LogWarning("Lighting bake only available in Editor");
        #endif
    }
}
'''

    @staticmethod
    def generate_light_probe_manager():
        """Generate light probe placement system"""
        return '''using UnityEngine;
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
'''

    @staticmethod
    def generate_reflection_probe_manager():
        """Generate reflection probe system"""
        return '''using UnityEngine;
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
'''

    @staticmethod
    def generate_all():
        """Generate all lighting systems"""
        return {
            'LightingManager.cs': LightingSystemGenerator.generate_lighting_manager(),
            'LightProbeManager.cs': LightingSystemGenerator.generate_light_probe_manager(),
            'ReflectionProbeManager.cs': LightingSystemGenerator.generate_reflection_probe_manager(),
        }
