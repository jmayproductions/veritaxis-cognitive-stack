using UnityEngine;
using UnityEditor;

namespace Ai.Editor
{
    [CustomEditor(typeof(GoalOrientedActionPlanner))]
    public class GoalOrientedActionPlannerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            GoalOrientedActionPlanner component = (GoalOrientedActionPlanner)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("GoalOrientedActionPlanner Controls", EditorStyles.boldLabel);
            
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
