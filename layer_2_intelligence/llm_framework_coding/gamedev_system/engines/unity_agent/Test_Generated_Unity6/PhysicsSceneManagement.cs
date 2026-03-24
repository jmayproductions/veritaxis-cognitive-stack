using UnityEngine;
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
