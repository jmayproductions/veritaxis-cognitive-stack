using UnityEngine;
using UnityEditor;

namespace Procedural.Editor
{
    [CustomEditor(typeof(NoiseGenerator))]
    public class NoiseGeneratorEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            NoiseGenerator component = (NoiseGenerator)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("NoiseGenerator Controls", EditorStyles.boldLabel);
            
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
