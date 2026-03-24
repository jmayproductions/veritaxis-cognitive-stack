using UnityEngine;
using UnityEditor;

namespace PerformanceOptimization.Editor
{
    [CustomEditor(typeof(BatchingSystem))]
    public class BatchingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            BatchingSystem component = (BatchingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("BatchingSystem Controls", EditorStyles.boldLabel);
            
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
