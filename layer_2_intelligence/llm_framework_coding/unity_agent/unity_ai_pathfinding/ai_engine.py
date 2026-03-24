"""
Unity AI & Pathfinding Intelligence - Main Engine
Module #167

Orchestrates AI and pathfinding system generation for Unity games.
Combines behavior, pathfinding, perception, steering, and formation systems.
"""

import os
from typing import Dict, List
from generators.behavior_systems import BehaviorSystemsGenerator
from generators.pathfinding_systems import PathfindingSystemsGenerator
from generators.perception_decision import PerceptionDecisionGenerator
from generators.steering_formation import SteeringFormationGenerator


class UnityAIEngine:
    """Main engine for Unity AI and pathfinding generation"""
    
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self.behavior_gen = BehaviorSystemsGenerator()
        self.pathfinding_gen = PathfindingSystemsGenerator()
        self.perception_gen = PerceptionDecisionGenerator()
        self.steering_gen = SteeringFormationGenerator()
        
        self.systems = {
            "behavior": [],
            "pathfinding": [],
            "perception": [],
            "steering": [],
            "utilities": []
        }
    
    def generate_complete_ai_system(self, project_name: str = "MyGame") -> Dict[str, str]:
        """
        Generate complete AI system with all components
        
        Returns dictionary of filename -> code mappings
        """
        
        print(f"\n{'='*70}")
        print(f"Unity AI & Pathfinding Intelligence - Complete System Generation")
        print(f"Project: {project_name}")
        print(f"{'='*70}\n")
        
        all_files = {}
        
        # Generate behavior systems
        print("🧠 Generating Behavior Systems...")
        behavior_files = self.behavior_gen.generate_all_behavior_systems()
        all_files.update(behavior_files)
        self.systems["behavior"] = list(behavior_files.keys())
        print(f"   ✓ Generated {len(behavior_files)} behavior systems")
        
        # Generate pathfinding systems
        print("\n🗺️  Generating Pathfinding Systems...")
        pathfinding_files = self.pathfinding_gen.generate_all_pathfinding()
        all_files.update(pathfinding_files)
        self.systems["pathfinding"] = list(pathfinding_files.keys())
        print(f"   ✓ Generated {len(pathfinding_files)} pathfinding systems")
        
        # Generate perception/decision systems
        print("\n👁️  Generating Perception & Decision Systems...")
        perception_files = self.perception_gen.generate_all_perception_decision()
        all_files.update(perception_files)
        self.systems["perception"] = list(perception_files.keys())
        print(f"   ✓ Generated {len(perception_files)} perception systems")
        
        # Generate steering/formation systems
        print("\n🎯 Generating Steering & Formation Systems...")
        steering_files = self.steering_gen.generate_all_steering_formation()
        all_files.update(steering_files)
        self.systems["steering"] = list(steering_files.keys())
        print(f"   ✓ Generated {len(steering_files)} steering systems")
        
        # Generate utility systems
        print("\n🔧 Generating Utility Systems...")
        utility_files = self._generate_utilities()
        all_files.update(utility_files)
        self.systems["utilities"] = list(utility_files.keys())
        print(f"   ✓ Generated {len(utility_files)} utility systems")
        
        print(f"\n{'='*70}")
        print(f"✅ Total: {len(all_files)} C# files generated")
        print(f"{'='*70}\n")
        
        return all_files
    
    def _generate_utilities(self) -> Dict[str, str]:
        """Generate utility helper systems"""
        
        utilities = {}
        
        # AI Manager
        utilities["AIManager.cs"] = self._generate_ai_manager()
        
        # Debug Visualizer
        utilities["AIDebugVisualizer.cs"] = self._generate_debug_visualizer()
        
        return utilities
    
    def _generate_ai_manager(self) -> str:
        """Generate AIManager for coordinating AI systems"""
        
        return '''using UnityEngine;
using System.Collections.Generic;

namespace Game.AI
{
    /// <summary>
    /// Central manager for AI systems
    /// </summary>
    public class AIManager : MonoBehaviour
    {
        private static AIManager instance;
        public static AIManager Instance
        {
            get
            {
                if (instance == null)
                {
                    instance = FindObjectOfType<AIManager>();
                    if (instance == null)
                    {
                        GameObject go = new GameObject("AIManager");
                        instance = go.AddComponent<AIManager>();
                    }
                }
                return instance;
            }
        }
        
        [Header("Global Settings")]
        [SerializeField] private bool enableAI = true;
        [SerializeField] private float globalTimeScale = 1f;
        
        private List<MonoBehaviour> registeredAIs = new List<MonoBehaviour>();
        
        private void Awake()
        {
            if (instance != null && instance != this)
            {
                Destroy(gameObject);
                return;
            }
            
            instance = this;
            DontDestroyOnLoad(gameObject);
        }
        
        /// <summary>
        /// Register AI component
        /// </summary>
        public void RegisterAI(MonoBehaviour ai)
        {
            if (!registeredAIs.Contains(ai))
            {
                registeredAIs.Add(ai);
            }
        }
        
        /// <summary>
        /// Unregister AI component
        /// </summary>
        public void UnregisterAI(MonoBehaviour ai)
        {
            registeredAIs.Remove(ai);
        }
        
        /// <summary>
        /// Enable/disable all AI
        /// </summary>
        public void SetAIEnabled(bool enabled)
        {
            enableAI = enabled;
            
            foreach (var ai in registeredAIs)
            {
                if (ai != null)
                {
                    ai.enabled = enabled;
                }
            }
        }
        
        /// <summary>
        /// Set global time scale for AI
        /// </summary>
        public void SetTimeScale(float scale)
        {
            globalTimeScale = Mathf.Clamp(scale, 0f, 10f);
        }
        
        /// <summary>
        /// Get AI count
        /// </summary>
        public int GetAICount()
        {
            registeredAIs.RemoveAll(ai => ai == null);
            return registeredAIs.Count;
        }
        
        /// <summary>
        /// Clear all registered AIs
        /// </summary>
        public void ClearAIs()
        {
            registeredAIs.Clear();
        }
    }
}'''
    
    def _generate_debug_visualizer(self) -> str:
        """Generate debug visualization tools"""
        
        return '''using UnityEngine;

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
}'''
    
    def save_to_disk(self, files: Dict[str, str], base_path: str = None) -> None:
        """
        Save generated files to disk
        
        Args:
            files: Dictionary of filename -> code
            base_path: Base directory path (uses self.output_dir if None)
        """
        
        if base_path is None:
            base_path = self.output_dir
        
        os.makedirs(base_path, exist_ok=True)
        
        print(f"\n💾 Saving files to: {base_path}")
        
        for filename, code in files.items():
            filepath = os.path.join(base_path, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            
            print(f"   ✓ {filename}")
        
        print(f"\n✅ Saved {len(files)} files successfully")
    
    def generate_usage_examples(self) -> Dict[str, str]:
        """Generate example usage scripts"""
        
        examples = {}
        
        examples["Example_BasicAI.cs"] = '''using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Basic AI with behavior tree and pathfinding
/// </summary>
public class Example_BasicAI : MonoBehaviour
{
    private BehaviorTree behaviorTree;
    private AStarPathfinder pathfinder;
    
    private void Start()
    {
        // Setup behavior tree
        behaviorTree = new BehaviorTree();
        
        var selector = new SelectorNode("Root");
        behaviorTree.Root = selector;
        
        // Add patrol behavior
        var patrolSequence = new SequenceNode("Patrol");
        patrolSequence.AddChild(new PatrolAction());
        selector.AddChild(patrolSequence);
        
        behaviorTree.Start();
        
        // Setup pathfinding
        pathfinder = GetComponent<AStarPathfinder>();
        if (pathfinder == null)
            pathfinder = gameObject.AddComponent<AStarPathfinder>();
    }
    
    private void Update()
    {
        behaviorTree.Tick();
    }
}

public class PatrolAction : ActionNode
{
    public PatrolAction() : base("Patrol") { }
    
    protected override NodeState Execute()
    {
        // Patrol logic here
        return NodeState.Success;
    }
}'''
        
        examples["Example_FlockingBirds.cs"] = '''using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Flocking behavior for birds
/// </summary>
public class Example_FlockingBirds : MonoBehaviour
{
    [SerializeField] private GameObject birdPrefab;
    [SerializeField] private int birdCount = 20;
    [SerializeField] private float spawnRadius = 10f;
    
    private void Start()
    {
        for (int i = 0; i < birdCount; i++)
        {
            Vector3 position = transform.position + Random.insideUnitSphere * spawnRadius;
            GameObject bird = Instantiate(birdPrefab, position, Quaternion.identity);
            
            // Add flocking
            var flocking = bird.AddComponent<FlockingAgent>();
        }
    }
}'''
        
        examples["Example_FormationMovement.cs"] = '''using UnityEngine;
using Game.AI;

/// <summary>
/// Example: Formation movement for squad
/// </summary>
public class Example_FormationMovement : MonoBehaviour
{
    [SerializeField] private GameObject unitPrefab;
    [SerializeField] private int unitCount = 5;
    
    private FormationManager formation;
    
    private void Start()
    {
        // Create formation manager
        formation = gameObject.AddComponent<FormationManager>();
        
        // Spawn units
        for (int i = 0; i < unitCount; i++)
        {
            Vector3 position = transform.position + Random.insideUnitSphere * 2f;
            GameObject unit = Instantiate(unitPrefab, position, Quaternion.identity);
            
            // Add to formation
            unit.AddComponent<FormationMover>();
            formation.AddMember(unit);
        }
        
        formation.SetFormationType(FormationType.Wedge);
    }
    
    private void Update()
    {
        // Move formation with WASD
        Vector3 input = new Vector3(Input.GetAxis("Horizontal"), 0f, Input.GetAxis("Vertical"));
        transform.position += input * 5f * Time.deltaTime;
    }
}'''
        
        examples["Example_SmartEnemy.cs"] = '''using UnityEngine;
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
}'''
        
        return examples
    
    def print_system_summary(self) -> None:
        """Print summary of generated systems"""
        
        print(f"\n{'='*70}")
        print("System Summary")
        print(f"{'='*70}\n")
        
        categories = [
            ("🧠 Behavior Systems", "behavior"),
            ("🗺️  Pathfinding Systems", "pathfinding"),
            ("👁️  Perception Systems", "perception"),
            ("🎯 Steering Systems", "steering"),
            ("🔧 Utility Systems", "utilities")
        ]
        
        for label, key in categories:
            systems = self.systems.get(key, [])
            print(f"{label}: {len(systems)} systems")
            for system in systems:
                print(f"   • {system}")
            print()
        
        total = sum(len(self.systems[key]) for key in self.systems)
        print(f"{'='*70}")
        print(f"Total Systems: {total}")
        print(f"{'='*70}\n")


def main():
    """Main execution"""
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║         Unity AI & Pathfinding Intelligence - Module #167           ║
║                                                                      ║
║  Complete AI system generation for Unity games including:           ║
║  • Behavior Trees & State Machines                                  ║
║  • A* Pathfinding & NavMesh Integration                             ║
║  • Sensor Systems & Perception                                      ║
║  • Utility AI & Decision Making                                     ║
║  • Steering Behaviors & Flocking                                    ║
║  • Formation Management                                             ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize engine
    engine = UnityAIEngine(output_dir="Generated_AI_Systems")
    
    # Generate complete system
    files = engine.generate_complete_ai_system(project_name="MyGame")
    
    # Generate examples
    print("\n📚 Generating Usage Examples...")
    examples = engine.generate_usage_examples()
    files.update(examples)
    print(f"   ✓ Generated {len(examples)} example scripts")
    
    # Save to disk
    engine.save_to_disk(files)
    
    # Print summary
    engine.print_system_summary()
    
    print("\n" + "="*70)
    print("✅ AI SYSTEM GENERATION COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
