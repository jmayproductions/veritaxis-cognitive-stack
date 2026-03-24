using UnityEngine;
using UnityEditor;

namespace PerformanceOptimization.Editor
{
    [CustomEditor(typeof(PerformanceMonitor))]
    public class PerformanceMonitorEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            PerformanceMonitor component = (PerformanceMonitor)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("PerformanceMonitor Controls", EditorStyles.boldLabel);
            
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
