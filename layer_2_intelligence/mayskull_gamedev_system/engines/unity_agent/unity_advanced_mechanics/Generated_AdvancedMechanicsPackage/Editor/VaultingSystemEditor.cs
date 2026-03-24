using UnityEngine;
using UnityEditor;

namespace AdvancedMechanics.Editor
{
    [CustomEditor(typeof(VaultingSystem))]
    public class VaultingSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            VaultingSystem component = (VaultingSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("VaultingSystem Controls", EditorStyles.boldLabel);
            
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
