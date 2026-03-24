using UnityEngine;
using UnityEditor;

namespace MultiplayerIntelligence.Editor
{
    [CustomEditor(typeof(LobbySystem))]
    public class LobbySystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            LobbySystem component = (LobbySystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("LobbySystem Controls", EditorStyles.boldLabel);
            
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
