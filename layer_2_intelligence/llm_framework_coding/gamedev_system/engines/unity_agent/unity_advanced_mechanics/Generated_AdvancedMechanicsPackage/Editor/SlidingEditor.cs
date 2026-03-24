using UnityEngine;
using UnityEditor;

namespace AdvancedMechanics.Editor
{
    [CustomEditor(typeof(Sliding))]
    public class SlidingEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            Sliding component = (Sliding)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Sliding Controls", EditorStyles.boldLabel);
            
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
