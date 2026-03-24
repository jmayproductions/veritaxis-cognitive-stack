using UnityEngine;
using Game.Animation;

/// <summary>
/// Example: Complete character animation setup
/// </summary>
public class Example_CharacterAnimation : MonoBehaviour
{
    private AnimationController animController;
    private BlendTreeController blendTree;
    private LookAtIK lookAtIK;
    private FootIK footIK;
    
    private void Start()
    {
        // Setup animation controller
        animController = GetComponent<AnimationController>();
        blendTree = GetComponent<BlendTreeController>();
        
        // Setup IK
        lookAtIK = gameObject.AddComponent<LookAtIK>();
        footIK = gameObject.AddComponent<FootIK>();
    }
    
    private void Update()
    {
        // Get input
        Vector3 moveInput = new Vector3(
            Input.GetAxis("Horizontal"),
            0f,
            Input.GetAxis("Vertical")
        );
        
        float speed = moveInput.magnitude;
        
        // Update blend tree
        blendTree.SetMovement(moveInput, speed);
        
        // Jump
        if (Input.GetKeyDown(KeyCode.Space))
        {
            animController.Trigger("Jump");
        }
        
        // Attack
        if (Input.GetMouseButtonDown(0))
        {
            animController.Trigger("Attack");
        }
    }
}