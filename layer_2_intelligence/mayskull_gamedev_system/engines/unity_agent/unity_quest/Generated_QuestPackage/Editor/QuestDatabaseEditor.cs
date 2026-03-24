using UnityEngine;
using UnityEditor;

namespace Quest.Editor
{
    [CustomEditor(typeof(QuestDatabase))]
    public class QuestDatabaseEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            QuestDatabase component = (QuestDatabase)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("QuestDatabase Controls", EditorStyles.boldLabel);
            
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
