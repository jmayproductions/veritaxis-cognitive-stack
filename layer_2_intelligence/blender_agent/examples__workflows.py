"""
Blender Agent Example Commands
===============================

Example batch command files for common workflows.
"""

# Example 1: Basic sprite sheet generation
SPRITE_SHEET_WORKFLOW = [
    {
        "command": "scene.create_scene",
        "params": {"name": "SpriteScene", "clear_existing": True}
    },
    {
        "command": "scene.create_primitive",
        "params": {"type": "CUBE", "name": "Character", "size": 1.0}
    },
    {
        "command": "material.create_procedural_material",
        "params": {"name": "CharMat", "preset": "CHECKER", "object_name": "Character"}
    },
    {
        "command": "render.configure_pixel_art",
        "params": {"resolution": [64, 64], "scale_factor": 1, "transparent_background": True}
    },
    {
        "command": "camera_array.create_camera_array",
        "params": {"preset": "SPRITE_8", "target": "Character", "distance": 3.0}
    },
    {
        "command": "render.render_from_cameras",
        "params": {"output_dir": "./sprites/", "cameras": "all"}
    }
]

# Example 2: Turntable animation
TURNTABLE_WORKFLOW = [
    {
        "command": "scene.create_scene",
        "params": {"name": "TurntableScene"}
    },
    {
        "command": "asset_import.import_model",
        "params": {"file_path": "./models/character.fbx"}
    },
    {
        "command": "dataset_capture.generate_turntable",
        "params": {
            "object_name": "character",
            "output_path": "./turntable/",
            "frames": 36,
            "camera_distance": 5.0
        }
    }
]

# Example 3: Animation dataset
ANIMATION_DATASET_WORKFLOW = [
    {
        "command": "scene.create_scene",
        "params": {"name": "AnimScene"}
    },
    {
        "command": "scene.create_primitive",
        "params": {"type": "CUBE", "name": "AnimCube"}
    },
    {
        "command": "animation.create_animation_loop",
        "params": {
            "object_name": "AnimCube",
            "loop_type": "BOUNCE",
            "frame_start": 1,
            "frame_end": 24,
            "axis": "Z",
            "amplitude": 1.0
        }
    },
    {
        "command": "camera_array.create_camera_array",
        "params": {"preset": "ISOMETRIC_8", "target": "AnimCube"}
    },
    {
        "command": "dataset_capture.generate_animation_dataset",
        "params": {
            "object_name": "AnimCube",
            "output_dir": "./animation_dataset/",
            "cameras": "all",
            "frame_start": 1,
            "frame_end": 24
        }
    }
]

# Example 4: Pose variation dataset (for ML training)
POSE_DATASET_WORKFLOW = [
    {
        "command": "scene.create_scene",
        "params": {"name": "PoseScene"}
    },
    {
        "command": "asset_import.import_model",
        "params": {"file_path": "./models/rigged_character.fbx"}
    },
    {
        "command": "dataset_capture.generate_pose_dataset",
        "params": {
            "object_name": "Armature",
            "output_dir": "./pose_dataset/",
            "poses": [
                {"name": "idle", "bone_rotations": {"spine": [0, 0, 0], "arm.L": [0, 0, 30]}},
                {"name": "walk1", "bone_rotations": {"spine": [0, 0, 5], "leg.L": [30, 0, 0]}},
                {"name": "walk2", "bone_rotations": {"spine": [0, 0, -5], "leg.R": [30, 0, 0]}}
            ],
            "camera_preset": "SPRITE_8",
            "resolution": [128, 128]
        }
    }
]

# Example 5: Pixel art game asset
PIXEL_ART_WORKFLOW = [
    {
        "command": "scene.create_scene",
        "params": {"name": "PixelScene"}
    },
    {
        "command": "pixel_shader.setup_pixel_scene",
        "params": {"resolution": [32, 32], "scale_factor": 4}
    },
    {
        "command": "pixel_shader.create_color_palette",
        "params": {
            "name": "GameBoy",
            "colors": [
                [0.06, 0.22, 0.06, 1.0],
                [0.19, 0.38, 0.19, 1.0],
                [0.55, 0.67, 0.06, 1.0],
                [0.61, 0.74, 0.06, 1.0]
            ],
            "generate_materials": True
        }
    },
    {
        "command": "scene.create_primitive",
        "params": {"type": "CUBE", "name": "Block", "size": 1.0}
    },
    {
        "command": "material.assign_material",
        "params": {"object_name": "Block", "material_name": "GameBoy_02"}
    },
    {
        "command": "render.render_frame",
        "params": {"output_path": "./pixel_art/block.png"}
    }
]


def get_workflow(name: str) -> list:
    """Get a predefined workflow by name."""
    workflows = {
        "sprite_sheet": SPRITE_SHEET_WORKFLOW,
        "turntable": TURNTABLE_WORKFLOW,
        "animation_dataset": ANIMATION_DATASET_WORKFLOW,
        "pose_dataset": POSE_DATASET_WORKFLOW,
        "pixel_art": PIXEL_ART_WORKFLOW
    }
    return workflows.get(name, [])


def list_workflows() -> list:
    """List available workflow names."""
    return ["sprite_sheet", "turntable", "animation_dataset", "pose_dataset", "pixel_art"]
