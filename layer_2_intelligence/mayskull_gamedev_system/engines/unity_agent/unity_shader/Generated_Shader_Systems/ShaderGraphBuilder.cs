using UnityEngine;
using System.Collections.Generic;
#if UNITY_EDITOR
using UnityEditor.ShaderGraph;
using UnityEditor;
#endif

/// <summary>
/// Programmatic Shader Graph builder for creating shaders at runtime or in editor
/// Supports node-based shader creation with visual graph programming
/// </summary>
public class ShaderGraphBuilder : MonoBehaviour
{
    #if UNITY_EDITOR
    [System.Serializable]
    public class ShaderNode
    {
        public string nodeType;
        public string nodeName;
        public Vector2 position;
        public Dictionary<string, object> properties = new Dictionary<string, object>();
        public List<Connection> connections = new List<Connection>();
    }

    [System.Serializable]
    public class Connection
    {
        public string outputNode;
        public string outputSlot;
        public string inputSlot;
    }

    [Header("Shader Graph Configuration")]
    public string shaderName = "CustomShader";
    public string shaderPath = "Assets/Shaders/";
    public bool isUnlit = false;
    public bool useAlpha = false;
    
    private List<ShaderNode> nodes = new List<ShaderNode>();
    
    /// <summary>
    /// Add a node to the shader graph
    /// </summary>
    public ShaderNode AddNode(string nodeType, string nodeName, Vector2 position)
    {
        ShaderNode node = new ShaderNode
        {
            nodeType = nodeType,
            nodeName = nodeName,
            position = position
        };
        nodes.Add(node);
        return node;
    }
    
    /// <summary>
    /// Connect two nodes
    /// </summary>
    public void ConnectNodes(string fromNode, string outputSlot, string toNode, string inputSlot)
    {
        ShaderNode node = nodes.Find(n => n.nodeName == fromNode);
        if (node != null)
        {
            node.connections.Add(new Connection
            {
                outputNode = toNode,
                outputSlot = outputSlot,
                inputSlot = inputSlot
            });
        }
    }
    
    /// <summary>
    /// Create PBR shader with customizable metallic and smoothness
    /// </summary>
    public void CreatePBRShader()
    {
        nodes.Clear();
        
        // Base color input
        var colorNode = AddNode("ColorNode", "BaseColor", new Vector2(0, 0));
        colorNode.properties["Color"] = Color.white;
        
        // Metallic input
        var metallicNode = AddNode("SliderNode", "Metallic", new Vector2(0, 100));
        metallicNode.properties["Value"] = 0.0f;
        
        // Smoothness input
        var smoothnessNode = AddNode("SliderNode", "Smoothness", new Vector2(0, 200));
        smoothnessNode.properties["Value"] = 0.5f;
        
        // Normal map
        var normalNode = AddNode("NormalMapNode", "NormalMap", new Vector2(0, 300));
        
        // Master node (output)
        var masterNode = AddNode("PBRMasterNode", "Master", new Vector2(400, 150));
        
        // Connect nodes
        ConnectNodes("BaseColor", "Out", "Master", "BaseColor");
        ConnectNodes("Metallic", "Out", "Master", "Metallic");
        ConnectNodes("Smoothness", "Out", "Master", "Smoothness");
        ConnectNodes("NormalMap", "Out", "Master", "Normal");
        
        Debug.Log("PBR Shader graph created with " + nodes.Count + " nodes");
    }
    
    /// <summary>
    /// Create toon shader with cel-shading
    /// </summary>
    public void CreateToonShader()
    {
        nodes.Clear();
        
        // Base color
        var colorNode = AddNode("ColorNode", "ToonColor", new Vector2(0, 0));
        
        // Light direction
        var lightDirNode = AddNode("LightDirectionNode", "LightDir", new Vector2(0, 100));
        
        // Normal
        var normalNode = AddNode("NormalNode", "Normal", new Vector2(0, 200));
        
        // Dot product (N dot L)
        var dotNode = AddNode("DotProductNode", "NdotL", new Vector2(200, 150));
        
        // Posterize (cel-shading effect)
        var posterizeNode = AddNode("PosterizeNode", "CelShade", new Vector2(400, 150));
        posterizeNode.properties["Steps"] = 4;
        
        // Master node
        var masterNode = AddNode("UnlitMasterNode", "Master", new Vector2(600, 150));
        
        // Connect nodes
        ConnectNodes("Normal", "Out", "NdotL", "A");
        ConnectNodes("LightDir", "Out", "NdotL", "B");
        ConnectNodes("NdotL", "Out", "CelShade", "In");
        ConnectNodes("ToonColor", "Out", "Master", "Color");
        ConnectNodes("CelShade", "Out", "Master", "Alpha");
        
        Debug.Log("Toon Shader graph created");
    }
    
