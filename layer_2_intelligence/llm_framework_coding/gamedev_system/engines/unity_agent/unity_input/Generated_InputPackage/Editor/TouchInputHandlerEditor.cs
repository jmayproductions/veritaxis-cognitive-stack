using UnityEngine;
using UnityEditor;

namespace Input.Editor
{
    [CustomEditor(typeof(TouchInputHandler))]
    public class TouchInputHandlerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TouchInputHandler component = (TouchInputHandler)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TouchInputHandler Controls", EditorStyles.boldLabel);
            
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
