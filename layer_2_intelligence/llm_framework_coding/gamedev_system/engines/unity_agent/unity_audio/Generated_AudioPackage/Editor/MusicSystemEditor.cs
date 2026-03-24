using UnityEngine;
using UnityEditor;

namespace Audio.Editor
{
    [CustomEditor(typeof(MusicSystem))]
    public class MusicSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            MusicSystem component = (MusicSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("MusicSystem Controls", EditorStyles.boldLabel);
            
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
