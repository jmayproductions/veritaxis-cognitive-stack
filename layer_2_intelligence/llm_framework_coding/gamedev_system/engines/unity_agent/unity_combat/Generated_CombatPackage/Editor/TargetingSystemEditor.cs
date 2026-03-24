using UnityEngine;
using UnityEditor;

namespace Combat.Editor
{
    [CustomEditor(typeof(TargetingSystem))]
    public class TargetingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TargetingSystem component = (TargetingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TargetingSystem Controls", EditorStyles.boldLabel);
            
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
