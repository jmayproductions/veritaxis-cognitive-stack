using UnityEngine;
using UnityEditor;

namespace Ai.Editor
{
    [CustomEditor(typeof(NavMeshController))]
    public class NavMeshControllerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            NavMeshController component = (NavMeshController)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("NavMeshController Controls", EditorStyles.boldLabel);
            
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
