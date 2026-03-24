using UnityEngine;
using UnityEditor;

namespace ArvrIntelligence.Editor
{
    [CustomEditor(typeof(PassthroughManager))]
    public class PassthroughManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            PassthroughManager component = (PassthroughManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("PassthroughManager Controls", EditorStyles.boldLabel);
            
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
