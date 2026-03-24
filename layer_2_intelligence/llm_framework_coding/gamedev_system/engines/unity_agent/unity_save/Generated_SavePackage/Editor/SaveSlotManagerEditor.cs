using UnityEngine;
using UnityEditor;

namespace Save.Editor
{
    [CustomEditor(typeof(SaveSlotManager))]
    public class SaveSlotManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            SaveSlotManager component = (SaveSlotManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("SaveSlotManager Controls", EditorStyles.boldLabel);
            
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
