using UnityEngine;
using UnityEditor;

namespace Input.Editor
{
    [CustomEditor(typeof(RebindingSystem))]
    public class RebindingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            RebindingSystem component = (RebindingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("RebindingSystem Controls", EditorStyles.boldLabel);
            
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
