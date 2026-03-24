using UnityEngine;
using UnityEditor;

namespace Ai.Editor
{
    [CustomEditor(typeof(UtilityAISystem))]
    public class UtilityAISystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            UtilityAISystem component = (UtilityAISystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("UtilityAISystem Controls", EditorStyles.boldLabel);
            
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
