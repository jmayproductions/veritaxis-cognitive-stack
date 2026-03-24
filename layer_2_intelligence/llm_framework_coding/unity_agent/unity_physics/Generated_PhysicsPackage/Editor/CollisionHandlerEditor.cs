using UnityEngine;
using UnityEditor;

namespace Physics.Editor
{
    [CustomEditor(typeof(CollisionHandler))]
    public class CollisionHandlerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            CollisionHandler component = (CollisionHandler)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("CollisionHandler Controls", EditorStyles.boldLabel);
            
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
