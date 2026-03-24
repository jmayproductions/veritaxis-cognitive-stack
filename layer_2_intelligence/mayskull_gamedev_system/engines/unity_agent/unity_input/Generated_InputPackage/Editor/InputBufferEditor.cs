using UnityEngine;
using UnityEditor;

namespace Input.Editor
{
    [CustomEditor(typeof(InputBuffer))]
    public class InputBufferEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            InputBuffer component = (InputBuffer)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("InputBuffer Controls", EditorStyles.boldLabel);
            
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
