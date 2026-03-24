using UnityEngine;
using UnityEditor;

namespace ImplementationIntelligence.Editor
{
    [CustomEditor(typeof(ValidationEngine))]
    public class ValidationEngineEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ValidationEngine component = (ValidationEngine)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ValidationEngine Controls", EditorStyles.boldLabel);
            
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
