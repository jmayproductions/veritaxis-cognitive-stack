"""
Material System Generator - Module #184
Generates material presets and material management systems
"""

class MaterialSystemGenerator:
    """Generates Unity material systems"""
    
    @staticmethod
    def generate_material_manager():
        """Generate material management system"""
        return '''using UnityEngine;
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
'''

    @staticmethod
    def generate_material_presets():
        """Generate material preset templates"""
        return '''using UnityEngine;

/// <summary>
/// Material preset templates for common material types
/// Use these as starting points for custom materials
/// </summary>
public class MaterialPresets : MonoBehaviour
{
    [Header("PBR Materials")]
    public Material metalMaterial;
    public Material plasticMaterial;
    public Material woodMaterial;
    public Material stoneMaterial;

    [Header("Stylized Materials")]
    public Material toonMaterial;
    public Material cellShadedMaterial;

    [Header("Special Materials")]
    public Material waterMaterial;
    public Material glassMaterial;
    public Material hologramMaterial;
    public Material dissolveMaterial;

    /// <summary>
    /// Create metal material (high metallic, high smoothness)
    /// </summary>
    public static Material CreateMetalMaterial(Color tint)
    {
        Material mat = new Material(Shader.Find("Standard"));
        mat.SetColor("_Color", tint);
        mat.SetFloat("_Metallic", 1.0f);
        mat.SetFloat("_Glossiness", 0.9f);
        return mat;
    }

    /// <summary>
    /// Create plastic material (low metallic, medium smoothness)
    /// </summary>
    public static Material CreatePlasticMaterial(Color color)
    {
        Material mat = new Material(Shader.Find("Standard"));
        mat.SetColor("_Color", color);
        mat.SetFloat("_Metallic", 0.0f);
        mat.SetFloat("_Glossiness", 0.6f);
        return mat;
    }

    /// <summary>
    /// Create wood material (low metallic, low smoothness)
    /// </summary>
    public static Material CreateWoodMaterial(Texture2D albedoMap, Texture2D normalMap)
    {
        Material mat = new Material(Shader.Find("Standard"));
        mat.SetTexture("_MainTex", albedoMap);
        mat.SetTexture("_BumpMap", normalMap);
        mat.SetFloat("_Metallic", 0.0f);
        mat.SetFloat("_Glossiness", 0.3f);
        return mat;
    }

    /// <summary>
    /// Create stone material
    /// </summary>
    public static Material CreateStoneMaterial(Texture2D albedoMap, Texture2D normalMap, Texture2D roughnessMap)
    {
        Material mat = new Material(Shader.Find("Standard"));
        mat.SetTexture("_MainTex", albedoMap);
        mat.SetTexture("_BumpMap", normalMap);
        mat.SetFloat("_Metallic", 0.0f);
        mat.SetFloat("_Glossiness", 0.2f);
        return mat;
    }

    /// <summary>
    /// Create emissive material
    /// </summary>
    public static Material CreateEmissiveMaterial(Color emissionColor, float intensity)
    {
        Material mat = new Material(Shader.Find("Standard"));
        mat.EnableKeyword("_EMISSION");
        mat.SetColor("_EmissionColor", emissionColor * intensity);
        mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
        return mat;
    }

    /// <summary>
    /// Create transparent material
    /// </summary>
    public static Material CreateTransparentMaterial(Color color, float alpha)
    {
        Material mat = new Material(Shader.Find("Standard"));
        mat.SetFloat("_Mode", 3); // Transparent mode
        mat.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
        mat.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        mat.SetInt("_ZWrite", 0);
        mat.DisableKeyword("_ALPHATEST_ON");
        mat.EnableKeyword("_ALPHABLEND_ON");
        mat.DisableKeyword("_ALPHAPREMULTIPLY_ON");
        mat.renderQueue = 3000;
        
        Color colorWithAlpha = color;
        colorWithAlpha.a = alpha;
        mat.SetColor("_Color", colorWithAlpha);
        
        return mat;
    }

    /// <summary>
    /// Create hologram material with scan lines
    /// </summary>
    public static Material CreateHologramMaterial(Color hologramColor, float rimPower = 3.0f)
    {
        Material mat = new Material(Shader.Find("Standard"));
        
        // Setup for transparency
        mat.SetFloat("_Mode", 3);
        mat.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
        mat.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        mat.EnableKeyword("_ALPHABLEND_ON");
        mat.renderQueue = 3000;
        
        // Emissive for glow
        mat.EnableKeyword("_EMISSION");
        mat.SetColor("_EmissionColor", hologramColor * 2.0f);
        
        Color baseColor = hologramColor;
        baseColor.a = 0.3f;
        mat.SetColor("_Color", baseColor);
        
        return mat;
    }

    /// <summary>
    /// Create dissolve material
    /// </summary>
    public static Material CreateDissolveMaterial(Texture2D dissolveTexture, Color edgeColor)
    {
        Material mat = new Material(Shader.Find("Standard"));
        
        // Note: Requires custom dissolve shader for full effect
        // This is a placeholder using standard shader
        mat.SetTexture("_MainTex", dissolveTexture);
        mat.EnableKeyword("_EMISSION");
        mat.SetColor("_EmissionColor", edgeColor);
        
        return mat;
    }
}
'''

    @staticmethod
    def generate_material_property_animator():
        """Generate material property animation system"""
        return '''using UnityEngine;
using System.Collections;

/// <summary>
/// Animates material properties over time
/// Supports float, color, and vector properties
/// </summary>
public class MaterialPropertyAnimator : MonoBehaviour
{
    [Header("Target")]
    public Renderer targetRenderer;
    public Material targetMaterial;

    [Header("Animation Settings")]
    public string propertyName = "_Color";
    public AnimationType animationType = AnimationType.PingPong;
    public PropertyType propertyType = PropertyType.Color;

    [Header("Float Animation")]
    public float floatStart = 0f;
    public float floatEnd = 1f;

    [Header("Color Animation")]
    public Color colorStart = Color.white;
    public Color colorEnd = Color.red;

    [Header("Timing")]
    public float duration = 2f;
    public AnimationCurve curve = AnimationCurve.EaseInOut(0, 0, 1, 1);
    public bool playOnStart = true;

    public enum AnimationType
    {
        Once,
        Loop,
        PingPong
    }

    public enum PropertyType
    {
        Float,
        Color,
        Vector
    }

    private Material instanceMaterial;
    private bool isAnimating = false;

    private void Start()
    {
        // Get material instance
        if (targetRenderer != null)
        {
            instanceMaterial = targetRenderer.material;
        }
        else if (targetMaterial != null)
        {
            instanceMaterial = new Material(targetMaterial);
        }

        if (playOnStart && instanceMaterial != null)
        {
            Play();
        }
    }

    /// <summary>
    /// Start animation
    /// </summary>
    public void Play()
    {
        if (instanceMaterial == null) return;
        
        if (!isAnimating)
        {
            StartCoroutine(AnimateProperty());
        }
    }

    /// <summary>
    /// Stop animation
    /// </summary>
    public void Stop()
    {
        isAnimating = false;
        StopAllCoroutines();
    }

    private IEnumerator AnimateProperty()
    {
        isAnimating = true;

        while (isAnimating)
        {
            float elapsed = 0f;

            // Forward animation
            while (elapsed < duration && isAnimating)
            {
                elapsed += Time.deltaTime;
                float t = curve.Evaluate(elapsed / duration);

                switch (propertyType)
                {
                    case PropertyType.Float:
                        float value = Mathf.Lerp(floatStart, floatEnd, t);
                        instanceMaterial.SetFloat(propertyName, value);
                        break;

                    case PropertyType.Color:
                        Color color = Color.Lerp(colorStart, colorEnd, t);
                        instanceMaterial.SetColor(propertyName, color);
                        break;
                }

                yield return null;
            }

            // Handle animation type
            switch (animationType)
            {
                case AnimationType.Once:
                    isAnimating = false;
                    break;

                case AnimationType.Loop:
                    // Reset to start
                    break;

                case AnimationType.PingPong:
                    // Animate backward
                    elapsed = 0f;
                    while (elapsed < duration && isAnimating)
                    {
                        elapsed += Time.deltaTime;
                        float t = curve.Evaluate(1f - (elapsed / duration));

                        switch (propertyType)
                        {
                            case PropertyType.Float:
                                float value = Mathf.Lerp(floatStart, floatEnd, t);
                                instanceMaterial.SetFloat(propertyName, value);
                                break;

                            case PropertyType.Color:
                                Color color = Color.Lerp(colorStart, colorEnd, t);
                                instanceMaterial.SetColor(propertyName, color);
                                break;
                        }

                        yield return null;
                    }
                    break;
            }

            yield return null;
        }
    }

    /// <summary>
    /// Set animation to specific time (0-1)
    /// </summary>
    public void SetTime(float normalizedTime)
    {
        if (instanceMaterial == null) return;

        float t = curve.Evaluate(Mathf.Clamp01(normalizedTime));

        switch (propertyType)
        {
            case PropertyType.Float:
                float value = Mathf.Lerp(floatStart, floatEnd, t);
                instanceMaterial.SetFloat(propertyName, value);
                break;

            case PropertyType.Color:
                Color color = Color.Lerp(colorStart, colorEnd, t);
                instanceMaterial.SetColor(propertyName, color);
                break;
        }
    }

    private void OnDestroy()
    {
        // Clean up material instance
        if (instanceMaterial != null && targetRenderer != null)
        {
            Destroy(instanceMaterial);
        }
    }
}
'''

    @staticmethod
    def generate_all():
        """Generate all material systems"""
        return {
            'MaterialManager.cs': MaterialSystemGenerator.generate_material_manager(),
            'MaterialPresets.cs': MaterialSystemGenerator.generate_material_presets(),
            'MaterialPropertyAnimator.cs': MaterialSystemGenerator.generate_material_property_animator(),
        }
