using UnityEngine;
using UnityEditor;

namespace Procedural.Editor
{
    [CustomEditor(typeof(TerrainGenerator))]
    public class TerrainGeneratorEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TerrainGenerator component = (TerrainGenerator)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TerrainGenerator Controls", EditorStyles.boldLabel);
            
            if (GUILayout.Button("Enable"))
            {
                component.Enable();
            }
            
            if (GUILayout.Button("Disable"))
            {
                component.Disable();
            }
        }
    }
}
