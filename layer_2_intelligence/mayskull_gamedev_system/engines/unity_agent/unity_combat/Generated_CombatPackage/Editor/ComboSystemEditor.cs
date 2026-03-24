using UnityEngine;
using UnityEditor;

namespace Combat.Editor
{
    [CustomEditor(typeof(ComboSystem))]
    public class ComboSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ComboSystem component = (ComboSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ComboSystem Controls", EditorStyles.boldLabel);
            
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
