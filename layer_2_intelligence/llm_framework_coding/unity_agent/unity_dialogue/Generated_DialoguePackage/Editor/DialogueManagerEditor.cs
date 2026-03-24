using UnityEngine;
using UnityEditor;

namespace Dialogue.Editor
{
    [CustomEditor(typeof(DialogueManager))]
    public class DialogueManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DialogueManager component = (DialogueManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DialogueManager Controls", EditorStyles.boldLabel);
            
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
