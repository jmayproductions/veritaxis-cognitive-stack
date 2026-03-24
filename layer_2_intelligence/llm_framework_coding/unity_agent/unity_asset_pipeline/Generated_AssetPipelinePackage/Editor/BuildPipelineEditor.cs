using UnityEngine;
using UnityEditor;

namespace AssetPipeline.Editor
{
    [CustomEditor(typeof(BuildPipeline))]
    public class BuildPipelineEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            BuildPipeline component = (BuildPipeline)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("BuildPipeline Controls", EditorStyles.boldLabel);
            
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
