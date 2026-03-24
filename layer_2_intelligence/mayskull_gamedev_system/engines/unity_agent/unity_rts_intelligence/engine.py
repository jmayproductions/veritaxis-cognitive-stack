"""
Unity RTS Intelligence - Main Engine
Module #163

Orchestrates all RTS systems into a complete RTS game framework.

Systems Included:
- Unit selection & formations
- Fog of war & minimap
- Resource management
- Building construction
- Unit commands & AI
"""

from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict
import os

from systems.unit_selection import UnitSelectionGenerator
from systems.fog_and_minimap import FogOfWarGenerator
from systems.resource_building import ResourceBuildingGenerator
from systems.command_ai import CommandAIGenerator


@dataclass
class RTSConfig:
    """Configuration for RTS game generation"""
    project_name: str
    
    # Selection systems
    enable_unit_selection: bool = True
    enable_formations: bool = True
    
    # Vision systems
    enable_fog_of_war: bool = True
    enable_minimap: bool = True
    
    # Economy systems
    enable_resources: bool = True
    enable_resource_gathering: bool = True
    enable_buildings: bool = True
    
    # Command systems
    enable_unit_commands: bool = True
    enable_group_commands: bool = True
    
    # Game settings
    player_team_id: int = 0
    starting_resources: Dict[str, int] = None
    
    def __post_init__(self):
        if self.starting_resources is None:
            self.starting_resources = {
                "gold": 500,
                "wood": 200,
                "food": 100,
                "stone": 100
            }


@dataclass
class RTSResult:
    """Result of RTS generation"""
    success: bool
    project_path: str
    scripts_generated: List[str]
    systems_enabled: List[str]
    errors: List[str]


