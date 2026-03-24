using UnityEngine;
using UnityEditor;

namespace Procedural.Editor
{
    [CustomEditor(typeof(DungeonBuilder))]
    public class DungeonBuilderEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DungeonBuilder component = (DungeonBuilder)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DungeonBuilder Controls", EditorStyles.boldLabel);
            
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
