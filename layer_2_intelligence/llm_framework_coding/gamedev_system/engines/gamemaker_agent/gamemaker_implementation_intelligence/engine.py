"""
GameMaker Implementation Engine

Main orchestrator for generating GameMaker Studio projects from game concepts.
Integrates with game_design_intelligence and physics_math_intelligence.
"""

from pathlib import Path
from typing import Dict, List, Optional
import sys

from .generators.gml_generator import GMLGenerator, GMLScript
from .generators.project_scaffolder import ProjectScaffolder
from .mappers.object_mapper import ObjectMapper, ObjectMapping

# Optional imports for integration
try:
    from game_design_intelligence import GameDesignEngine, GameDesignSchema
    GAME_DESIGN_AVAILABLE = True
except ImportError:
    GAME_DESIGN_AVAILABLE = False

try:
    from physics_math_intelligence import PhysicsMathEngine
    PHYSICS_MATH_AVAILABLE = True
except ImportError:
    PHYSICS_MATH_AVAILABLE = False


class GameMakerImplementationEngine:
    """
    Main engine for generating GameMaker Studio projects
    
    Transforms game concepts and designs into production-ready GameMaker
    projects with GML code, objects, and room structure.
    """
    
    def __init__(self):
        self.gml_gen = GMLGenerator()
        self.scaffolder = ProjectScaffolder()
        self.mapper = ObjectMapper()
        self.game_design_available = GAME_DESIGN_AVAILABLE
        self.physics_available = PHYSICS_MATH_AVAILABLE
    
    def generate_gamemaker_project(self, game_concept: str, output_path: Path,
                                   project_name: str, game_type: str = "2D",
                                   mechanics: Optional[List[str]] = None,
                                   include_physics: bool = False) -> Dict:
        """
        Generate complete GameMaker project from game concept
        
        Args:
            game_concept: Text description of the game
            output_path: Directory to create project in
            project_name: Name of the project
            game_type: "2D" or "3D" (GameMaker is primarily 2D)
            mechanics: List of mechanics to implement
            include_physics: Include physics utility scripts
            
        Returns:
            Dictionary with project information
        """
        
        # Infer mechanics if not provided
        if mechanics is None:
            mechanics = self._infer_mechanics(game_concept)
        
        # Step 1: Create project structure
        project_info = self.scaffolder.create_project_structure(
            output_path=output_path,
            project_name=project_name,
            game_type=game_type
        )
        
        project_path = Path(project_info["project_path"])
        
        # Step 2: Map mechanics to objects
        player_mappings = self.mapper.map_player_mechanics(mechanics)
        ui_mapping = self.mapper.map_ui_system("hud")
        
        all_mappings = player_mappings.copy()
        
        # Add UI mappings (returns list)
        if isinstance(ui_mapping, list):
            all_mappings.extend(ui_mapping)
        else:
            all_mappings.append(ui_mapping)
        
        # Add enemy mappings if combat present
        if "combat" in mechanics or "enemy" in mechanics:
            enemy_mappings = self.mapper.map_enemy_mechanics("patrol")
            all_mappings.extend(enemy_mappings)
        
        # Step 3: Generate objects and GML code
        objects_created = []
        scripts_generated = []
        
        # Generate player object
        player_scripts = self.gml_gen.generate_player_object(
            mechanics=mechanics,
            move_speed=4.0,
            jump_force=8.0
        )
        
        # Create player object file
        obj_player_path = self.scaffolder.create_object_file(
            object_name="obj_player",
            project_path=project_path,
            sprite_name="",  # User will assign sprite
            is_persistent=False
        )
        objects_created.append("obj_player")
        
        # Write player event scripts
        for script in player_scripts:
            event_path = project_path / "objects" / "obj_player" / script.get_filename()
            self._write_script(script, event_path)
            scripts_generated.append(f"obj_player/{script.get_filename()}")
        
        # Generate enemy if combat present
        if "combat" in mechanics or "enemy" in mechanics:
            enemy_scripts = self.gml_gen.generate_enemy_object(
                behavior_type="patrol",
                detection_range=100.0,
                attack_range=32.0
            )
            
            obj_enemy_path = self.scaffolder.create_object_file(
                object_name="obj_enemy",
                project_path=project_path,
                sprite_name="",
                is_persistent=False
            )
            objects_created.append("obj_enemy")
            
            for script in enemy_scripts:
                event_path = project_path / "objects" / "obj_enemy" / script.get_filename()
                self._write_script(script, event_path)
                scripts_generated.append(f"obj_enemy/{script.get_filename()}")
        
        # Generate solid collision object
        obj_solid_path = self.scaffolder.create_object_file(
            object_name="obj_solid",
            project_path=project_path,
            sprite_name="",
            is_persistent=False
        )
        objects_created.append("obj_solid")
        
        # Generate game controller
        controller_scripts = self.gml_gen.generate_game_controller(project_name)
        
        obj_controller_path = self.scaffolder.create_object_file(
            object_name="obj_controller",
            project_path=project_path,
            sprite_name="",
            is_persistent=True
        )
        objects_created.append("obj_controller")
        
        for script in controller_scripts:
            event_path = project_path / "objects" / "obj_controller" / script.get_filename()
            self._write_script(script, event_path)
            scripts_generated.append(f"obj_controller/{script.get_filename()}")
        
        # Generate utility scripts
        utility_scripts = [
            self.gml_gen.generate_utility_script("scr_approach", "movement"),
            self.gml_gen.generate_utility_script("scr_collision", "collision"),
        ]
        
        if include_physics and self.physics_available:
            physics_script = self._generate_physics_utilities(project_name)
            utility_scripts.append(physics_script)
        
        scripts_dir = project_path / "scripts"
        for script in utility_scripts:
            script_path = scripts_dir / script.name / f"{script.name}.gml"
            script_path.parent.mkdir(parents=True, exist_ok=True)
            self._write_script(script, script_path)
            scripts_generated.append(f"scripts/{script.name}.gml")
        
        # Step 4: Create rooms
        room_game_path = self.scaffolder.create_room_file(
            room_name="rm_game",
            project_path=project_path,
            width=1024,
            height=768,
            view_enabled=True
        )
        
        # Step 5: Get architecture recommendations
        genre = self._infer_genre(game_concept)
        arch_recommendations = self.mapper.recommend_architecture(
            game_genre=genre,
            scope="medium" if len(mechanics) > 3 else "small"
        )
        
        # Step 6: Calculate complexity
        complexity_estimate = self.mapper.estimate_complexity(all_mappings)
        
        return {
            "project_path": str(project_path),
            "project_name": project_name,
            "game_type": game_type,
            "gamemaker_version": "2023.8",
            "folders_created": project_info["folders_created"],
            "objects_created": len(objects_created),
            "object_names": objects_created,
            "scripts_generated": len(scripts_generated),
            "script_files": scripts_generated,
            "rooms_created": 1,
            "mechanics_implemented": mechanics,
            "object_mappings": len(all_mappings),
            "architecture_recommendations": arch_recommendations,
            "complexity_estimate": complexity_estimate,
            "physics_integrated": include_physics and self.physics_available
        }
    
    def generate_from_game_design_schema(self, schema_dict: Dict, 
                                        output_path: Path,
                                        project_name: str) -> Dict:
        """
        Generate GameMaker project from game_design_intelligence schema
        
        Args:
            schema_dict: GameDesignSchema dictionary
            output_path: Directory to create project in
            project_name: Name of the project
            
        Returns:
            Dictionary with project information
        """
        
        # Extract information from schema
        game_type = "2D"  # GameMaker is primarily 2D
        if "rendering" in schema_dict:
            rendering = schema_dict["rendering"]
            if isinstance(rendering, dict) and "style" in rendering:
                game_type = rendering["style"]
        
        mechanics = schema_dict.get("mechanics", [])
        genre = schema_dict.get("genre", "action")
        
        # Generate project
        result = self.generate_gamemaker_project(
            game_concept=f"{genre} game with {', '.join(mechanics)}",
            output_path=output_path,
            project_name=project_name,
            game_type=game_type,
            mechanics=mechanics,
            include_physics=True
        )
        
        # Add schema information
        result["source_schema"] = {
            "game_title": schema_dict.get("game_title", project_name),
            "genre": genre,
            "mechanics": mechanics,
            "has_procedural": "procedural" in str(schema_dict).lower()
        }
        
        return result
    
    def _generate_physics_utilities(self, project_name: str) -> GMLScript:
        """
        Generate physics utility scripts integrated with physics_math_intelligence
        
        Args:
            project_name: Name of the project
            
        Returns:
            GMLScript with physics utilities
        """
        
        code = '''/// @function physics_calculate_jump(jump_height, time_to_apex)
/// @description Calculate jump velocity and gravity for desired jump
/// @param {real} jump_height Maximum jump height in pixels
/// @param {real} time_to_apex Time to reach peak in seconds
/// @return {struct} Struct with velocity and gravity

function physics_calculate_jump(jump_height, time_to_apex) {
    // Using kinematic equations: v0 = √(2gh), g = 2h/t²
    var gravity = (2 * jump_height) / (time_to_apex * time_to_apex);
    var initial_velocity = sqrt(2 * gravity * jump_height);
    
    return {
        velocity: initial_velocity,
        gravity: gravity
    };
}

/// @function physics_ease_out_quad(t)
/// @description Quadratic ease-out easing function
/// @param {real} t Time value (0 to 1)
/// @return {real} Eased value

function physics_ease_out_quad(t) {
    return t * (2 - t);
}

/// @function physics_dash(start_pos, distance, duration, current_frame)
/// @description Calculate dash position with easing
/// @param {real} start_pos Starting position
/// @param {real} distance Total dash distance
/// @param {real} duration Dash duration in frames
/// @param {real} current_frame Current frame of dash
/// @return {real} Current position

function physics_dash(start_pos, distance, duration, current_frame) {
    var t = clamp(current_frame / duration, 0, 1);
    var eased = physics_ease_out_quad(t);
    return start_pos + (distance * eased);
}

/// @function physics_projectile_arc(start_x, start_y, velocity_x, velocity_y, gravity, time)
/// @description Calculate projectile position at time
/// @param {real} start_x Starting X position
/// @param {real} start_y Starting Y position
/// @param {real} velocity_x Horizontal velocity
/// @param {real} velocity_y Initial vertical velocity
/// @param {real} gravity Gravity acceleration
/// @param {real} time Time elapsed in seconds
/// @return {struct} Struct with x and y position

function physics_projectile_arc(start_x, start_y, velocity_x, velocity_y, gravity, time) {
    var pos_x = start_x + (velocity_x * time);
    var pos_y = start_y + (velocity_y * time) + (0.5 * gravity * time * time);
    
    return {
        x: pos_x,
        y: pos_y
    };
}

/// @function physics_screen_shake(amplitude, duration)
/// @description Start screen shake effect
/// @param {real} amplitude Shake intensity
/// @param {real} duration Duration in seconds

function physics_screen_shake(amplitude, duration) {
    // This assumes a camera object exists
    if (instance_exists(obj_camera)) {
        with (obj_camera) {
            shake_amount = amplitude;
            shake_time = duration * room_speed;
        }
    }
}
'''
        
        return GMLScript(
            name="scr_physics_utilities",
            object_name="",
            event_type="Script",
            code=code,
            description="Physics utilities for jump, dash, projectiles"
        )
    
    def _infer_mechanics(self, concept: str) -> List[str]:
        """Infer mechanics from game concept text"""
        mechanics = []
        concept_lower = concept.lower()
        
        # Always include movement
        mechanics.append("movement")
        
        # Check for common mechanics
        if "jump" in concept_lower or "platformer" in concept_lower:
            mechanics.append("jump")
        
        if "dash" in concept_lower:
            mechanics.append("dash")
        
        if "combat" in concept_lower or "fight" in concept_lower or "attack" in concept_lower or "enemy" in concept_lower:
            mechanics.append("combat")
        
        if "inventory" in concept_lower or "item" in concept_lower:
            mechanics.append("inventory")
        
        if "ability" in concept_lower or "skill" in concept_lower or "magic" in concept_lower:
            mechanics.append("ability")
        
        if "procedural" in concept_lower or "random" in concept_lower or "generated" in concept_lower:
            mechanics.append("procedural_generation")
        
        return mechanics
    
    def _infer_genre(self, concept: str) -> str:
        """Infer game genre from concept"""
        concept_lower = concept.lower()
        
        if "platformer" in concept_lower or "jump" in concept_lower:
            return "platformer"
        elif "rpg" in concept_lower or "role" in concept_lower:
            return "rpg"
        elif "roguelike" in concept_lower or "rogue" in concept_lower:
            return "roguelike"
        elif "shooter" in concept_lower or "shoot" in concept_lower:
            return "shooter"
        elif "puzzle" in concept_lower:
            return "puzzle"
        elif "adventure" in concept_lower:
            return "adventure"
        else:
            return "action"
    
    def _write_script(self, script: GMLScript, target_path: Path) -> None:
        """Write GML script to file"""
        target_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(target_path, 'w', encoding='utf-8') as f:
            # Add header comment
            f.write(f"// {script.description}\n")
            f.write(f"// Generated by gamemaker_implementation_intelligence\n\n")
            f.write(script.code)
