using UnityEngine;
using UnityEditor;

namespace PerformanceOptimization.Editor
{
    [CustomEditor(typeof(OcclusionCuller))]
    public class OcclusionCullerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            OcclusionCuller component = (OcclusionCuller)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("OcclusionCuller Controls", EditorStyles.boldLabel);
            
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
