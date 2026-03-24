using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Smart enemy with sensors and targeting
/// </summary>
public class Example_SmartEnemy : MonoBehaviour
{
    private SensorSystem sensors;
    private TargetSelector targetSelector;
    private SmartNavAgent navAgent;
    
    private void Start()
    {
        // Setup sensors
        sensors = gameObject.AddComponent<SensorSystem>();
        
        // Setup targeting
        targetSelector = gameObject.AddComponent<TargetSelector>();
        targetSelector.SetStrategy(TargetingStrategy.HighestThreat);
        
        // Setup navigation
        navAgent = gameObject.AddComponent<SmartNavAgent>();
    }
    
    private void Update()
    {
        // Select target
        targetSelector.UpdateTargetSelection();
        GameObject target = targetSelector.GetCurrentTarget();
        
        if (target != null)
        {
            // Chase target
            navAgent.SetDestination(target.transform.position);
        }
    }
}