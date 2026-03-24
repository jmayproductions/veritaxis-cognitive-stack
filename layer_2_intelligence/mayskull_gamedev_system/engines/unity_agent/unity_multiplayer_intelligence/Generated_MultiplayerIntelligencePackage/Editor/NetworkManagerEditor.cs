using UnityEngine;
using UnityEditor;

namespace MultiplayerIntelligence.Editor
{
    [CustomEditor(typeof(NetworkManager))]
    public class NetworkManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            NetworkManager component = (NetworkManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("NetworkManager Controls", EditorStyles.boldLabel);
            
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
