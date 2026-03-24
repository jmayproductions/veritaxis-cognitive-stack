using UnityEngine;

namespace Game.AI
{
    /// <summary>
    /// Debug visualizer for AI systems
    /// </summary>
    public class AIDebugVisualizer : MonoBehaviour
    {
        [Header("Visualization")]
        [SerializeField] private bool showPaths = true;
        [SerializeField] private bool showSensors = true;
        [SerializeField] private bool showTargets = true;
        [SerializeField] private bool showFormations = true;
        [SerializeField] private bool showVelocity = true;
        
        [Header("Colors")]
        [SerializeField] private Color pathColor = Color.green;
        [SerializeField] private Color sensorColor = Color.yellow;
        [SerializeField] private Color targetColor = Color.red;
        [SerializeField] private Color velocityColor = Color.cyan;
        
        private void OnDrawGizmos()
        {
            if (showPaths)
                DrawPaths();
            
            if (showSensors)
                DrawSensors();
            
            if (showTargets)
                DrawTargets();
            
            if (showFormations)
                DrawFormations();
            
            if (showVelocity)
                DrawVelocity();
        }
        
        private void DrawPaths()
        {
            var pathfinders = FindObjectsOfType<AStarPathfinder>();
            Gizmos.color = pathColor;
            
            foreach (var pathfinder in pathfinders)
            {
                // Path visualization handled by component
            }
        }
        
        private void DrawSensors()
        {
            var sensors = FindObjectsOfType<SensorSystem>();
            Gizmos.color = sensorColor;
            
            foreach (var sensor in sensors)
            {
                // Sensor visualization handled by component
            }
        }
        
        private void DrawTargets()
        {
            var selectors = FindObjectsOfType<TargetSelector>();
            Gizmos.color = targetColor;
            
            foreach (var selector in selectors)
            {
                // Target visualization handled by component
            }
        }
        
        private void DrawFormations()
        {
            var formations = FindObjectsOfType<FormationManager>();
            
            foreach (var formation in formations)
            {
                // Formation visualization handled by component
            }
        }
        
        private void DrawVelocity()
        {
            var agents = FindObjectsOfType<SteeringBehaviors>();
            Gizmos.color = velocityColor;
            
            foreach (var agent in agents)
            {
                if (agent.Velocity.magnitude > 0.01f)
                {
                    Gizmos.DrawRay(agent.transform.position, agent.Velocity);
                }
            }
        }
        
        /// <summary>
        /// Toggle all visualizations
        /// </summary>
        public void ToggleAll(bool enabled)
        {
            showPaths = enabled;
            showSensors = enabled;
            showTargets = enabled;
            showFormations = enabled;
            showVelocity = enabled;
        }
    }
}