using UnityEngine;
using UnityEditor;

namespace Physics.Editor
{
    [CustomEditor(typeof(RigidbodyController))]
    public class RigidbodyControllerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            RigidbodyController component = (RigidbodyController)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("RigidbodyController Controls", EditorStyles.boldLabel);
            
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
