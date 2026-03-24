using UnityEngine;
using UnityEditor;

namespace AssetPipeline.Editor
{
    [CustomEditor(typeof(ResourcePooler))]
    public class ResourcePoolerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ResourcePooler component = (ResourcePooler)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ResourcePooler Controls", EditorStyles.boldLabel);
            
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
