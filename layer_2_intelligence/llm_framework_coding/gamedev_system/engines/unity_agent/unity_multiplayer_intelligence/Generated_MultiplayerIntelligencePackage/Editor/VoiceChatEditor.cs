using UnityEngine;
using UnityEditor;

namespace MultiplayerIntelligence.Editor
{
    [CustomEditor(typeof(VoiceChat))]
    public class VoiceChatEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            VoiceChat component = (VoiceChat)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("VoiceChat Controls", EditorStyles.boldLabel);
            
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
