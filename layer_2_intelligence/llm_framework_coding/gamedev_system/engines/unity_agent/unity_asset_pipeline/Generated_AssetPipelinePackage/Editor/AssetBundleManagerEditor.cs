using UnityEngine;
using UnityEditor;

namespace AssetPipeline.Editor
{
    [CustomEditor(typeof(AssetBundleManager))]
    public class AssetBundleManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AssetBundleManager component = (AssetBundleManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AssetBundleManager Controls", EditorStyles.boldLabel);
            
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
