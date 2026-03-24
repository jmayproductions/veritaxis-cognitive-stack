# Unity Advanced Mechanics Library

**Module #162** - Advanced game mechanics for Unity projects

## Overview

Unity Advanced Mechanics Library provides production-ready advanced mechanics systems for Unity games:

- **Physics**: Rope, destruction, ragdoll, vehicles
- **AI**: FSM, behavior trees, pathfinding, flocking
- **Animation/Procedural**: IK, terrain, dungeons
- **Persistence/UI**: Save/load, inventory, dialogue, quests

## Features

### 🎯 Physics Systems

- **Rope Physics**: Verlet integration for realistic cables and chains
- **Destructible Objects**: Procedural fracture with debris
- **Ragdoll System**: Animation-blended character physics
- **Vehicle Physics**: Arcade-style with downforce and anti-roll

### 🤖 AI Systems

- **Finite State Machine**: Complete enemy AI with states (Idle, Patrol, Chase, Attack)
- **Behavior Trees**: Hierarchical decision-making with composite nodes
- **A* Pathfinding**: Grid-based navigation with obstacle avoidance
- **Flocking/Boids**: Group behavior (separation, alignment, cohesion)

### 🎨 Animation & Procedural

- **IK System**: Full-body inverse kinematics (hands, feet, look-at)
- **Foot IK**: Procedural terrain adaptation
- **Look-At System**: Smooth head/body tracking
- **Procedural Terrain**: Perlin noise terrain generation
- **Dungeon Generator**: BSP-style rooms & corridors

### 💾 Persistence & UI

- **Save System**: JSON-based with auto-save
- **Inventory System**: Item management with stacking
- **Dialogue System**: Branching conversations with typing effect
- **Quest System**: Objectives with rewards

## Quick Start

### 1. Action Game Mechanics

```python
from unity_advanced_mechanics import (
    UnityAdvancedMechanicsEngine,
    create_action_game_mechanics
)

config = create_action_game_mechanics("MyActionGame")
# Includes: Ragdoll, Destructible, FSM, Pathfinding, IK, Save, Inventory

engine = UnityAdvancedMechanicsEngine()
result = engine.add_mechanics_to_project("C:/Projects/MyGame", config)
```

### 2. RPG Game Mechanics

```python
from unity_advanced_mechanics import create_rpg_mechanics

config = create_rpg_mechanics("MyRPG")
# Includes: Behavior Tree, Pathfinding, IK, Foot IK, Save, Inventory, Dialogue, Quests

engine = UnityAdvancedMechanicsEngine()
result = engine.add_mechanics_to_project("C:/Projects/MyRPG", config)
```

### 3. Procedural/Roguelike Mechanics

```python
from unity_advanced_mechanics import create_procedural_game_mechanics

config = create_procedural_game_mechanics("MyRoguelike")
# Includes: Procedural Terrain, Dungeon Generator, Destructible, FSM, Save, Inventory

engine = UnityAdvancedMechanicsEngine()
result = engine.add_mechanics_to_project("C:/Projects/MyRoguelike", config)
```

### 4. Custom Mechanics Mix

```python
from unity_advanced_mechanics import MechanicsConfig

config = MechanicsConfig(
    project_name="MyGame",
    enable_rope_physics=True,
    enable_behavior_tree=True,
    enable_ik=True,
    enable_dungeon_generator=True,
    enable_save_system=True,
    enable_quest=True
)

engine = UnityAdvancedMechanicsEngine()
result = engine.add_mechanics_to_project("C:/Projects/MyGame", config)
```

## Usage Examples

### Rope Physics

```csharp
using MyGame.Physics;

// Create rope between two anchors
var rope = gameObject.AddComponent<RopePhysics>();
rope.segments = 20;
rope.segmentLength = 0.2f;
rope.startAnchor = anchorA;
rope.endAnchor = anchorB;
rope.gravity = 9.81f;

// Cut rope at segment
rope.CutRope(atSegment: 10);
```

### Destructible Objects

