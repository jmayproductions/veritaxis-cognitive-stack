using UnityEngine;
using UnityEditor;

namespace Social.Editor
{
    [CustomEditor(typeof(SocialUI))]
    public class SocialUIEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            SocialUI component = (SocialUI)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("SocialUI Controls", EditorStyles.boldLabel);
            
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
