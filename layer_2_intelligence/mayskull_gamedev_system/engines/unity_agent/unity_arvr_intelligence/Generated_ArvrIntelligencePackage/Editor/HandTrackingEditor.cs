using UnityEngine;
using UnityEditor;

namespace ArvrIntelligence.Editor
{
    [CustomEditor(typeof(HandTracking))]
    public class HandTrackingEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            HandTracking component = (HandTracking)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("HandTracking Controls", EditorStyles.boldLabel);
            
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
