"""
Unity AR/VR Intelligence Engine

Main orchestrator for adding XR capabilities to Unity projects.
Integrates with unity_implementation_intelligence (Module #158).
"""

import os
import json
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional
from enum import Enum
from pathlib import Path

from .generators.xr_generator import (
    XRGenerator, XRPlatform, InteractionType, XRScript
)
from .systems.scene_system import (
    VRSceneSystem, SceneType, LocomotionMode, SceneConfig
)


@dataclass
class XRProjectConfig:
    """Configuration for XR project generation"""
    project_name: str
    platform: XRPlatform = XRPlatform.UNIVERSAL
    scene_type: SceneType = SceneType.ROOM_SCALE
    
    # Interaction
    enable_hand_tracking: bool = True
    enable_controllers: bool = True
    enable_gaze: bool = False
    
    # Locomotion
    locomotion_modes: List[LocomotionMode] = None
    
    # Features
    enable_spatial_audio: bool = True
    enable_comfort_mode: bool = True
    enable_passthrough: bool = False
    enable_boundary: bool = True
    
    # Platform-specific
    target_quest: bool = False
    target_vision_pro: bool = False
    target_steamvr: bool = False
    target_ar_mobile: bool = False
    
    def __post_init__(self):
        if self.locomotion_modes is None:
            self.locomotion_modes = [
                LocomotionMode.TELEPORT,
                LocomotionMode.CONTINUOUS,
                LocomotionMode.SNAP_TURN
            ]
        
        # Auto-detect platform from targets
        if self.target_quest:
            self.platform = XRPlatform.QUEST
        elif self.target_vision_pro:
            self.platform = XRPlatform.VISION_PRO
        elif self.target_steamvr:
            self.platform = XRPlatform.STEAMVR
        elif self.target_ar_mobile:
            self.platform = XRPlatform.AR_FOUNDATION


@dataclass
class XRProjectResult:
    """Result from XR project generation"""
    success: bool
    project_path: str
    scripts_generated: List[str]
    platform: XRPlatform
    features_enabled: List[str]
    errors: List[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)


