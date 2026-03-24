using UnityEngine;
using UnityEditor;

namespace Ui.Editor
{
    [CustomEditor(typeof(HUDSystem))]
    public class HUDSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            HUDSystem component = (HUDSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("HUDSystem Controls", EditorStyles.boldLabel);
            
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
