using UnityEngine;
using Game.Animation;

/// <summary>
/// Example: Ragdoll death effect
/// </summary>
public class Example_RagdollDeath : MonoBehaviour
{
    private RagdollController ragdoll;
    
    private void Start()
    {
        ragdoll = GetComponent<RagdollController>();
    }
    
    public void Die(Vector3 hitPoint, Vector3 hitForce)
    {
        // Enable ragdoll
        ragdoll.EnableRagdoll();
        
        // Apply death force
        ragdoll.ApplyForce(hitForce, hitPoint);
    }
}