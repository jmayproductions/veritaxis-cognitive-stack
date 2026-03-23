# Unity RTS Intelligence

**Module #163** - Complete RTS game systems for Unity

## Overview

Unity RTS Intelligence provides production-ready real-time strategy (RTS) game systems for Unity:

- **Selection**: Unit selection with drag-box, multi-select, and formations
- **Vision**: Fog of war and minimap systems
- **Economy**: Resource management, gathering, and building construction
- **Commands**: Unit commands with pathfinding and group control
- **Combat**: Health, damage, and attack systems

## Features

### 🎯 Selection Systems

- **Unit Selection**: Single-click and drag-box selection
- **Multi-Select**: Shift-click to add/remove from selection
- **Selection Groups**: Ctrl+1-9 to save, 1-9 to recall
- **Formations**: Line, box, circle, wedge formations
- **Selection Feedback**: Visual indicators and highlights

### 👁️ Vision Systems

- **Fog of War**: Grid-based visibility with explored/visible states
- **Vision Providers**: Units and buildings provide vision
- **Minimap**: Real-time minimap with camera control
- **Unit Icons**: Team-colored icons on minimap
- **Click-to-Navigate**: Click minimap to move camera

### 💰 Economy Systems

- **Resource Management**: Gold, wood, food, stone
- **Resource Gathering**: Worker units harvest from nodes
- **Resource Nodes**: Depletable/regenerating resources
- **Building Construction**: Placement system with validation
- **Build Queues**: Queue multiple units/upgrades

### ⚔️ Command & Combat

- **Unit Commands**: Move, attack, patrol, follow, stop
- **Attack-Move**: Attack enemies while moving to destination
- **Command Queueing**: Shift-queue multiple commands
- **Group Commands**: Issue commands to selected units
- **Combat System**: Health, damage, attack range, cooldown

## Quick Start

### 1. Basic RTS Setup

```python
from unity_rts_intelligence import UnityRTSEngine, create_basic_rts

config = create_basic_rts("MyRTS")
# Includes: Selection, formations, minimap, resources, buildings, commands

engine = UnityRTSEngine()
result = engine.add_rts_to_project("C:/Projects/MyRTS", config)
```

### 2. Full-Featured RTS

```python
from unity_rts_intelligence import create_full_rts

config = create_full_rts("FullRTS")
# Includes ALL systems (fog of war, minimap, economy, combat)

engine = UnityRTSEngine()
result = engine.add_rts_to_project("C:/Projects/FullRTS", config)
```

### 3. Combat-Focused RTS

```python
from unity_rts_intelligence import create_combat_rts

config = create_combat_rts("CombatRTS")
# Includes: Selection, fog of war, commands (NO economy)

engine = UnityRTSEngine()
result = engine.add_rts_to_project("C:/Projects/CombatRTS", config)
```

### 4. Custom Configuration

```python
from unity_rts_intelligence import RTSConfig

config = RTSConfig(
    project_name="CustomRTS",
    enable_unit_selection=True,
    enable_formations=True,
    enable_fog_of_war=True,
    enable_minimap=True,
    enable_resources=True,
    enable_buildings=True,
    enable_unit_commands=True,
    starting_resources={"gold": 1000, "wood": 500}
)

engine = UnityRTSEngine()
result = engine.add_rts_to_project("C:/Projects/CustomRTS", config)
```

## Unity Setup

### Selection System

```csharp
// Add to units
SelectableUnit selectable = unit.AddComponent<SelectableUnit>();
selectable.teamId = 0; // Player team

// Add to scene
RTSSelectionManager selection = gameObject.AddComponent<RTSSelectionManager>();
selection.selectableLayer = LayerMask.GetMask("Selectable");
```

### Formations

```csharp
FormationSystem formations = gameObject.AddComponent<FormationSystem>();

// Get formation positions
List<Vector3> positions = formations.GetFormationPositions(
    center: targetPos,
    forward: Vector3.forward,
    unitCount: 10,
    formation: FormationType.Box
);
```

### Fog of War

```csharp
// Add to scene
FogOfWar fog = gameObject.AddComponent<FogOfWar>();
fog.gridWidth = 100;
fog.gridHeight = 100;

// Add to units/buildings
VisionProvider vision = unit.AddComponent<VisionProvider>();
vision.visionRadius = 10f;
vision.teamId = 0;
```

### Minimap

```csharp
// Add to scene
MinimapSystem minimap = gameObject.AddComponent<MinimapSystem>();
minimap.minimapImage = minimapRawImage;
minimap.mapSize = 100f;

// Add to units
MinimapIcon icon = unit.AddComponent<MinimapIcon>();
icon.teamId = 0;
```

### Resources

```csharp
// Singleton resource manager
ResourceManager.Instance.AddResource(ResourceType.Gold, 100);
bool hasGold = ResourceManager.Instance.GetResource(ResourceType.Gold) >= 50;

// Resource cost
ResourceCost cost = new ResourceCost(gold: 100, wood: 50);
bool canAfford = ResourceManager.Instance.HasResources(cost);
ResourceManager.Instance.SpendResources(cost);
```

### Building Construction

```csharp
// Start placement
BuildingPlacer placer = FindObjectOfType<BuildingPlacer>();
placer.StartPlacing(buildingData);

// Building component
Building building = buildingObj.AddComponent<Building>();
building.constructionTime = 10f;
building.canProduceUnits = true;
```

### Unit Commands

