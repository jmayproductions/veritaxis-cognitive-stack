using UnityEngine;
using UnityEditor;

namespace Audio.Editor
{
    [CustomEditor(typeof(SpatialAudioManager))]
    public class SpatialAudioManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            SpatialAudioManager component = (SpatialAudioManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("SpatialAudioManager Controls", EditorStyles.boldLabel);
            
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
