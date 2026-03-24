using UnityEngine;

/// <summary>
/// Unity 6 Articulation Body Enhancements
/// Improved robotics and vehicle physics
/// </summary>
[RequireComponent(typeof(ArticulationBody))]
public class ArticulationBodyController : MonoBehaviour
{
    [Header("References")]
    public ArticulationBody articulationBody;
    
    [Header("Drive Settings")]
    public bool useDrives = true;
    public float driveStiffness = 10000f;
    public float driveDamping = 100f;
    public float driveForceLimit = 1000f;
    
    [Header("Joint Control")]
    public bool enableJointControl = true;
    public float targetPosition = 0f;
    public float targetVelocity = 0f;
    
    void Start()
    {
        if (articulationBody == null)
            articulationBody = GetComponent<ArticulationBody>();
        
        ConfigureArticulationBody();
    }
    
    void ConfigureArticulationBody()
    {
        #if UNITY_6000_0_OR_NEWER
        // Unity 6 enhanced articulation body features
        
        if (useDrives)
        {
            ConfigureDrives();
        }
        
        // Unity 6 improvements:
        // - Better stability
        // - Improved solver
        // - Enhanced performance
        
        Debug.Log("Articulation Body configured with Unity 6 enhancements");
        #else
        ConfigureDrives();
        #endif
    }
    
    void ConfigureDrives()
    {
        ArticulationDrive drive = articulationBody.xDrive;
        drive.stiffness = driveStiffness;
        drive.damping = driveDamping;
        drive.forceLimit = driveForceLimit;
        
        articulationBody.xDrive = drive;
    }
    
    public void SetTargetPosition(float position)
    {
        if (!enableJointControl) return;
        
        targetPosition = position;
        
        ArticulationDrive drive = articulationBody.xDrive;
        drive.target = targetPosition;
        articulationBody.xDrive = drive;
    }
    
    public void SetTargetVelocity(float velocity)
    {
        if (!enableJointControl) return;
        
        targetVelocity = velocity;
        
        ArticulationDrive drive = articulationBody.xDrive;
        drive.targetVelocity = targetVelocity;
        articulationBody.xDrive = drive;
    }
    
    public void ApplyForce(Vector3 force)
    {
        articulationBody.AddForce(force, ForceMode.Force);
    }
    
    public void ApplyTorque(Vector3 torque)
    {
        articulationBody.AddTorque(torque, ForceMode.Force);
    }
    
    public Vector3 GetJointPosition()
    {
        return articulationBody.jointPosition;
    }
    
    public Vector3 GetJointVelocity()
    {
        return articulationBody.jointVelocity;
    }
}
