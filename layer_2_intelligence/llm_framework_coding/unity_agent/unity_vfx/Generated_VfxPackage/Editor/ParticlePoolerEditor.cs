using UnityEngine;
using UnityEditor;

namespace Vfx.Editor
{
    [CustomEditor(typeof(ParticlePooler))]
    public class ParticlePoolerEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ParticlePooler component = (ParticlePooler)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ParticlePooler Controls", EditorStyles.boldLabel);
            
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
