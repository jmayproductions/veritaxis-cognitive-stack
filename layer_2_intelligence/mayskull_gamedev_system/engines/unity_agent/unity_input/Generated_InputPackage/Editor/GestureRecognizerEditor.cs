using UnityEngine;
using UnityEditor;

namespace Input.Editor
{
    [CustomEditor(typeof(GestureRecognizer))]
    public class GestureRecognizerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            GestureRecognizer component = (GestureRecognizer)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("GestureRecognizer Controls", EditorStyles.boldLabel);
            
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
