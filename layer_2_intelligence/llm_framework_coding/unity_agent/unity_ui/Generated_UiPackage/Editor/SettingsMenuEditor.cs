using UnityEngine;
using UnityEditor;

namespace Ui.Editor
{
    [CustomEditor(typeof(SettingsMenu))]
    public class SettingsMenuEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            SettingsMenu component = (SettingsMenu)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("SettingsMenu Controls", EditorStyles.boldLabel);
            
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
