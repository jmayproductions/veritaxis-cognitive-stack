using UnityEngine;
using UnityEditor;

namespace ArvrIntelligence.Editor
{
    [CustomEditor(typeof(XRManager))]
    public class XRManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            XRManager component = (XRManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("XRManager Controls", EditorStyles.boldLabel);
            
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
