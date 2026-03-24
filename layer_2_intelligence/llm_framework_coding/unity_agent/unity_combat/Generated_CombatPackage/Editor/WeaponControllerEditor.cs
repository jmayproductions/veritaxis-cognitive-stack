using UnityEngine;
using UnityEditor;

namespace Combat.Editor
{
    [CustomEditor(typeof(WeaponController))]
    public class WeaponControllerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            WeaponController component = (WeaponController)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("WeaponController Controls", EditorStyles.boldLabel);
            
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
