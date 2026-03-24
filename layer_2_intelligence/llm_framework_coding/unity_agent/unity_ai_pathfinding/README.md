# Unity AI & Pathfinding Intelligence - Module #167

Complete AI and pathfinding system generator for Unity games. Generates production-ready C# code for intelligent agents, navigation, perception, decision-making, and group behaviors.

## 🌟 Features

### 🧠 Behavior Systems
- **Behavior Trees**: Hierarchical AI decision-making with composite, decorator, and leaf nodes
- **State Machines**: Simple FSM for character states with transitions
- **Hierarchical FSM**: Nested state machines for complex behaviors

### 🗺️ Pathfinding Systems
- **A* Pathfinding**: Grid-based pathfinding with path smoothing
- **NavMesh Integration**: Smart wrapper for Unity's NavMeshAgent
- **Obstacle Avoidance**: Dynamic obstacle detection and avoidance

### 👁️ Perception Systems
- **Multi-Sensor System**: Sight (FOV), hearing (radius), touch (proximity)
- **Memory System**: Remembers perceived objects with time-based expiration
- **Utility AI**: Decision-making framework with response curves
- **Target Selection**: Multiple targeting strategies (closest, weakest, threat-based)

### 🎯 Movement Systems
- **Steering Behaviors**: Seek, flee, arrive, pursue, evade, wander
- **Flocking**: Separation, alignment, cohesion for group movement
- **Formations**: Line, column, wedge, circle, box formations

### 🔧 Utilities
- **AI Manager**: Central management for all AI systems
- **Debug Visualizer**: Gizmos for paths, sensors, targets, formations

## 📦 What Gets Generated

The system generates **15 complete C# scripts** (~10,000+ lines):

| Category | Scripts | Lines |
|----------|---------|-------|
| Behavior | BehaviorTree, StateMachine, HierarchicalFSM | ~2,500 |
| Pathfinding | AStarPathfinder, SmartNavAgent, ObstacleAvoidance | ~2,200 |
| Perception | SensorSystem, UtilityAI, TargetSelector | ~2,400 |
| Movement | SteeringBehaviors, FlockingAgent, FormationManager | ~2,300 |
| Utilities | AIManager, AIDebugVisualizer | ~500 |

## 🚀 Quick Start

### 1. Generate AI Systems

```bash
python ai_engine.py
```

This generates all C# files in `Generated_AI_Systems/` folder.

### 2. Copy to Unity

Copy all `.cs` files to your Unity project:
```
YourUnityProject/
└── Assets/
    └── Scripts/
        └── AI/
            ├── BehaviorTree.cs
            ├── AStarPathfinder.cs
            ├── SensorSystem.cs
            └── ... (all generated files)
```

### 3. Basic Usage

```csharp
using UnityEngine;
using Game.AI;

public class SimpleEnemy : MonoBehaviour
{
    private SmartNavAgent navAgent;
    private SensorSystem sensors;
    
    private void Start()
    {
        navAgent = gameObject.AddComponent<SmartNavAgent>();
        sensors = gameObject.AddComponent<SensorSystem>();
        
        sensors.OnObjectDetected += OnPlayerDetected;
    }
    
    private void OnPlayerDetected(PerceptedObject obj)
    {
        if (obj.GameObject.CompareTag("Player"))
        {
            navAgent.SetDestination(obj.Position);
        }
    }
}
```

See [QUICKSTART.md](QUICKSTART.md) for more examples!

## 📚 System Documentation

### Behavior Trees

Hierarchical decision-making system with reusable nodes.

**Example: Guard AI**
```csharp
var tree = new BehaviorTree();

var root = new SelectorNode("Root");

// High priority: Chase if player visible
var chase = new SequenceNode("Chase");
chase.AddChild(new IsPlayerVisibleCondition());
chase.AddChild(new ChaseAction());

// Low priority: Patrol
var patrol = new SequenceNode("Patrol");
patrol.AddChild(new PatrolAction());

root.AddChild(chase);
root.AddChild(patrol);

tree.Root = root;
tree.Start();

// In Update()
tree.Tick();
```

