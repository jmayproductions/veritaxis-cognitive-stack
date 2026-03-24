using UnityEngine;
using UnityEditor;

namespace RtsIntelligence.Editor
{
    [CustomEditor(typeof(BuildingSystem))]
    public class BuildingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            BuildingSystem component = (BuildingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("BuildingSystem Controls", EditorStyles.boldLabel);
            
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
