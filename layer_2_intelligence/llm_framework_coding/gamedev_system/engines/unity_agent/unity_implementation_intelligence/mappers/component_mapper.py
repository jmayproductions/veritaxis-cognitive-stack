"""
Component Mapper

Maps game design concepts to Unity component architectures.
Determines when to use MonoBehaviour vs ScriptableObject vs ECS.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class ComponentPattern(Enum):
    """Unity component architecture patterns"""
    MONOBEHAVIOUR = "MonoBehaviour"
    SCRIPTABLE_OBJECT = "ScriptableObject"
    PURE_ECS = "Pure ECS"
    HYBRID_ECS = "Hybrid ECS"
    SINGLETON = "Singleton Manager"
    SERVICE_LOCATOR = "Service Locator"
    EVENT_SYSTEM = "Event System"


@dataclass
class ComponentMapping:
    """Maps a game mechanic to Unity components"""
    mechanic_name: str
    pattern: ComponentPattern
    components: List[str]
    dependencies: List[str]
    description: str


class ComponentMapper:
    """Maps game design patterns to Unity component architectures"""
    
    def __init__(self):
        self.mappings = {}
        
    def map_player_mechanics(self, mechanics: List[str]) -> List[ComponentMapping]:
        """Map player mechanics to Unity components"""
        
        mappings = []
        
        # Always need basic player components
        mappings.append(ComponentMapping(
            mechanic_name="Player Core",
            pattern=ComponentPattern.MONOBEHAVIOUR,
            components=["PlayerController", "Rigidbody2D", "Animator", "SpriteRenderer"],
            dependencies=["Unity.InputSystem"],
            description="Core player GameObject with movement and animation"
        ))
        
        # Combat system
        if any(m in str(mechanics).lower() for m in ["combat", "attack", "damage"]):
            mappings.append(ComponentMapping(
                mechanic_name="Combat System",
                pattern=ComponentPattern.MONOBEHAVIOUR,
                components=["HealthSystem", "IDamageable interface"],
                dependencies=["UnityEngine.Events"],
                description="Health management and damage handling"
            ))
            
            # Weapon data as ScriptableObject
            mappings.append(ComponentMapping(
                mechanic_name="Weapon Data",
                pattern=ComponentPattern.SCRIPTABLE_OBJECT,
                components=["WeaponData"],
                dependencies=[],
                description="Weapon stats stored as data assets"
            ))
        
        # Inventory system
        if "inventory" in str(mechanics).lower():
            mappings.append(ComponentMapping(
                mechanic_name="Inventory System",
                pattern=ComponentPattern.SINGLETON,
                components=["InventoryManager"],
                dependencies=[],
                description="Singleton manager for player inventory"
            ))
            
            mappings.append(ComponentMapping(
                mechanic_name="Item Data",
                pattern=ComponentPattern.SCRIPTABLE_OBJECT,
                components=["ItemData"],
                dependencies=[],
                description="Item definitions as data assets"
            ))
        
        # Abilities/Skills
        if any(m in str(mechanics).lower() for m in ["ability", "skill", "power"]):
            mappings.append(ComponentMapping(
                mechanic_name="Ability System",
                pattern=ComponentPattern.SCRIPTABLE_OBJECT,
                components=["AbilityData", "AbilityController"],
                dependencies=["System.Collections"],
                description="Data-driven ability system with cooldowns"
            ))
        
        return mappings
    
    def map_enemy_mechanics(self, behavior_type: str) -> List[ComponentMapping]:
        """Map enemy AI to Unity components"""
        
        mappings = []
        
        # Basic AI
        mappings.append(ComponentMapping(
            mechanic_name="Enemy AI",
            pattern=ComponentPattern.MONOBEHAVIOUR,
            components=["EnemyAI", "NavMeshAgent", "Animator"],
            dependencies=["UnityEngine.AI"],
            description=f"Enemy with {behavior_type} behavior"
        ))
        
        # Health system
        mappings.append(ComponentMapping(
            mechanic_name="Enemy Health",
            pattern=ComponentPattern.MONOBEHAVIOUR,
            components=["HealthSystem"],
            dependencies=["UnityEngine.Events"],
            description="Enemy health and damage handling"
        ))
        
        # Enemy stats as data
        mappings.append(ComponentMapping(
            mechanic_name="Enemy Stats",
            pattern=ComponentPattern.SCRIPTABLE_OBJECT,
            components=["EnemyData"],
            dependencies=[],
            description="Enemy stats (health, damage, speed) as data"
        ))
        
        return mappings
    
    def map_procedural_generation(self, gen_type: str) -> List[ComponentMapping]:
        """Map procedural generation to Unity components"""
        
        mappings = []
        
        if gen_type in ["dungeon", "level", "map"]:
            # Generator as manager
            mappings.append(ComponentMapping(
                mechanic_name="Procedural Generator",
                pattern=ComponentPattern.SINGLETON,
                components=["DungeonGenerator"],
                dependencies=[],
                description="Generates levels at runtime"
            ))
            
            # Generation config as data
            mappings.append(ComponentMapping(
                mechanic_name="Generation Config",
                pattern=ComponentPattern.SCRIPTABLE_OBJECT,
                components=["GenerationSettings"],
                dependencies=[],
                description="Configurable generation parameters"
            ))
            
            # Room/Tile prefabs
            mappings.append(ComponentMapping(
                mechanic_name="Room Templates",
                pattern=ComponentPattern.MONOBEHAVIOUR,
                components=["RoomTemplate"],
                dependencies=[],
                description="Prefab rooms for procedural assembly"
            ))
        
        return mappings
    
    def map_ui_system(self, ui_type: str) -> List[ComponentMapping]:
        """Map UI systems to Unity components"""
        
        mappings = []
        
        # UI Manager
        mappings.append(ComponentMapping(
            mechanic_name="UI Manager",
            pattern=ComponentPattern.SINGLETON,
            components=["UIManager", "Canvas", "CanvasScaler"],
            dependencies=["UnityEngine.UI", "TMPro"],
            description="Manages UI screens and transitions"
        ))
        
        # Health bar
        if ui_type in ["hud", "gameplay"]:
            mappings.append(ComponentMapping(
                mechanic_name="Health Bar",
                pattern=ComponentPattern.MONOBEHAVIOUR,
                components=["HealthBar", "Slider"],
                dependencies=["UnityEngine.UI"],
                description="Visual health display"
            ))
        
        # Menu system
        if ui_type in ["menu", "navigation"]:
            mappings.append(ComponentMapping(
                mechanic_name="Menu System",
                pattern=ComponentPattern.MONOBEHAVIOUR,
                components=["MenuController", "Button"],
                dependencies=["UnityEngine.UI", "UnityEngine.SceneManagement"],
                description="Scene-based menu navigation"
            ))
        
        return mappings
    
    def map_save_system(self) -> List[ComponentMapping]:
        """Map save/load system to Unity components"""
        
        return [
            ComponentMapping(
                mechanic_name="Save Manager",
                pattern=ComponentPattern.SINGLETON,
                components=["SaveManager"],
                dependencies=["System.IO", "System.Runtime.Serialization"],
                description="Handles save/load operations with JSON"
            ),
            ComponentMapping(
                mechanic_name="Save Data",
                pattern=ComponentPattern.SCRIPTABLE_OBJECT,
                components=["SaveData"],
                dependencies=[],
                description="Serializable save data structure"
            )
        ]
    
    def map_audio_system(self) -> List[ComponentMapping]:
        """Map audio system to Unity components"""
        
        return [
            ComponentMapping(
                mechanic_name="Audio Manager",
                pattern=ComponentPattern.SINGLETON,
                components=["AudioManager", "AudioSource"],
                dependencies=["UnityEngine.Audio"],
                description="Global audio playback and mixing"
            ),
            ComponentMapping(
                mechanic_name="Audio Clips",
                pattern=ComponentPattern.SCRIPTABLE_OBJECT,
                components=["AudioClipData"],
                dependencies=[],
                description="Audio clip library with categories"
            )
        ]
    
    def recommend_architecture(
        self,
        game_genre: str,
        scope: str = "medium"
    ) -> Dict[str, Any]:
        """Recommend overall architecture based on game type"""
        
        recommendations = {
            "genre": game_genre,
            "scope": scope,
            "core_pattern": None,
            "state_management": None,
            "data_architecture": None,
            "recommended_patterns": [],
            "avoid_patterns": []
        }
        
        # Determine core pattern
        if scope == "small":
            recommendations["core_pattern"] = "Simple MonoBehaviour"
            recommendations["state_management"] = "Component-based state"
            recommendations["data_architecture"] = "Inspector-configured"
        elif scope == "medium":
            recommendations["core_pattern"] = "MonoBehaviour + ScriptableObjects"
            recommendations["state_management"] = "Manager singletons"
            recommendations["data_architecture"] = "ScriptableObject data assets"
            recommendations["recommended_patterns"] = [
                "Singleton managers for global systems",
                "ScriptableObjects for data",
                "Event system for decoupling",
                "Object pooling for performance"
            ]
        else:  # large
            recommendations["core_pattern"] = "Hybrid ECS + MonoBehaviour"
            recommendations["state_management"] = "Service locator + dependency injection"
            recommendations["data_architecture"] = "ECS + ScriptableObjects"
            recommendations["recommended_patterns"] = [
                "ECS for performance-critical systems",
                "Addressables for asset management",
                "Command pattern for undo/redo",
                "State machines for complex AI"
            ]
            recommendations["avoid_patterns"] = [
                "Avoid Update() in hundreds of objects",
                "Avoid FindObjectOfType() in loops",
                "Avoid string-based references"
            ]
        
        # Genre-specific
        if game_genre.lower() in ["platformer", "action"]:
            recommendations["recommended_patterns"].append("Physics-based movement")
            recommendations["recommended_patterns"].append("Particle system for juice")
        elif game_genre.lower() in ["rpg", "strategy"]:
            recommendations["recommended_patterns"].append("Turn-based state machine")
            recommendations["recommended_patterns"].append("Inventory system with ScriptableObjects")
        elif game_genre.lower() in ["roguelike", "roguelite"]:
            recommendations["recommended_patterns"].append("Procedural generation at runtime")
            recommendations["recommended_patterns"].append("Run-based save system")
        
        return recommendations
    
    def generate_dependency_graph(
        self,
        mappings: List[ComponentMapping]
    ) -> Dict[str, List[str]]:
        """Generate component dependency graph"""
        
        graph = {}
        
        for mapping in mappings:
            component = mapping.components[0] if mapping.components else mapping.mechanic_name
            graph[component] = mapping.dependencies
        
        return graph
    
    def estimate_complexity(self, mappings: List[ComponentMapping]) -> Dict[str, Any]:
        """Estimate implementation complexity"""
        
        total_components = sum(len(m.components) for m in mappings)
        total_dependencies = len(set(dep for m in mappings for dep in m.dependencies))
        
        # Complexity scoring
        complexity_score = (
            total_components * 1.0 +
            total_dependencies * 0.5 +
            len([m for m in mappings if m.pattern == ComponentPattern.PURE_ECS]) * 2.0
        )
        
        if complexity_score < 10:
            complexity = "Low"
            estimate_hours = 8
        elif complexity_score < 25:
            complexity = "Medium"
            estimate_hours = 24
        else:
            complexity = "High"
            estimate_hours = 48
        
        return {
            "complexity": complexity,
            "score": complexity_score,
            "estimated_hours": estimate_hours,
            "total_components": total_components,
            "unique_dependencies": total_dependencies,
            "patterns_used": len(set(m.pattern for m in mappings))
        }
