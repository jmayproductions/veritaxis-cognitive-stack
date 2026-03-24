# Unity AI & Pathfinding Intelligence - Quick Start Guide

## 🚀 Getting Started

### Installation

1. **Generate AI Systems**
```bash
python ai_engine.py
```

2. **Copy Generated Files to Unity**
   - Navigate to `Generated_AI_Systems/` folder
   - Copy all `.cs` files to your Unity project's `Assets/Scripts/AI/` folder

3. **Import Unity Packages**
   - Ensure you have Unity's AI Navigation package installed
   - Window → Package Manager → AI Navigation

---

## 🧠 Basic AI Agent

### Simple Patrolling Enemy

```csharp
using UnityEngine;
using Game.AI;

public class PatrolEnemy : MonoBehaviour
{
    [SerializeField] private Transform[] waypoints;
    private int currentWaypoint = 0;
    private SmartNavAgent navAgent;
    
    private void Start()
    {
        navAgent = gameObject.AddComponent<SmartNavAgent>();
        MoveToNextWaypoint();
        
        navAgent.OnDestinationReached += () => MoveToNextWaypoint();
    }
    
    private void MoveToNextWaypoint()
    {
        if (waypoints.Length == 0) return;
        
        navAgent.SetDestination(waypoints[currentWaypoint].position);
        currentWaypoint = (currentWaypoint + 1) % waypoints.Length;
    }
}
```

---

## 🎯 Smart Enemy with Sensors

### Enemy That Detects and Chases Player

```csharp
using UnityEngine;
using Game.AI;

public class SmartEnemy : MonoBehaviour
{
    private SensorSystem sensors;
    private SmartNavAgent navAgent;
    private GameObject player;
    
    private void Start()
    {
        // Setup sensors
        sensors = gameObject.AddComponent<SensorSystem>();
        sensors.SetSightRange(15f);
        sensors.SetSightAngle(90f);
        
        // Setup navigation
        navAgent = gameObject.AddComponent<SmartNavAgent>();
        
        // Listen for detection
        sensors.OnObjectDetected += OnPlayerDetected;
    }
    
    private void Update()
    {
        if (player != null)
        {
            // Chase player if detected
            navAgent.SetDestination(player.transform.position);
        }
        else
        {
            // Check memory for last known position
            var memory = sensors.GetMemory();
            if (memory.Count > 0)
            {
                var lastPos = sensors.GetLastKnownPosition(memory[0].GameObject);
                navAgent.SetDestination(lastPos);
            }
        }
    }
    
    private void OnPlayerDetected(PerceptedObject obj)
    {
        if (obj.GameObject.CompareTag("Player"))
        {
            player = obj.GameObject;
        }
    }
}
```

---

## 🌊 Flocking Birds

### Create a Flock of Birds

```csharp
using UnityEngine;
using Game.AI;

public class BirdFlock : MonoBehaviour
{
    [SerializeField] private GameObject birdPrefab;
    [SerializeField] private int birdCount = 20;
    [SerializeField] private float spawnRadius = 10f;
    [SerializeField] private LayerMask flockLayer;
    
    private void Start()
    {
        for (int i = 0; i < birdCount; i++)
        {
            SpawnBird();
        }
    }
    
    private void SpawnBird()
    {
        Vector3 position = transform.position + Random.insideUnitSphere * spawnRadius;
        GameObject bird = Instantiate(birdPrefab, position, Quaternion.identity);
        
        // Add flocking behavior
        var flocking = bird.AddComponent<FlockingAgent>();
        
        // Configure
        bird.layer = LayerMask.NameToLayer("Flock");
    }
}
```

**Setup:**
1. Create layer "Flock" in Unity
2. Assign `flockLayer` to "Flock" layer
3. Birds will automatically flock together!

---

## 👥 Formation Movement

### Squad with Formation

```csharp
using UnityEngine;
using Game.AI;

public class SquadController : MonoBehaviour
{
    [SerializeField] private GameObject unitPrefab;
    [SerializeField] private int squadSize = 5;
    
    private FormationManager formation;
    
    private void Start()
    {
        // Create formation
        formation = gameObject.AddComponent<FormationManager>();
        formation.SetFormationType(FormationType.Wedge);
        
        // Spawn squad members
        for (int i = 0; i < squadSize; i++)
        {
            GameObject unit = Instantiate(unitPrefab, transform.position, Quaternion.identity);
            unit.AddComponent<FormationMover>();
            formation.AddMember(unit);
        }
    }
    
    private void Update()
    {
        // Move formation with input
        Vector3 input = new Vector3(
            Input.GetAxis("Horizontal"),
            0f,
            Input.GetAxis("Vertical")
        );
        
        transform.position += input * 5f * Time.deltaTime;
        
        // Rotate formation with Q/E
        if (Input.GetKey(KeyCode.Q))
            transform.Rotate(Vector3.up, -90f * Time.deltaTime);
        if (Input.GetKey(KeyCode.E))
            transform.Rotate(Vector3.up, 90f * Time.deltaTime);
        
        // Change formation type
        if (Input.GetKeyDown(KeyCode.Alpha1))
            formation.SetFormationType(FormationType.Line);
        if (Input.GetKeyDown(KeyCode.Alpha2))
            formation.SetFormationType(FormationType.Column);
        if (Input.GetKeyDown(KeyCode.Alpha3))
            formation.SetFormationType(FormationType.Wedge);
        if (Input.GetKeyDown(KeyCode.Alpha4))
            formation.SetFormationType(FormationType.Circle);
    }
}
```

