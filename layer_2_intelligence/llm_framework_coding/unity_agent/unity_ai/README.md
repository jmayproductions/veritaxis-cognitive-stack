# Unity AI System Intelligence

**Module #178** - Complete AI system for Unity game development

## Overview

The Unity AI System Intelligence provides a comprehensive suite of 8 AI systems for building sophisticated game AI with behavior trees, state machines, pathfinding, perception, decision-making, NPC controllers, and squad coordination.

## Features

### 🎯 AI Behavior & State Machine (2 Systems)
- **AIBehavior** - Modular behavior patterns (Idle, Patrol, Chase, Attack, Flee, Search, Investigate, Wander, Guard, Follow)
- **AIStateMachine** - Flexible state machine with transitions and events

### 🗺️ Pathfinding & Navigation (2 Systems)
- **AStarPathfinding** - Grid-based A* algorithm with obstacle avoidance
- **AINavigation** - NavMesh integration with fallback pathfinding

### 👁️ Perception & Decision (2 Systems)
- **AIPerception** - Vision cone and hearing range with memory system
- **AIDecisionMaker** - Utility-based AI with weighted decisions

### 👥 NPC & Squad (2 Systems)
- **NPCController** - NPC interactions, dialogue, trading, quests
- **SquadSystem** - Group coordination with formations and tactics

## Installation

1. **Copy the module:**
   ```bash
   # Copy unity_ai folder to your Unity project
   cp -r unity_ai/ path/to/your/unity/project/Assets/
   ```

2. **Generate AI systems:**
   ```bash
   python ai_engine.py
   ```

3. **Import into Unity:**
   - The generated C# scripts will be in `Generated_AI_Systems/`
   - Copy all `.cs` files to your Unity project's `Assets/Scripts/AI/` folder
   - Let Unity compile the scripts

## Quick Start

### 1. Basic Enemy AI

```csharp
using UnityEngine;

public class EnemyAI : MonoBehaviour
{
    private AIStateMachine stateMachine;
    private AIPerception perception;
    private AINavigation navigation;
    
    private void Awake()
    {
        // Add components
        stateMachine = gameObject.AddComponent<AIStateMachine>();
        perception = gameObject.AddComponent<AIPerception>();
        navigation = gameObject.AddComponent<AINavigation>();
        
        // Register states
        stateMachine.RegisterState("Patrol", new PatrolState());
        stateMachine.RegisterState("Chase", new ChaseState());
        stateMachine.RegisterState("Attack", new AttackState());
        
        // Start in patrol state
        stateMachine.ChangeState("Patrol");
    }
    
    private void Update()
    {
        // Check for visible targets
        var targets = perception.GetVisibleTargets();
        
        if (targets.Count > 0)
        {
            // Chase the most threatening target
            var threat = perception.GetMostThreateningTarget();
            navigation.SetDestination(threat.position);
            stateMachine.ChangeState("Chase");
        }
    }
}
```

### 2. NPC with Dialogue

```csharp
using UnityEngine;

public class VillagerNPC : MonoBehaviour
{
    private NPCController npcController;
    
    private void Awake()
    {
        npcController = gameObject.AddComponent<NPCController>();
        
        // Configure NPC
        npcController.SetName("Village Elder");
        npcController.SetType(NPCController.NPCType.Friendly);
        npcController.EnableDialogue("elder_greetings");
        npcController.EnableQuests(new[] { "fetch_quest", "defend_village" });
    }
}
```

### 3. Squad Coordination

```csharp
using UnityEngine;

public class SquadCommander : MonoBehaviour
{
    private SquadSystem squad;
    
    [SerializeField] private AIController[] soldiers;
    [SerializeField] private Transform enemyTarget;
    
    private void Start()
    {
        squad = gameObject.AddComponent<SquadSystem>();
        
        // Add soldiers to squad
        foreach (var soldier in soldiers)
        {
            squad.AddMember(soldier);
        }
        
        // Set formation
        squad.SetFormation(SquadSystem.FormationType.Wedge);
        
        // Attack target
        squad.SetSquadTarget(enemyTarget);
        squad.SetTactic(SquadSystem.SquadTactic.Aggressive);
    }
}
```

### 4. Pathfinding Setup

```csharp
using UnityEngine;

public class AISetup : MonoBehaviour
{
    private void Start()
    {
        // Add A* pathfinding to scene
        var pathfinding = gameObject.AddComponent<AStarPathfinding>();
        pathfinding.gridSizeX = 100;
        pathfinding.gridSizeY = 100;
        pathfinding.nodeSize = 1f;
        pathfinding.unwalkableLayer = LayerMask.GetMask("Obstacle");
        
        // Add navigation to AI
        var navigation = gameObject.AddComponent<AINavigation>();
        navigation.moveSpeed = 3.5f;
        navigation.stoppingDistance = 0.5f;
    }
}
```