```csharp
using MyGame.Physics;

var destructible = wall.AddComponent<DestructibleObject>();
destructible.destructionThreshold = 100f;
destructible.fractureCount = 8;

// Apply damage
destructible.ApplyDamage(50f);

// Check damage
float damagePercent = destructible.GetDamagePercent();
```

### Finite State Machine

```csharp
using MyGame.AI;

var fsm = enemy.AddComponent<StateMachine>();

// Add states
fsm.AddState("Idle", new EnemyIdleState(transform, fsm));
fsm.AddState("Patrol", new EnemyPatrolState(transform, fsm, patrolPoints));
fsm.AddState("Chase", new EnemyChaseState(transform, fsm));
fsm.AddState("Attack", new EnemyAttackState(transform, fsm));

// Start with idle
fsm.ChangeState("Idle");
```

### Behavior Tree

```csharp
using MyGame.AI;

var bt = enemy.AddComponent<BehaviorTree>();

// Create AI tree
BehaviorNode aiTree = new SelectorNode(
    new SequenceNode(
        new ConditionNode(() => PlayerNearby()),
        new ActionNode(() => AttackPlayer())
    ),
    new ActionNode(() => Patrol())
);

bt.SetRootNode(aiTree);
```

### A* Pathfinding

```csharp
using MyGame.AI;

var pathfinding = GetComponent<Pathfinding>();

// Find path
List<Vector3> path = pathfinding.FindPath(startPos, targetPos);

// Follow path
foreach (var waypoint in path)
{
    // Move to waypoint
}
```

### IK System

```csharp
using MyGame.Animation;

var ik = character.AddComponent<IKSystem>();

// Set hand target
ik.SetHandTarget(isLeft: true, leftHandTarget, weight: 1f);

// Set look-at target
ik.SetLookAtTarget(lookTarget, weight: 1f);
```

### Procedural Terrain

```csharp
using MyGame.Procedural;

var terrain = new GameObject("Terrain").AddComponent<ProceduralTerrain>();
terrain.width = 256;
terrain.height = 256;
terrain.heightMultiplier = 10f;
terrain.octaves = 4;
terrain.seed = 12345;

terrain.GenerateTerrain();

// Get height at position
float height = terrain.GetHeightAtPosition(worldPosition);
```

### Dungeon Generator

```csharp
using MyGame.Procedural;

var dungeon = new GameObject("Dungeon").AddComponent<DungeonGenerator>();
dungeon.dungeonWidth = 50;
dungeon.dungeonHeight = 50;
dungeon.roomCount = 10;
dungeon.minRoomSize = new Vector2Int(5, 5);
dungeon.maxRoomSize = new Vector2Int(10, 10);

dungeon.GenerateDungeon();

// Get rooms
List<Room> rooms = dungeon.GetRooms();
Room spawnRoom = dungeon.GetRandomRoom();
```

### Save System

```csharp
using MyGame.Systems;

// Save game
SaveSystem.Instance.Save();

// Load game
if (SaveSystem.Instance.Load())
{
    Debug.Log("Game loaded");
}

// Set player data
SaveSystem.Instance.SetPlayerData(position, rotation, health, level);

// Add to inventory
SaveSystem.Instance.AddToInventory("health_potion");

// Set quest flag
SaveSystem.Instance.SetQuestFlag("quest_1", completed: true);
```

### Inventory System

```csharp
using MyGame.Systems;

// Add items
InventorySystem.Instance.AddItem("health_potion", quantity: 5);
InventorySystem.Instance.AddItem("sword", quantity: 1);

// Remove items
InventorySystem.Instance.RemoveItem("health_potion", quantity: 1);

// Check items
bool hasSword = InventorySystem.Instance.HasItem("sword");
int potionCount = InventorySystem.Instance.GetItemCount("health_potion");

// Use item
InventorySystem.Instance.UseItem(slotIndex: 0);
```

### Dialogue System

```csharp
using MyGame.Systems;

// Start dialogue
DialogueSystem.Instance.StartDialogue(dialogueAsset);

// End dialogue
DialogueSystem.Instance.EndDialogue();

// Skip typing animation
DialogueSystem.Instance.SkipTyping();
```

