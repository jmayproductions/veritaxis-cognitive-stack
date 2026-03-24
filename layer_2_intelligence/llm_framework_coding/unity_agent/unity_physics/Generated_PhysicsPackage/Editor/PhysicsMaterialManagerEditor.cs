using UnityEngine;
using UnityEditor;

namespace Physics.Editor
{
    [CustomEditor(typeof(PhysicsMaterialManager))]
    public class PhysicsMaterialManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            PhysicsMaterialManager component = (PhysicsMaterialManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("PhysicsMaterialManager Controls", EditorStyles.boldLabel);
            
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
