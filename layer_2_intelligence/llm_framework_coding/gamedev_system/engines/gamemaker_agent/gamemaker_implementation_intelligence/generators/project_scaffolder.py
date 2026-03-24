"""
GameMaker Project Scaffolder

Creates complete GameMaker Studio 2/2023 project structure with proper .yyp format.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
import uuid


class ProjectScaffolder:
    """Creates GameMaker project structure and configuration files"""
    
    def __init__(self):
        self.project_guid = str(uuid.uuid4())
    
    def create_project_structure(self, output_path: Path, project_name: str, 
                                game_type: str = "2D") -> Dict:
        """
        Create complete GameMaker project structure
        
        Args:
            output_path: Directory to create project in
            project_name: Name of the project
            game_type: "2D" or "3D" (GameMaker is primarily 2D)
            
        Returns:
            Dictionary with project information
        """
        project_path = output_path / project_name
        project_path.mkdir(parents=True, exist_ok=True)
        
        # Create folder structure
        folders = self._get_folder_structure()
        folders_created = 0
        
        for folder in folders:
            folder_path = project_path / folder
            folder_path.mkdir(parents=True, exist_ok=True)
            folders_created += 1
        
        # Create project file (.yyp)
        yyp_content = self._generate_project_file(project_name, game_type)
        yyp_path = project_path / f"{project_name}.yyp"
        with open(yyp_path, 'w', encoding='utf-8') as f:
            json.dump(yyp_content, f, indent=2)
        
        # Create .gitignore
        gitignore_path = project_path / ".gitignore"
        with open(gitignore_path, 'w', encoding='utf-8') as f:
            f.write(self._generate_gitignore())
        
        # Create README
        readme_path = project_path / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(self._generate_readme(project_name))
        
        # Create default options
        options_path = project_path / "options" / "main" / "options_main.yy"
        options_path.parent.mkdir(parents=True, exist_ok=True)
        with open(options_path, 'w', encoding='utf-8') as f:
            json.dump(self._generate_options(), f, indent=2)
        
        return {
            "project_path": str(project_path),
            "project_file": str(yyp_path),
            "folders_created": folders_created,
            "game_type": game_type
        }
    
    def _get_folder_structure(self) -> List[str]:
        """Get the standard GameMaker folder structure"""
        return [
            "sprites",
            "tilesets",
            "sounds",
            "paths",
            "scripts",
            "shaders",
            "fonts",
            "timelines",
            "objects",
            "rooms",
            "sequences",
            "animation_curves",
            "notes",
            "extensions",
            "options/main",
            "options/windows",
            "options/linux",
            "options/mac",
            "datafiles",
        ]
    
    def _generate_project_file(self, project_name: str, game_type: str) -> Dict:
        """
        Generate .yyp project file content
        
        GameMaker uses a specific JSON format for project files
        """
        return {
            "resourceType": "GMProject",
            "resourceVersion": "1.6",
            "name": project_name,
            "resources": [],
            "Options": [
                {
                    "name": "Main",
                    "path": "options/main/options_main.yy"
                }
            ],
            "defaultScriptType": 1,
            "isEcma": False,
            "configs": {
                "name": "Default",
                "children": []
            },
            "RoomOrderNodes": [],
            "Folders": [
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Sprites",
                    "folderPath": "folders/Sprites.yy",
                    "order": 1
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Tile Sets",
                    "folderPath": "folders/Tile Sets.yy",
                    "order": 2
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Sounds",
                    "folderPath": "folders/Sounds.yy",
                    "order": 3
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Paths",
                    "folderPath": "folders/Paths.yy",
                    "order": 4
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Scripts",
                    "folderPath": "folders/Scripts.yy",
                    "order": 5
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Shaders",
                    "folderPath": "folders/Shaders.yy",
                    "order": 6
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Fonts",
                    "folderPath": "folders/Fonts.yy",
                    "order": 7
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Objects",
                    "folderPath": "folders/Objects.yy",
                    "order": 9
                },
                {
                    "resourceType": "GMFolder",
                    "resourceVersion": "1.0",
                    "name": "Rooms",
                    "folderPath": "folders/Rooms.yy",
                    "order": 10
                }
            ],
            "AudioGroups": [
                {
                    "resourceType": "GMAudioGroup",
                    "resourceVersion": "1.3",
                    "name": "audiogroup_default",
                    "targets": -1
                }
            ],
            "TextureGroups": [
                {
                    "resourceType": "GMTextureGroup",
                    "resourceVersion": "1.3",
                    "name": "Default",
                    "isScaled": True,
                    "compressFormat": "bz2",
                    "loadType": "default",
                    "directory": "",
                    "autocrop": True,
                    "border": 2,
                    "mipsToGenerate": 0,
                    "groupParent": None,
                    "targets": -1
                }
            ],
            "IncludedFiles": [],
            "MetaData": {
                "IDEVersion": "2023.8.2.108"
            }
        }
    
    def create_object_file(self, object_name: str, project_path: Path, 
                          sprite_name: str = "", parent_object: str = "",
                          is_persistent: bool = False) -> str:
        """
        Create a GameMaker object .yy file
        
        Args:
            object_name: Name of the object (e.g., "obj_player")
            project_path: Root project directory
            sprite_name: Associated sprite (optional)
            parent_object: Parent object name (optional)
            is_persistent: Whether object persists between rooms
            
        Returns:
            Path to created object file
        """
        objects_dir = project_path / "objects" / object_name
        objects_dir.mkdir(parents=True, exist_ok=True)
        
        object_content = {
            "resourceType": "GMObject",
            "resourceVersion": "1.0",
            "name": object_name,
            "spriteId": {
                "name": sprite_name,
                "path": f"sprites/{sprite_name}/{sprite_name}.yy"
            } if sprite_name else None,
            "solid": False,
            "visible": True,
            "managed": True,
            "spriteMaskId": None,
            "persistent": is_persistent,
            "parentObjectId": {
                "name": parent_object,
                "path": f"objects/{parent_object}/{parent_object}.yy"
            } if parent_object else None,
            "physicsObject": False,
            "physicsSensor": False,
            "physicsShape": 1,
            "physicsGroup": 0,
            "physicsDensity": 0.5,
            "physicsRestitution": 0.1,
            "physicsLinearDamping": 0.1,
            "physicsAngularDamping": 0.1,
            "physicsFriction": 0.2,
            "physicsStartAwake": True,
            "physicsKinematic": False,
            "physicsShapePoints": [],
            "eventList": [],
            "properties": [],
            "overriddenProperties": [],
            "parent": {
                "name": "Objects",
                "path": "folders/Objects.yy"
            }
        }
        
        object_file_path = objects_dir / f"{object_name}.yy"
        with open(object_file_path, 'w', encoding='utf-8') as f:
            json.dump(object_content, f, indent=2)
        
        return str(object_file_path)
    
    def add_event_to_object(self, object_path: Path, event_type: str, 
                           event_num: int = 0, collision_object: str = "") -> str:
        """
        Add an event to an existing object file
        
        Args:
            object_path: Path to the object .yy file
            event_type: Event type ("Create", "Step", "Draw", "Collision", etc.)
            event_num: Event number (0 for most events)
            collision_object: Object name for collision events
            
        Returns:
            Path to event GML file
        """
        # Read existing object
        with open(object_path, 'r', encoding='utf-8') as f:
            object_data = json.load(f)
        
        # Map event types to GameMaker event numbers
        event_type_map = {
            "Create": (0, 0),
            "Destroy": (1, 0),
            "Alarm": (2, event_num),
            "Step": (3, 0),
            "Collision": (4, 0),
            "Keyboard": (5, event_num),
            "Mouse": (6, event_num),
            "Other": (7, event_num),
            "Draw": (8, 0),
            "KeyPress": (9, event_num),
            "KeyRelease": (10, event_num),
            "Trigger": (11, event_num),
            "CleanUp": (12, 0),
            "Gesture": (13, event_num)
        }
        
        event_type_num, event_num_final = event_type_map.get(event_type, (0, 0))
        
        # Create event entry
        event_entry = {
            "resourceType": "GMEvent",
            "resourceVersion": "1.0",
            "name": "",
            "isDnD": False,
            "eventNum": event_num_final,
            "eventType": event_type_num,
            "collisionObjectId": {
                "name": collision_object,
                "path": f"objects/{collision_object}/{collision_object}.yy"
            } if collision_object else None
        }
        
        # Add to eventList
        object_data["eventList"].append(event_entry)
        
        # Write updated object
        with open(object_path, 'w', encoding='utf-8') as f:
            json.dump(object_data, f, indent=2)
        
        # Return path where event GML should be created
        object_dir = object_path.parent
        event_filename = self._get_event_filename(event_type, event_num_final, collision_object)
        return str(object_dir / event_filename)
    
    def _get_event_filename(self, event_type: str, event_num: int, collision_object: str) -> str:
        """Get the appropriate filename for an event"""
        if event_type == "Create":
            return "Create_0.gml"
        elif event_type == "Step":
            return "Step_0.gml"
        elif event_type == "Draw":
            return "Draw_0.gml"
        elif event_type == "Destroy":
            return "Destroy_0.gml"
        elif event_type == "CleanUp":
            return "CleanUp_0.gml"
        elif event_type == "Alarm":
            return f"Alarm_{event_num}.gml"
        elif event_type == "Collision":
            return f"Collision_{collision_object}.gml"
        else:
            return f"{event_type}_{event_num}.gml"
    
    def create_room_file(self, room_name: str, project_path: Path, 
                        width: int = 1024, height: int = 768,
                        view_enabled: bool = True) -> str:
        """
        Create a GameMaker room .yy file
        
        Args:
            room_name: Name of the room (e.g., "rm_game")
            project_path: Root project directory
            width: Room width in pixels
            height: Room height in pixels
            view_enabled: Enable view/camera
            
        Returns:
            Path to created room file
        """
        rooms_dir = project_path / "rooms" / room_name
        rooms_dir.mkdir(parents=True, exist_ok=True)
        
        room_content = {
            "resourceType": "GMRoom",
            "resourceVersion": "1.0",
            "name": room_name,
            "isDnd": False,
            "volume": 1.0,
            "parentRoom": None,
            "views": [
                {
                    "inherit": False,
                    "visible": view_enabled,
                    "xview": 0,
                    "yview": 0,
                    "wview": width,
                    "hview": height,
                    "xport": 0,
                    "yport": 0,
                    "wport": width,
                    "hport": height,
                    "hborder": 32,
                    "vborder": 32,
                    "hspeed": -1,
                    "vspeed": -1,
                    "objectId": None
                }
            ] + [{"inherit": False, "visible": False} for _ in range(7)],
            "layers": [
                {
                    "resourceType": "GMRInstanceLayer",
                    "resourceVersion": "1.0",
                    "name": "Instances",
                    "instances": [],
                    "visible": True,
                    "depth": 0,
                    "userdefinedDepth": False,
                    "inheritLayerDepth": False,
                    "inheritLayerSettings": False,
                    "gridX": 32,
                    "gridY": 32,
                    "layers": [],
                    "hierarchyFrozen": False,
                    "effectEnabled": True,
                    "effectType": None,
                    "properties": []
                },
                {
                    "resourceType": "GMRBackgroundLayer",
                    "resourceVersion": "1.0",
                    "name": "Background",
                    "spriteId": None,
                    "colour": 4278190080,
                    "x": 0,
                    "y": 0,
                    "htiled": False,
                    "vtiled": False,
                    "hspeed": 0.0,
                    "vspeed": 0.0,
                    "stretch": False,
                    "animationFPS": 15.0,
                    "animationSpeedType": 0,
                    "userdefinedAnimFPS": False,
                    "visible": True,
                    "depth": 100,
                    "userdefinedDepth": False,
                    "inheritLayerDepth": False,
                    "inheritLayerSettings": False,
                    "gridX": 32,
                    "gridY": 32,
                    "layers": [],
                    "hierarchyFrozen": False,
                    "effectEnabled": True,
                    "effectType": None,
                    "properties": []
                }
            ],
            "inheritLayers": False,
            "creationCodeFile": "",
            "inheritCode": False,
            "instanceCreationOrder": [],
            "inheritCreationOrder": False,
            "sequenceId": None,
            "roomSettings": {
                "inheritRoomSettings": False,
                "Width": width,
                "Height": height,
                "persistent": False
            },
            "viewSettings": {
                "inheritViewSettings": False,
                "enableViews": view_enabled,
                "clearViewBackground": False,
                "clearDisplayBuffer": True
            },
            "physicsSettings": {
                "inheritPhysicsSettings": False,
                "PhysicsWorld": False,
                "PhysicsWorldGravityX": 0.0,
                "PhysicsWorldGravityY": 10.0,
                "PhysicsWorldPixToMetres": 0.1
            },
            "parent": {
                "name": "Rooms",
                "path": "folders/Rooms.yy"
            }
        }
        
        room_file_path = rooms_dir / f"{room_name}.yy"
        with open(room_file_path, 'w', encoding='utf-8') as f:
            json.dump(room_content, f, indent=2)
        
        return str(room_file_path)
    
    def _generate_gitignore(self) -> str:
        """Generate .gitignore for GameMaker projects"""
        return """# GameMaker Studio 2
