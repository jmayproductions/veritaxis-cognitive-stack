using UnityEngine;
using UnityEditor;

namespace Social.Editor
{
    [CustomEditor(typeof(PartyManager))]
    public class PartyManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            PartyManager component = (PartyManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("PartyManager Controls", EditorStyles.boldLabel);
            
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
