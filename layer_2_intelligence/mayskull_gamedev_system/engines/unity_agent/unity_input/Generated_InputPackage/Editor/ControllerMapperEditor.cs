using UnityEngine;
using UnityEditor;

namespace Input.Editor
{
    [CustomEditor(typeof(ControllerMapper))]
    public class ControllerMapperEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ControllerMapper component = (ControllerMapper)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ControllerMapper Controls", EditorStyles.boldLabel);
            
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
