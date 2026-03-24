using UnityEngine;
using UnityEditor;

namespace Input.Editor
{
    [CustomEditor(typeof(InputManager))]
    public class InputManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            InputManager component = (InputManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("InputManager Controls", EditorStyles.boldLabel);
            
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
