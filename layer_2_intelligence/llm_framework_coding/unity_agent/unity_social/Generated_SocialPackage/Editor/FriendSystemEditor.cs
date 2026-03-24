using UnityEngine;
using UnityEditor;

namespace Social.Editor
{
    [CustomEditor(typeof(FriendSystem))]
    public class FriendSystemEditor : UnityEditor.Editor
    {
        public override void OnInspectorGUI()
        {
            DrawDefaultInspector();
            
            FriendSystem component = (FriendSystem)target;
            
            EditorGUILayout.Space();
            EditorGUILayout.LabelField("FriendSystem Controls", EditorStyles.boldLabel);
            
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
