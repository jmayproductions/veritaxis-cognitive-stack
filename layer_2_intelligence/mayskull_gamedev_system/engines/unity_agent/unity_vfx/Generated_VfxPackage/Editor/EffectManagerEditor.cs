using UnityEngine;
using UnityEditor;

namespace Vfx.Editor
{
    [CustomEditor(typeof(EffectManager))]
    public class EffectManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            EffectManager component = (EffectManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("EffectManager Controls", EditorStyles.boldLabel);
            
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
