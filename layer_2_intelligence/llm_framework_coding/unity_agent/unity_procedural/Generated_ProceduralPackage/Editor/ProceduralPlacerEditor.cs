using UnityEngine;
using UnityEditor;

namespace Procedural.Editor
{
    [CustomEditor(typeof(ProceduralPlacer))]
    public class ProceduralPlacerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ProceduralPlacer component = (ProceduralPlacer)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ProceduralPlacer Controls", EditorStyles.boldLabel);
            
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
