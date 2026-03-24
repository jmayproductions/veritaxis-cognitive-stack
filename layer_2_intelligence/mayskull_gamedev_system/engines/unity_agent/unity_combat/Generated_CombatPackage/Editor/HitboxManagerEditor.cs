using UnityEngine;
using UnityEditor;

namespace Combat.Editor
{
    [CustomEditor(typeof(HitboxManager))]
    public class HitboxManagerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            HitboxManager component = (HitboxManager)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("HitboxManager Controls", EditorStyles.boldLabel);
            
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
