using UnityEngine;
using System.Collections.Generic;

/// <summary>
/// Library of common shader nodes and their properties
/// Reference for building custom shader graphs
/// </summary>
public class ShaderNodeLibrary : ScriptableObject
{
    [System.Serializable]
    public class NodeDefinition
    {
        public string nodeName;
        public string category;
        public string description;
        public List<InputSlot> inputs = new List<InputSlot>();
        public List<OutputSlot> outputs = new List<OutputSlot>();
    }

    [System.Serializable]
    public class InputSlot
    {
        public string name;
        public string type; // Float, Vector2, Vector3, Vector4, Color, Texture2D
        public object defaultValue;
    }

    [System.Serializable]
    public class OutputSlot
    {
        public string name;
        public string type;
    }

    public List<NodeDefinition> nodes = new List<NodeDefinition>();

    private void OnEnable()
    {
        InitializeLibrary();
    }

    private void InitializeLibrary()
    {
        if (nodes.Count > 0) return;

        // Input Nodes
        AddNode("Color", "Input", "Color input property",
            new InputSlot[] { },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Color" } });

        AddNode("Float", "Input", "Float input property",
            new InputSlot[] { },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Float" } });

        AddNode("Vector2", "Input", "Vector2 input property",
            new InputSlot[] { },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Vector2" } });

        AddNode("Texture2D", "Input", "Texture input property",
            new InputSlot[] { new InputSlot { name = "UV", type = "Vector2" } },
            new OutputSlot[] { new OutputSlot { name = "RGBA", type = "Vector4" }, new OutputSlot { name = "R", type = "Float" } });

        // Math Nodes
        AddNode("Add", "Math", "Add two values",
            new InputSlot[] { new InputSlot { name = "A", type = "Float" }, new InputSlot { name = "B", type = "Float" } },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Float" } });

        AddNode("Multiply", "Math", "Multiply two values",
            new InputSlot[] { new InputSlot { name = "A", type = "Float" }, new InputSlot { name = "B", type = "Float" } },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Float" } });

        AddNode("Power", "Math", "Raise A to the power of B",
            new InputSlot[] { new InputSlot { name = "A", type = "Float" }, new InputSlot { name = "B", type = "Float" } },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Float" } });

        // UV Nodes
        AddNode("UV", "UV", "UV coordinates",
            new InputSlot[] { },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Vector2" } });

        AddNode("Tiling And Offset", "UV", "Tile and offset UVs",
            new InputSlot[] { new InputSlot { name = "UV", type = "Vector2" }, new InputSlot { name = "Tiling", type = "Vector2" }, new InputSlot { name = "Offset", type = "Vector2" } },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Vector2" } });

        // Utility Nodes
        AddNode("Fresnel", "Utility", "Fresnel effect",
            new InputSlot[] { new InputSlot { name = "Normal", type = "Vector3" }, new InputSlot { name = "View Direction", type = "Vector3" }, new InputSlot { name = "Power", type = "Float" } },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Float" } });

        AddNode("Time", "Utility", "Time value for animation",
            new InputSlot[] { },
            new OutputSlot[] { new OutputSlot { name = "Time", type = "Float" }, new OutputSlot { name = "Sine Time", type = "Float" } });

        // Normal Nodes
        AddNode("Normal From Texture", "Normal", "Normal map sampling",
            new InputSlot[] { new InputSlot { name = "Texture", type = "Texture2D" }, new InputSlot { name = "Strength", type = "Float" } },
            new OutputSlot[] { new OutputSlot { name = "Out", type = "Vector3" } });

        Debug.Log("Shader Node Library initialized with " + nodes.Count + " node definitions");
    }

    private void AddNode(string name, string category, string description, InputSlot[] inputs, OutputSlot[] outputs)
    {
        NodeDefinition node = new NodeDefinition
        {
            nodeName = name,
            category = category,
            description = description
        };
        node.inputs.AddRange(inputs);
        node.outputs.AddRange(outputs);
        nodes.Add(node);
    }

    /// <summary>
    /// Get node definition by name
    /// </summary>
    public NodeDefinition GetNode(string nodeName)
    {
        return nodes.Find(n => n.nodeName == nodeName);
    }

    /// <summary>
    /// Get all nodes in a category
    /// </summary>
    public List<NodeDefinition> GetNodesByCategory(string category)
    {
        return nodes.FindAll(n => n.category == category);
    }
}
