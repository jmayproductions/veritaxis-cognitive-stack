using UnityEngine;
using UnityEditor;

namespace Save.Editor
{
    [CustomEditor(typeof(DataSerializer))]
    public class DataSerializerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DataSerializer component = (DataSerializer)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DataSerializer Controls", EditorStyles.boldLabel);
            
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
