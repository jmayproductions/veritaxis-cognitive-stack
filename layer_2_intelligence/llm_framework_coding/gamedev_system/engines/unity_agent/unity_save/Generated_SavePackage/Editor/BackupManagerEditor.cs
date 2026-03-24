using UnityEngine;
using UnityEditor;

namespace Save.Editor
{
    [CustomEditor(typeof(BackupManager))]
    public class BackupManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            BackupManager component = (BackupManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("BackupManager Controls", EditorStyles.boldLabel);
            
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
