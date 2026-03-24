using UnityEngine;
using UnityEditor;

namespace Social.Editor
{
    [CustomEditor(typeof(AchievementTracker))]
    public class AchievementTrackerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AchievementTracker component = (AchievementTracker)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AchievementTracker Controls", EditorStyles.boldLabel);
            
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
