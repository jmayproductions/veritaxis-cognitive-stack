using UnityEngine;
using UnityEditor;

namespace Ui.Editor
{
    [CustomEditor(typeof(InventoryUI))]
    public class InventoryUIEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            InventoryUI component = (InventoryUI)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("InventoryUI Controls", EditorStyles.boldLabel);
            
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
