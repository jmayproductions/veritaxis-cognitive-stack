using UnityEngine;
using UnityEditor;

namespace AssetPipeline.Editor
{
    [CustomEditor(typeof(AddressableLoader))]
    public class AddressableLoaderEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            AddressableLoader component = (AddressableLoader)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("AddressableLoader Controls", EditorStyles.boldLabel);
            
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
