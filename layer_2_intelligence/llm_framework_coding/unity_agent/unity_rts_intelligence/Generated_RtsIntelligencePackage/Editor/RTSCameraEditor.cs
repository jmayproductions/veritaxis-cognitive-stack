using UnityEngine;
using UnityEditor;

namespace RtsIntelligence.Editor
{
    [CustomEditor(typeof(RTSCamera))]
    public class RTSCameraEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            RTSCamera component = (RTSCamera)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("RTSCamera Controls", EditorStyles.boldLabel);
            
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
