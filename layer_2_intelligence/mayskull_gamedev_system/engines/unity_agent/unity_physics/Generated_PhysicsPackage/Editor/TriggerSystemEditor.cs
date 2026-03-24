using UnityEngine;
using UnityEditor;

namespace Physics.Editor
{
    [CustomEditor(typeof(TriggerSystem))]
    public class TriggerSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TriggerSystem component = (TriggerSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TriggerSystem Controls", EditorStyles.boldLabel);
            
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
