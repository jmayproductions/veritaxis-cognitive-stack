using UnityEngine;
using UnityEditor;

namespace Dialogue.Editor
{
    [CustomEditor(typeof(ConversationTree))]
    public class ConversationTreeEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ConversationTree component = (ConversationTree)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ConversationTree Controls", EditorStyles.boldLabel);
            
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
