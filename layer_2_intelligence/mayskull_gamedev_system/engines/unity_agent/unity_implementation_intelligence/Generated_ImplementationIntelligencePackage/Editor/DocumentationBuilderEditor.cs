using UnityEngine;
using UnityEditor;

namespace ImplementationIntelligence.Editor
{
    [CustomEditor(typeof(DocumentationBuilder))]
    public class DocumentationBuilderEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DocumentationBuilder component = (DocumentationBuilder)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DocumentationBuilder Controls", EditorStyles.boldLabel);
            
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