class UnityXREngine:
    """
    Main engine for Unity XR/AR/VR project generation.
    
    Capabilities:
    1. Add XR to existing Unity project (from Module #158)
    2. Generate XR project from scratch
    3. Multi-platform support (Quest, Vision Pro, SteamVR, AR)
    4. Complete scene setup (room-scale, passthrough, spatial audio)
    """
    
    def __init__(self):
        self.xr_generator = XRGenerator()
        self.scene_system = VRSceneSystem()
        self.generated_scripts: List[XRScript] = []
    
    def add_xr_to_project(
        self,
        base_project_path: str,
        config: XRProjectConfig
    ) -> XRProjectResult:
        """
        Add XR capabilities to existing Unity project.
        
        Args:
            base_project_path: Path to existing Unity project (from Module #158)
            config: XR configuration
        
        Returns:
            XRProjectResult with generated files
        """
        
        print(f"Adding XR to project: {base_project_path}")
        print(f"Platform: {config.platform.value}")
        
        errors = []
        features_enabled = []
        self.generated_scripts = []
        
        # Validate base project
        if not os.path.exists(base_project_path):
            errors.append(f"Project path does not exist: {base_project_path}")
            return XRProjectResult(
                success=False,
                project_path=base_project_path,
                scripts_generated=[],
                platform=config.platform,
                features_enabled=[],
                errors=errors
            )
        
        # Create XR scripts directory
        xr_scripts_dir = os.path.join(base_project_path, "Assets", "Scripts", "XR")
        os.makedirs(xr_scripts_dir, exist_ok=True)
        
        try:
            # 1. Generate XR rig
            print("Generating XR rig...")
            interaction_types = []
            if config.enable_hand_tracking:
                interaction_types.append(InteractionType.HAND_TRACKING)
                features_enabled.append("Hand Tracking")
            if config.enable_controllers:
                interaction_types.append(InteractionType.CONTROLLER)
                features_enabled.append("Controllers")
            if config.enable_gaze:
                interaction_types.append(InteractionType.GAZE)
                features_enabled.append("Gaze Interaction")
            
            xr_rig = self.xr_generator.generate_xr_rig(
                project_name=config.project_name,
                platform=config.platform,
                interaction_types=interaction_types,
                enable_locomotion=len(config.locomotion_modes) > 0
            )
            self.generated_scripts.append(xr_rig)
            
            # 2. Generate grabbable objects
            print("Generating interactable objects...")
            grabbable = self.xr_generator.generate_interactable_object(
                project_name=config.project_name,
                object_type="grabbable",
                enable_physics=True,
                enable_haptics=True
            )
            self.generated_scripts.append(grabbable)
            
            button = self.xr_generator.generate_interactable_object(
                project_name=config.project_name,
                object_type="button",
                enable_physics=False,
                enable_haptics=True
            )
            self.generated_scripts.append(button)
            features_enabled.append("Interactable Objects")
            
            # 3. Generate hand tracking (if enabled)
            if config.enable_hand_tracking:
                print("Generating hand tracking...")
                hand_interaction = self.xr_generator.generate_hand_interaction(
                    project_name=config.project_name,
                    enable_pinch=True,
                    enable_gestures=True
                )
                self.generated_scripts.append(hand_interaction)
            
            # 4. Generate AR features (if platform supports)
            if config.platform in [XRPlatform.AR_FOUNDATION, XRPlatform.VISION_PRO]:
                print("Generating AR features...")
                ar_plane = self.xr_generator.generate_ar_plane_detection(
                    project_name=config.project_name,
                    enable_placement=True,
                    visualize_planes=True
                )
                self.generated_scripts.append(ar_plane)
                features_enabled.append("AR Plane Detection")
            
            # 5. Generate scene systems
            print("Generating scene systems...")
            scene_config = SceneConfig(
                scene_type=config.scene_type,
                enable_boundary=config.enable_boundary,
                enable_spatial_audio=config.enable_spatial_audio,
                enable_comfort_mode=config.enable_comfort_mode,
                locomotion_modes=config.locomotion_modes,
                enable_passthrough=config.enable_passthrough
            )
            
            # Room-scale setup
            if config.scene_type == SceneType.ROOM_SCALE:
                room_scale = self.scene_system.generate_room_scale_setup(
                    project_name=config.project_name,
                    config=scene_config
                )
                self.generated_scripts.append(room_scale)
                features_enabled.append("Room-Scale VR")
            
            # Spatial audio
            if config.enable_spatial_audio:
                spatial_audio = self.scene_system.generate_spatial_audio_system(
                    project_name=config.project_name
                )
                self.generated_scripts.append(spatial_audio)
                features_enabled.append("Spatial Audio")
            
            # Comfort settings
            if config.enable_comfort_mode:
                comfort = self.scene_system.generate_comfort_settings(
                    project_name=config.project_name
                )
                self.generated_scripts.append(comfort)
                features_enabled.append("Comfort Mode")
            
            # Passthrough/MR
            if config.enable_passthrough:
                passthrough = self.scene_system.generate_passthrough_system(
                    project_name=config.project_name
                )
                self.generated_scripts.append(passthrough)
                features_enabled.append("Passthrough/MR")
            
            # Locomotion
            if len(config.locomotion_modes) > 0:
                locomotion = self.scene_system.generate_locomotion_system(
                    project_name=config.project_name,
                    modes=config.locomotion_modes
                )
                self.generated_scripts.append(locomotion)
                features_enabled.append(f"Locomotion ({len(config.locomotion_modes)} modes)")
            
            # 6. Write all scripts to disk
            print(f"Writing {len(self.generated_scripts)} scripts to disk...")
            scripts_written = self._write_scripts(xr_scripts_dir)
            
            # 7. Generate XR scene setup
            print("Generating XR scene setup...")
            self._generate_scene_setup(base_project_path, config)
            
            # 8. Generate package manifest updates
            print("Updating package manifest...")
            self._update_package_manifest(base_project_path, config)
            
            # 9. Generate README
            self._generate_xr_readme(base_project_path, config, features_enabled)
            
            print(f"✅ XR integration complete!")
            print(f"   Platform: {config.platform.value}")
            print(f"   Scripts: {len(scripts_written)}")
            print(f"   Features: {', '.join(features_enabled)}")
            
            return XRProjectResult(
                success=True,
                project_path=base_project_path,
                scripts_generated=scripts_written,
                platform=config.platform,
                features_enabled=features_enabled,
                errors=None
            )
        
        except Exception as e:
            errors.append(f"XR generation failed: {str(e)}")
            return XRProjectResult(
                success=False,
                project_path=base_project_path,
                scripts_generated=[],
                platform=config.platform,
                features_enabled=features_enabled,
                errors=errors
            )
    
    def generate_xr_project(
        self,
        output_dir: str,
        config: XRProjectConfig
    ) -> XRProjectResult:
        """
        Generate standalone XR project from scratch.
        
        Args:
            output_dir: Directory to create project in
            config: XR configuration
        
        Returns:
            XRProjectResult with generated files
        """
        
        print(f"Generating XR project: {config.project_name}")
        
        # Create project directory
        project_path = os.path.join(output_dir, config.project_name)
        os.makedirs(project_path, exist_ok=True)
        
        # Create Unity project structure
        self._create_unity_project_structure(project_path)
        
        # Add XR to project
        return self.add_xr_to_project(project_path, config)
    
    def _write_scripts(self, output_dir: str) -> List[str]:
        """Write generated scripts to disk"""
        
        written = []
        
        for script in self.generated_scripts:
            # Create file content
            content = f"""using {';'.join(['using ' + dep for dep in script.dependencies])};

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
    
    def _create_unity_project_structure(self, project_path: str):
        """Create basic Unity project structure"""
        
        # Create directories
        dirs = [
            "Assets",
            "Assets/Scripts",
            "Assets/Scripts/XR",
            "Assets/Scenes",
            "Assets/Prefabs",
            "Assets/Materials",
            "Packages",
            "ProjectSettings"
        ]
        
        for dir_path in dirs:
            os.makedirs(os.path.join(project_path, dir_path), exist_ok=True)
    
    def _generate_scene_setup(self, project_path: str, config: XRProjectConfig):
        """Generate Unity scene setup instructions"""
        
        scene_setup = {
            "scene_name": f"{config.project_name}_XR",
            "platform": config.platform.value,
            "components": {
                "xr_rig": {
                    "prefab": "XR Origin (XR Rig)",
                    "scripts": ["XRRigSetup"]
                },
                "locomotion": {
                    "scripts": ["LocomotionSystem"],
                    "modes": [mode.value for mode in config.locomotion_modes]
                },
                "spatial_audio": {
                    "enabled": config.enable_spatial_audio,
                    "scripts": ["SpatialAudioSystem"] if config.enable_spatial_audio else []
                },
                "comfort": {
                    "enabled": config.enable_comfort_mode,
                    "scripts": ["VRComfortSettings"] if config.enable_comfort_mode else []
                }
            }
        }
        
        scene_path = os.path.join(project_path, "Assets", "Scenes", "XR_SETUP.json")
        with open(scene_path, 'w', encoding='utf-8') as f:
            json.dump(scene_setup, f, indent=2)
    
    def _update_package_manifest(self, project_path: str, config: XRProjectConfig):
        """Update Unity package manifest with XR packages"""
        
        packages = {
            "dependencies": {
                "com.unity.xr.interaction.toolkit": "2.5.2",
                "com.unity.xr.core-utils": "2.2.3",
                "com.unity.xr.management": "4.4.0"
            }
        }
        
        # Platform-specific packages
        if config.platform == XRPlatform.QUEST:
            packages["dependencies"]["com.unity.xr.oculus"] = "4.1.2"
        elif config.platform == XRPlatform.AR_FOUNDATION:
            packages["dependencies"]["com.unity.xr.arfoundation"] = "5.1.0"
            packages["dependencies"]["com.unity.xr.arkit"] = "5.1.0"
            packages["dependencies"]["com.unity.xr.arcore"] = "5.1.0"
        elif config.platform == XRPlatform.STEAMVR:
            packages["dependencies"]["com.unity.xr.openxr"] = "1.9.1"
        
        manifest_path = os.path.join(project_path, "Packages", "manifest.json")
        
        # Read existing manifest if it exists
        if os.path.exists(manifest_path):
            with open(manifest_path, 'r', encoding='utf-8') as f:
                existing = json.load(f)
            
            # Merge dependencies
            existing.setdefault("dependencies", {}).update(packages["dependencies"])
            packages = existing
        
        # Write updated manifest
        with open(manifest_path, 'w', encoding='utf-8') as f:
            json.dump(packages, f, indent=2)
    
    def _generate_xr_readme(
        self,
        project_path: str,
        config: XRProjectConfig,
        features: List[str]
    ):
        """Generate README for XR project"""
        
        platform_setup = {
            XRPlatform.QUEST: """
