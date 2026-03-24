using UnityEngine;
using UnityEditor;

namespace AdvancedMechanics.Editor
{
    [CustomEditor(typeof(Swimming))]
    public class SwimmingEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            Swimming component = (Swimming)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Swimming Controls", EditorStyles.boldLabel);
            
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
