using UnityEngine;
using UnityEditor;

namespace Audio.Editor
{
    [CustomEditor(typeof(AudioEventSystem))]
    public class AudioEventSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AudioEventSystem component = (AudioEventSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AudioEventSystem Controls", EditorStyles.boldLabel);
            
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
