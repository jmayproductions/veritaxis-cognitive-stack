using UnityEngine;
using UnityEditor;

namespace RtsIntelligence.Editor
{
    [CustomEditor(typeof(ResourceGathering))]
    public class ResourceGatheringEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            ResourceGathering component = (ResourceGathering)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("ResourceGathering Controls", EditorStyles.boldLabel);
            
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
