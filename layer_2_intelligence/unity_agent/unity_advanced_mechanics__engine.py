"""
Unity Advanced Mechanics Library Engine

Main orchestrator for adding advanced game mechanics to Unity projects.
Integrates with unity_implementation_intelligence (Module #158).
"""

import os
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
from enum import Enum
from pathlib import Path

from .generators.physics_generator import AdvancedPhysicsGenerator, PhysicsType
from .generators.ai_generator import AIBehaviorGenerator, AISystemType
from .generators.animation_generator import AnimationProceduralGenerator, AnimationSystemType
from .systems.persistence_ui_systems import PersistenceUIGenerator, SystemType


@dataclass
class MechanicsConfig:
    """Configuration for advanced mechanics"""
    project_name: str
    
    # Physics systems
    enable_rope_physics: bool = False
    enable_destructible: bool = False
    enable_ragdoll: bool = False
    enable_vehicle: bool = False
    
    # AI systems
    enable_fsm: bool = False
    enable_behavior_tree: bool = False
    enable_pathfinding: bool = False
    enable_flocking: bool = False
    
    # Animation/Procedural
    enable_ik: bool = False
    enable_foot_ik: bool = False
    enable_look_at: bool = False
    enable_procedural_terrain: bool = False
    enable_dungeon_generator: bool = False
    
    # Persistence/UI
    enable_save_system: bool = True
    enable_inventory: bool = False
    enable_dialogue: bool = False
    enable_quest: bool = False


