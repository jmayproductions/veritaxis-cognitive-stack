"""
Unity AR/VR Intelligence - Quick Start Examples

Complete working examples for:
1. Add VR to existing Unity project
2. Add AR to existing Unity project  
3. Generate Quest VR game from scratch
4. Generate Vision Pro spatial app
5. Generate mobile AR app
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from engine import (
    UnityXREngine, XRProjectConfig, XRPlatform,
    SceneType, LocomotionMode,
    quick_quest_project, quick_vision_pro_project, quick_ar_mobile_project
)


def example_1_add_vr_to_existing_project():
    """
    Example 1: Add VR to existing Unity project from Module #158
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Add VR to Existing Unity Project")
    print("="*60 + "\n")
    
    # Configuration
    base_project = "C:/Projects/MyUnityGame"  # From Module #158
    
    config = XRProjectConfig(
        project_name="MyUnityGame",
        platform=XRPlatform.QUEST,
        scene_type=SceneType.ROOM_SCALE,
        
        # Interaction
        enable_hand_tracking=True,
        enable_controllers=True,
        enable_gaze=False,
        
        # Locomotion
        locomotion_modes=[
            LocomotionMode.TELEPORT,
            LocomotionMode.CONTINUOUS,
            LocomotionMode.SNAP_TURN
        ],
        
        # Features
        enable_spatial_audio=True,
        enable_comfort_mode=True,
        enable_boundary=True,
        enable_passthrough=False
    )
    
    # Add XR
    engine = UnityXREngine()
    result = engine.add_xr_to_project(base_project, config)
    
    # Display results
    if result.success:
        print(f"\n✅ XR integration successful!")
        print(f"   Project: {result.project_path}")
        print(f"   Platform: {result.platform.value}")
        print(f"   Scripts: {len(result.scripts_generated)}")
        print(f"   Features: {', '.join(result.features_enabled)}")
    else:
        print(f"\n❌ XR integration failed:")
        for error in result.errors:
            print(f"   - {error}")
    
    return result


def example_2_add_ar_to_existing_project():
    """
    Example 2: Add AR to existing Unity project
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Add AR to Existing Unity Project")
    print("="*60 + "\n")
    
    base_project = "C:/Projects/MyUnityApp"
    
    config = XRProjectConfig(
        project_name="MyUnityApp",
        platform=XRPlatform.AR_FOUNDATION,
        scene_type=SceneType.MIXED_REALITY,
        
        # AR uses spatial touch instead of controllers
        enable_hand_tracking=False,
        enable_controllers=False,
        enable_gaze=False,
        
        # No locomotion in AR (uses real-world movement)
        locomotion_modes=[],
        
        # AR features
        enable_spatial_audio=True,
        enable_comfort_mode=False,
        enable_boundary=False,
        enable_passthrough=True  # Camera passthrough
    )
    
    engine = UnityXREngine()
    result = engine.add_xr_to_project(base_project, config)
    
    if result.success:
        print(f"\n✅ AR integration successful!")
        print(f"   Platform: iOS ARKit / Android ARCore")
        print(f"   Features: {', '.join(result.features_enabled)}")
    else:
        print(f"\n❌ AR integration failed: {result.errors}")
    
    return result


def example_3_generate_quest_vr_game():
    """
    Example 3: Generate Meta Quest VR game from scratch
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 3: Generate Quest VR Game From Scratch")
    print("="*60 + "\n")
    
    output_dir = "C:/XRProjects"
    project_name = "QuestPuzzleGame"
    
    # Quick Quest project
    result = quick_quest_project(project_name, output_dir)
    
    if result.success:
        print(f"\n✅ Quest VR project created!")
        print(f"   Path: {result.project_path}")
        print(f"   Scripts: {len(result.scripts_generated)}")
        print(f"\nNext steps:")
        print(f"   1. Open project in Unity 2022.3 LTS or newer")
        print(f"   2. Install Oculus XR Plugin via Package Manager")
        print(f"   3. Enable Oculus in XR Plug-in Management")
        print(f"   4. Set build target to Android")
        print(f"   5. Build and deploy to Quest device")
    else:
        print(f"\n❌ Project generation failed: {result.errors}")
    
    return result


