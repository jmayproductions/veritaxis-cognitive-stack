using UnityEngine;
using UnityEditor;

namespace Procedural.Editor
{
    [CustomEditor(typeof(MeshGenerator))]
    public class MeshGeneratorEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            MeshGenerator component = (MeshGenerator)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("MeshGenerator Controls", EditorStyles.boldLabel);
            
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
