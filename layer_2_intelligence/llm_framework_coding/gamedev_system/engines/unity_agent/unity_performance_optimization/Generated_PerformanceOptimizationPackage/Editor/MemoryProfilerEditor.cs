using UnityEngine;
using UnityEditor;

namespace PerformanceOptimization.Editor
{
    [CustomEditor(typeof(MemoryProfiler))]
    public class MemoryProfilerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            MemoryProfiler component = (MemoryProfiler)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("MemoryProfiler Controls", EditorStyles.boldLabel);
            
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
