using UnityEngine;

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
