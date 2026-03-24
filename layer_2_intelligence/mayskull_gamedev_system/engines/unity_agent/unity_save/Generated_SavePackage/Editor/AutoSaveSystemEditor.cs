using UnityEngine;
using UnityEditor;

namespace Save.Editor
{
    [CustomEditor(typeof(AutoSaveSystem))]
    public class AutoSaveSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AutoSaveSystem component = (AutoSaveSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AutoSaveSystem Controls", EditorStyles.boldLabel);
            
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
