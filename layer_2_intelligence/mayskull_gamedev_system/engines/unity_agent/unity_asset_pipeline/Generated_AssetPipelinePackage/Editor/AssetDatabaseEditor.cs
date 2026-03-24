using UnityEngine;
using UnityEditor;

namespace AssetPipeline.Editor
{
    [CustomEditor(typeof(AssetDatabase))]
    public class AssetDatabaseEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AssetDatabase component = (AssetDatabase)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AssetDatabase Controls", EditorStyles.boldLabel);
            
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
