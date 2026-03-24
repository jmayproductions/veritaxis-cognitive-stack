using UnityEngine;
using UnityEditor;

namespace ImplementationIntelligence.Editor
{
    [CustomEditor(typeof(CodeGenerator))]
    public class CodeGeneratorEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            CodeGenerator component = (CodeGenerator)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("CodeGenerator Controls", EditorStyles.boldLabel);
            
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
