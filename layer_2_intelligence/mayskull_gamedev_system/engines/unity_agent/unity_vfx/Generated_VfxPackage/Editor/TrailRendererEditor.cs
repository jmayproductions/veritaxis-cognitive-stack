using UnityEngine;
using UnityEditor;

namespace Vfx.Editor
{
    [CustomEditor(typeof(TrailRenderer))]
    public class TrailRendererEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            TrailRenderer component = (TrailRenderer)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("TrailRenderer Controls", EditorStyles.boldLabel);
            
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
