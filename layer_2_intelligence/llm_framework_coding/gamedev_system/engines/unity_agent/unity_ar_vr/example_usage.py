"""
Unity AR/VR Module - Usage Example
Demonstrates how to use the module to generate systems
"""

from unity_ar_vr import ARVREngine

def main():
    """Example usage of Unity AR/VR module"""
    
    print("Unity AR/VR Intelligence Module #192")
    print("=" * 60)
    
    # Create engine instance
    engine = ARVREngine(output_dir="My_ARVR_Systems")
    
    # Generate all systems
    print("\nGenerating AR/VR systems...")
    systems = engine.generate_all_systems()
    
    # Display what was generated
    print("\n" + "=" * 60)
    print("Generation Complete!")
    print("=" * 60)
    print(f"\nTotal Systems: {len(systems)}")
    print("\nSystems by category:")
    
    categories = {
        "XR Interaction": ["XRController", "HandTracker", "GazeInteraction"],
        "AR Foundation": ["ARPlaneDetector", "ARImageTracker", "ARObjectPlacer"],
        "VR Systems": ["VRTeleporter", "VRGrabInteraction", "VRUIInteraction"],
        "Spatial Computing": ["SpatialAnchor", "PassthroughManager", "RoomScaleSetup"]
    }
    
    for category, system_list in categories.items():
        print(f"\n{category}:")
        for system in system_list:
            if system in systems:
                print(f"  ✓ {system}")
    
    print("\n" + "=" * 60)
    print("Copy the generated .cs files to your Unity project!")
    print("Location: My_ARVR_Systems/")
    print("=" * 60)

if __name__ == "__main__":
    main()
