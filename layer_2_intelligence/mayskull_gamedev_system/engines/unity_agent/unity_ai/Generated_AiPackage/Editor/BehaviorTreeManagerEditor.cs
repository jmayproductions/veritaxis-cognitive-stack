using UnityEngine;
using UnityEditor;

namespace Ai.Editor
{
    [CustomEditor(typeof(BehaviorTreeManager))]
    public class BehaviorTreeManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            BehaviorTreeManager component = (BehaviorTreeManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("BehaviorTreeManager Controls", EditorStyles.boldLabel);
            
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
