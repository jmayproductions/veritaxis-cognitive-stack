using UnityEngine;
using UnityEditor;

namespace Physics.Editor
{
    [CustomEditor(typeof(PhysicsManager))]
    public class PhysicsManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            PhysicsManager component = (PhysicsManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("PhysicsManager Controls", EditorStyles.boldLabel);
            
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
