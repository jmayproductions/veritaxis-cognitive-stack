using UnityEngine;
using UnityEditor;

namespace AdvancedMechanics.Editor
{
    [CustomEditor(typeof(GrapplingHook))]
    public class GrapplingHookEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            GrapplingHook component = (GrapplingHook)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("GrapplingHook Controls", EditorStyles.boldLabel);
            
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