**Controls:**
- WASD: Move formation
- Q/E: Rotate formation
- 1-4: Change formation type

---

## 🌳 Behavior Tree AI

### Advanced AI with Behavior Tree

```csharp
using UnityEngine;
using Game.AI;

public class GuardAI : MonoBehaviour
{
    private BehaviorTree behaviorTree;
    private SensorSystem sensors;
    private SmartNavAgent navAgent;
    
    [SerializeField] private Transform[] patrolPoints;
    [SerializeField] private float chaseSpeed = 6f;
    [SerializeField] private float patrolSpeed = 2f;
    
    private void Start()
    {
        sensors = gameObject.AddComponent<SensorSystem>();
        navAgent = gameObject.AddComponent<SmartNavAgent>();
        
        // Build behavior tree
        behaviorTree = new BehaviorTree();
        
        // Root selector (priority order)
        var root = new SelectorNode("Root");
        
        // Chase sequence (high priority)
        var chaseSequence = new SequenceNode("Chase");
        chaseSequence.AddChild(new IsPlayerVisibleCondition(sensors));
        chaseSequence.AddChild(new ChasePlayerAction(navAgent, chaseSpeed));
        
        // Patrol sequence (low priority)
        var patrolSequence = new SequenceNode("Patrol");
        patrolSequence.AddChild(new PatrolAction(navAgent, patrolPoints, patrolSpeed));
        
        root.AddChild(chaseSequence);
        root.AddChild(patrolSequence);
        
        behaviorTree.Root = root;
        behaviorTree.Start();
    }
    
    private void Update()
    {
        behaviorTree.Tick();
    }
}

// Custom condition node
public class IsPlayerVisibleCondition : ConditionNode
{
    private SensorSystem sensors;
    
    public IsPlayerVisibleCondition(SensorSystem sensors) : base("IsPlayerVisible")
    {
        this.sensors = sensors;
    }
    
    protected override bool Check()
    {
        var visible = sensors.GetVisibleObjects();
        foreach (var obj in visible)
        {
            if (obj.GameObject.CompareTag("Player"))
                return true;
        }
        return false;
    }
}

// Custom action node
public class ChasePlayerAction : ActionNode
{
    private SmartNavAgent navAgent;
    private float speed;
    
    public ChasePlayerAction(SmartNavAgent navAgent, float speed) : base("Chase")
    {
        this.navAgent = navAgent;
        this.speed = speed;
    }
    
    protected override NodeState Execute()
    {
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        if (player != null)
        {
            navAgent.SetSpeed(speed);
            navAgent.SetDestination(player.transform.position);
            return NodeState.Running;
        }
        return NodeState.Failure;
    }
}

public class PatrolAction : ActionNode
{
    private SmartNavAgent navAgent;
    private Transform[] points;
    private float speed;
    private int currentPoint = 0;
    
    public PatrolAction(SmartNavAgent navAgent, Transform[] points, float speed) : base("Patrol")
    {
        this.navAgent = navAgent;
        this.points = points;
        this.speed = speed;
    }
    
    protected override NodeState Execute()
    {
        if (points.Length == 0)
            return NodeState.Failure;
        
        navAgent.SetSpeed(speed);
        navAgent.SetDestination(points[currentPoint].position);
        
        if (navAgent.HasReachedDestination)
        {
            currentPoint = (currentPoint + 1) % points.Length;
        }
        
        return NodeState.Running;
    }
}
```

---

## 🎮 Utility AI for Decision Making

### AI That Makes Smart Decisions

