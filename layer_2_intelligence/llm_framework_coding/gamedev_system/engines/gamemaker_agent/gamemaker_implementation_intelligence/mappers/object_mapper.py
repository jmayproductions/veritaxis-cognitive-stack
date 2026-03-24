"""
Object Mapper for GameMaker

Maps game mechanics to GameMaker objects and event patterns.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum


class ObjectPattern(Enum):
    """GameMaker object patterns"""
    INSTANCE_OBJECT = "instance_object"  # Regular game object (player, enemy)
    CONTROLLER = "controller"  # Global controller (singleton-like)
    DATA_OBJECT = "data_object"  # Object used only for data storage
    PARENT_OBJECT = "parent_object"  # Parent for inheritance
    COLLISION_OBJECT = "collision_object"  # Static collision object


@dataclass
class ObjectMapping:
    """Maps a game mechanic to GameMaker objects"""
    mechanic_name: str
    pattern: ObjectPattern
    objects: List[str]  # Object names (e.g., "obj_player", "obj_enemy")
    events: List[str]  # Required events (e.g., "Create", "Step", "Draw")
    scripts: List[str]  # Utility scripts needed
    description: str


class ObjectMapper:
    """Maps game mechanics to GameMaker object architecture"""
    
    def map_player_mechanics(self, mechanics: List[str]) -> List[ObjectMapping]:
        """
        Map player mechanics to GameMaker objects
        
        Args:
            mechanics: List of mechanics (e.g., ["movement", "jump", "combat"])
            
        Returns:
            List of ObjectMapping for player systems
        """
        mappings = []
        
        # Core player object
        player_events = ["Create", "Step", "Draw"]
        player_scripts = []
        
        if "jump" in mechanics:
            player_scripts.append("scr_player_jump")
        if "dash" in mechanics or "dash_mechanic" in mechanics:
            player_scripts.append("scr_player_dash")
        if "combat" in mechanics or "attack" in mechanics:
            player_events.append("Collision")
            player_scripts.append("scr_player_attack")
        
        mappings.append(ObjectMapping(
            mechanic_name="Player Core",
            pattern=ObjectPattern.INSTANCE_OBJECT,
            objects=["obj_player"],
            events=player_events,
            scripts=player_scripts,
            description="Main player character with movement and interaction"
        ))
        
        # Combat system
        if "combat" in mechanics or "attack" in mechanics:
            mappings.append(ObjectMapping(
                mechanic_name="Combat System",
                pattern=ObjectPattern.INSTANCE_OBJECT,
                objects=["obj_player", "obj_enemy"],
                events=["Create", "Step", "Collision"],
                scripts=["scr_damage_system", "scr_knockback"],
                description="Health and damage handling for player and enemies"
            ))
        
        # Inventory system
        if "inventory" in mechanics:
            mappings.append(ObjectMapping(
                mechanic_name="Inventory System",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_inventory_manager"],
                events=["Create", "Step", "Draw"],
                scripts=["scr_add_item", "scr_remove_item", "scr_use_item"],
                description="Global inventory management with item data structures"
            ))
        
        # Ability system
        if "ability" in mechanics or "skill" in mechanics:
            mappings.append(ObjectMapping(
                mechanic_name="Ability System",
                pattern=ObjectPattern.INSTANCE_OBJECT,
                objects=["obj_ability_base", "obj_ability_fireball", "obj_ability_dash"],
                events=["Create", "Step", "Draw", "Collision"],
                scripts=["scr_cast_ability", "scr_ability_cooldown"],
                description="Ability casting with parent/child object hierarchy"
            ))
        
        return mappings
    
    def map_enemy_mechanics(self, behavior_type: str = "patrol") -> List[ObjectMapping]:
        """
        Map enemy mechanics to GameMaker objects
        
        Args:
            behavior_type: Enemy AI type ("patrol", "chase", "stationary", "flying")
            
        Returns:
            List of ObjectMapping for enemy systems
        """
        mappings = []
        
        # Base enemy
        enemy_events = ["Create", "Step", "Draw", "Collision"]
        enemy_scripts = ["scr_enemy_ai", "scr_enemy_death"]
        
        if behavior_type == "patrol":
            enemy_scripts.append("scr_patrol_behavior")
        elif behavior_type == "chase":
            enemy_scripts.append("scr_chase_behavior")
        elif behavior_type == "flying":
            enemy_scripts.append("scr_flying_behavior")
        
        mappings.append(ObjectMapping(
            mechanic_name="Enemy AI",
            pattern=ObjectPattern.INSTANCE_OBJECT,
            objects=["obj_enemy_base", "obj_enemy_patrol", "obj_enemy_flying"],
            events=enemy_events,
            scripts=enemy_scripts,
            description=f"Enemy with {behavior_type} AI behavior"
        ))
        
        # Enemy spawner
        mappings.append(ObjectMapping(
            mechanic_name="Enemy Spawner",
            pattern=ObjectPattern.CONTROLLER,
            objects=["obj_spawner"],
            events=["Create", "Alarm"],
            scripts=["scr_spawn_enemy"],
            description="Spawns enemies at intervals or triggers"
        ))
        
        return mappings
    
    def map_procedural_generation(self, gen_type: str = "dungeon") -> List[ObjectMapping]:
        """
        Map procedural generation to GameMaker objects
        
        Args:
            gen_type: Generation type ("dungeon", "platformer", "terrain")
            
        Returns:
            List of ObjectMapping for procedural generation
        """
        mappings = []
        
        if gen_type == "dungeon":
            mappings.append(ObjectMapping(
                mechanic_name="Dungeon Generator",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_dungeon_generator"],
                events=["Create"],
                scripts=["scr_generate_dungeon", "scr_place_room", "scr_connect_rooms"],
                description="Generates dungeon layout with rooms and corridors"
            ))
        
        elif gen_type == "platformer":
            mappings.append(ObjectMapping(
                mechanic_name="Platform Generator",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_level_generator"],
                events=["Create"],
                scripts=["scr_generate_platforms", "scr_place_collectibles"],
                description="Generates platformer level with platforms and obstacles"
            ))
        
        else:  # terrain
            mappings.append(ObjectMapping(
                mechanic_name="Terrain Generator",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_terrain_generator"],
                events=["Create"],
                scripts=["scr_perlin_noise", "scr_generate_terrain"],
                description="Generates natural-looking terrain"
            ))
        
        return mappings
    
    def map_ui_system(self, ui_type: str = "hud") -> List[ObjectMapping]:
        """
        Map UI systems to GameMaker objects
        
        Args:
            ui_type: UI type ("hud", "menu", "dialogue")
            
        Returns:
            List of ObjectMapping for UI
        """
        mappings = []
        
        if ui_type == "hud" or ui_type == "all":
            mappings.append(ObjectMapping(
                mechanic_name="HUD System",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_hud"],
                events=["Create", "Draw"],
                scripts=["scr_draw_health_bar", "scr_draw_score"],
                description="Heads-up display showing health, score, etc."
            ))
        
        if ui_type == "menu" or ui_type == "all":
            mappings.append(ObjectMapping(
                mechanic_name="Menu System",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_menu"],
                events=["Create", "Step", "Draw"],
                scripts=["scr_menu_navigation", "scr_button_click"],
                description="Main menu with options and navigation"
            ))
        
        if ui_type == "dialogue" or ui_type == "all":
            mappings.append(ObjectMapping(
                mechanic_name="Dialogue System",
                pattern=ObjectPattern.CONTROLLER,
                objects=["obj_dialogue_box"],
                events=["Create", "Step", "Draw"],
                scripts=["scr_show_dialogue", "scr_typewriter_effect"],
                description="Dialogue box with text display"
            ))
        
        return mappings
    
    def map_save_system(self) -> ObjectMapping:
        """Map save/load system to GameMaker objects"""
        return ObjectMapping(
            mechanic_name="Save System",
            pattern=ObjectPattern.CONTROLLER,
            objects=["obj_save_manager"],
            events=["Create"],
            scripts=["scr_save_game", "scr_load_game", "scr_ini_save", "scr_json_save"],
            description="Save and load game data using INI or JSON"
        )
    
    def map_audio_system(self) -> ObjectMapping:
        """Map audio management to GameMaker objects"""
        return ObjectMapping(
            mechanic_name="Audio System",
            pattern=ObjectPattern.CONTROLLER,
            objects=["obj_audio_manager"],
            events=["Create"],
            scripts=["scr_play_sound", "scr_play_music", "scr_set_volume"],
            description="Manage music and sound effects with volume control"
        )
    
    def recommend_architecture(self, game_genre: str, scope: str) -> Dict:
        """
        Recommend GameMaker architecture based on game requirements
        
        Args:
            game_genre: Game genre ("platformer", "rpg", "shooter", etc.)
            scope: Project scope ("small", "medium", "large")
            
        Returns:
            Dictionary with architecture recommendations
        """
        
        if scope == "small":
            return {
                "core_pattern": "Simple instance objects",
                "state_management": "Instance variables",
                "data_architecture": "Arrays and structs",
                "recommended_patterns": [
                    "Keep logic in object Step events",
                    "Use instance variables for state",
                    "Minimal controller objects",
                    "Direct collision detection"
                ],
                "complexity": "Low",
                "estimated_objects": "3-10"
            }
        
        elif scope == "medium":
            return {
                "core_pattern": "Instance objects + Controllers",
                "state_management": "Global variables and controllers",
                "data_architecture": "DS maps and structs",
                "recommended_patterns": [
                    "Use controller objects for game management",
                    "Parent objects for shared behavior",
                    "DS structures for complex data",
                    "Separate scripts for utilities",
                    "Object pooling for projectiles"
                ],
                "complexity": "Medium",
                "estimated_objects": "10-30",
                "genre_specific": self._get_genre_recommendations(game_genre)
            }
        
        else:  # large
            return {
                "core_pattern": "Object hierarchy with controllers",
                "state_management": "Global state machine + controllers",
                "data_architecture": "DS maps, grids, and JSON",
                "recommended_patterns": [
                    "Deep object inheritance hierarchy",
                    "Multiple controller objects",
                    "Data structures for everything",
                    "Separate scripts library",
                    "Room-based scene management",
                    "Asset streaming for large games"
                ],
                "complexity": "High",
                "estimated_objects": "30+",
                "avoid_patterns": [
                    "Too many instances (>500 active)",
                    "Checking every instance every frame",
                    "Unoptimized collision checks"
                ],
                "genre_specific": self._get_genre_recommendations(game_genre)
            }
    
    def _get_genre_recommendations(self, genre: str) -> Dict[str, str]:
        """Get genre-specific recommendations"""
        
        genre_tips = {
            "platformer": {
                "physics": "Precise pixel collision",
                "camera": "Follow player with smoothing",
                "optimization": "Deactivate off-screen instances",
                "special": "Use tilemap for level geometry"
            },
            "rpg": {
                "physics": "Grid-based or free movement",
                "camera": "Top-down or isometric view",
                "optimization": "Load areas dynamically",
                "special": "Dialogue system and inventory crucial"
            },
            "shooter": {
                "physics": "Fast collision detection",
                "camera": "Fixed or parallax scrolling",
                "optimization": "Object pooling for bullets",
                "special": "Enemy spawning system important"
            },
            "roguelike": {
                "physics": "Turn-based or real-time",
                "camera": "Dungeon view with fog of war",
                "optimization": "Procedural generation on Create",
                "special": "Seed-based generation for consistency"
            },
            "puzzle": {
                "physics": "Grid-based logic",
                "camera": "Static or level view",
                "optimization": "Minimal objects",
                "special": "Undo system with DS stacks"
            }
        }
        
        return genre_tips.get(genre, {
            "physics": "Genre-appropriate collision",
            "camera": "Follow main action",
            "optimization": "Profile and optimize hotspots",
            "special": "Design patterns for genre"
        })
    
    def estimate_complexity(self, mappings: List[ObjectMapping]) -> Dict:
        """
        Estimate project complexity based on object mappings
        
        Args:
            mappings: List of ObjectMapping
            
        Returns:
            Dictionary with complexity metrics
        """
        
        total_objects = sum(len(m.objects) for m in mappings)
        total_events = sum(len(m.events) for m in mappings)
        total_scripts = sum(len(m.scripts) for m in mappings)
        
        # Calculate complexity score
        score = (total_objects * 1.5) + (total_events * 1.0) + (total_scripts * 0.5)
        
        # Determine complexity level
        if score < 20:
            complexity = "Low"
            estimated_hours = 8
        elif score < 50:
            complexity = "Medium"
            estimated_hours = 24
        else:
            complexity = "High"
            estimated_hours = 48
        
        patterns_used = len(set(m.pattern for m in mappings))
        
        return {
            "complexity": complexity,
            "score": score,
            "estimated_hours": estimated_hours,
            "total_objects": total_objects,
            "total_events": total_events,
            "total_scripts": total_scripts,
            "patterns_used": patterns_used,
            "systems": len(mappings)
        }
