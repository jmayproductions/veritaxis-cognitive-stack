using UnityEngine;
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
