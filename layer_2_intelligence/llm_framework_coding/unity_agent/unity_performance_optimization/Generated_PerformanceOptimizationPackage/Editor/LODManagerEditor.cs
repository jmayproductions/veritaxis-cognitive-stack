using UnityEngine;
using UnityEditor;

namespace PerformanceOptimization.Editor
{
    [CustomEditor(typeof(LODManager))]
    public class LODManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            LODManager component = (LODManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("LODManager Controls", EditorStyles.boldLabel);
            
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