```csharp
// Add to units
RTSUnitCommand cmd = unit.AddComponent<RTSUnitCommand>();
RTSUnit unitComponent = unit.AddComponent<RTSUnit>();

// Issue commands
cmd.CommandMove(targetPosition, queueCommand: false);
cmd.CommandAttack(enemyUnit, queueCommand: false);
cmd.CommandPatrol(patrolPoint, queueCommand: false);
cmd.CommandStop();

// Group commands
GroupCommandSystem groupCmd = gameObject.AddComponent<GroupCommandSystem>();
```

## Controls

### Selection
- **Left Click**: Select unit
- **Shift + Left Click**: Add/remove from selection
- **Drag Box**: Multi-select
- **Ctrl + 1-9**: Save selection group
- **1-9**: Recall selection group
- **Ctrl + Right Click**: Deselect all

### Commands
- **Right Click Ground**: Move
- **Right Click Enemy**: Attack
- **A + Click**: Attack-move
- **P + Click**: Patrol
- **S**: Stop
- **Shift + Command**: Queue command

### Building
- **Left Click**: Place building
- **Right Click/Esc**: Cancel
- **R**: Rotate
- **Shift + Place**: Continue placing

## Code Examples

### Select and Move Units

```csharp
// Selection manager
RTSSelectionManager selection = FindObjectOfType<RTSSelectionManager>();
List<SelectableUnit> selected = selection.SelectedUnits;

// Move all selected units
foreach (SelectableUnit unit in selected)
{
    RTSUnitCommand cmd = unit.GetComponent<RTSUnitCommand>();
    cmd.CommandMove(targetPosition);
}
```

### Resource Gathering

```csharp
ResourceGatherer gatherer = worker.GetComponent<ResourceGatherer>();
ResourceNode node = FindClosestResource();
Building dropoff = FindClosestBase();

gatherer.GatherResource(node, dropoff);
```

### Build Structure

```csharp
// Check resources
ResourceCost cost = new ResourceCost(gold: 100, wood: 50);
if (ResourceManager.Instance.HasResources(cost))
{
    BuildingPlacer placer = FindObjectOfType<BuildingPlacer>();
    placer.StartPlacing(buildingData);
}
```

### Attack Enemy

```csharp
RTSUnit unit = selectedUnit.GetComponent<RTSUnit>();
RTSUnit enemy = FindNearestEnemy();

if (enemy != null)
{
    unit.SetAttackTarget(enemy.gameObject);
}
```

### Check Fog of War

```csharp
FogOfWar fog = FindObjectOfType<FogOfWar>();

bool visible = fog.IsVisible(worldPosition);
bool explored = fog.IsExplored(worldPosition);
```

## Architecture

```
unity_rts_intelligence/
├── engine.py                       # Main orchestrator
├── systems/
│   ├── unit_selection.py          # Selection & formations
│   ├── fog_and_minimap.py         # Vision systems
│   ├── resource_building.py       # Economy systems
│   └── command_ai.py              # Commands & combat
├── QUICKSTART.py                   # Examples
└── README.md                       # This file
```

## System Categories

### Selection (3 systems)
1. **SelectableUnit** - Unit selection component
2. **RTSSelectionManager** - Multi-select with drag-box
3. **FormationSystem** - Unit formations

### Vision (4 systems)
4. **FogOfWar** - Grid-based visibility
5. **VisionProvider** - Vision component
6. **MinimapSystem** - Minimap with camera
7. **MinimapIcon** - Unit icons

### Economy (5 systems)
8. **ResourceManager** - Resource tracking
9. **ResourceGatherer** - Worker units
10. **ResourceNode** - Harvestable resources
11. **BuildingPlacer** - Construction placement
12. **Building** - Building component

### Commands (3 systems)
13. **RTSUnitCommand** - Unit commands
14. **RTSUnit** - Combat component
15. **GroupCommandSystem** - Group commands

**Total: 15 RTS systems**

## Preset Configurations

### Basic RTS
- Selection, formations, minimap, resources, buildings, commands

### Full RTS
- All systems enabled (fog of war, minimap, economy, combat)

### Combat RTS
- Selection, fog of war, commands (no economy)

### Economy RTS
- Selection, minimap, resources, buildings (minimal combat)

## Integration with Module Stack

### Module #158: unity_implementation_intelligence

Module #163 extends Module #158 projects:

```python
# Step 1: Generate base Unity project
from unity_implementation_intelligence import UnityImplementationEngine

unity = UnityImplementationEngine()
base = unity.generate_unity_project(
    game_concept="RTS Game",
    mechanics=["strategy", "resource_management"]
)

# Step 2: Add RTS systems
from unity_rts_intelligence import UnityRTSEngine, create_full_rts

rts_engine = UnityRTSEngine()
result = rts_engine.add_rts_to_project(
    base_project_path=base['project_path'],
    config=create_full_rts(base['name'])
)
```

## Performance Tips

1. **Fog of War**: Use larger cell sizes (2-5 units)
2. **Selection**: Limit selection group size (max 200 units)
3. **Minimap**: Use 512x512 render texture
4. **Pathfinding**: Rely on Unity NavMesh
5. **Resource Gathering**: Update state every 0.1s, not every frame

## Dependencies

- **Unity 2022.3 LTS** or newer
- **Unity NavMesh** (for pathfinding)
- **UnityEngine.UI** (for selection box, minimap)

## Examples

See [QUICKSTART.py](QUICKSTART.py) for complete examples:

1. Basic RTS game
2. Full-featured RTS (all systems)
3. Combat-focused RTS
4. Economy-focused RTS
5. Custom configuration
6. StarCraft-style RTS

## License

Part of LLM Logic Framework - Module #163

---

**Module**: #163 Unity RTS Intelligence  
**Version**: 1.0.0  
**Systems**: 15 RTS systems  
**Unity**: 2022.3 LTS+