## System Details

### AIBehavior

**Behavior Types:**
- `Idle` - Wait with random duration
- `Patrol` - Follow waypoint path
- `Chase` - Pursue target
- `Attack` - Engage target in combat
- `Flee` - Escape from threat
- `Search` - Look for target in area
- `Investigate` - Check point of interest
- `Wander` - Random movement
- `Guard` - Protect position
- `Follow` - Stay near target

**Usage:**
```csharp
// Create patrol behavior
var patrol = gameObject.AddComponent<PatrolBehavior>();
patrol.waypoints = new List<Transform> { wp1, wp2, wp3 };
patrol.Execute();

// Create chase behavior
var chase = gameObject.AddComponent<ChaseBehavior>();
chase.target = player.transform;
chase.minDistance = 2f;
chase.Execute();
```

### AIStateMachine

**Features:**
- State registration and transitions
- Previous state tracking
- State change events
- Lifecycle methods (Enter/Update/Exit)

**Usage:**
```csharp
var stateMachine = GetComponent<AIStateMachine>();

// Register states
stateMachine.RegisterState("Idle", new IdleState());
stateMachine.RegisterState("Combat", new CombatState());

// Handle state changes
stateMachine.OnStateChanged += (prev, next) => {
    Debug.Log($"Transitioned from {prev} to {next}");
};

// Change state
stateMachine.ChangeState("Combat");
```

### AStarPathfinding

**Features:**
- Grid-based pathfinding
- Obstacle detection
- Path simplification
- Proximity penalties
- Distance limits

**Configuration:**
```csharp
var pathfinding = GetComponent<AStarPathfinding>();
pathfinding.gridSizeX = 50;
pathfinding.gridSizeY = 50;
pathfinding.nodeSize = 1f;
pathfinding.unwalkableLayer = LayerMask.GetMask("Wall", "Obstacle");
pathfinding.obstacleProximityPenalty = 10;
pathfinding.maxPathDistance = 100f;

// Find path
var path = pathfinding.FindPath(startPos, targetPos);
```

### AINavigation

**Features:**
- NavMesh integration
- A* fallback
- Path following
- Rotation smoothing
- Destination checking

**Usage:**
```csharp
var navigation = GetComponent<AINavigation>();
navigation.moveSpeed = 3.5f;
navigation.rotationSpeed = 120f;
navigation.stoppingDistance = 0.5f;

// Set destination
navigation.SetDestination(targetPosition);

// Check if reached
if (navigation.IsPathComplete())
{
    Debug.Log("Reached destination!");
}

// Events
navigation.OnDestinationReached += () => Debug.Log("Arrived!");
navigation.OnPathBlocked += () => Debug.Log("Path blocked!");
```

### AIPerception

**Features:**
- Vision cone detection
- Hearing range
- Threat assessment
- Memory system
- Line of sight checking

**Configuration:**
```csharp
var perception = GetComponent<AIPerception>();
perception.visionRange = 10f;
perception.visionAngle = 90f;
perception.hearingRange = 15f;
perception.memoryDuration = 5f;
perception.detectionLayers = LayerMask.GetMask("Player", "Enemy");

// Get targets
var visibleTargets = perception.GetVisibleTargets();
var threatTarget = perception.GetMostThreateningTarget();

// Check last known position
if (perception.HasLineOfSight(target))
{
    var lastSeen = perception.GetLastKnownPosition(target);
}
```

### AIDecisionMaker

**Features:**
- Utility-based decisions
- Weighted considerations
- Action scoring
- Decision history
- Cooldown tracking

**Usage:**
```csharp
var decisionMaker = GetComponent<AIDecisionMaker>();

// Configure decisions
decisionMaker.AddDecision("Attack", 1.0f, new List<Consideration> {
    new DistanceConsideration(attackRange),
    new HealthConsideration(0.3f)
});

// Make decision
var action = decisionMaker.MakeBestDecision();
action?.Execute();
```

### NPCController

**Features:**
- Interaction system
- Dialogue integration
- Trading support
- Quest giving
- State management

**Setup:**
```csharp
var npc = GetComponent<NPCController>();
npc.npcName = "Blacksmith";
npc.npcType = NPCController.NPCType.Vendor;
npc.hasDialogue = true;
npc.dialogueId = "blacksmith_shop";
npc.canTrade = true;
npc.canGiveQuests = true;
npc.availableQuests = new[] { "repair_sword", "gather_ore" };

// Events
npc.OnInteractionStart += () => Debug.Log("Started interaction");
npc.OnDialogueStart += (id) => Debug.Log($"Starting dialogue: {id}");
npc.OnTradeStart += () => Debug.Log("Opening shop");
```

