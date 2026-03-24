using UnityEngine;
using UnityEditor;

namespace Inventory.Editor
{
    [CustomEditor(typeof(ItemDatabase))]
    public class ItemDatabaseEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ItemDatabase component = (ItemDatabase)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ItemDatabase Controls", EditorStyles.boldLabel);
            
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