*.yyp.backup
.cache/
_cache_/
gen/

# Build outputs
export/
Build/

# OS files
.DS_Store
Thumbs.db
desktop.ini

# IDE
.vscode/
.idea/
"""
    
    def _generate_readme(self, project_name: str) -> str:
        """Generate README for GameMaker project"""
        return f"""# {project_name}

GameMaker Studio 2/2023 project generated by gamemaker_implementation_intelligence.

## Setup

1. Open GameMaker Studio 2 or 2023
2. File → Open → Select `{project_name}.yyp`
3. Wait for project to load
4. Add sprites to `sprites/` folder
5. Add sounds to `sounds/` folder
6. Configure object sprites in object properties
7. Place objects in rooms
8. Press F5 to run

## Project Structure

- **objects/** - Game objects with GML code
- **rooms/** - Game scenes/levels
- **sprites/** - Visual assets (add your own)
- **sounds/** - Audio assets (add your own)
- **scripts/** - Reusable GML functions

## Controls

Default controls (customize in object events):
- Arrow Keys / WASD: Movement
- Space: Jump
- Shift: Dash
- Mouse Left: Attack
- ESC: Pause
- F5: Restart room
- F1: Toggle debug mode

## Next Steps

1. Create sprites for obj_player, obj_enemy, obj_solid
2. Assign sprites to objects in object properties
3. Build level in rm_game room
4. Test and iterate!

---

Generated with gamemaker_implementation_intelligence (Module #159)
"""
    
    def _generate_options(self) -> Dict:
        """Generate main options file"""
        return {
            "resourceType": "GMMainOptions",
            "resourceVersion": "1.4",
            "name": "Main",
            "option_gameguid": self.project_guid,
            "option_game_speed": 60,
            "option_mips_for_3d_textures": False,
            "option_draw_colour": 4294967295,
            "option_window_colour": 255,
            "option_steam_app_id": "0",
            "option_sci_usesci": False,
            "option_author": "",
            "option_collision_compatibility": False,
            "option_lastchanged": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "option_spine_licence": False,
            "option_template_image": "${base_options_dir}/main/template_image.png",
            "option_template_icon": "${base_options_dir}/main/template_icon.png",
            "option_template_description": None
        }