### SquadSystem

**Features:**
- Formation management (Line, Column, Wedge, Circle, Box)
- Target sharing
- Tactical commands
- Rally points
- Member coordination

**Usage:**
```csharp
var squad = GetComponent<SquadSystem>();

// Add members
foreach (var soldier in soldiers)
{
    squad.AddMember(soldier);
}

// Set formation
squad.SetFormation(SquadSystem.FormationType.Wedge);
squad.formationSpacing = 2f;
squad.maintainFormation = true;

// Set tactics
squad.SetTactic(SquadSystem.SquadTactic.Flanking);
squad.SetSquadTarget(enemy);
squad.SetRallyPoint(rallyPosition);

// Enable coordination
squad.shareTargets = true;
squad.focusFire = true;
```

## Integration Examples

### Complete Enemy AI

```csharp
using UnityEngine;

public class CompleteEnemyAI : MonoBehaviour
{
    private AIStateMachine stateMachine;
    private AIPerception perception;
    private AINavigation navigation;
    private AIDecisionMaker decisionMaker;
    
    [SerializeField] private Transform[] patrolPoints;
    [SerializeField] private float attackRange = 2f;
    
    private void Awake()
    {
        InitializeComponents();
        SetupStateMachine();
        SetupPerception();
        SetupDecisions();
    }
    
    private void InitializeComponents()
    {
        stateMachine = gameObject.AddComponent<AIStateMachine>();
        perception = gameObject.AddComponent<AIPerception>();
        navigation = gameObject.AddComponent<AINavigation>();
        decisionMaker = gameObject.AddComponent<AIDecisionMaker>();
    }
    
    private void SetupStateMachine()
    {
        stateMachine.RegisterState("Patrol", new PatrolState(patrolPoints));
        stateMachine.RegisterState("Investigate", new InvestigateState());
        stateMachine.RegisterState("Chase", new ChaseState());
        stateMachine.RegisterState("Attack", new AttackState());
        stateMachine.RegisterState("Flee", new FleeState());
        
        stateMachine.ChangeState("Patrol");
    }
    
    private void SetupPerception()
    {
        perception.visionRange = 15f;
        perception.visionAngle = 120f;
        perception.hearingRange = 20f;
        perception.memoryDuration = 5f;
    }
    
    private void SetupDecisions()
    {
        // Attack decision
        decisionMaker.AddDecision("Attack", 1.0f, new List<Consideration> {
            new DistanceConsideration(attackRange, 0f, 5f),
            new HealthConsideration(0.3f, 1.0f)
        });
        
        // Flee decision
        decisionMaker.AddDecision("Flee", 0.8f, new List<Consideration> {
            new HealthConsideration(0f, 0.3f),
            new ThreatLevelConsideration(0.7f, 1.0f)
        });
        
        // Chase decision
        decisionMaker.AddDecision("Chase", 0.7f, new List<Consideration> {
            new DistanceConsideration(5f, 15f),
            new HealthConsideration(0.5f, 1.0f)
        });
    }
    
    private void Update()
    {
        UpdateAILogic();
    }
    
    private void UpdateAILogic()
    {
        var targets = perception.GetVisibleTargets();
        
        if (targets.Count > 0)
        {
            var threat = perception.GetMostThreateningTarget();
            
            // Make decision based on situation
            var decision = decisionMaker.MakeBestDecision();
            
            if (decision != null)
            {
                stateMachine.ChangeState(decision.actionName);
                
                switch (decision.actionName)
                {
                    case "Attack":
                        navigation.SetDestination(threat.position);
                        break;
                    case "Chase":
                        navigation.SetDestination(threat.position);
                        break;
                    case "Flee":
                        var fleeDirection = (transform.position - threat.position).normalized;
                        navigation.SetDestination(transform.position + fleeDirection * 10f);
                        break;
                }
            }
        }
        else
        {
            // No targets, return to patrol
            if (stateMachine.GetCurrentState() != "Patrol")
            {
                stateMachine.ChangeState("Patrol");
            }
        }
    }
}
```

### Squad-Based Combat

