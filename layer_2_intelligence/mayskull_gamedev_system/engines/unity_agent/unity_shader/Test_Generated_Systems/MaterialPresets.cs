using UnityEngine;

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
