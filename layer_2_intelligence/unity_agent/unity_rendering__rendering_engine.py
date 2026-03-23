"""
Unity Rendering System Engine - Module #185
Main engine for generating rendering, lighting, camera, and optimization systems
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'generators'))

from generators.lighting_systems import LightingSystemGenerator
from generators.camera_systems import CameraSystemGenerator
from generators.particle_systems import ParticleSystemGenerator
from generators.lod_optimization import LODOptimizationGenerator
from generators.decal_systems import DecalSystemGenerator
from generators.rendering_features import RenderingFeatureGenerator


class RenderingEngine:
    """
    Unity Rendering System Engine
    
    Generates 11 rendering systems:
    - Lighting Systems (3 systems)
    - Camera Systems (3 systems)
    - Particle Systems (1 system)
    - LOD Optimization (1 system)
    - Decal Systems (1 system)
    - Rendering Features (1 system)
    """
    
    def __init__(self, output_dir='Generated_Rendering_Systems'):
        self.output_dir = output_dir
        self.generators = {
            'Lighting Systems': LightingSystemGenerator,
            'Camera Systems': CameraSystemGenerator,
            'Particle Systems': ParticleSystemGenerator,
            'LOD Optimization': LODOptimizationGenerator,
            'Decal Systems': DecalSystemGenerator,
            'Rendering Features': RenderingFeatureGenerator,
        }
    
    def generate_all(self):
        """Generate all rendering systems"""
        print("=" * 70)
        print("UNITY RENDERING SYSTEM ENGINE - MODULE #185")
        print("=" * 70)
        print()
        
        os.makedirs(self.output_dir, exist_ok=True)
        
        all_systems = {}
        total_systems = 0
        
        for category, generator_class in self.generators.items():
            print(f"Generating {category}...")
            systems = generator_class.generate_all()
            
            for filename, code in systems.items():
                filepath = os.path.join(self.output_dir, filename)
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(code)
                all_systems[filename] = code
                total_systems += 1
                print(f"  ✓ {filename}")
            
            print()
        
        print("=" * 70)
        print(f"✓ Successfully generated {total_systems} rendering systems")
        print(f"✓ Output directory: {self.output_dir}")
        print("=" * 70)
        
        return all_systems
    
    def list_systems(self):
        """List all available systems"""
        print("\n" + "=" * 70)
        print("UNITY RENDERING SYSTEMS - MODULE #185")
        print("=" * 70)
        
        print("\n📊 Available System Categories:\n")
        
        systems_info = {
            'Lighting Systems': [
                'LightingManager - Real-time, baked, mixed lighting',
                'LightProbeManager - Automatic light probe placement',
                'ReflectionProbeManager - Reflection probe management',
            ],
            'Camera Systems': [
                'CameraController - Follow, orbit, first-person, third-person',
                'CameraPathSystem - Cinematic camera paths with waypoints',
                'CameraSwitcher - Multi-camera switching system',
            ],
            'Particle Systems': [
                'ParticleManager - Pooled particle effects',
            ],
            'LOD Optimization': [
                'LODManager - Level of Detail management',
            ],
            'Decal Systems': [
                'DecalProjector - Bullet holes, blood decals',
            ],
            'Rendering Features': [
                'OcclusionCullingController - Occlusion culling',
            ],
        }
        
        for category, systems in systems_info.items():
            print(f"🔷 {category}")
            for system in systems:
                print(f"   • {system}")
            print()
        
        print("=" * 70)
        print("Total: 11 rendering systems")
        print("=" * 70)


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Unity Rendering System Engine - Module #185')
    parser.add_argument('--generate', action='store_true', help='Generate all rendering systems')
    parser.add_argument('--list', action='store_true', help='List available systems')
    parser.add_argument('--output', type=str, default='Generated_Rendering_Systems', 
                       help='Output directory')
    
    args = parser.parse_args()
    
    engine = RenderingEngine(output_dir=args.output)
    
    if args.list:
        engine.list_systems()
    elif args.generate:
        engine.generate_all()
    else:
        engine.generate_all()


if __name__ == '__main__':
    main()