**Node Types:**
- **Composite**: Sequence (AND), Selector (OR), Parallel
- **Decorator**: Inverter, Repeater, UntilFail
- **Leaf**: ActionNode, ConditionNode

### State Machines

Simple finite state machine for character behaviors.

**Example: Character States**
```csharp
var stateMachine = new StateMachine();

stateMachine.AddState(new IdleState());
stateMachine.AddState(new WalkState());
stateMachine.AddState(new RunState());

stateMachine.AddTransition<IdleState, WalkState>(() => Input.GetAxis("Horizontal") != 0);
stateMachine.AddTransition<WalkState, RunState>(() => Input.GetKey(KeyCode.LeftShift));
stateMachine.AddAnyTransition<IdleState>(() => Input.GetKeyDown(KeyCode.Space));

stateMachine.SetState<IdleState>();

// In Update()
stateMachine.Update();
```

### A* Pathfinding

Grid-based pathfinding with automatic path smoothing.

**Setup:**
```csharp
var pathfinder = gameObject.AddComponent<AStarPathfinder>();

// Grid auto-created based on scene geometry
// Configure in inspector: Grid Size, Node Size, Unwalkable Mask

var path = pathfinder.FindPath(startPos, targetPos);

foreach (var waypoint in path)
{
    // Move to waypoint
}
```

**Features:**
- 8-directional movement (diagonal support)
- Line-of-sight path smoothing
- Dynamic grid updates for moving obstacles
- Configurable node size and grid dimensions

### NavMesh Agent

Enhanced wrapper for Unity's NavMeshAgent.

**Usage:**
```csharp
var navAgent = gameObject.AddComponent<SmartNavAgent>();

navAgent.SetDestination(targetPosition);

// Events
navAgent.OnDestinationReached += () => Debug.Log("Arrived!");
navAgent.OnPathBlocked += () => Debug.Log("Path blocked!");

// Properties
if (navAgent.HasReachedDestination) { }
float pathLength = navAgent.GetPathLength();
List<Vector3> path = navAgent.GetPath();
```

### Sensor System

Multi-modal perception with memory.

**Setup:**
```csharp
var sensors = gameObject.AddComponent<SensorSystem>();

sensors.SetSightRange(15f);
sensors.SetSightAngle(90f);
sensors.SetHearingRange(20f);
sensors.SetTouchRange(2f);

sensors.OnObjectDetected += (obj) => {
    Debug.Log($"Detected: {obj.GameObject.name} via {obj.PerceptionType}");
};

// Query
var visible = sensors.GetVisibleObjects();
var heard = sensors.GetHeardObjects();
var touching = sensors.GetTouchedObjects();

// Memory
var memory = sensors.GetMemory();
bool remembered = sensors.IsRemembered(someObject);
Vector3 lastPos = sensors.GetLastKnownPosition(someObject);
```

**Perception Types:**
- **Sight**: FOV-based with line-of-sight checking
- **Hearing**: Omnidirectional radius detection
- **Touch**: Close proximity detection

**Memory System:**
- Automatic expiration after 5 seconds (configurable)
- LRU eviction at 20 entries max
- Last known position tracking

### Utility AI

Score-based decision-making with response curves.

**Example:**
```csharp
var utilityAI = new UtilityAI();
var context = new AIContext();

// Add actions
utilityAI.AddAction(new EatAction());
utilityAI.AddAction(new SleepAction());
utilityAI.AddAction(new FightAction());

// Update context
context.SetValue("hunger", 0.8f);
context.SetValue("tiredness", 0.3f);
context.SetValue("threat", 0.6f);

// Select best action
var action = utilityAI.SelectBestAction(context);
action.Execute(context);
```

