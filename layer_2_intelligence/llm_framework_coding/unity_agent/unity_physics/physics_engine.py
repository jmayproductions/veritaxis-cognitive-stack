"""
Unity Physics Engine - Module #180
Main engine for generating all physics systems
"""

from generators.physics_collision import PhysicsCollisionGenerator
from generators.ragdoll_destruction import RagdollDestructionGenerator
from generators.forces_joints import ForcesJointsGenerator


class PhysicsEngine:
    """Main engine for Unity Physics System"""
    
    def __init__(self):
        """Initialize the physics engine"""
        self.physics_collision_gen = PhysicsCollisionGenerator()
        self.ragdoll_destruction_gen = RagdollDestructionGenerator()
        self.forces_joints_gen = ForcesJointsGenerator()
    
    def generate_all_physics_systems(self, output_dir: str = "Generated_Physics_Systems") -> dict:
        """
        Generate all physics systems
        
        Args:
            output_dir: Directory to save generated files
            
        Returns:
            Dictionary mapping filenames to generated code
        """
        import os
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        all_systems = {}
        
        # Generate physics and collision systems
        print("Generating physics & collision systems...")
        physics_collision_systems = self.physics_collision_gen.generate_all_physics_collision_systems()
        all_systems.update(physics_collision_systems)
        
        # Generate ragdoll and destruction systems
        print("Generating ragdoll & destruction systems...")
        ragdoll_destruction_systems = self.ragdoll_destruction_gen.generate_all_ragdoll_destruction_systems()
        all_systems.update(ragdoll_destruction_systems)
        
        # Generate forces and joints systems
        print("Generating forces & joints systems...")
        forces_joints_systems = self.forces_joints_gen.generate_all_forces_joints_systems()
        all_systems.update(forces_joints_systems)
        
        # Save all files
        for filename, code in all_systems.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            print(f"✓ Generated: {filename}")
        
        print(f"\n✅ Successfully generated {len(all_systems)} physics systems!")
        return all_systems
    
    def list_all_systems(self):
        """List all available physics systems"""
        systems = {
            "Physics & Collision Systems": [
                "PhysicsManager.cs - Advanced physics management and configuration",
                "CollisionHandler.cs - Collision detection with damage and effects"
            ],
            "Ragdoll & Destruction Systems": [
                "RagdollController.cs - Dynamic ragdoll physics with recovery",
                "DestructibleObject.cs - Breakable objects with fragments"
            ],
            "Forces & Joints Systems": [
                "ForceApplier.cs - Wind, buoyancy, magnetism, orbital forces",
                "JointManager.cs - Dynamic joint creation and constraint management"
            ]
        }
        
        print("\n" + "=" * 60)
        print("Unity Physics System - Module #180")
        print("=" * 60)
        
        for category, system_list in systems.items():
            print(f"\n{category}:")
            for system in system_list:
                print(f"  • {system}")
        
        print("\n" + "=" * 60)
        print(f"Total Systems: {sum(len(s) for s in systems.values())}")
        print("=" * 60 + "\n")


def main():
    """Main entry point for CLI usage"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Unity Physics Engine - Module #180"
    )
    parser.add_argument(
        '--generate',
        action='store_true',
        help='Generate all physics systems'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available systems'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='Generated_Physics_Systems',
        help='Output directory for generated files'
    )
    
    args = parser.parse_args()
    
    engine = PhysicsEngine()
    
    if args.list:
        engine.list_all_systems()
    elif args.generate:
        engine.generate_all_physics_systems(args.output)
    else:
        # Default: list systems
        engine.list_all_systems()
        print("Run with --generate to create all systems")
        print("Run with --list to see this list again")


if __name__ == "__main__":
    main()
