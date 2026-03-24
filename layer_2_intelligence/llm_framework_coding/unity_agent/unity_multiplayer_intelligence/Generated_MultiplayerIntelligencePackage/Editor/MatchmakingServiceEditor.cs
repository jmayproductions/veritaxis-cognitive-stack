using UnityEngine;
using UnityEditor;

namespace MultiplayerIntelligence.Editor
{
    [CustomEditor(typeof(MatchmakingService))]
    public class MatchmakingServiceEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            MatchmakingService component = (MatchmakingService)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("MatchmakingService Controls", EditorStyles.boldLabel);
            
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