**Custom Action:**
```csharp
public class EatAction : UtilityAction
{
    public EatAction() : base("Eat")
    {
        AddConsideration(new HungerConsideration());
    }
    
    public override void Execute(AIContext context)
    {
        // Eating logic
    }
}

public class HungerConsideration : UtilityConsideration
{
    public HungerConsideration() : base("Hunger")
    {
        curve = new LogisticCurve(5f, 0.5f); // S-curve
    }
    
    public override float Evaluate(AIContext context)
    {
        return context.GetValue<float>("hunger", 0f);
    }
}
```

**Response Curves:**
- **Linear**: Direct 1:1 mapping
- **Inverse**: Inverted score
- **Quadratic**: Exponential growth
- **Logistic**: S-curve with steepness/midpoint

### Target Selection

Prioritize targets with multiple strategies.

**Usage:**
```csharp
var selector = gameObject.AddComponent<TargetSelector>();
selector.SetStrategy(TargetingStrategy.HighestThreat);

selector.OnTargetChanged += (newTarget) => {
    Debug.Log($"New target: {newTarget.name}");
};

// Get target
GameObject target = selector.GetCurrentTarget();

// Get ranked list
var targets = selector.GetRankedTargets();
foreach (var info in targets)
{
    Debug.Log($"{info.GameObject.name}: Score {info.Score}");
}
```

**Strategies:**
- **Closest**: Prioritizes nearest target
- **Weakest**: Targets lowest health
- **HighestThreat**: Focuses on most dangerous enemy
- **Weighted**: Combines all factors with configurable weights

### Steering Behaviors

Physics-based movement behaviors.

**Usage:**
```csharp
var steering = gameObject.AddComponent<SteeringBehaviors>();

// Basic behaviors
Vector3 seekForce = steering.Seek(targetPosition);
Vector3 fleeForce = steering.Flee(threatPosition);
Vector3 arriveForce = steering.Arrive(destination);

// Advanced behaviors
Vector3 pursueForce = steering.Pursue(targetTransform, targetVelocity);
Vector3 evadeForce = steering.Evade(threatTransform, threatVelocity);
Vector3 wanderForce = steering.Wander();

// Apply steering
steering.ApplySteering(seekForce, Time.deltaTime);
```

**Behaviors:**
- **Seek**: Move towards target
- **Flee**: Move away from target
- **Arrive**: Decelerate when approaching
- **Pursue**: Predict and chase moving target
- **Evade**: Predict and flee from moving target
- **Wander**: Random exploration

### Flocking

Group behavior with separation, alignment, cohesion.

**Setup:**
```csharp
// Create flock members
for (int i = 0; i < 20; i++)
{
    GameObject bird = Instantiate(birdPrefab);
    var flocking = bird.AddComponent<FlockingAgent>();
    bird.layer = LayerMask.NameToLayer("Flock");
}
```

**Configuration:**
```csharp
flocking.neighborRadius = 5f;       // Detection range
flocking.separationRadius = 2f;     // Personal space
flocking.separationWeight = 1.5f;   // Avoid crowding
flocking.alignmentWeight = 1f;      // Match heading
flocking.cohesionWeight = 1f;       // Move to center
```

**How It Works:**
- **Separation**: Avoids crowding neighbors (steers away)
- **Alignment**: Matches average velocity of flock
- **Cohesion**: Steers towards center of mass

### Formations

Organized group movement patterns.

**Setup:**
```csharp
var formation = gameObject.AddComponent<FormationManager>();
formation.SetFormationType(FormationType.Wedge);

// Add units
for (int i = 0; i < 5; i++)
{
    GameObject unit = Instantiate(unitPrefab);
    unit.AddComponent<FormationMover>();
    formation.AddMember(unit);
}

// Move formation
transform.position = leaderPosition;
transform.forward = leaderDirection;
```

**Formation Types:**
- **Line**: Horizontal line (flanking)
- **Column**: Vertical line (march)
- **Wedge**: Triangle (attack formation)
- **Circle**: Defensive circle
- **Box**: Square grid

**Dynamic Changes:**
```csharp
formation.SetFormationType(FormationType.Circle); // Switch formation
formation.AddMember(newUnit);                      // Add unit
formation.RemoveMember(deadUnit);                  // Remove unit
```

