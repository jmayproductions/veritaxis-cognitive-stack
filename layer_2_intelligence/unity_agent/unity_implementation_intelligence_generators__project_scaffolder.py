"""
Unity Project Scaffolder

Generates complete Unity project structure with folders, manifests, and configuration files.
"""

from pathlib import Path
from typing import Dict, List, Any, Optional
import json
from dataclasses import dataclass


@dataclass
class UnityPackage:
    """Represents a Unity Package Manager package"""
    name: str
    version: str
    display_name: Optional[str] = None
    
    def to_dict(self) -> Dict[str, str]:
        return {
            self.name: self.version
        }


class ProjectScaffolder:
    """Creates Unity project file structure"""
    
    # Unity 6 LTS packages
    DEFAULT_PACKAGES = [
        UnityPackage("com.unity.collab-proxy", "2.4.4"),
        UnityPackage("com.unity.feature.2d", "2.0.0"),
        UnityPackage("com.unity.ide.visualstudio", "2.0.22"),
        UnityPackage("com.unity.inputsystem", "1.8.2"),
        UnityPackage("com.unity.textmeshpro", "3.2.0-pre.9"),
        UnityPackage("com.unity.timeline", "1.8.6"),
        UnityPackage("com.unity.ugui", "2.0.0"),
    ]
    
    def __init__(self):
        self.project_name = "GameProject"
        
    def create_project_structure(
        self,
        output_path: Path,
        project_name: str = "GameProject",
        game_type: str = "2D",
        include_samples: bool = True
    ) -> Dict[str, Any]:
        """Create complete Unity project structure"""
        
        self.project_name = project_name
        project_root = output_path / project_name
        
        # Create folder structure
        folders = self._get_folder_structure(game_type, include_samples)
        created_folders = []
        
        for folder in folders:
            folder_path = project_root / folder
            folder_path.mkdir(parents=True, exist_ok=True)
            created_folders.append(str(folder_path.relative_to(output_path)))
        
        # Create manifest.json
        manifest_path = project_root / "Packages" / "manifest.json"
        manifest_content = self._generate_manifest(game_type)
        manifest_path.write_text(json.dumps(manifest_content, indent=2))
        
        # Create ProjectSettings/ProjectVersion.txt
        project_version_path = project_root / "ProjectSettings" / "ProjectVersion.txt"
        project_version_path.write_text("m_EditorVersion: 6000.0.0f1\nm_EditorVersionWithRevision: 6000.0.0f1")
        
        # Create .gitignore
        gitignore_path = project_root / ".gitignore"
        gitignore_path.write_text(self._get_gitignore_content())
        
        # Create assembly definitions
        self._create_assembly_definitions(project_root)
        
        # Create README
        readme_path = project_root / "README.md"
        readme_path.write_text(self._generate_readme(project_name, game_type))
        
        return {
            "project_path": str(project_root),
            "folders_created": created_folders,
            "packages": len(manifest_content.get("dependencies", {})),
            "assembly_definitions": 3,
            "unity_version": "6000.0.0f1"
        }
    
    def _get_folder_structure(self, game_type: str, include_samples: bool) -> List[str]:
        """Get Unity project folder structure"""
        
        folders = [
            # Core Assets folders
            "Assets/Scripts",
            "Assets/Scripts/Player",
            "Assets/Scripts/Enemies",
            "Assets/Scripts/Combat",
            "Assets/Scripts/UI",
            "Assets/Scripts/Managers",
            "Assets/Scripts/Data",
            "Assets/Scripts/Utilities",
            
            # Prefabs
            "Assets/Prefabs",
            "Assets/Prefabs/Player",
            "Assets/Prefabs/Enemies",
            "Assets/Prefabs/Props",
            "Assets/Prefabs/UI",
            
            # Scenes
            "Assets/Scenes",
            
            # Resources
            "Assets/Resources",
            "Assets/Resources/Audio",
            "Assets/Resources/Audio/Music",
            "Assets/Resources/Audio/SFX",
            
            # Art
            "Assets/Art",
            "Assets/Art/Materials",
            "Assets/Art/Shaders",
            
            # Data
            "Assets/Data",
            "Assets/Data/ScriptableObjects",
            
            # Settings
            "Assets/Settings",
            
            # Packages
            "Packages",
            
            # ProjectSettings
            "ProjectSettings",
        ]
        
        if game_type == "2D":
            folders.extend([
                "Assets/Art/Sprites",
                "Assets/Art/Sprites/Characters",
                "Assets/Art/Sprites/Environment",
                "Assets/Art/Sprites/UI",
                "Assets/Art/Animations",
                "Assets/Art/Animations/Player",
                "Assets/Art/Animations/Enemies",
                "Assets/Art/Tilemaps",
                "Assets/Art/Tilemaps/Tilesets",
            ])
        else:  # 3D
            folders.extend([
                "Assets/Art/Models",
                "Assets/Art/Models/Characters",
                "Assets/Art/Models/Environment",
                "Assets/Art/Textures",
                "Assets/Art/Animations",
            ])
        
        if include_samples:
            folders.extend([
                "Assets/Samples",
                "Assets/Samples/Scripts",
                "Assets/Samples/Scenes",
            ])
        
        return folders
    
    def _generate_manifest(self, game_type: str) -> Dict[str, Any]:
        """Generate Unity Package Manager manifest"""
        
        dependencies = {}
        for package in self.DEFAULT_PACKAGES:
            dependencies.update(package.to_dict())
        
        # Add game-type specific packages
        if game_type == "2D":
            dependencies["com.unity.2d.sprite"] = "1.0.0"
            dependencies["com.unity.2d.tilemap"] = "1.0.0"
            dependencies["com.unity.2d.tilemap.extras"] = "4.0.2"
            dependencies["com.unity.2d.animation"] = "10.1.2"
        else:  # 3D
            dependencies["com.unity.probuilder"] = "6.0.2"
            dependencies["com.unity.cinemachine"] = "2.10.1"
        
        return {
            "dependencies": dependencies,
            "scopedRegistries": []
        }
    
    def _create_assembly_definitions(self, project_root: Path):
        """Create assembly definition files for better compile times"""
        
        # Runtime assembly
        runtime_asmdef = {
            "name": f"{self.project_name}.Runtime",
            "rootNamespace": self.project_name,
            "references": [
                "Unity.InputSystem"
            ],
            "includePlatforms": [],
            "excludePlatforms": [],
            "allowUnsafeCode": False,
            "overrideReferences": False,
            "precompiledReferences": [],
            "autoReferenced": True,
            "defineConstraints": [],
            "versionDefines": [],
            "noEngineReferences": False
        }
        
        runtime_path = project_root / "Assets" / "Scripts" / f"{self.project_name}.Runtime.asmdef"
        runtime_path.write_text(json.dumps(runtime_asmdef, indent=2))
        
        # Editor assembly
        editor_asmdef = {
            "name": f"{self.project_name}.Editor",
            "rootNamespace": f"{self.project_name}.Editor",
            "references": [
                f"{self.project_name}.Runtime"
            ],
            "includePlatforms": ["Editor"],
            "excludePlatforms": [],
            "allowUnsafeCode": False,
            "overrideReferences": False,
            "precompiledReferences": [],
            "autoReferenced": True,
            "defineConstraints": [],
            "versionDefines": [],
            "noEngineReferences": False
        }
        
        # Create Editor folder
        editor_folder = project_root / "Assets" / "Editor"
        editor_folder.mkdir(parents=True, exist_ok=True)
        
        editor_path = editor_folder / f"{self.project_name}.Editor.asmdef"
        editor_path.write_text(json.dumps(editor_asmdef, indent=2))
        
        # Tests assembly
        tests_asmdef = {
            "name": f"{self.project_name}.Tests",
            "rootNamespace": f"{self.project_name}.Tests",
            "references": [
                f"{self.project_name}.Runtime",
                "UnityEngine.TestRunner",
                "UnityEditor.TestRunner"
            ],
            "includePlatforms": [],
            "excludePlatforms": [],
            "allowUnsafeCode": False,
            "overrideReferences": True,
            "precompiledReferences": [
                "nunit.framework.dll"
            ],
            "autoReferenced": False,
            "defineConstraints": ["UNITY_INCLUDE_TESTS"],
            "versionDefines": [],
            "noEngineReferences": False
        }
        
        # Create Tests folder
        tests_folder = project_root / "Assets" / "Tests"
        tests_folder.mkdir(parents=True, exist_ok=True)
        
        tests_path = tests_folder / f"{self.project_name}.Tests.asmdef"
        tests_path.write_text(json.dumps(tests_asmdef, indent=2))
    
    def _get_gitignore_content(self) -> str:
        """Get Unity .gitignore content"""
        return """# Unity generated
[Ll]ibrary/
[Tt]emp/
[Oo]bj/
[Bb]uild/
[Bb]uilds/
[Ll]ogs/
[Uu]ser[Ss]ettings/

# MemoryCaptures can get excessive in size
/[Mm]emoryCaptures/

# Asset meta data should only be ignored when the corresponding asset is also ignored
!/[Aa]ssets/**/*.meta

# Uncomment this line if you wish to ignore the asset store tools plugin
# /[Aa]ssets/AssetStoreTools*

# Autogenerated Jetbrains Rider plugin
/[Aa]ssets/Plugins/Editor/JetBrains*

# Visual Studio cache directory
.vs/

# Gradle cache directory
.gradle/

# Autogenerated VS/MD/Consulo solution and project files
ExportedObj/
.consulo/
*.csproj
*.unityproj
*.sln
*.suo
*.tmp
*.user
*.userprefs
*.pidb
*.booproj
*.svd
*.pdb
*.mdb
*.opendb
*.VC.db

# Unity3D generated meta files
*.pidb.meta
*.pdb.meta
*.mdb.meta

# Unity3D generated file on crash reports
sysinfo.txt

# Builds
*.apk
*.aab
*.unitypackage
*.app

# Crashlytics generated file
crashlytics-build.properties

# Packed Addressables
/[Aa]ssets/[Aa]ddressable[Aa]ssets[Dd]ata/*/*.bin*

# Temporary auto-generated Android Assets
/[Aa]ssets/[Ss]treamingAssets/aa.meta
/[Aa]ssets/[Ss]treamingAssets/aa/*
"""
    
    def _generate_readme(self, project_name: str, game_type: str) -> str:
        """Generate project README"""
        return f"""# {project_name}

A Unity {game_type} game project.

## Setup

1. Open the project in Unity 6 or later
2. Wait for package resolution to complete
3. Open `Assets/Scenes/MainMenu.unity` to start

## Project Structure

- `Assets/Scripts/` - C# game scripts organized by feature
- `Assets/Prefabs/` - Reusable game objects
- `Assets/Scenes/` - Game scenes
- `Assets/Art/` - Visual assets (sprites, textures, materials)
- `Assets/Data/` - ScriptableObjects for game data
- `Assets/Resources/` - Runtime-loadable assets

## Assembly Definitions

This project uses assembly definitions for faster compilation:
- `{project_name}.Runtime` - Main game code
- `{project_name}.Editor` - Editor-only scripts
- `{project_name}.Tests` - Unit and integration tests

## Input System

This project uses Unity's new Input System. Player input is configured in `Assets/Settings/InputActions.inputactions`.

## Getting Started

See the sample scene in `Assets/Samples/Scenes/` for examples of:
- Player movement
- Enemy AI
- Combat system
- UI integration

## Building

Build settings are configured for {game_type} projects. Use `File > Build Settings` to configure your target platform.
"""
    
    def create_input_actions(self, project_root: Path, mechanics: List[str]) -> str:
        """Generate Input System actions asset (JSON format)"""
        
        actions = {
            "name": "PlayerInput",
            "maps": [
                {
                    "name": "Gameplay",
                    "id": "gameplay-map-id",
                    "actions": [
                        {
                            "name": "Move",
                            "type": "Value",
                            "id": "move-action-id",
                            "expectedControlType": "Vector2",
                            "processors": "",
                            "interactions": "",
                            "initialStateCheck": True
                        }
                    ],
                    "bindings": [
                        {
                            "name": "WASD",
                            "id": "wasd-composite-id",
                            "path": "2DVector",
                            "interactions": "",
                            "processors": "",
                            "groups": "",
                            "action": "Move",
                            "isComposite": True,
                            "isPartOfComposite": False
                        },
                        {
                            "name": "up",
                            "id": "wasd-up-id",
                            "path": "<Keyboard>/w",
                            "interactions": "",
                            "processors": "",
                            "groups": "Keyboard&Mouse",
                            "action": "Move",
                            "isComposite": False,
                            "isPartOfComposite": True
                        },
                        {
                            "name": "down",
                            "id": "wasd-down-id",
                            "path": "<Keyboard>/s",
                            "interactions": "",
                            "processors": "",
                            "groups": "Keyboard&Mouse",
                            "action": "Move",
                            "isComposite": False,
                            "isPartOfComposite": True
                        },
                        {
                            "name": "left",
                            "id": "wasd-left-id",
                            "path": "<Keyboard>/a",
                            "interactions": "",
                            "processors": "",
                            "groups": "Keyboard&Mouse",
                            "action": "Move",
                            "isComposite": False,
                            "isPartOfComposite": True
                        },
                        {
                            "name": "right",
                            "id": "wasd-right-id",
                            "path": "<Keyboard>/d",
                            "interactions": "",
                            "processors": "",
                            "groups": "Keyboard&Mouse",
                            "action": "Move",
                            "isComposite": False,
                            "isPartOfComposite": True
                        }
                    ]
                }
            ],
            "controlSchemes": [
                {
                    "name": "Keyboard&Mouse",
                    "bindingGroup": "Keyboard&Mouse",
                    "devices": [
                        {
                            "devicePath": "<Keyboard>",
                            "isOptional": False,
                            "isOR": False
                        },
                        {
                            "devicePath": "<Mouse>",
                            "isOptional": False,
                            "isOR": False
                        }
                    ]
                }
            ]
        }
        
        # Add jump if in mechanics
        if "jump" in str(mechanics).lower():
            actions["maps"][0]["actions"].append({
                "name": "Jump",
                "type": "Button",
                "id": "jump-action-id",
                "expectedControlType": "Button",
                "processors": "",
                "interactions": "",
                "initialStateCheck": False
            })
            actions["maps"][0]["bindings"].append({
                "name": "",
                "id": "jump-binding-id",
                "path": "<Keyboard>/space",
                "interactions": "",
                "processors": "",
                "groups": "Keyboard&Mouse",
                "action": "Jump",
                "isComposite": False,
                "isPartOfComposite": False
            })
        
        # Add dash if in mechanics
        if "dash" in str(mechanics).lower():
            actions["maps"][0]["actions"].append({
                "name": "Dash",
                "type": "Button",
                "id": "dash-action-id",
                "expectedControlType": "Button",
                "processors": "",
                "interactions": "",
                "initialStateCheck": False
            })
            actions["maps"][0]["bindings"].append({
                "name": "",
                "id": "dash-binding-id",
                "path": "<Keyboard>/leftShift",
                "interactions": "",
                "processors": "",
                "groups": "Keyboard&Mouse",
                "action": "Dash",
                "isComposite": False,
                "isPartOfComposite": False
            })
        
        # Add attack if in mechanics
        if "attack" in str(mechanics).lower() or "combat" in str(mechanics).lower():
            actions["maps"][0]["actions"].append({
                "name": "Attack",
                "type": "Button",
                "id": "attack-action-id",
                "expectedControlType": "Button",
                "processors": "",
                "interactions": "",
                "initialStateCheck": False
            })
            actions["maps"][0]["bindings"].append({
                "name": "",
                "id": "attack-binding-id",
                "path": "<Mouse>/leftButton",
                "interactions": "",
                "processors": "",
                "groups": "Keyboard&Mouse",
                "action": "Attack",
                "isComposite": False,
                "isPartOfComposite": False
            })
        
        # Save input actions
        settings_path = project_root / "Assets" / "Settings"
        settings_path.mkdir(parents=True, exist_ok=True)
        
        input_actions_path = settings_path / "InputActions.inputactions"
        input_actions_path.write_text(json.dumps(actions, indent=2))
        
        return str(input_actions_path)
