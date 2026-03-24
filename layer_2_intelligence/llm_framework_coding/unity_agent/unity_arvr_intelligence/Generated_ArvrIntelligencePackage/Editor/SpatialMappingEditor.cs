using UnityEngine;
using UnityEditor;

namespace ArvrIntelligence.Editor
{
    [CustomEditor(typeof(SpatialMapping))]
    public class SpatialMappingEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            SpatialMapping component = (SpatialMapping)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("SpatialMapping Controls", EditorStyles.boldLabel);
            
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
