using UnityEngine;
using UnityEditor;

namespace Combat.Editor
{
    [CustomEditor(typeof(DamageSystem))]
    public class DamageSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DamageSystem component = (DamageSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DamageSystem Controls", EditorStyles.boldLabel);
            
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
