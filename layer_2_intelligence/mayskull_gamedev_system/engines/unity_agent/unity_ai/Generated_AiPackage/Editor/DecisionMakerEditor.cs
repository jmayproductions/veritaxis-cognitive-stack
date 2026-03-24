using UnityEngine;
using UnityEditor;

namespace Ai.Editor
{
    [CustomEditor(typeof(DecisionMaker))]
    public class DecisionMakerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DecisionMaker component = (DecisionMaker)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DecisionMaker Controls", EditorStyles.boldLabel);
            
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
