using UnityEngine;
using UnityEditor;

namespace Physics.Editor
{
    [CustomEditor(typeof(ForceApplicator))]
    public class ForceApplicatorEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ForceApplicator component = (ForceApplicator)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ForceApplicator Controls", EditorStyles.boldLabel);
            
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
