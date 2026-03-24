using UnityEngine;
using UnityEditor;

namespace ArvrIntelligence.Editor
{
    [CustomEditor(typeof(GazeInteraction))]
    public class GazeInteractionEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            GazeInteraction component = (GazeInteraction)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("GazeInteraction Controls", EditorStyles.boldLabel);
            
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
