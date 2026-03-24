using UnityEngine;
using UnityEditor;

namespace Quest.Editor
{
    [CustomEditor(typeof(ProgressTracker))]
    public class ProgressTrackerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ProgressTracker component = (ProgressTracker)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ProgressTracker Controls", EditorStyles.boldLabel);
            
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
