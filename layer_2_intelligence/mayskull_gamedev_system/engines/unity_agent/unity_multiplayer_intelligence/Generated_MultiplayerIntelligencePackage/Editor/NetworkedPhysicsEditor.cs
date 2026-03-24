using UnityEngine;
using UnityEditor;

namespace MultiplayerIntelligence.Editor
{
    [CustomEditor(typeof(NetworkedPhysics))]
    public class NetworkedPhysicsEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            NetworkedPhysics component = (NetworkedPhysics)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("NetworkedPhysics Controls", EditorStyles.boldLabel);
            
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
