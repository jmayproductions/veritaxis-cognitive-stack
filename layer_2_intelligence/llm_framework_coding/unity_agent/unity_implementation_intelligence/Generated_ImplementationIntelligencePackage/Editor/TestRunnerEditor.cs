using UnityEngine;
using UnityEditor;

namespace ImplementationIntelligence.Editor
{
    [CustomEditor(typeof(TestRunner))]
    public class TestRunnerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TestRunner component = (TestRunner)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TestRunner Controls", EditorStyles.boldLabel);
            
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
