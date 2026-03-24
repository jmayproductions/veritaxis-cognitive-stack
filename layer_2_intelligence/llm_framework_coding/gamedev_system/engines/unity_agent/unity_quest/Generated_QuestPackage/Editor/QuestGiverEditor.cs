using UnityEngine;
using UnityEditor;

namespace Quest.Editor
{
    [CustomEditor(typeof(QuestGiver))]
    public class QuestGiverEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            QuestGiver component = (QuestGiver)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("QuestGiver Controls", EditorStyles.boldLabel);
            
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