    /// <summary>
    /// Create water shader with waves and reflections
    /// </summary>
    public void CreateWaterShader()
    {
        nodes.Clear();
        
        // Water color
        var waterColorNode = AddNode("ColorNode", "WaterColor", new Vector2(0, 0));
        waterColorNode.properties["Color"] = new Color(0.1f, 0.3f, 0.5f, 0.8f);
        
        // UV coordinates
        var uvNode = AddNode("UVNode", "UV", new Vector2(0, 100));
        
        // Time node for animation
        var timeNode = AddNode("TimeNode", "Time", new Vector2(0, 200));
        
        // Wave pattern (sine wave)
        var waveNode = AddNode("SineNode", "Wave", new Vector2(200, 150));
        
        // Normal distortion
        var distortNode = AddNode("DistortionNode", "Distort", new Vector2(400, 150));
        
        // Fresnel for edge glow
        var fresnelNode = AddNode("FresnelNode", "Fresnel", new Vector2(400, 250));
        fresnelNode.properties["Power"] = 3.0f;
        
        // Reflection
        var reflectionNode = AddNode("ReflectionProbeNode", "Reflection", new Vector2(400, 350));
        
        // Master node
        var masterNode = AddNode("PBRMasterNode", "Master", new Vector2(800, 200));
        
        Debug.Log("Water Shader graph created");
    }
    
    /// <summary>
    /// Create glass shader with refraction
    /// </summary>
    public void CreateGlassShader()
    {
        nodes.Clear();
        
        // Glass color (tint)
        var colorNode = AddNode("ColorNode", "GlassTint", new Vector2(0, 0));
        colorNode.properties["Color"] = new Color(0.9f, 0.9f, 1.0f, 0.3f);
        
        // Scene color (for refraction)
        var sceneColorNode = AddNode("SceneColorNode", "SceneColor", new Vector2(0, 100));
        
        // Normal map for distortion
        var normalNode = AddNode("NormalMapNode", "DistortionNormal", new Vector2(0, 200));
        
        // Refraction
        var refractNode = AddNode("RefractionNode", "Refraction", new Vector2(400, 100));
        refractNode.properties["IOR"] = 1.45f; // Index of refraction for glass
        
        // Fresnel for edge reflection
        var fresnelNode = AddNode("FresnelNode", "Fresnel", new Vector2(400, 200));
        fresnelNode.properties["Power"] = 5.0f;
        
        // Smoothness
        var smoothnessNode = AddNode("SliderNode", "Smoothness", new Vector2(400, 300));
        smoothnessNode.properties["Value"] = 0.95f;
        
        // Master node
        var masterNode = AddNode("PBRMasterNode", "Master", new Vector2(800, 150));
        
        Debug.Log("Glass Shader graph created");
    }
    
    /// <summary>
    /// Create dissolve shader with texture-based cutoff
    /// </summary>
    public void CreateDissolveShader()
    {
        nodes.Clear();
        
        // Base texture
        var textureNode = AddNode("TextureNode", "BaseTexture", new Vector2(0, 0));
        
        // Dissolve texture (noise)
        var dissolveTexNode = AddNode("TextureNode", "DissolveTexture", new Vector2(0, 100));
        
        // Dissolve amount (animated slider)
        var dissolveAmountNode = AddNode("SliderNode", "DissolveAmount", new Vector2(0, 200));
        dissolveAmountNode.properties["Range"] = new Vector2(0, 1);
        
        // Edge color
        var edgeColorNode = AddNode("ColorNode", "EdgeColor", new Vector2(0, 300));
        edgeColorNode.properties["Color"] = new Color(1, 0.5f, 0, 1); // Orange glow
        
        // Edge width
        var edgeWidthNode = AddNode("SliderNode", "EdgeWidth", new Vector2(0, 400));
        edgeWidthNode.properties["Value"] = 0.1f;
        
        // Compare nodes for cutoff
        var compareNode = AddNode("ComparisonNode", "DissolveCompare", new Vector2(400, 150));
        
        // Master node
        var masterNode = AddNode("UnlitMasterNode", "Master", new Vector2(800, 200));
        
        Debug.Log("Dissolve Shader graph created");
    }
    
    /// <summary>
    /// Export shader graph to asset (Editor only)
    /// </summary>
    public void ExportShaderGraph()
    {
        if (!System.IO.Directory.Exists(shaderPath))
        {
            System.IO.Directory.CreateDirectory(shaderPath);
        }
        
        string fullPath = shaderPath + shaderName + ".shadergraph";
        Debug.Log("Shader graph would be exported to: " + fullPath);
        Debug.Log("Note: Actual ShaderGraph asset creation requires Unity's ShaderGraph API");
    }
    #endif
}
