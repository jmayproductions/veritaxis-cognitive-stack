using UnityEngine;
using UnityEditor;

namespace Vfx.Editor
{
    [CustomEditor(typeof(DecalSystem))]
    public class DecalSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            DecalSystem component = (DecalSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("DecalSystem Controls", EditorStyles.boldLabel);
            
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
