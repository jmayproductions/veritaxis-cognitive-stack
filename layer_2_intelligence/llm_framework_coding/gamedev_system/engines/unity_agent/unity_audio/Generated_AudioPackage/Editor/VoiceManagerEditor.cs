using UnityEngine;
using UnityEditor;

namespace Audio.Editor
{
    [CustomEditor(typeof(VoiceManager))]
    public class VoiceManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            VoiceManager component = (VoiceManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("VoiceManager Controls", EditorStyles.boldLabel);
            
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
