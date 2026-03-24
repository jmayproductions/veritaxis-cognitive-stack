using UnityEngine;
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
