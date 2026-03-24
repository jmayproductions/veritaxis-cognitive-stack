using UnityEngine;
using UnityEditor;

namespace Save.Editor
{
    [CustomEditor(typeof(CloudSaveHandler))]
    public class CloudSaveHandlerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            CloudSaveHandler component = (CloudSaveHandler)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("CloudSaveHandler Controls", EditorStyles.boldLabel);
            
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