## 🎮 Complete Examples

### Smart Guard AI

```csharp
using UnityEngine;
using Game.AI;

public class GuardAI : MonoBehaviour
{
    [SerializeField] private Transform[] patrolPoints;
    
    private BehaviorTree behaviorTree;
    private SensorSystem sensors;
    private SmartNavAgent navAgent;
    private TargetSelector targetSelector;
    
    private void Start()
    {
        // Setup components
        sensors = gameObject.AddComponent<SensorSystem>();
        navAgent = gameObject.AddComponent<SmartNavAgent>();
        targetSelector = gameObject.AddComponent<TargetSelector>();
        
        // Build behavior tree
        behaviorTree = new BehaviorTree();
        
        var root = new SelectorNode("Root");
        
        // Attack sequence
        var attack = new SequenceNode("Attack");
        attack.AddChild(new HasTargetCondition(targetSelector));
        attack.AddChild(new AttackAction(navAgent, targetSelector));
        
        // Patrol sequence
        var patrol = new SequenceNode("Patrol");
        patrol.AddChild(new PatrolAction(navAgent, patrolPoints));
        
        root.AddChild(attack);
        root.AddChild(patrol);
        
        behaviorTree.Root = root;
        behaviorTree.Start();
    }
    
    private void Update()
    {
        targetSelector.UpdateTargetSelection();
        behaviorTree.Tick();
    }
}
```

### Flocking Birds with Predator Avoidance

```csharp
using UnityEngine;
using Game.AI;

public class SmartBird : MonoBehaviour
{
    private FlockingAgent flocking;
    private SteeringBehaviors steering;
    private SensorSystem sensors;
    
    private void Start()
    {
        flocking = gameObject.AddComponent<FlockingAgent>();
        steering = GetComponent<SteeringBehaviors>();
        sensors = gameObject.AddComponent<SensorSystem>();
    }
    
    private void Update()
    {
        // Check for predators
        var visible = sensors.GetVisibleObjects();
        foreach (var obj in visible)
        {
            if (obj.GameObject.CompareTag("Predator"))
            {
                // Flee from predator (overrides flocking)
                Vector3 flee = steering.Flee(obj.Position);
                steering.ApplySteering(flee * 2f, Time.deltaTime);
                return;
            }
        }
        
        // Normal flocking behavior handled automatically
    }
}
```

### RTS Squad Controller

```csharp
using UnityEngine;
using Game.AI;

public class RTSSquad : MonoBehaviour
{
    private FormationManager formation;
    private List<GameObject> units = new List<GameObject>();
    
    private void Start()
    {
        formation = gameObject.AddComponent<FormationManager>();
        formation.SetFormationType(FormationType.Wedge);
    }
    
    private void Update()
    {
        // Right-click to move
        if (Input.GetMouseButtonDown(1))
        {
            Ray ray = Camera.main.ScreenPointToRay(Input.mousePosition);
            if (Physics.Raycast(ray, out RaycastHit hit))
            {
                transform.position = hit.point;
            }
        }
        
        // Number keys change formation
        if (Input.GetKeyDown(KeyCode.Alpha1))
            formation.SetFormationType(FormationType.Line);
        if (Input.GetKeyDown(KeyCode.Alpha2))
            formation.SetFormationType(FormationType.Wedge);
        if (Input.GetKeyDown(KeyCode.Alpha3))
            formation.SetFormationType(FormationType.Circle);
    }
    
    public void AddUnit(GameObject unit)
    {
        units.Add(unit);
        unit.AddComponent<FormationMover>();
        formation.AddMember(unit);
    }
}
```

## 🔧 API Reference

### BehaviorTree
```csharp
BehaviorTree tree = new BehaviorTree();
tree.Root = compositeNode;
tree.Start();
tree.Tick(); // Call every frame
tree.Reset();
```

### StateMachine
```csharp
StateMachine fsm = new StateMachine();
fsm.AddState(state);
fsm.AddTransition<FromState, ToState>(condition);
fsm.SetState<InitialState>();
fsm.Update(); // Call every frame
```