def example_4_generate_vision_pro_spatial_app():
    """
    Example 4: Generate Apple Vision Pro spatial computing app
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Generate Vision Pro Spatial App")
    print("="*60 + "\n")
    
    output_dir = "C:/XRProjects"
    project_name = "VisionProWorkspace"
    
    # Quick Vision Pro project
    result = quick_vision_pro_project(project_name, output_dir)
    
    if result.success:
        print(f"\n✅ Vision Pro spatial app created!")
        print(f"   Path: {result.project_path}")
        print(f"   Features: Hand tracking, gaze interaction, passthrough MR")
        print(f"\nNext steps:")
        print(f"   1. Install visionOS platform support in Unity")
        print(f"   2. Enable visionOS in XR Plug-in Management")
        print(f"   3. Set build target to visionOS")
        print(f"   4. Build and deploy to Vision Pro")
    else:
        print(f"\n❌ Project generation failed: {result.errors}")
    
    return result


def example_5_generate_mobile_ar_app():
    """
    Example 5: Generate mobile AR app (iOS/Android)
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 5: Generate Mobile AR App")
    print("="*60 + "\n")
    
    output_dir = "C:/XRProjects"
    project_name = "MobileARExplorer"
    
    # Quick AR mobile project
    result = quick_ar_mobile_project(project_name, output_dir)
    
    if result.success:
        print(f"\n✅ Mobile AR app created!")
        print(f"   Path: {result.project_path}")
        print(f"   Platforms: iOS (ARKit) / Android (ARCore)")
        print(f"\nNext steps:")
        print(f"   1. Install AR Foundation packages")
        print(f"   2. Install ARKit XR Plugin (iOS) or ARCore XR Plugin (Android)")
        print(f"   3. Set build target to iOS or Android")
        print(f"   4. Configure camera permissions")
        print(f"   5. Build and deploy to device")
    else:
        print(f"\n❌ Project generation failed: {result.errors}")
    
    return result


def example_6_custom_configuration():
    """
    Example 6: Custom XR configuration
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 6: Custom XR Configuration")
    print("="*60 + "\n")
    
    # Custom seated VR experience with comfort features
    config = XRProjectConfig(
        project_name="SeatedVRExperience",
        platform=XRPlatform.STEAMVR,
        scene_type=SceneType.SEATED,  # Seated experience
        
        # Controllers only (no hand tracking)
        enable_hand_tracking=False,
        enable_controllers=True,
        enable_gaze=True,  # Gaze for UI interaction
        
        # Limited locomotion for seated
        locomotion_modes=[
            LocomotionMode.SNAP_TURN  # Snap turn only
        ],
        
        # Full comfort features
        enable_spatial_audio=True,
        enable_comfort_mode=True,  # Vignette for seated rotation
        enable_boundary=False,  # No boundary for seated
        enable_passthrough=False
    )
    
    engine = UnityXREngine()
    result = engine.generate_xr_project("C:/XRProjects", config)
    
    if result.success:
        print(f"\n✅ Custom XR project created!")
        print(f"   Scene Type: {config.scene_type.value}")
        print(f"   Features: {', '.join(result.features_enabled)}")
    else:
        print(f"\n❌ Project generation failed: {result.errors}")
    
    return result


def example_7_platform_comparison():
    """
    Example 7: Compare XR platforms
    """
    
    print("\n" + "="*60)
    print("EXAMPLE 7: XR Platform Comparison")
    print("="*60 + "\n")
    
    platforms = [
        ("Meta Quest 3", XRPlatform.QUEST, "Standalone VR, hand tracking, controllers"),
        ("Apple Vision Pro", XRPlatform.VISION_PRO, "Spatial computing, eye tracking, gestures"),
        ("SteamVR", XRPlatform.STEAMVR, "PC VR, controllers, high fidelity"),
        ("AR Foundation", XRPlatform.AR_FOUNDATION, "Mobile AR, iOS ARKit, Android ARCore")
    ]
    
    print("Platform Support Matrix:\n")
    print(f"{'Platform':<20} {'Type':<15} {'Features':<50}")
    print("-" * 85)
    
    for name, platform, features in platforms:
        print(f"{name:<20} {platform.value:<15} {features:<50}")
    
    print("\n\nRecommendations:")
    print("  • Quest 3: Best for standalone VR gaming (most popular)")
    print("  • Vision Pro: Best for productivity & spatial computing")
    print("  • SteamVR: Best for high-end PC VR experiences")
    print("  • AR Foundation: Best for mobile AR (iOS/Android)")


def main():
    """Run all examples"""
    
    print("\n" + "="*60)
    print("Unity AR/VR Intelligence - Quick Start Examples")
    print("Module #161")
    print("="*60)
    
    examples = [
        ("Add VR to Existing Project", example_1_add_vr_to_existing_project),
        ("Add AR to Existing Project", example_2_add_ar_to_existing_project),
        ("Generate Quest VR Game", example_3_generate_quest_vr_game),
        ("Generate Vision Pro App", example_4_generate_vision_pro_spatial_app),
        ("Generate Mobile AR App", example_5_generate_mobile_ar_app),
        ("Custom Configuration", example_6_custom_configuration),
        ("Platform Comparison", example_7_platform_comparison)
    ]
    
    print("\n\nAvailable Examples:\n")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\n" + "="*60)
    print("\nTo run an example, uncomment the desired line below:\n")
    
    # Uncomment to run specific examples:
    # example_1_add_vr_to_existing_project()
    # example_2_add_ar_to_existing_project()
    # example_3_generate_quest_vr_game()
    # example_4_generate_vision_pro_spatial_app()
    # example_5_generate_mobile_ar_app()
    # example_6_custom_configuration()
    example_7_platform_comparison()  # Run platform comparison by default


if __name__ == "__main__":
    main()