@dataclass
class MechanicsResult:
    """Result from mechanics generation"""
    success: bool
    project_path: str
    scripts_generated: List[str]
    systems_enabled: List[str]
    errors: List[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


class UnityAdvancedMechanicsEngine:
    """
    Main engine for Unity advanced mechanics generation.
    
    Capabilities:
    1. Add advanced mechanics to existing Unity project (from Module #158)
    2. Physics systems (rope, destruction, ragdoll, vehicles)
    3. AI systems (FSM, behavior trees, pathfinding, flocking)
    4. Animation/Procedural (IK, terrain, dungeons)
    5. Persistence/UI (save/load, inventory, dialogue, quests)
    """
    
    def __init__(self):
        self.physics_gen = AdvancedPhysicsGenerator()
        self.ai_gen = AIBehaviorGenerator()
        self.anim_gen = AnimationProceduralGenerator()
        self.system_gen = PersistenceUIGenerator()
        self.generated_scripts = []
    
    def add_mechanics_to_project(
        self,
        base_project_path: str,
        config: MechanicsConfig
    ) -> MechanicsResult:
        """
        Add advanced mechanics to existing Unity project.
        
        Args:
            base_project_path: Path to existing Unity project
            config: Mechanics configuration
        
        Returns:
            MechanicsResult with generated files
        """
        
        print(f"Adding advanced mechanics to: {base_project_path}")
        
        errors = []
        systems_enabled = []
        self.generated_scripts = []
        
        # Validate project
        if not os.path.exists(base_project_path):
            errors.append(f"Project path does not exist: {base_project_path}")
            return MechanicsResult(
                success=False,
                project_path=base_project_path,
                scripts_generated=[],
                systems_enabled=[],
                errors=errors
            )
        
        # Create scripts directories
        scripts_dir = os.path.join(base_project_path, "Assets", "Scripts")
        physics_dir = os.path.join(scripts_dir, "Physics")
        ai_dir = os.path.join(scripts_dir, "AI")
        anim_dir = os.path.join(scripts_dir, "Animation")
        proc_dir = os.path.join(scripts_dir, "Procedural")
        systems_dir = os.path.join(scripts_dir, "Systems")
        
        for directory in [physics_dir, ai_dir, anim_dir, proc_dir, systems_dir]:
            os.makedirs(directory, exist_ok=True)
        
        try:
            # Generate physics systems
            if config.enable_rope_physics:
                print("Generating rope physics...")
                rope = self.physics_gen.generate_rope_physics(config.project_name)
                self.generated_scripts.append((rope, physics_dir))
                systems_enabled.append("Rope Physics")
            
            if config.enable_destructible:
                print("Generating destructible objects...")
                dest = self.physics_gen.generate_destructible_object(config.project_name)
                self.generated_scripts.append((dest, physics_dir))
                systems_enabled.append("Destructible Objects")
            
            if config.enable_ragdoll:
                print("Generating ragdoll system...")
                ragdoll = self.physics_gen.generate_ragdoll_system(config.project_name)
                self.generated_scripts.append((ragdoll, physics_dir))
                systems_enabled.append("Ragdoll System")
            
            if config.enable_vehicle:
                print("Generating vehicle physics...")
                vehicle = self.physics_gen.generate_vehicle_physics(config.project_name)
                self.generated_scripts.append((vehicle, physics_dir))
                systems_enabled.append("Vehicle Physics")
            
            # Generate AI systems
            if config.enable_fsm:
                print("Generating FSM system...")
                fsm = self.ai_gen.generate_fsm_system(config.project_name)
                self.generated_scripts.append((fsm, ai_dir))
                systems_enabled.append("Finite State Machine")
            
            if config.enable_behavior_tree:
                print("Generating behavior tree...")
                bt = self.ai_gen.generate_behavior_tree(config.project_name)
                self.generated_scripts.append((bt, ai_dir))
                systems_enabled.append("Behavior Tree")
            
            if config.enable_pathfinding:
                print("Generating pathfinding system...")
                pathfind = self.ai_gen.generate_pathfinding_system(config.project_name)
                self.generated_scripts.append((pathfind, ai_dir))
                systems_enabled.append("A* Pathfinding")
            
            if config.enable_flocking:
                print("Generating flocking system...")
                flock = self.ai_gen.generate_flocking_system(config.project_name)
                self.generated_scripts.append((flock, ai_dir))
                systems_enabled.append("Flocking/Boids")
            
            # Generate animation/procedural systems
            if config.enable_ik:
                print("Generating IK system...")
                ik = self.anim_gen.generate_ik_system(config.project_name)
                self.generated_scripts.append((ik, anim_dir))
                systems_enabled.append("IK System")
            
            if config.enable_foot_ik:
                print("Generating foot IK...")
                foot_ik = self.anim_gen.generate_foot_ik(config.project_name)
                self.generated_scripts.append((foot_ik, anim_dir))
                systems_enabled.append("Foot IK")
            
            if config.enable_look_at:
                print("Generating look-at system...")
                look_at = self.anim_gen.generate_look_at_system(config.project_name)
                self.generated_scripts.append((look_at, anim_dir))
                systems_enabled.append("Look-At System")
            
            if config.enable_procedural_terrain:
                print("Generating procedural terrain...")
                terrain = self.anim_gen.generate_procedural_terrain(config.project_name)
                self.generated_scripts.append((terrain, proc_dir))
                systems_enabled.append("Procedural Terrain")
            
            if config.enable_dungeon_generator:
                print("Generating dungeon generator...")
                dungeon = self.anim_gen.generate_dungeon_generator(config.project_name)
                self.generated_scripts.append((dungeon, proc_dir))
                systems_enabled.append("Dungeon Generator")
            
            # Generate persistence/UI systems
            if config.enable_save_system:
                print("Generating save system...")
                save = self.system_gen.generate_save_system(config.project_name)
                self.generated_scripts.append((save, systems_dir))
                systems_enabled.append("Save/Load System")
            
            if config.enable_inventory:
                print("Generating inventory system...")
                inv = self.system_gen.generate_inventory_system(config.project_name)
                self.generated_scripts.append((inv, systems_dir))
                systems_enabled.append("Inventory System")
            
            if config.enable_dialogue:
                print("Generating dialogue system...")
                dialogue = self.system_gen.generate_dialogue_system(config.project_name)
                self.generated_scripts.append((dialogue, systems_dir))
                systems_enabled.append("Dialogue System")
            
            if config.enable_quest:
                print("Generating quest system...")
                quest = self.system_gen.generate_quest_system(config.project_name)
                self.generated_scripts.append((quest, systems_dir))
                systems_enabled.append("Quest System")
            
            # Write all scripts to disk
            print(f"Writing {len(self.generated_scripts)} scripts...")
            scripts_written = self._write_scripts()
            
            # Generate README
            self._generate_mechanics_readme(base_project_path, config, systems_enabled)
            
            print(f"✅ Advanced mechanics integration complete!")
            print(f"   Scripts: {len(scripts_written)}")
            print(f"   Systems: {', '.join(systems_enabled)}")
            
            return MechanicsResult(
                success=True,
                project_path=base_project_path,
                scripts_generated=scripts_written,
                systems_enabled=systems_enabled,
                errors=None
            )
        
        except Exception as e:
            errors.append(f"Mechanics generation failed: {str(e)}")
            return MechanicsResult(
                success=False,
                project_path=base_project_path,
                scripts_generated=[],
                systems_enabled=systems_enabled,
                errors=errors
            )
    
    def _write_scripts(self) -> List[str]:
        """Write generated scripts to disk"""
        
        written = []
        
        for script, output_dir in self.generated_scripts:
            # Create file content with proper using statements
            using_statements = '\n'.join([f"using {dep};" for dep in script.dependencies])
            
            content = f"""{using_statements}

namespace {script.namespace}
{{
{script.code}
}}
"""
            
            # Write file
            file_path = os.path.join(output_dir, script.filename)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            written.append(file_path)
            print(f"  ✓ {script.filename}")
        
        return written
    
    def _generate_mechanics_readme(
        self,
        project_path: str,
        config: MechanicsConfig,
        systems: List[str]
    ):
        """Generate README for mechanics integration"""
        
        readme = f"""# {config.project_name} - Advanced Mechanics

Generated by Unity Advanced Mechanics Library (Module #162)

## Systems Integrated

{chr(10).join([f'- {system}' for system in systems])}

## Usage Guide

### Physics Systems

**Rope Physics**: Realistic cable simulation using Verlet integration
```csharp
// Attach to GameObject with LineRenderer
var rope = gameObject.AddComponent<RopePhysics>();
rope.segments = 20;
rope.startAnchor = anchorA;
rope.endAnchor = anchorB;
```

**Destructible Objects**: Fracture and destruction with procedural debris
```csharp
var destructible = gameObject.AddComponent<DestructibleObject>();
destructible.destructionThreshold = 100f;
destructible.ApplyDamage(50f);
```

**Ragdoll System**: Animation-blended ragdoll physics
```csharp
var ragdoll = character.AddComponent<RagdollSystem>();
ragdoll.EnableRagdoll(force, hitPosition);
ragdoll.BlendToAnimation();  // Recover from ragdoll
```

**Vehicle Physics**: Arcade-style vehicle with downforce
```csharp
var vehicle = car.AddComponent<VehiclePhysics>();
vehicle.maxMotorTorque = 1500f;
float speed = vehicle.GetSpeedKPH();
```

### AI Systems

**Finite State Machine**: Enemy AI with states
```csharp
var fsm = enemy.AddComponent<StateMachine>();
fsm.AddState("Idle", new EnemyIdleState(transform, fsm));
fsm.AddState("Chase", new EnemyChaseState(transform, fsm));
fsm.ChangeState("Idle");
```

**Behavior Tree**: Hierarchical AI decisions
```csharp
var bt = enemy.AddComponent<BehaviorTree>();
bt.SetRootNode(BehaviorTree.CreateEnemyAI(enemy.transform, player.transform));
```

**A* Pathfinding**: Grid-based navigation
```csharp
var pathfinding = GetComponent<Pathfinding>();
List<Vector3> path = pathfinding.FindPath(startPos, targetPos);
```

**Flocking/Boids**: Group behavior simulation
```csharp
var manager = new GameObject("FlockManager").AddComponent<FlockingManager>();
manager.agentCount = 50;
```

### Animation/Procedural Systems

**IK System**: Full-body inverse kinematics
```csharp
var ik = character.AddComponent<IKSystem>();
ik.SetHandTarget(isLeft: true, handTarget);
ik.SetLookAtTarget(lookTarget);
```

**Foot IK**: Terrain-adaptive foot placement
```csharp
var footIK = character.AddComponent<FootIK>();
// Automatically adapts feet to terrain
```

**Procedural Terrain**: Perlin noise terrain generation
```csharp
var terrain = new GameObject("Terrain").AddComponent<ProceduralTerrain>();
terrain.width = 256;
terrain.heightMultiplier = 10f;
terrain.GenerateTerrain();
```

**Dungeon Generator**: Procedural dungeon rooms & corridors
```csharp
var dungeon = new GameObject("Dungeon").AddComponent<DungeonGenerator>();
dungeon.roomCount = 10;
dungeon.GenerateDungeon();
```

### Persistence/UI Systems

**Save System**: JSON-based save/load with auto-save
```csharp
SaveSystem.Instance.Save();
SaveSystem.Instance.Load();
SaveSystem.Instance.SetPlayerData(pos, rot, health, level);
```

**Inventory System**: Item management with stacking
```csharp
InventorySystem.Instance.AddItem("health_potion", 5);
InventorySystem.Instance.UseItem(slotIndex);
bool hasItem = InventorySystem.Instance.HasItem("sword");
```

**Dialogue System**: Branching conversations
```csharp
DialogueSystem.Instance.StartDialogue(dialogueAsset);
```

**Quest System**: Objective tracking with rewards
```csharp
QuestSystem.Instance.StartQuest(questAsset);
QuestSystem.Instance.IncrementObjective(quest, objectiveIndex);
```

## Integration Tips

1. **Combine Systems**: Mix and match mechanics as needed
2. **Performance**: Use object pooling for destructibles and projectiles
3. **Save Integration**: SaveSystem can store data from all other systems
4. **Event-Driven**: Most systems have UnityEvents for integration

## Next Steps

1. Attach components to GameObjects in your scenes
2. Configure parameters in Inspector
3. Integrate with existing gameplay code
4. Test and tune for your game's feel

---

Generated: {config.project_name}
Module: #162 Unity Advanced Mechanics Library
Systems: {len(systems)}
"""
        
        readme_path = os.path.join(project_path, "MECHANICS_README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme)


# Preset configurations

def create_action_game_mechanics(project_name: str) -> MechanicsConfig:
    """Preset for action games"""
    return MechanicsConfig(
        project_name=project_name,
        enable_ragdoll=True,
        enable_destructible=True,
        enable_fsm=True,
        enable_pathfinding=True,
        enable_ik=True,
        enable_save_system=True,
        enable_inventory=True
    )

def create_rpg_mechanics(project_name: str) -> MechanicsConfig:
    """Preset for RPG games"""
    return MechanicsConfig(
        project_name=project_name,
        enable_behavior_tree=True,
        enable_pathfinding=True,
        enable_ik=True,
        enable_foot_ik=True,
        enable_save_system=True,
        enable_inventory=True,
        enable_dialogue=True,
        enable_quest=True
    )

def create_procedural_game_mechanics(project_name: str) -> MechanicsConfig:
    """Preset for procedural/roguelike games"""
    return MechanicsConfig(
        project_name=project_name,
        enable_procedural_terrain=True,
        enable_dungeon_generator=True,
        enable_destructible=True,
        enable_fsm=True,
        enable_save_system=True,
        enable_inventory=True
    )

def create_racing_game_mechanics(project_name: str) -> MechanicsConfig:
    """Preset for racing games"""
    return MechanicsConfig(
        project_name=project_name,
        enable_vehicle=True,
        enable_ragdoll=True,
        enable_save_system=True
    )
