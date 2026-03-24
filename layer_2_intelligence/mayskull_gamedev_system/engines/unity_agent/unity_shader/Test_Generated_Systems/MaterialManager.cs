using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Central material management system with presets and runtime modification
/// Manages material instances, property animation, and material pooling
/// </summary>
public class MaterialManager : MonoBehaviour
{
    public static MaterialManager Instance { get; private set; }

    [Header("Material Presets")]
    public MaterialPreset[] presets;

    [Header("Settings")]
    public bool useInstancing = true;
    public int poolSize = 50;

    [System.Serializable]
    public class MaterialPreset
    {
        public string presetName;
        public Material material;
        public MaterialType type;
    }

    public enum MaterialType
    {
        PBR,
        Toon,
        Water,
        Glass,
        Hologram,
        Dissolve,
        Emissive
    }

    private Dictionary<string, Material> materialCache = new Dictionary<string, Material>();
    private Queue<Material> materialPool = new Queue<Material>();
    private Dictionary<Material, List<MaterialPropertyBlock>> propertyBlocks = new Dictionary<Material, List<MaterialPropertyBlock>>();

    private void Awake()
    {
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
            InitializeMaterialSystem();
        }
        else
        {
            Destroy(gameObject);
        }
    }

    private void InitializeMaterialSystem()
    {
        // Cache presets
        foreach (var preset in presets)
        {
            if (preset.material != null)
            {
                materialCache[preset.presetName] = preset.material;
            }
        }

        // Initialize pool
        for (int i = 0; i < poolSize; i++)
        {
            Material mat = new Material(Shader.Find("Standard"));
            materialPool.Enqueue(mat);
        }

        Debug.Log($"MaterialManager initialized with {presets.Length} presets and pool size {poolSize}");
    }

    /// <summary>
    /// Get material preset by name
    /// </summary>
    public Material GetMaterial(string presetName)
    {
        if (materialCache.TryGetValue(presetName, out Material mat))
        {
            return mat;
        }
        Debug.LogWarning($"Material preset '{presetName}' not found");
        return null;
    }

    /// <summary>
    /// Get material instance (for runtime modification)
    /// </summary>
    public Material GetMaterialInstance(string presetName)
    {
        Material baseMat = GetMaterial(presetName);
        if (baseMat != null)
        {
            return new Material(baseMat);
        }
        return null;
    }

    /// <summary>
    /// Get material from pool
    /// </summary>
    public Material GetPooledMaterial()
    {
        if (materialPool.Count > 0)
        {
            return materialPool.Dequeue();
        }
        // Pool exhausted, create new
        return new Material(Shader.Find("Standard"));
    }

    /// <summary>
    /// Return material to pool
    /// </summary>
    public void ReturnToPool(Material mat)
    {
        if (mat != null)
        {
            materialPool.Enqueue(mat);
        }
    }

    /// <summary>
    /// Apply material to renderer
    /// </summary>
    public void ApplyMaterial(Renderer renderer, string presetName, bool useInstance = true)
    {
        Material mat = useInstance ? GetMaterialInstance(presetName) : GetMaterial(presetName);
        if (mat != null && renderer != null)
        {
            renderer.material = mat;
        }
    }

    /// <summary>
    /// Animate material property over time
    /// </summary>
    public void AnimateMaterialProperty(Material mat, string propertyName, float targetValue, float duration)
    {
        StartCoroutine(AnimatePropertyCoroutine(mat, propertyName, targetValue, duration));
    }

    private System.Collections.IEnumerator AnimatePropertyCoroutine(Material mat, string propertyName, float targetValue, float duration)
    {
        if (mat == null) yield break;

        float startValue = mat.GetFloat(propertyName);
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            float currentValue = Mathf.Lerp(startValue, targetValue, t);
            mat.SetFloat(propertyName, currentValue);
            yield return null;
        }

        mat.SetFloat(propertyName, targetValue);
    }

    /// <summary>
    /// Animate material color over time
    /// </summary>
    public void AnimateMaterialColor(Material mat, string propertyName, Color targetColor, float duration)
    {
        StartCoroutine(AnimateColorCoroutine(mat, propertyName, targetColor, duration));
    }

    private System.Collections.IEnumerator AnimateColorCoroutine(Material mat, string propertyName, Color targetColor, float duration)
    {
        if (mat == null) yield break;

        Color startColor = mat.GetColor(propertyName);
        float elapsed = 0f;

        while (elapsed < duration)
        {
            elapsed += Time.deltaTime;
            float t = elapsed / duration;
            Color currentColor = Color.Lerp(startColor, targetColor, t);
            mat.SetColor(propertyName, currentColor);
            yield return null;
        }

        mat.SetColor(propertyName, targetColor);
    }

    /// <summary>
    /// Create PBR material at runtime
    /// </summary>
    public Material CreatePBRMaterial(Color albedo, float metallic, float smoothness)
    {
        Material mat = GetPooledMaterial();
        mat.shader = Shader.Find("Standard");
        mat.SetColor("_Color", albedo);
        mat.SetFloat("_Metallic", metallic);
        mat.SetFloat("_Glossiness", smoothness);
        return mat;
    }

    /// <summary>
    /// Create emissive material
    /// </summary>
    public Material CreateEmissiveMaterial(Color emissionColor, float intensity)
    {
        Material mat = GetPooledMaterial();
        mat.shader = Shader.Find("Standard");
        mat.EnableKeyword("_EMISSION");
        mat.SetColor("_EmissionColor", emissionColor * intensity);
        mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
        return mat;
    }

    /// <summary>
    /// Batch update materials
    /// </summary>
    public void BatchUpdateMaterials(Renderer[] renderers, string propertyName, float value)
    {
        foreach (var renderer in renderers)
        {
            if (renderer != null && renderer.material != null)
            {
                renderer.material.SetFloat(propertyName, value);
            }
        }
    }
}
