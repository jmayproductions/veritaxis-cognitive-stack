using UnityEngine;
using UnityEditor;

namespace Audio.Editor
{
    [CustomEditor(typeof(AudioMixerController))]
    public class AudioMixerControllerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AudioMixerController component = (AudioMixerController)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AudioMixerController Controls", EditorStyles.boldLabel);
            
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