class UnityRTSEngine:
    """Main engine for generating Unity RTS games"""
    
    def __init__(self):
        self.selection_gen = UnitSelectionGenerator()
        self.fog_gen = FogOfWarGenerator()
        self.resource_gen = ResourceBuildingGenerator()
        self.command_gen = CommandAIGenerator()
    
    def add_rts_to_project(self, base_project_path: str, config: RTSConfig) -> RTSResult:
        """
        Add complete RTS systems to an existing Unity project
        
        Args:
            base_project_path: Path to Unity project root
            config: RTS configuration
            
        Returns:
            RTSResult with generation details
        """
        
        errors = []
        scripts_generated = []
        systems_enabled = []
        
        # Validate project path
        project_path = Path(base_project_path)
        if not project_path.exists():
            errors.append(f"Project path does not exist: {base_project_path}")
            return RTSResult(False, base_project_path, [], [], errors)
        
        # Create RTS script directories
        scripts_path = project_path / "Assets" / "Scripts" / "RTS"
        
        directories = [
            scripts_path / "Selection",
            scripts_path / "Vision",
            scripts_path / "Economy",
            scripts_path / "Commands",
            scripts_path / "Core"
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Generate systems based on config
        all_scripts = {}
        
        # Selection systems
        if config.enable_unit_selection or config.enable_formations:
            selection_scripts = self.selection_gen.generate_all_selection_systems()
            
            if config.enable_unit_selection:
                all_scripts["Selection/SelectableUnit.cs"] = selection_scripts["SelectableUnit.cs"]
                all_scripts["Selection/RTSSelectionManager.cs"] = selection_scripts["RTSSelectionManager.cs"]
                systems_enabled.extend(["Unit Selection", "Multi-Select", "Selection Groups"])
            
            if config.enable_formations:
                all_scripts["Selection/FormationSystem.cs"] = selection_scripts["FormationSystem.cs"]
                systems_enabled.append("Unit Formations")
        
        # Vision systems
        if config.enable_fog_of_war or config.enable_minimap:
            vision_scripts = self.fog_gen.generate_all_fog_minimap_systems()
            
            if config.enable_fog_of_war:
                all_scripts["Vision/FogOfWar.cs"] = vision_scripts["FogOfWar.cs"]
                all_scripts["Vision/VisionProvider.cs"] = vision_scripts["VisionProvider.cs"]
                systems_enabled.extend(["Fog of War", "Vision System"])
            
            if config.enable_minimap:
                all_scripts["Vision/MinimapSystem.cs"] = vision_scripts["MinimapSystem.cs"]
                all_scripts["Vision/MinimapIcon.cs"] = vision_scripts["MinimapIcon.cs"]
                systems_enabled.append("Minimap")
        
        # Economy systems
        if config.enable_resources or config.enable_resource_gathering or config.enable_buildings:
            economy_scripts = self.resource_gen.generate_all_resource_building_systems()
            
            if config.enable_resources:
                all_scripts["Economy/ResourceManager.cs"] = economy_scripts["ResourceManager.cs"]
                all_scripts["Economy/ResourceNode.cs"] = economy_scripts["ResourceNode.cs"]
                systems_enabled.extend(["Resource Management", "Resource Nodes"])
            
            if config.enable_resource_gathering:
                all_scripts["Economy/ResourceGatherer.cs"] = economy_scripts["ResourceGatherer.cs"]
                systems_enabled.append("Resource Gathering")
            
            if config.enable_buildings:
                all_scripts["Economy/Building.cs"] = economy_scripts["Building.cs"]
                all_scripts["Economy/BuildingPlacer.cs"] = economy_scripts["BuildingPlacer.cs"]
                systems_enabled.extend(["Building System", "Building Placement"])
        
        # Command systems
        if config.enable_unit_commands or config.enable_group_commands:
            command_scripts = self.command_gen.generate_all_command_ai_systems()
            
            if config.enable_unit_commands:
                all_scripts["Commands/RTSUnitCommand.cs"] = command_scripts["RTSUnitCommand.cs"]
                all_scripts["Commands/RTSUnit.cs"] = command_scripts["RTSUnit.cs"]
                systems_enabled.extend(["Unit Commands", "Combat System"])
            
            if config.enable_group_commands:
                all_scripts["Commands/GroupCommandSystem.cs"] = command_scripts["GroupCommandSystem.cs"]
                systems_enabled.append("Group Commands")
        
        # Write all scripts
        for relative_path, content in all_scripts.items():
            full_path = scripts_path / relative_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                self._write_script(full_path, content, config)
                scripts_generated.append(str(relative_path))
            except Exception as e:
                errors.append(f"Failed to write {relative_path}: {str(e)}")
        
        # Generate README
        readme_path = scripts_path / "RTS_README.md"
        readme_content = self._generate_rts_readme(config, systems_enabled)
        
        try:
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(readme_content)
            scripts_generated.append("RTS_README.md")
        except Exception as e:
            errors.append(f"Failed to write README: {str(e)}")
        
        success = len(errors) == 0
        
        return RTSResult(
            success=success,
            project_path=base_project_path,
            scripts_generated=scripts_generated,
            systems_enabled=systems_enabled,
            errors=errors
        )
    
    def _write_script(self, path: Path, content: str, config: RTSConfig):
        """Write C# script with namespace"""
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _generate_rts_readme(self, config: RTSConfig, systems: List[str]) -> str:
        """Generate README for RTS systems"""
        
        readme = f"""# {config.project_name} - RTS Systems

## Generated Systems

This project includes the following RTS systems:

"""
        
        for system in systems:
            readme += f"- {system}\n"
        
        readme += """

## Quick Setup Guide

### 1. Unit Selection

1. Add `SelectableUnit` component to units
2. Add `RTSSelectionManager` to scene
3. Configure selection box UI
4. Assign selectable layer

### 2. Formations

1. Add `FormationSystem` to scene
2. Use formation types: Line, Box, Circle, Wedge
3. Adjust unit spacing and row spacing

### 3. Fog of War

1. Add `FogOfWar` to scene
2. Configure grid size and cell size
3. Add `VisionProvider` to units/buildings
4. Set vision radius per unit

### 4. Minimap

1. Add `MinimapSystem` to scene
2. Create minimap UI (RawImage)
3. Add `MinimapIcon` to units
4. Configure minimap camera

### 5. Resources

1. Add `ResourceManager` to scene (singleton)
2. Set starting resources
3. Place `ResourceNode` objects (gold, wood, etc.)
4. Add `ResourceGatherer` to worker units

### 6. Buildings

1. Add `BuildingPlacer` to scene
2. Create building prefabs with `Building` component
3. Configure placement materials (valid/invalid)
4. Set construction time and costs

### 7. Unit Commands

1. Add `RTSUnitCommand` to all units
2. Add `RTSUnit` for combat
3. Add `GroupCommandSystem` to scene
4. Configure NavMeshAgent on units

## Controls

### Selection
- **Left Click**: Select unit
- **Shift + Left Click**: Add to selection
- **Drag Box**: Multi-select units
- **Ctrl + 1-9**: Save selection group
- **1-9**: Recall selection group

### Commands
- **Right Click Ground**: Move command
- **Right Click Enemy**: Attack command
- **A + Click**: Attack-move
- **P + Click**: Patrol
- **S**: Stop
- **Shift + Command**: Queue command

### Building
- **Select building**: Start placement mode
- **Left Click**: Place building
- **Right Click**: Cancel
- **R**: Rotate building
- **Shift + Place**: Continue placing

## Code Examples

### Issue Move Command
```csharp
RTSUnitCommand unitCmd = unit.GetComponent<RTSUnitCommand>();
unitCmd.CommandMove(targetPosition, queueCommand: false);
```

### Gather Resources
```csharp
ResourceGatherer gatherer = worker.GetComponent<ResourceGatherer>();
gatherer.GatherResource(resourceNode, dropoffBuilding);
```

### Build Structure
```csharp
BuildingPlacer placer = FindObjectOfType<BuildingPlacer>();
placer.StartPlacing(buildingData);
```

### Check Resources
```csharp
ResourceCost cost = new ResourceCost(gold: 100, wood: 50);
bool canAfford = ResourceManager.Instance.HasResources(cost);
```

## Team Setup

Set team IDs consistently:
- Player: teamId = 0
- AI Team 1: teamId = 1
- AI Team 2: teamId = 2
- Neutral: teamId = -1

## Performance Tips

1. **Fog of War**: Use larger cell size for better performance
2. **Selection**: Limit selection group size for large armies
3. **Minimap**: Use lower resolution render texture
4. **Pathfinding**: Use NavMesh for efficient pathfinding

## Next Steps

1. Configure NavMesh for your terrain
2. Create unit and building prefabs
3. Set up team colors and materials
4. Add UI for resource display
5. Implement game rules (win/loss conditions)

---

**Module**: #163 Unity RTS Intelligence
**Systems**: {len(systems)}
**Generated**: Unity C# Scripts
"""
        
        return readme
    
    def list_available_systems(self) -> List[str]:
        """List all available RTS systems"""
        
        return [
            "Unit Selection",
            "Multi-Select (Drag Box)",
            "Selection Groups (1-9 keys)",
            "Unit Formations (Line, Box, Circle, Wedge)",
            "Fog of War (Grid-based)",
            "Vision System",
            "Minimap with Camera",
            "Minimap Unit Icons",
            "Resource Management (4 types)",
            "Resource Gathering",
            "Resource Nodes",
            "Building Construction",
            "Building Placement",
            "Build Queues",
            "Unit Commands (Move, Attack, Patrol, etc.)",
            "Combat System",
            "Group Commands",
            "Attack-Move",
            "Command Queueing"
        ]


# Preset configurations

def create_basic_rts(project_name: str) -> RTSConfig:
    """Basic RTS with core features"""
    
    return RTSConfig(
        project_name=project_name,
        enable_unit_selection=True,
        enable_formations=True,
        enable_fog_of_war=False,
        enable_minimap=True,
        enable_resources=True,
        enable_resource_gathering=True,
        enable_buildings=True,
        enable_unit_commands=True,
        enable_group_commands=True
    )


def create_full_rts(project_name: str) -> RTSConfig:
    """Full-featured RTS with all systems"""
    
    return RTSConfig(
        project_name=project_name,
        enable_unit_selection=True,
        enable_formations=True,
        enable_fog_of_war=True,
        enable_minimap=True,
        enable_resources=True,
        enable_resource_gathering=True,
        enable_buildings=True,
        enable_unit_commands=True,
        enable_group_commands=True
    )


def create_combat_rts(project_name: str) -> RTSConfig:
    """Combat-focused RTS (no economy)"""
    
    return RTSConfig(
        project_name=project_name,
        enable_unit_selection=True,
        enable_formations=True,
        enable_fog_of_war=True,
        enable_minimap=True,
        enable_resources=False,
        enable_resource_gathering=False,
        enable_buildings=False,
        enable_unit_commands=True,
        enable_group_commands=True
    )


def create_economy_rts(project_name: str) -> RTSConfig:
    """Economy-focused RTS"""
    
    return RTSConfig(
        project_name=project_name,
        enable_unit_selection=True,
        enable_formations=False,
        enable_fog_of_war=False,
        enable_minimap=True,
        enable_resources=True,
        enable_resource_gathering=True,
        enable_buildings=True,
        enable_unit_commands=True,
        enable_group_commands=False
    )


if __name__ == "__main__":
    engine = UnityRTSEngine()
    
    print("\n" + "="*60)
    print("Unity RTS Intelligence - Module #163")
    print("="*60)
    
    print("\nAvailable Systems:")
    for i, system in enumerate(engine.list_available_systems(), 1):
        print(f"  {i}. {system}")
    
    print("\n" + "="*60)
    print("\nPreset Configurations:")
    print("  - create_basic_rts(): Core RTS features")
    print("  - create_full_rts(): All systems enabled")
    print("  - create_combat_rts(): Combat-focused (no economy)")
    print("  - create_economy_rts(): Economy-focused")
    print("\n" + "="*60)
