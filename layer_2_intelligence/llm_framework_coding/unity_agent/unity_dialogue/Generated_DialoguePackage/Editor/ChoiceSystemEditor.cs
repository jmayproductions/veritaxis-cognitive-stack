using UnityEngine;
using UnityEditor;

namespace Dialogue.Editor
{
    [CustomEditor(typeof(ChoiceSystem))]
    public class ChoiceSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ChoiceSystem component = (ChoiceSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ChoiceSystem Controls", EditorStyles.boldLabel);
            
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