```csharp
using UnityEngine;
using Game.AI;

public class SurvivalAI : MonoBehaviour
{
    private UtilityAI utilityAI;
    private AIContext context;
    
    private void Start()
    {
        utilityAI = new UtilityAI();
        context = new AIContext();
        
        // Add actions
        utilityAI.AddAction(new EatAction());
        utilityAI.AddAction(new SleepAction());
        utilityAI.AddAction(new ExploreAction());
        
        InvokeRepeating(nameof(MakeDecision), 0f, 1f);
    }
    
    private void MakeDecision()
    {
        // Update context
        context.SetValue("hunger", GetHunger());
        context.SetValue("tiredness", GetTiredness());
        context.SetValue("boredom", GetBoredom());
        
        // Select best action
        var action = utilityAI.SelectBestAction(context);
        if (action != null)
        {
            action.Execute(context);
        }
    }
    
    private float GetHunger() => Random.Range(0f, 1f);
    private float GetTiredness() => Random.Range(0f, 1f);
    private float GetBoredom() => Random.Range(0f, 1f);
}

public class EatAction : UtilityAction
{
    public EatAction() : base("Eat")
    {
        AddConsideration(new HungerConsideration());
    }
    
    public override void Execute(AIContext context)
    {
        Debug.Log("Eating food!");
    }
}

public class HungerConsideration : UtilityConsideration
{
    public HungerConsideration() : base("Hunger")
    {
        curve = new LinearCurve();
    }
    
    public override float Evaluate(AIContext context)
    {
        return context.GetValue<float>("hunger", 0f);
    }
}
```

---

## 🗺️ Custom Pathfinding Grid

### A* Pathfinding Setup

```csharp
using UnityEngine;
using Game.AI;

public class PathfindingSetup : MonoBehaviour
{
    [SerializeField] private Vector2 gridSize = new Vector2(50f, 50f);
    [SerializeField] private float nodeSize = 1f;
    [SerializeField] private LayerMask unwalkableMask;
    
    private AStarPathfinder pathfinder;
    
    private void Start()
    {
        pathfinder = gameObject.AddComponent<AStarPathfinder>();
        // Grid is automatically created by pathfinder
    }
    
    public void FindPath(Vector3 start, Vector3 end)
    {
        var path = pathfinder.FindPath(start, end);
        
        if (path != null && path.Count > 0)
        {
            Debug.Log($"Found path with {path.Count} waypoints");
            
            // Move along path
            StartCoroutine(FollowPath(path));
        }
    }
    
    private System.Collections.IEnumerator FollowPath(System.Collections.Generic.List<Vector3> path)
    {
        foreach (var point in path)
        {
            while (Vector3.Distance(transform.position, point) > 0.1f)
            {
                transform.position = Vector3.MoveTowards(transform.position, point, 5f * Time.deltaTime);
                yield return null;
            }
        }
    }
}
```

---

## 🎨 Debug Visualization

### Enable Debug Gizmos

```csharp
using UnityEngine;
using Game.AI;

public class AIDebugger : MonoBehaviour
{
    private void Start()
    {
        var visualizer = gameObject.AddComponent<AIDebugVisualizer>();
        visualizer.ToggleAll(true);
    }
}
```

**In Unity Editor:**
- Click Gizmos button in Scene view
- Enable all Game.AI gizmos
- See paths, sensors, formations in real-time!

---

## 📊 Performance Tips

### Optimization Best Practices

1. **Sensor Updates**
```csharp
// Update sensors less frequently
InvokeRepeating(nameof(UpdateSensors), 0f, 0.2f); // 5 times per second
```

2. **Pathfinding**
```csharp
// Cache paths, don't recalculate every frame
private float pathUpdateInterval = 0.5f;
```

3. **Formation Updates**
```csharp
// Update formation on demand, not every frame
formation.UpdateFormation();
```

4. **Use Object Pooling**
```csharp
// Reuse AI agents instead of Instantiate/Destroy
```

---

## 🔧 Common Issues

### NavMesh Not Working
- Ensure NavMesh is baked (Window → AI → Navigation)
- Check object has NavMeshAgent component
- Verify target is on NavMesh surface

### Sensors Not Detecting
- Check LayerMask settings
- Verify target has collider
- Ensure sight angle and range are sufficient

### Formation Not Moving
- Ensure FormationManager has members
- Check FormationMover component on units
- Verify movement speed > 0

---

## 📚 Next Steps

1. **Explore Examples**: Check `Example_*.cs` files in Generated_AI_Systems
2. **Customize Behavior Trees**: Create your own action/condition nodes
3. **Tune Parameters**: Adjust sensor ranges, speeds, weights for your game
4. **Combine Systems**: Mix behavior trees with utility AI for complex behavior
5. **Add Audio**: Integrate with hearing sensor for sound-based detection

---

## 🎯 Quick Reference

| System | Key Component | Main Method |
|--------|---------------|-------------|
| Pathfinding | `AStarPathfinder` | `FindPath(start, end)` |
| Navigation | `SmartNavAgent` | `SetDestination(target)` |
| Behavior | `BehaviorTree` | `Tick()` |
| Sensors | `SensorSystem` | `GetVisibleObjects()` |
| Targeting | `TargetSelector` | `GetCurrentTarget()` |
| Steering | `SteeringBehaviors` | `Seek(target)` |
| Flocking | `FlockingAgent` | Auto-updates |
| Formation | `FormationManager` | `AddMember(unit)` |

---

**Need help?** Check the full README.md for detailed API documentation!
