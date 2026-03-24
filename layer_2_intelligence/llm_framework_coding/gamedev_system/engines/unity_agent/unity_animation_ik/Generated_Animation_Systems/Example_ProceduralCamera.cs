using UnityEngine;
using Game.Animation;

/// <summary>
/// Example: Procedural camera with bob and sway
/// </summary>
public class Example_ProceduralCamera : MonoBehaviour
{
    private ProceduralMotion motion;
    
    private void Start()
    {
        motion = gameObject.AddComponent<ProceduralMotion>();
        
        // Configure for walking
        motion.SetHeadBob(1.5f, 0.1f, 0.05f);
        motion.SetSway(0.02f, 6f, 5f);
    }
}