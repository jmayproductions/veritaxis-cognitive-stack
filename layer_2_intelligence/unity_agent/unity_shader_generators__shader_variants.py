"""
Shader Variant Generator - Module #184
Generates shader variant management and compilation systems
"""

class ShaderVariantGenerator:
    """Generates Unity shader variant systems"""
    
    @staticmethod
    def generate_shader_variant_manager():
        """Generate shader variant management system"""
        return '''using UnityEngine;
using System.Collections.Generic;
#if UNITY_EDITOR
using UnityEditor;
#endif

/// <summary>
/// Shader variant management system
/// Handles shader compilation, keywords, and variant optimization
/// </summary>
public class ShaderVariantManager : MonoBehaviour
{
    [Header("Shader Settings")]
    public Shader[] shadersToManage;
    public bool autoWarmup = true;
    public bool stripUnusedVariants = true;

    [Header("Keyword Management")]
    public List<string> globalKeywords = new List<string>();
    public List<string> localKeywords = new List<string>();

    private Dictionary<Shader, List<string>> shaderKeywords = new Dictionary<Shader, List<string>>();
    private ShaderVariantCollection variantCollection;

    private void Start()
    {
        if (autoWarmup)
        {
            WarmupShaders();
        }
    }

    /// <summary>
    /// Warmup shaders to prevent runtime compilation stutters
    /// </summary>
    public void WarmupShaders()
    {
        if (variantCollection != null)
        {
            variantCollection.WarmUp();
            Debug.Log("Shader variants warmed up");
        }
        else
        {
            Debug.LogWarning("No ShaderVariantCollection assigned");
        }
    }

    /// <summary>
    /// Enable global shader keyword
    /// </summary>
    public void EnableGlobalKeyword(string keyword)
    {
        Shader.EnableKeyword(keyword);
        if (!globalKeywords.Contains(keyword))
        {
            globalKeywords.Add(keyword);
        }
        Debug.Log($"Enabled global keyword: {keyword}");
    }

    /// <summary>
    /// Disable global shader keyword
    /// </summary>
    public void DisableGlobalKeyword(string keyword)
    {
        Shader.DisableKeyword(keyword);
        globalKeywords.Remove(keyword);
        Debug.Log($"Disabled global keyword: {keyword}");
    }

    /// <summary>
    /// Enable local shader keyword on material
    /// </summary>
    public void EnableLocalKeyword(Material material, string keyword)
    {
        if (material != null)
        {
            material.EnableKeyword(keyword);
            Debug.Log($"Enabled local keyword '{keyword}' on material '{material.name}'");
        }
    }

    /// <summary>
    /// Disable local shader keyword on material
    /// </summary>
    public void DisableLocalKeyword(Material material, string keyword)
    {
        if (material != null)
        {
            material.DisableKeyword(keyword);
            Debug.Log($"Disabled local keyword '{keyword}' on material '{material.name}'");
        }
    }

    /// <summary>
    /// Get all keywords for a shader
    /// </summary>
    public string[] GetShaderKeywords(Shader shader)
    {
        if (shader == null) return new string[0];

        List<string> keywords = new List<string>();
        
#if UNITY_EDITOR
        SerializedObject serializedShader = new SerializedObject(shader);
        SerializedProperty keywordsProp = serializedShader.FindProperty("m_ParsedForm.m_KeywordNames");
        
        if (keywordsProp != null && keywordsProp.isArray)
        {
            for (int i = 0; i < keywordsProp.arraySize; i++)
            {
                keywords.Add(keywordsProp.GetArrayElementAtIndex(i).stringValue);
            }
        }
#endif

        return keywords.ToArray();
    }

    /// <summary>
    /// Set shader LOD level
    /// </summary>
    public void SetShaderLOD(Shader shader, int lod)
    {
        if (shader != null)
        {
            shader.maximumLOD = lod;
            Debug.Log($"Set shader '{shader.name}' LOD to {lod}");
        }
    }

    /// <summary>
    /// Set global shader LOD
    /// </summary>
    public void SetGlobalShaderLOD(int lod)
    {
        Shader.globalMaximumLOD = lod;
        Debug.Log($"Set global shader LOD to {lod}");
    }

    /// <summary>
    /// Analyze shader complexity
    /// </summary>
    public void AnalyzeShader(Shader shader)
    {
        if (shader == null) return;

        Debug.Log($"Analyzing shader: {shader.name}");
        Debug.Log($"  Render queue: {shader.renderQueue}");
        Debug.Log($"  Pass count: {shader.passCount}");
        
#if UNITY_EDITOR
        string[] keywords = GetShaderKeywords(shader);
        Debug.Log($"  Keywords: {keywords.Length}");
        foreach (string keyword in keywords)
        {
            Debug.Log($"    - {keyword}");
        }
#endif
    }

    #if UNITY_EDITOR
    /// <summary>
    /// Create shader variant collection (Editor only)
    /// </summary>
    [ContextMenu("Create Variant Collection")]
    public void CreateVariantCollection()
    {
        ShaderVariantCollection collection = new ShaderVariantCollection();
        
        foreach (Shader shader in shadersToManage)
        {
            if (shader != null)
            {
                // Add common variants
                ShaderVariantCollection.ShaderVariant variant = new ShaderVariantCollection.ShaderVariant();
                variant.shader = shader;
                variant.passType = UnityEngine.Rendering.PassType.ForwardBase;
                variant.keywords = new string[0]; // Default variant
                
                collection.Add(variant);
            }
        }

        string path = "Assets/ShaderVariants/CustomVariants.shadervariants";
        AssetDatabase.CreateAsset(collection, path);
        AssetDatabase.SaveAssets();
        
        Debug.Log($"Created shader variant collection at {path}");
    }
    #endif
}
'''

    @staticmethod
    def generate_shader_quality_manager():
        """Generate shader quality management"""
        return '''using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Manages shader quality levels for different platforms
/// Automatically adjusts shader complexity based on performance
/// </summary>
public class ShaderQualityManager : MonoBehaviour
{
    public enum QualityLevel
    {
        Low,
        Medium,
        High,
        Ultra
    }

    [Header("Quality Settings")]
    public QualityLevel currentQuality = QualityLevel.High;
    public bool autoAdjustQuality = false;
    public float targetFrameRate = 60f;

    [Header("Quality Configurations")]
    public QualityConfig lowQuality;
    public QualityConfig mediumQuality;
    public QualityConfig highQuality;
    public QualityConfig ultraQuality;

    [System.Serializable]
    public class QualityConfig
    {
        public int shaderLOD = 200;
        public int maxPixelLights = 4;
        public bool enableShadows = true;
        public UnityEngine.Rendering.ShadowQuality shadowQuality = UnityEngine.Rendering.ShadowQuality.All;
        public List<string> disabledKeywords = new List<string>();
        public List<string> enabledKeywords = new List<string>();
    }

    private float frameTimeAccumulator = 0f;
    private int frameCount = 0;
    private const int FRAME_SAMPLE_COUNT = 60;

    private void Start()
    {
        InitializeQualityConfigs();
        ApplyQualityLevel(currentQuality);
    }

    private void Update()
    {
        if (autoAdjustQuality)
        {
            MonitorPerformance();
        }
    }

    private void InitializeQualityConfigs()
    {
        // Low quality
        if (lowQuality == null)
        {
            lowQuality = new QualityConfig
            {
                shaderLOD = 100,
                maxPixelLights = 1,
                enableShadows = false,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.Disable
            };
            lowQuality.disabledKeywords.Add("_NORMALMAP");
            lowQuality.disabledKeywords.Add("_SPECGLOSSMAP");
        }

        // Medium quality
        if (mediumQuality == null)
        {
            mediumQuality = new QualityConfig
            {
                shaderLOD = 200,
                maxPixelLights = 2,
                enableShadows = true,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.HardOnly
            };
        }

        // High quality
        if (highQuality == null)
        {
            highQuality = new QualityConfig
            {
                shaderLOD = 300,
                maxPixelLights = 4,
                enableShadows = true,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.All
            };
            highQuality.enabledKeywords.Add("_NORMALMAP");
        }

        // Ultra quality
        if (ultraQuality == null)
        {
            ultraQuality = new QualityConfig
            {
                shaderLOD = 600,
                maxPixelLights = 8,
                enableShadows = true,
                shadowQuality = UnityEngine.Rendering.ShadowQuality.All
            };
            ultraQuality.enabledKeywords.Add("_NORMALMAP");
            ultraQuality.enabledKeywords.Add("_SPECGLOSSMAP");
            ultraQuality.enabledKeywords.Add("_PARALLAXMAP");
        }
    }

    /// <summary>
    /// Apply shader quality level
    /// </summary>
    public void ApplyQualityLevel(QualityLevel level)
    {
        currentQuality = level;
        QualityConfig config = GetQualityConfig(level);

        if (config != null)
        {
            // Apply shader LOD
            Shader.globalMaximumLOD = config.shaderLOD;

            // Apply lighting settings
            QualitySettings.pixelLightCount = config.maxPixelLights;
            QualitySettings.shadows = config.enableShadows ? UnityEngine.Rendering.ShadowQuality.All : UnityEngine.Rendering.ShadowQuality.Disable;
            QualitySettings.shadowResolution = config.shadowQuality;

            // Apply shader keywords
            foreach (string keyword in config.disabledKeywords)
            {
                Shader.DisableKeyword(keyword);
            }
            foreach (string keyword in config.enabledKeywords)
            {
                Shader.EnableKeyword(keyword);
            }

            Debug.Log($"Applied quality level: {level}");
        }
    }

    private QualityConfig GetQualityConfig(QualityLevel level)
    {
        switch (level)
        {
            case QualityLevel.Low: return lowQuality;
            case QualityLevel.Medium: return mediumQuality;
            case QualityLevel.High: return highQuality;
            case QualityLevel.Ultra: return ultraQuality;
            default: return mediumQuality;
        }
    }

    /// <summary>
    /// Monitor performance and adjust quality
    /// </summary>
    private void MonitorPerformance()
    {
        frameTimeAccumulator += Time.unscaledDeltaTime;
        frameCount++;

        if (frameCount >= FRAME_SAMPLE_COUNT)
        {
            float averageFrameTime = frameTimeAccumulator / frameCount;
            float averageFPS = 1f / averageFrameTime;

            // Adjust quality based on FPS
            if (averageFPS < targetFrameRate * 0.8f && currentQuality > QualityLevel.Low)
            {
                // Decrease quality
                ApplyQualityLevel(currentQuality - 1);
                Debug.Log($"Performance low ({averageFPS:F1} FPS), decreasing quality");
            }
            else if (averageFPS > targetFrameRate * 1.2f && currentQuality < QualityLevel.Ultra)
            {
                // Can increase quality
                ApplyQualityLevel(currentQuality + 1);
                Debug.Log($"Performance good ({averageFPS:F1} FPS), increasing quality");
            }

            // Reset counters
            frameTimeAccumulator = 0f;
            frameCount = 0;
        }
    }

    /// <summary>
    /// Set quality for platform
    /// </summary>
    public void SetQualityForPlatform()
    {
        #if UNITY_ANDROID || UNITY_IOS
            ApplyQualityLevel(QualityLevel.Low);
        #elif UNITY_STANDALONE
            ApplyQualityLevel(QualityLevel.High);
        #elif UNITY_WEBGL
            ApplyQualityLevel(QualityLevel.Medium);
        #else
            ApplyQualityLevel(QualityLevel.Medium);
        #endif
    }
}
'''

    @staticmethod
    def generate_all():
        """Generate all shader variant systems"""
        return {
            'ShaderVariantManager.cs': ShaderVariantGenerator.generate_shader_variant_manager(),
            'ShaderQualityManager.cs': ShaderVariantGenerator.generate_shader_quality_manager(),
        }
