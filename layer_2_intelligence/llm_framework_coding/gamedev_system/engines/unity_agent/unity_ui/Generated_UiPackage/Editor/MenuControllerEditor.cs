using UnityEngine;
using UnityEditor;

namespace Ui.Editor
{
    [CustomEditor(typeof(MenuController))]
    public class MenuControllerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            MenuController component = (MenuController)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("MenuController Controls", EditorStyles.boldLabel);
            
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
