"""
Unity Procedural Generation Engine - Module #179
Main engine for generating all procedural systems
"""

from generators.terrain_dungeon import TerrainDungeonGenerator
from generators.mesh_texture import MeshTextureGenerator
from generators.content_level import ContentLevelGenerator


class ProceduralEngine:
    """Main engine for Unity Procedural Generation"""
    
    def __init__(self):
        """Initialize the procedural generation engine"""
        self.terrain_dungeon_gen = TerrainDungeonGenerator()
        self.mesh_texture_gen = MeshTextureGenerator()
        self.content_level_gen = ContentLevelGenerator()
    
    def generate_all_procedural_systems(self, output_dir: str = "Generated_Procedural_Systems") -> dict:
        """
        Generate all procedural generation systems
        
        Args:
            output_dir: Directory to save generated files
            
        Returns:
            Dictionary mapping filenames to generated code
        """
        import os
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        all_systems = {}
        
        # Generate terrain and dungeon systems
        print("Generating terrain & dungeon systems...")
        terrain_dungeon_systems = self.terrain_dungeon_gen.generate_all_terrain_dungeon_systems()
        all_systems.update(terrain_dungeon_systems)
        
        # Generate mesh and texture systems
        print("Generating mesh & texture systems...")
        mesh_texture_systems = self.mesh_texture_gen.generate_all_mesh_texture_systems()
        all_systems.update(mesh_texture_systems)
        
        # Generate content and level systems
        print("Generating content & level systems...")
        content_level_systems = self.content_level_gen.generate_all_content_level_systems()
        all_systems.update(content_level_systems)
        
        # Save all files
        for filename, code in all_systems.items():
            filepath = os.path.join(output_dir, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            print(f"✓ Generated: {filename}")
        
        print(f"\n✅ Successfully generated {len(all_systems)} procedural systems!")
        return all_systems
    
    def list_all_systems(self):
        """List all available procedural systems"""
        systems = {
            "Terrain & Dungeon Systems": [
                "ProceduralTerrainGenerator.cs - Perlin noise terrain with biomes",
                "ProceduralDungeonGenerator.cs - BSP dungeon with rooms & corridors"
            ],
            "Mesh & Texture Systems": [
                "ProceduralMeshGenerator.cs - Custom mesh generation (plane, sphere, cylinder, etc.)",
                "ProceduralTextureGenerator.cs - Noise-based texture synthesis"
            ],
            "Content & Level Systems": [
                "ProceduralContentGenerator.cs - Item/enemy/prop generation with rarity",
                "LevelAssemblySystem.cs - Complete level assembly & population"
            ]
        }
        
        print("\n" + "=" * 60)
        print("Unity Procedural Generation - Module #179")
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
        description="Unity Procedural Generation Engine - Module #179"
    )
    parser.add_argument(
        '--generate',
        action='store_true',
        help='Generate all procedural systems'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='List all available systems'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='Generated_Procedural_Systems',
        help='Output directory for generated files'
    )
    
    args = parser.parse_args()
    
    engine = ProceduralEngine()
    
    if args.list:
        engine.list_all_systems()
    elif args.generate:
        engine.generate_all_procedural_systems(args.output)
    else:
        # Default: list systems
        engine.list_all_systems()
        print("Run with --generate to create all systems")
        print("Run with --list to see this list again")


if __name__ == "__main__":
    main()
