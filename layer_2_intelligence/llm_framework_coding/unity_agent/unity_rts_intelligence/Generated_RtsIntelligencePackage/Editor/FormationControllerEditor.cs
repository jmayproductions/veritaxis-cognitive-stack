using UnityEngine;
using UnityEditor;

namespace RtsIntelligence.Editor
{
    [CustomEditor(typeof(FormationController))]
    public class FormationControllerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            FormationController component = (FormationController)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("FormationController Controls", EditorStyles.boldLabel);
            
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