```csharp
using UnityEngine;

public class SquadCombat : MonoBehaviour
{
    private SquadSystem squad;
    
    [SerializeField] private AIController[] squadMembers;
    [SerializeField] private Transform[] enemySquad;
    [SerializeField] private Transform coverPosition;
    
    private enum CombatPhase { Advance, Engage, Retreat }
    private CombatPhase currentPhase = CombatPhase.Advance;
    
    private void Start()
    {
        SetupSquad();
    }
    
    private void SetupSquad()
    {
        squad = gameObject.AddComponent<SquadSystem>();
        
        foreach (var member in squadMembers)
        {
            squad.AddMember(member);
        }
        
        squad.shareTargets = true;
        squad.focusFire = false; // Distribute targets
    }
    
    private void Update()
    {
        UpdateCombatPhase();
    }
    
    private void UpdateCombatPhase()
    {
        int aliveMembers = squad.GetAliveMemberCount();
        int aliveEnemies = CountAliveEnemies();
        
        switch (currentPhase)
        {
            case CombatPhase.Advance:
                squad.SetFormation(SquadSystem.FormationType.Wedge);
                squad.SetTactic(SquadSystem.SquadTactic.Aggressive);
                
                if (aliveEnemies > 0)
                {
                    squad.SetSquadTarget(enemySquad[0]);
                    currentPhase = CombatPhase.Engage;
                }
                break;
                
            case CombatPhase.Engage:
                if (aliveMembers < squadMembers.Length * 0.3f)
                {
                    // Heavy casualties, retreat
                    currentPhase = CombatPhase.Retreat;
                }
                else if (aliveEnemies == 0)
                {
                    // Victory, regroup
                    squad.SetFormation(SquadSystem.FormationType.Line);
                    squad.SetTactic(SquadSystem.SquadTactic.Defensive);
                }
                else
                {
                    // Continue fighting
                    squad.SetFormation(SquadSystem.FormationType.Box);
                    squad.SetTactic(SquadSystem.SquadTactic.Covering);
                }
                break;
                
            case CombatPhase.Retreat:
                squad.SetRallyPoint(coverPosition.position);
                squad.SetTactic(SquadSystem.SquadTactic.Retreating);
                
                if (Vector3.Distance(transform.position, coverPosition.position) < 2f)
                {
                    // Reached cover, regroup
                    squad.SetFormation(SquadSystem.FormationType.Circle);
                    squad.SetTactic(SquadSystem.SquadTactic.Defensive);
                }
                break;
        }
    }
    
    private int CountAliveEnemies()
    {
        int count = 0;
        foreach (var enemy in enemySquad)
        {
            if (enemy != null)
            {
                var health = enemy.GetComponent<HealthSystem>();
                if (health != null && !health.IsDead())
                {
                    count++;
                }
            }
        }
        return count;
    }
}
```

## Architecture

```
unity_ai/
├── __init__.py              # Module initialization
├── ai_engine.py             # Main generation engine
├── README.md                # This file
├── BUILD_COMPLETE.py        # Verification script
└── generators/
    ├── __init__.py          # Generator package
    ├── ai_behavior_state.py # Behavior & state machine
    ├── pathfinding_navigation.py # Pathfinding & navigation
    ├── perception_decision.py    # Perception & decision
    └── npc_squad.py         # NPC & squad systems
```

## Requirements

- Unity 2020.3 or later
- NavMesh components (for AINavigation)
- Physics system (for AIPerception)

## Best Practices

1. **Layering** - Use proper Unity layers for detection (Player, Enemy, Obstacle, etc.)
2. **Performance** - Use perception intervals to reduce raycasting overhead
3. **Formation** - Choose formation based on terrain and combat situation
4. **Decision-Making** - Balance utility weights for realistic AI behavior
5. **State Machine** - Keep states simple and focused
6. **Pathfinding** - Use NavMesh for primary navigation, A* as fallback
7. **Memory** - Tune memory duration for desired AI awareness
8. **Squad Size** - Keep squads reasonably sized (3-8 members) for performance

## Troubleshooting

**AI not detecting targets:**
- Check detection layers are set correctly
- Verify vision angle and range values
- Ensure obstacles aren't blocking line of sight

**Pathfinding not working:**
- Bake NavMesh in Unity (Window > AI > Navigation)
- Check walkable layers in AStarPathfinding
- Verify grid size covers your level

**Squad members not forming up:**
- Ensure maintainFormation is true
- Check formation spacing value
- Verify all members have AINavigation

**NPC not responding:**
- Check interaction range
- Verify player is tagged correctly
- Ensure NPC state is Idle

## Performance Tips

1. **Perception Intervals** - Use 0.2-0.5s check intervals instead of per-frame
2. **Path Caching** - Cache paths and update on interval (0.5-1s)
3. **Grid Size** - Balance A* grid size vs accuracy needs
4. **Squad Size** - Limit squad members to 5-10 for best performance
5. **LOD** - Disable AI updates for distant characters
6. **Culling** - Stop AI processing for off-screen characters

## License

Part of the Stack Template Module system.

## Version History

- **1.0.0** (2024) - Initial release
  - 8 AI systems
  - Behavior trees and state machines
  - Pathfinding and navigation
  - Perception and decision-making
  - NPC and squad coordination

---

**Module #178** - Unity AI System Intelligence  
*Complete AI solution for Unity game development*
