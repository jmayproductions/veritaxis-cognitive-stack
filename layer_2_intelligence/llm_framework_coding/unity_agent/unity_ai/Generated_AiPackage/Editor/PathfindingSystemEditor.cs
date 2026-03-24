using UnityEngine;
using UnityEditor;

namespace Ai.Editor
{
    [CustomEditor(typeof(PathfindingSystem))]
    public class PathfindingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            PathfindingSystem component = (PathfindingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("PathfindingSystem Controls", EditorStyles.boldLabel);
            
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
