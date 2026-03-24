using UnityEngine;
using UnityEditor;

namespace Vfx.Editor
{
    [CustomEditor(typeof(ScreenEffects))]
    public class ScreenEffectsEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ScreenEffects component = (ScreenEffects)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ScreenEffects Controls", EditorStyles.boldLabel);
            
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
