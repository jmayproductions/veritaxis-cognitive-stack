using UnityEngine;
using UnityEditor;

namespace Inventory.Editor
{
    [CustomEditor(typeof(LootManager))]
    public class LootManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            LootManager component = (LootManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("LootManager Controls", EditorStyles.boldLabel);
            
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
