using UnityEngine;
using UnityEditor;

namespace AdvancedMechanics.Editor
{
    [CustomEditor(typeof(Climbing))]
    public class ClimbingEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            Climbing component = (Climbing)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("Climbing Controls", EditorStyles.boldLabel);
            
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
