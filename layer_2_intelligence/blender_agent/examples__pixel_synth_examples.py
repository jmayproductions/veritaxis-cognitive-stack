"""
PixelSynth Example Workflows
=============================

Real-world usage examples for PixelSynthCaptureModule.
"""

# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: Quick Sprite Sheet for 2D Platformer
# ═══════════════════════════════════════════════════════════════════════════

def example_platformer_sprites():
    """Generate sprite sheets for a 2D platformer character"""
    from blender_agent.core.agent import BlenderAgent
    
    agent = BlenderAgent()
    module = agent.get_module("pixel_synth_capture")
    
    # Step 1: Configure pixel-perfect pipeline
    pipeline = module.configure_pixel_pipeline({
        "resolution_x": 64,
        "resolution_y": 64,
        "pixel_scale": 4,  # Final output: 256x256
        "disable_antialiasing": True,
        "disable_motion_blur": True,
        "background_mode": "transparent",
        "render_engine": "BLENDER_WORKBENCH"
    })
    
    print(f"✅ Pipeline configured: {pipeline['pipeline_id']}")
    
    # Step 2: Build side-scroller camera rig
    rig = module.build_camera_rig({
        "rig_name": "platformer_rig",
        "preset": "side_scroller_lr",
        "target_object": "Player_Character",
        "distance": 8.0,
        "lock_cameras": True
    })
    
    print(f"✅ Camera rig built: {rig['camera_count']} cameras")
    
    # Step 3: Capture idle animation
    idle_result = module.capture_sprite_sheet({
        "object_name": "Player_Character",
        "action_name": "Idle",
        "rig_name": "platformer_rig",
        "output_dir": "S:/GameAssets/Player/idle",
        "frame_start": 1,
        "frame_end": 12,
        "columns": 12,
        "padding": 0,
        "generate_gif": True,
        "metadata_verbosity": "standard"
    })
    
    print(f"✅ Idle animation: {idle_result['frame_count']} frames")
    
    # Step 4: Capture walk animation
    walk_result = module.capture_sprite_sheet({
        "object_name": "Player_Character",
        "action_name": "Walk",
        "rig_name": "platformer_rig",
        "output_dir": "S:/GameAssets/Player/walk",
        "frame_start": 1,
        "frame_end": 8,
        "columns": 8,
        "generate_gif": True
    })
    
    print(f"✅ Walk animation: {walk_result['frame_count']} frames")
    print(f"📦 Ready for Unity/Godot import!")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: Isometric Game Dataset (Multiple Characters)
# ═══════════════════════════════════════════════════════════════════════════

def example_isometric_dataset():
    """Generate full dataset for isometric game"""
    import json
    from pathlib import Path
    
    from blender_agent.core.agent import BlenderAgent
    
    agent = BlenderAgent()
    module = agent.get_module("pixel_synth_capture")
    
    # Define characters to process
    characters = [
        {
            "asset_id": "warrior_001",
            "object_name": "Warrior_Rig",
            "animations": [
                {"action_name": "Idle", "frame_start": 1, "frame_end": 20, "label": "idle"},
                {"action_name": "Walk", "frame_start": 1, "frame_end": 16, "label": "walk"},
                {"action_name": "Attack", "frame_start": 1, "frame_end": 12, "label": "attack"},
                {"action_name": "Die", "frame_start": 1, "frame_end": 24, "label": "death"},
            ]
        },
        {
            "asset_id": "mage_001",
            "object_name": "Mage_Rig",
            "animations": [
                {"action_name": "Idle", "frame_start": 1, "frame_end": 24, "label": "idle"},
                {"action_name": "Walk", "frame_start": 1, "frame_end": 16, "label": "walk"},
                {"action_name": "CastSpell", "frame_start": 1, "frame_end": 20, "label": "spell"},
            ]
        }
    ]
    
    # Process each character
    for char in characters:
        dataset_request = {
            "asset_id": char["asset_id"],
            "object_name": char["object_name"],
            "animations": char["animations"],
            "camera_rig_preset": "isometric_true",  # 8 isometric angles
            "output_root": f"S:/IsometricGame/Characters/{char['asset_id']}",
            "pipeline_config": {
                "resolution_x": 128,
                "resolution_y": 128,
                "pixel_scale": 2,
                "disable_antialiasing": True,
                "background_mode": "transparent",
                "render_engine": "BLENDER_WORKBENCH"
            },
            "validate_all_loops": True,
            "generate_sprite_sheets": True,
            "generate_gifs": True,
            "metadata_verbosity": "full"
        }
        
        print(f"\n🎮 Processing {char['asset_id']}...")
        result = module.generate_pixel_dataset(dataset_request)
        
        if result['success']:
            print(f"  ✅ Complete: {result['total_images']} images")
            print(f"  📄 Manifest: {result['dataset_manifest']}")
        else:
            print(f"  ❌ Failed: {result['errors']}")
    
    print("\n🎉 All characters processed!")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 3: ML Training Dataset (Pose Estimation)