### Quest System

```csharp
using MyGame.Systems;

// Start quest
QuestSystem.Instance.StartQuest(questAsset);

// Update objective progress
QuestSystem.Instance.UpdateObjective(quest, objectiveIndex: 0, progress: 5);

// Increment objective
QuestSystem.Instance.IncrementObjective(quest, objectiveIndex: 0);

// Check quest status
bool isActive = QuestSystem.Instance.IsQuestActive("quest_1");
bool isCompleted = QuestSystem.Instance.IsQuestCompleted("quest_1");
```

## Integration with Module Stack

### Module #158: unity_implementation_intelligence

Module #162 extends Module #158 projects with advanced mechanics:

```python
# Step 1: Generate base Unity project
from unity_implementation_intelligence import UnityImplementationEngine

unity = UnityImplementationEngine()
base_project = unity.generate_unity_project(
    game_concept="Action RPG",
    mechanics=["combat", "exploration"]
)

# Step 2: Add advanced mechanics
from unity_advanced_mechanics import UnityAdvancedMechanicsEngine, create_rpg_mechanics

mechanics_engine = UnityAdvancedMechanicsEngine()
result = mechanics_engine.add_mechanics_to_project(
    base_project_path=base_project['project_path'],
    config=create_rpg_mechanics(base_project['name'])
)
```

## Architecture

```
unity_advanced_mechanics/
├── engine.py                           # Main orchestrator
├── generators/
│   ├── physics_generator.py           # Physics systems
│   ├── ai_generator.py                # AI systems
│   └── animation_generator.py         # Animation/procedural
├── systems/
│   └── persistence_ui_systems.py      # Persistence/UI
├── examples/
│   └── QUICKSTART.py                  # Complete examples
└── README.md                           # This file
```

## System Categories

### Physics (4 systems)
1. Rope Physics - Realistic cable simulation
2. Destructible Objects - Fracture & debris
3. Ragdoll System - Character physics
4. Vehicle Physics - Arcade-style racing

### AI (4 systems)
5. Finite State Machine - Enemy AI states
6. Behavior Trees - Hierarchical decisions
7. A* Pathfinding - Grid navigation
8. Flocking/Boids - Group behavior

### Animation/Procedural (5 systems)
9. IK System - Full-body IK
10. Foot IK - Terrain adaptation
11. Look-At System - Head/body tracking
12. Procedural Terrain - Perlin noise
13. Dungeon Generator - BSP rooms

### Persistence/UI (4 systems)
14. Save System - JSON save/load
15. Inventory System - Item management
16. Dialogue System - Branching conversations
17. Quest System - Objectives & rewards

**Total: 17 advanced mechanics systems**

## Preset Configurations

### Action Game
- Ragdoll, Destructible, FSM, Pathfinding, IK, Save, Inventory

### RPG Game
- Behavior Tree, Pathfinding, IK, Foot IK, Save, Inventory, Dialogue, Quests

### Procedural/Roguelike
- Procedural Terrain, Dungeon Generator, Destructible, FSM, Save, Inventory

### Racing Game
- Vehicle Physics, Ragdoll, Save

## Performance Considerations

- **Physics**: Use object pooling for destructible debris
- **AI**: Limit pathfinding recalculations (cache paths)
- **Procedural**: Generate terrain/dungeons asynchronously
- **Save System**: Compress large save files if needed

## Dependencies

- **Unity 2022.3 LTS** or newer
- **TextMeshPro** (for dialogue system UI)
- **Unity Physics** (built-in)

## Examples

See [QUICKSTART.py](QUICKSTART.py) for complete examples:

1. Action game mechanics
2. RPG game mechanics
3. Procedural/roguelike mechanics
4. Racing game mechanics
5. Custom mechanics mix
6. All mechanics enabled

## License

Part of LLM Logic Framework - Module #162

---

**Module**: #162 Unity Advanced Mechanics Library  
**Version**: 1.0.0  
**Systems**: 17 advanced mechanics  
**Unity**: 2022.3 LTS+