### AStarPathfinder
```csharp
List<Vector3> path = pathfinder.FindPath(start, end);
pathfinder.UpdateGrid(); // Rebuild for dynamic obstacles
```

### SmartNavAgent
```csharp
navAgent.SetDestination(target);
navAgent.Stop();
navAgent.RecalculatePath();
bool arrived = navAgent.HasReachedDestination;
```

### SensorSystem
```csharp
List<PerceptedObject> visible = sensors.GetVisibleObjects();
bool remembered = sensors.IsRemembered(obj);
Vector3 lastPos = sensors.GetLastKnownPosition(obj);
```

### UtilityAI
```csharp
utilityAI.AddAction(action);
UtilityAction best = utilityAI.SelectBestAction(context);
List<(UtilityAction, float)> ranked = utilityAI.GetRankedActions(context);
```

### TargetSelector
```csharp
selector.SetStrategy(TargetingStrategy.Closest);
GameObject target = selector.GetCurrentTarget();
List<TargetInfo> ranked = selector.GetRankedTargets();
```

### SteeringBehaviors
```csharp
Vector3 force = steering.Seek(target);
steering.ApplySteering(force, Time.deltaTime);
```

### FormationManager
```csharp
formation.SetFormationType(FormationType.Wedge);
formation.AddMember(unit);
formation.RemoveMember(unit);
formation.UpdateFormation();
```

## 🎨 Debug Visualization

Enable gizmos to see AI systems in action:

```csharp
var visualizer = gameObject.AddComponent<AIDebugVisualizer>();
visualizer.showPaths = true;
visualizer.showSensors = true;
visualizer.showTargets = true;
visualizer.showFormations = true;
visualizer.showVelocity = true;
```

**In Unity Editor:**
- Scene view → Gizmos → Enable all
- See paths (green), sensors (yellow), targets (red), velocity (cyan)

## ⚡ Performance Optimization

### Update Frequencies

```csharp
// Sensors: 5-10 times per second
InvokeRepeating(nameof(UpdateSensors), 0f, 0.2f);

// Pathfinding: Update on demand or every 0.5s
if (Time.time - lastPathUpdate > 0.5f)
{
    RecalculatePath();
    lastPathUpdate = Time.time;
}

// Behavior trees: Every frame is fine (lightweight)
behaviorTree.Tick();
```

### Distance Checks

```csharp
// Use squared distance to avoid sqrt
float sqrDist = (target - transform.position).sqrMagnitude;
if (sqrDist < detectionRange * detectionRange)
{
    // In range
}
```

### Layer Masks

```csharp
// Use specific layers to reduce collision checks
[SerializeField] private LayerMask enemyLayer;
[SerializeField] private LayerMask obstacleLayer;
```

## 📋 Requirements

- Unity 2020.3 or higher
- Unity AI Navigation package (for NavMesh features)

## 🗂️ Project Structure

```
unity_ai_pathfinding/
├── ai_engine.py                    # Main generator engine
├── generators/
│   ├── behavior_systems.py         # Behavior trees, FSMs
│   ├── pathfinding_systems.py      # A*, NavMesh, avoidance
│   ├── perception_decision.py      # Sensors, utility AI, targeting
│   └── steering_formation.py       # Steering, flocking, formations
├── QUICKSTART.md                   # Quick start guide
├── README.md                       # This file
└── Generated_AI_Systems/           # Output folder
    ├── BehaviorTree.cs
    ├── AStarPathfinder.cs
    ├── SensorSystem.cs
    └── ... (15 total files)
```

## 🚀 Next Steps

1. **Run generator**: `python ai_engine.py`
2. **Read QUICKSTART.md**: Get up and running in 5 minutes
3. **Try examples**: Use provided example scripts
4. **Customize**: Extend base classes for your game
5. **Optimize**: Tune parameters for your performance needs

## 📄 License

This module is part of the Stack Template system.

---

**Module #167 - Unity AI & Pathfinding Intelligence**  
*Complete AI system generation for Unity games*