# ═══════════════════════════════════════════════════════════════════════════

def example_ml_pose_dataset():
    """Generate ML training dataset for pose estimation"""
    from blender_agent.core.agent import BlenderAgent
    
    agent = BlenderAgent()
    module = agent.get_module("pixel_synth_capture")
    
    # High-resolution, multi-angle capture for ML
    dataset_request = {
        "asset_id": "human_rigged_001",
        "object_name": "Human_Armature",
        "animations": [
            {"action_name": "Walk_Cycle", "frame_start": 1, "frame_end": 30},
            {"action_name": "Run_Cycle", "frame_start": 1, "frame_end": 20},
            {"action_name": "Jump", "frame_start": 1, "frame_end": 40},
            {"action_name": "Wave", "frame_start": 1, "frame_end": 60},
            {"action_name": "Sit_Down", "frame_start": 1, "frame_end": 50},
        ],
        "camera_rig_preset": "orbital_turntable",  # 31 angles for 3D reconstruction
        "output_root": "S:/ML_Datasets/human_pose_001",
        "pipeline_config": {
            "resolution_x": 512,
            "resolution_y": 512,
            "pixel_scale": 1,  # No upscaling for ML
            "disable_antialiasing": False,  # Allow AA for ML training
            "background_mode": "solid_color",
            "background_color": [0.0, 1.0, 0.0],  # Green screen for segmentation
            "render_engine": "BLENDER_EEVEE"
        },
        "validate_all_loops": False,  # ML doesn't require loops
        "generate_sprite_sheets": False,
        "generate_gifs": False,
        "include_bone_transforms": True,  # Critical for pose estimation
        "metadata_verbosity": "full"
    }
    
    print("🤖 Generating ML training dataset...")
    result = module.generate_pixel_dataset(dataset_request)
    
    if result['success']:
        print(f"✅ Dataset complete!")
        print(f"   Total images: {result['total_images']}")
        print(f"   Animations: {result['total_animations']}")
        print(f"   Manifest: {result['dataset_manifest']}")
        print(f"\n📊 Ready for PyTorch/TensorFlow training!")
    else:
        print(f"❌ Dataset generation failed: {result['errors']}")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 4: Custom Camera Rig for Tactical RPG
# ═══════════════════════════════════════════════════════════════════════════

def example_tactical_rpg_custom_rig():
    """Custom camera rig for tactical RPG (Fire Emblem style)"""
    import math
    from blender_agent.core.agent import BlenderAgent
    
    agent = BlenderAgent()
    module = agent.get_module("pixel_synth_capture")
    
    # Step 1: Configure pipeline
    module.configure_pixel_pipeline({
        "resolution_x": 96,
        "resolution_y": 96,
        "pixel_scale": 2,
        "background_mode": "transparent"
    })
    
    # Step 2: Build custom tactical camera rig
    # (Elevated orthographic view with slight angle variation)
    custom_cameras = []
    
    for i in range(4):
        angle_deg = i * 90  # 4 cardinal directions
        elevation = 60  # High elevation for tactical view
        distance = 12.0
        
        angle_rad = math.radians(angle_deg)
        elev_rad = math.radians(elevation)
        
        x = distance * math.cos(angle_rad) * math.cos(elev_rad)
        y = distance * math.sin(angle_rad) * math.cos(elev_rad)
        z = distance * math.sin(elev_rad)
        
        custom_cameras.append({
            "name": f"tactical_{i:02d}",
            "location": [x, y, z],
            "rotation": [math.radians(90 - elevation), 0.0, angle_rad],
            "orthographic": True,
            "ortho_scale": 8.0
        })
    
    rig_result = module.build_camera_rig({
        "rig_name": "tactical_rig",
        "target_object": "Unit_Armature",
        "custom_cameras": custom_cameras,
        "lock_cameras": True
    })
    
    print(f"✅ Tactical camera rig built: {rig_result['camera_count']} cameras")
    
    # Step 3: Capture unit animations
    for anim in ["Idle", "Move", "AttackMelee", "AttackRanged", "TakeDamage", "Victory"]:
        result = module.capture_sprite_sheet({
            "object_name": "Unit_Armature",
            "action_name": anim,
            "rig_name": "tactical_rig",
            "output_dir": f"S:/TacticalRPG/Units/Knight/{anim.lower()}",
            "frame_start": 1,
            "frame_end": 16,
            "columns": 4,
            "generate_gif": True
        })
        
        print(f"  ✅ {anim}: {result['frame_count']} frames")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 5: Animation Loop Validation & Auto-Fix