## Meta Quest Setup

1. Install Oculus XR Plugin via Package Manager
2. Enable Oculus in XR Plug-in Management
3. Set Android build target
4. Configure player settings:
   - Minimum API Level: Android 10.0 (API 29)
   - Install Location: Auto
   - Graphics API: Vulkan
5. Build and deploy to Quest device
""",
            XRPlatform.VISION_PRO: """
## Apple Vision Pro Setup

1. Install visionOS platform support
2. Enable visionOS in XR Plug-in Management
3. Set build target to visionOS
4. Configure player settings:
   - Minimum visionOS Version: 1.0
   - Enable spatial computing
5. Build and deploy to Vision Pro
""",
            XRPlatform.STEAMVR: """
## SteamVR Setup

1. Install OpenXR Plugin via Package Manager
2. Enable OpenXR in XR Plug-in Management
3. Select SteamVR as interaction profile
4. Ensure SteamVR is installed and running
5. Build for Windows standalone
""",
            XRPlatform.AR_FOUNDATION: """
## AR Foundation Setup

1. Install AR Foundation packages
2. Install ARKit XR Plugin (iOS) or ARCore XR Plugin (Android)
3. Enable respective plugin in XR Plug-in Management
4. Configure player settings:
   - iOS: Camera Usage Description
   - Android: ARCore Required/Optional
