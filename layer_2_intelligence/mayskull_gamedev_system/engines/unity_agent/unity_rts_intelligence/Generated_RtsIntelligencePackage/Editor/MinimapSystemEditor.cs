using UnityEngine;
using UnityEditor;

namespace RtsIntelligence.Editor
{
    [CustomEditor(typeof(MinimapSystem))]
    public class MinimapSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            MinimapSystem component = (MinimapSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("MinimapSystem Controls", EditorStyles.boldLabel);
            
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
