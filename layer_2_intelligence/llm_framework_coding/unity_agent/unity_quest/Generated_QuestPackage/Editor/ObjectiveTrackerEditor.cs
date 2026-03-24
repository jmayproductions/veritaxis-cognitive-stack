using UnityEngine;
using UnityEditor;

namespace Quest.Editor
{
    [CustomEditor(typeof(ObjectiveTracker))]
    public class ObjectiveTrackerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ObjectiveTracker component = (ObjectiveTracker)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ObjectiveTracker Controls", EditorStyles.boldLabel);
            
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
