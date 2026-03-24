using UnityEngine;
using UnityEditor;

namespace Inventory.Editor
{
    [CustomEditor(typeof(CraftingSystem))]
    public class CraftingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            CraftingSystem component = (CraftingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("CraftingSystem Controls", EditorStyles.boldLabel);
            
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
