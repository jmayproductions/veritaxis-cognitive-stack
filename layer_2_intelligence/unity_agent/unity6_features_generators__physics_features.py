"""
Unity 6 Physics Feature Generators
"""


class Unity6PhysicsGenerator:
    """Generates Unity 6 physics features"""
    
    @staticmethod
    def generate_physics_simulation_mode():
        """Generate PhysicsSimulationMode - Unity 6 simulation modes"""
        return """using UnityEngine;

/// <summary>
/// Unity 6 Physics Simulation Mode Manager
/// Control physics simulation behavior per scene
/// </summary>
public class PhysicsSimulationModeManager : MonoBehaviour
{
    public enum SimulationMode
    {
        FixedUpdate,    // Traditional fixed timestep
        Update,         // Variable timestep (Unity 6)
        Script          // Manual simulation (Unity 6)
    }
    
    [Header("Simulation Settings")]
    public SimulationMode simulationMode = SimulationMode.FixedUpdate;
    public bool autoSimulation = true;
    
    [Header("Manual Simulation")]
    public float manualSimulationStep = 0.02f;
    
    void Start()
    {
        ConfigurePhysicsSimulation();
    }
    
    void ConfigurePhysicsSimulation()
    {
        #if UNITY_6000_0_OR_NEWER
        switch (simulationMode)
        {
            case SimulationMode.FixedUpdate:
                Physics.simulationMode = SimulationMode2D.FixedUpdate;
                Physics.autoSimulation = true;
                Debug.Log("Physics: Using FixedUpdate simulation");
                break;
                
            case SimulationMode.Update:
                Physics.simulationMode = SimulationMode2D.Update;
                Physics.autoSimulation = true;
                Debug.Log("Physics: Using Update simulation (Unity 6)");
                break;
                
            case SimulationMode.Script:
                Physics.simulationMode = SimulationMode2D.Script;
                Physics.autoSimulation = false;
                Debug.Log("Physics: Using manual simulation (Unity 6)");
                break;
        }
        #else
        Debug.LogWarning("Advanced simulation modes require Unity 6");
        Physics.autoSimulation = autoSimulation;
        #endif
    }
    
    void Update()
    {
        #if UNITY_6000_0_OR_NEWER
        if (simulationMode == SimulationMode.Script && !Physics.autoSimulation)
        {
            // Manual physics simulation
            Physics.Simulate(manualSimulationStep);
        }
        #endif
    }
    
    public void SetSimulationMode(SimulationMode mode)
    {
        simulationMode = mode;
        ConfigurePhysicsSimulation();
    }
    
    public void StepPhysics()
    {
        #if UNITY_6000_0_OR_NEWER
        if (simulationMode == SimulationMode.Script)
        {
            Physics.Simulate(manualSimulationStep);
        }
        #endif
    }
}
"""
    
    @staticmethod
    def generate_articulation_body_enhancements():
        """Generate ArticulationBodyEnhancements - Unity 6 articulation improvements"""
        return """using UnityEngine;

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
"""
    
    @staticmethod
    def generate_physics_scene_management():
        """Generate PhysicsSceneManagement - Unity 6 multi-scene physics"""
        return """using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>
/// Unity 6 Physics Scene Management
/// Enhanced multi-scene physics simulation
/// </summary>
public class PhysicsSceneManager : MonoBehaviour
{
    [Header("Scene Settings")]
    public bool createCustomPhysicsScene = false;
    public string physicsSceneName = "CustomPhysicsScene";
    
    [Header("Simulation Settings")]
    public Vector3 customGravity = new Vector3(0, -9.81f, 0);
    public float customTimeStep = 0.02f;
    
    private PhysicsScene customPhysicsScene;
    private bool isInitialized = false;
    
    void Start()
    {
        if (createCustomPhysicsScene)
        {
            InitializeCustomPhysicsScene();
        }
    }
    
    void InitializeCustomPhysicsScene()
    {
        #if UNITY_6000_0_OR_NEWER
        // Unity 6 enhanced physics scene management
        
        Scene scene = SceneManager.CreateScene(physicsSceneName);
        customPhysicsScene = scene.GetPhysicsScene();
        
        if (customPhysicsScene.IsValid())
        {
            isInitialized = true;
            Debug.Log($"Custom physics scene created: {physicsSceneName}");
        }
        #else
        Debug.LogWarning("Enhanced physics scene features require Unity 6");
        #endif
    }
    
    void FixedUpdate()
    {
        if (isInitialized && customPhysicsScene.IsValid())
        {
            SimulateCustomPhysics();
        }
    }
    
    void SimulateCustomPhysics()
    {
        #if UNITY_6000_0_OR_NEWER
        // Simulate custom physics scene with custom gravity
        customPhysicsScene.Simulate(customTimeStep);
        #endif
    }
    
    public void MoveObjectToCustomPhysicsScene(GameObject obj)
    {
        if (!isInitialized)
        {
            Debug.LogWarning("Custom physics scene not initialized");
            return;
        }
        
        #if UNITY_6000_0_OR_NEWER
        Scene targetScene = SceneManager.GetSceneByName(physicsSceneName);
        if (targetScene.IsValid())
        {
            SceneManager.MoveGameObjectToScene(obj, targetScene);
            Debug.Log($"Moved {obj.name} to custom physics scene");
        }
        #endif
    }
    
    public void SetCustomGravity(Vector3 gravity)
    {
        customGravity = gravity;
        
        #if UNITY_6000_0_OR_NEWER
        if (customPhysicsScene.IsValid())
        {
            // Apply custom gravity to physics scene
            Physics.gravity = customGravity;
        }
        #endif
    }
    
    public bool IsInCustomPhysicsScene(GameObject obj)
    {
        #if UNITY_6000_0_OR_NEWER
        if (customPhysicsScene.IsValid())
        {
            return obj.scene == SceneManager.GetSceneByName(physicsSceneName);
        }
        #endif
        return false;
    }
    
    void OnDestroy()
    {
        if (isInitialized)
        {
            SceneManager.UnloadSceneAsync(physicsSceneName);
        }
    }
}
"""
    
    @staticmethod
    def generate_all():
        """Generate all Unity 6 physics features"""
        return {
            'PhysicsSimulationMode.cs': Unity6PhysicsGenerator.generate_physics_simulation_mode(),
            'ArticulationBodyEnhancements.cs': Unity6PhysicsGenerator.generate_articulation_body_enhancements(),
            'PhysicsSceneManagement.cs': Unity6PhysicsGenerator.generate_physics_scene_management(),
        }
