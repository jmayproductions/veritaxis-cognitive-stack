using UnityEngine;
using UnityEditor;

namespace Social.Editor
{
    [CustomEditor(typeof(LeaderboardManager))]
    public class LeaderboardManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            LeaderboardManager component = (LeaderboardManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("LeaderboardManager Controls", EditorStyles.boldLabel);
            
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