# ═══════════════════════════════════════════════════════════════════════════

def example_loop_validation():
    """Validate and fix animation loops"""
    from blender_agent.core.agent import BlenderAgent
    
    agent = BlenderAgent()
    module = agent.get_module("pixel_synth_capture")
    
    animations_to_check = ["Idle", "Walk", "Run", "Swim"]
    
    for anim in animations_to_check:
        print(f"\n🔍 Validating {anim} loop...")
        
        result = module.validate_animation_loop({
            "object_name": "Character_Rig",
            "action_name": anim,
            "tolerance": 0.001,
            "check_bones": True,
            "fix_if_broken": True  # Auto-fix enabled
        })
        
        if result['is_valid']:
            print(f"  ✅ {anim} loops perfectly (delta={result['delta_max']:.6f})")
        else:
            print(f"  ⚠️  {anim} loop broken (delta={result['delta_max']:.6f})")
            
            if result['broken_bones']:
                print(f"  📋 Broken bones:")
                for bone in result['broken_bones']:
                    print(f"     - {bone['bone']}: loc={bone['location_delta']:.6f}, rot={bone['rotation_delta']:.6f}")
            
            # Auto-fix was applied
            print(f"  🔧 Auto-fix applied - re-validate:")
            
            recheck = module.validate_animation_loop({
                "object_name": "Character_Rig",
                "action_name": anim,
                "tolerance": 0.001,
                "check_bones": True,
                "fix_if_broken": False
            })
            
            if recheck['is_valid']:
                print(f"  ✅ Fixed! Loop now perfect.")
            else:
                print(f"  ❌ Manual correction required.")


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 6: Batch Processing Multiple Blend Files
# ═══════════════════════════════════════════════════════════════════════════

def example_batch_processing():
    """Batch process multiple .blend files"""
    from pathlib import Path
    from blender_agent.core.agent import BlenderAgent
    
    blend_files = [
        "S:/Assets/Characters/hero_001.blend",
        "S:/Assets/Characters/hero_002.blend",
        "S:/Assets/Characters/villain_001.blend",
        "S:/Assets/Characters/npc_merchant.blend",
    ]
    
    for blend_path in blend_files:
        print(f"\n📂 Processing {Path(blend_path).name}...")
        
        # Create agent instance for this file
        agent = BlenderAgent()
        agent.load_blend_file(blend_path)
        
        module = agent.get_module("pixel_synth_capture")
        
        # Standard sprite generation
        dataset_request = {
            "asset_id": Path(blend_path).stem,
            "object_name": "Armature",  # Assume standard naming
            "animations": [
                {"action_name": "Idle", "frame_start": 1, "frame_end": 20},
                {"action_name": "Walk", "frame_start": 1, "frame_end": 16},
            ],
            "camera_rig_preset": "eight_direction",
            "output_root": f"S:/Output/{Path(blend_path).stem}",
            "pipeline_config": {
                "resolution_x": 64,
                "resolution_y": 64,
                "pixel_scale": 4
            },
            "generate_sprite_sheets": True,
            "generate_gifs": True
        }
        
        result = module.generate_pixel_dataset(dataset_request)
        
        if result['success']:
            print(f"  ✅ Complete: {result['total_images']} images")
        else:
            print(f"  ❌ Failed: {result['errors']}")


# ═══════════════════════════════════════════════════════════════════════════
# MAIN - Run Examples
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    
    examples = {
        "1": ("Platformer Sprites", example_platformer_sprites),
        "2": ("Isometric Dataset", example_isometric_dataset),
        "3": ("ML Pose Dataset", example_ml_pose_dataset),
        "4": ("Tactical RPG Custom Rig", example_tactical_rpg_custom_rig),
        "5": ("Loop Validation", example_loop_validation),
        "6": ("Batch Processing", example_batch_processing),
    }
    
    if len(sys.argv) > 1:
        choice = sys.argv[1]
        if choice in examples:
            name, func = examples[choice]
            print(f"\n{'='*60}")
            print(f"EXAMPLE {choice}: {name}")
            print(f"{'='*60}\n")
            func()
        else:
            print("Invalid example number")
    else:
        print("\nPixelSynth Example Workflows")
        print("="*60)
        for num, (name, _) in examples.items():
            print(f"  {num}. {name}")
        print("\nUsage: python pixel_synth_examples.py <example_number>")
