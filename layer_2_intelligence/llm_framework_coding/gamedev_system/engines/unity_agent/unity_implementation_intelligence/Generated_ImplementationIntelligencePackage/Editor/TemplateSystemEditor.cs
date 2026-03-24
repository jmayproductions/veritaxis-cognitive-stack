using UnityEngine;
using UnityEditor;

namespace ImplementationIntelligence.Editor
{
    [CustomEditor(typeof(TemplateSystem))]
    public class TemplateSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TemplateSystem component = (TemplateSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TemplateSystem Controls", EditorStyles.boldLabel);
            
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