5. Build for mobile platform
"""
        }
        
        readme = f"""# {config.project_name} - XR Project

Generated by Unity AR/VR Intelligence (Module #161)

## Platform

**Target Platform:** {config.platform.value}

## Features Enabled

{chr(10).join([f'- {feature}' for feature in features])}

## Scene Type

**Scene Configuration:** {config.scene_type.value}

## Locomotion Modes

{chr(10).join([f'- {mode.value}' for mode in config.locomotion_modes])}

{platform_setup.get(config.platform, '')}

## XR Components

### XR Rig

The project includes a fully configured XR rig with:
- Camera rig with head tracking
- Controller support ({config.enable_controllers})
- Hand tracking support ({config.enable_hand_tracking})
- Gaze interaction ({config.enable_gaze})

### Interaction System

- Grabbable objects with physics
- Pressable VR buttons
- Custom interactables

### Scene Systems

- Room-scale boundary system: {config.enable_boundary}
- Spatial audio: {config.enable_spatial_audio}
- Comfort mode (vignette): {config.enable_comfort_mode}
- Passthrough/MR: {config.enable_passthrough}

## Quick Start

1. Open Unity project
2. Load `Scenes/XR_SETUP.json` for scene configuration
3. Add XR Origin to scene
4. Attach generated scripts to GameObjects
5. Build and deploy to target platform

## Testing in Editor

For Quest/SteamVR:
1. Enable XR Device Simulator in XR Interaction Toolkit
2. Use keyboard/mouse to simulate VR input
3. Press Play in Unity Editor

## Performance Optimization

- Target 90 FPS (Quest) or 120 FPS (Vision Pro)
- Use single-pass stereo rendering
- Enable fixed foveated rendering (mobile)
- Optimize draw calls and batching

## Support

For issues or questions, refer to:
- Unity XR Interaction Toolkit documentation
- Platform-specific SDKs (Oculus, visionOS, OpenXR)

---

Generated: {config.project_name}
Platform: {config.platform.value}
Module: #161 Unity AR/VR Intelligence
"""
        
        readme_path = os.path.join(project_path, "XR_README.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme)


# Convenience functions for quick XR project generation

def quick_quest_project(project_name: str, output_dir: str) -> XRProjectResult:
    """Generate Meta Quest VR project"""
    
    config = XRProjectConfig(
        project_name=project_name,
        platform=XRPlatform.QUEST,
        target_quest=True,
        enable_hand_tracking=True,
        enable_controllers=True,
        locomotion_modes=[LocomotionMode.TELEPORT, LocomotionMode.SNAP_TURN]
    )
    
    engine = UnityXREngine()
    return engine.generate_xr_project(output_dir, config)


def quick_vision_pro_project(project_name: str, output_dir: str) -> XRProjectResult:
    """Generate Apple Vision Pro spatial computing project"""
    
    config = XRProjectConfig(
        project_name=project_name,
        platform=XRPlatform.VISION_PRO,
        target_vision_pro=True,
        enable_hand_tracking=True,
        enable_gaze=True,
        enable_controllers=False,
        enable_passthrough=True,
        scene_type=SceneType.MIXED_REALITY
    )
    
    engine = UnityXREngine()
    return engine.generate_xr_project(output_dir, config)


def quick_ar_mobile_project(project_name: str, output_dir: str) -> XRProjectResult:
    """Generate mobile AR project (iOS/Android)"""
    
    config = XRProjectConfig(
        project_name=project_name,
        platform=XRPlatform.AR_FOUNDATION,
        target_ar_mobile=True,
        enable_hand_tracking=False,
        enable_controllers=False,
        enable_gaze=False,
        locomotion_modes=[],  # AR uses real-world movement
        scene_type=SceneType.MIXED_REALITY
    )
    
    engine = UnityXREngine()
    return engine.generate_xr_project(output_dir, config)
