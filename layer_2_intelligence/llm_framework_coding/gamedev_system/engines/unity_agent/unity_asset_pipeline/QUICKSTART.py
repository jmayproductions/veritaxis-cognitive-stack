"""
Unity Asset Pipeline Intelligence - QUICKSTART GUIDE
Module #165

Quick examples for generating Unity asset pipeline systems
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from engine import UnityAssetPipelineEngine, AssetPipelineConfig


def example_1_addressables_pipeline():
    """
    Example 1: Modern Addressables Pipeline
    
    Best for: New projects, remote content delivery, mobile games
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Modern Addressables Pipeline")
    print("=" * 70)
    print("\nGenerating Addressables system...")
    print("  • AddressableLoader - Async asset loading with handle management")
    print("  • ContentCatalogManager - Remote content updates")
    print("  • AddressablePool - Object pooling for addressables")
    print()
    
    engine = UnityAssetPipelineEngine()
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Example1_Addressables/Assets/Scripts/AssetPipeline",
        preset="addressables_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} files")
    print("\nUsage:")
    print("  1. Install Addressables package in Unity")
    print("  2. Mark assets as Addressable")
    print("  3. Use AddressableLoader.Instance.LoadAssetAsync<>()")
    print("\nExample Code:")
    print('  var sprite = await AddressableLoader.Instance.LoadAssetAsync<Sprite>("UI/Button");')
    

def example_2_asset_bundle_system():
    """
    Example 2: Traditional AssetBundle System
    
    Best for: Existing projects, full control, custom CDN
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Traditional AssetBundle System")
    print("=" * 70)
    print("\nGenerating AssetBundle system...")
    print("  • BundleLoader - Load bundles with dependency management")
    print("  • BundleBuilder - Editor tool for building bundles")
    print("  • BundleCacheManager - Cache management and cleanup")
    print()
    
    engine = UnityAssetPipelineEngine()
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Example2_Bundles/Assets/Scripts/AssetPipeline",
        preset="bundles_only"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} files")
    print("\nUsage:")
    print("  1. Assign AssetBundle names in Unity")
    print("  2. Use Tools/Asset Pipeline/Bundle Builder")
    print("  3. Use BundleLoader.Instance.LoadBundleAsync()")
    print("\nExample Code:")
    print('  var prefab = await BundleLoader.Instance.LoadAssetAsync<GameObject>("characters", "Player");')
    

def example_3_streaming_lod_system():
    """
    Example 3: Dynamic LOD Streaming
    
    Best for: Open world games, large environments, memory-constrained platforms
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Dynamic LOD Streaming System")
    print("=" * 70)
    print("\nGenerating streaming system...")
    print("  • SmartResourceLoader - Priority-based loading with memory awareness")
    print("  • LODStreamingSystem - Distance-based LOD switching")
    print("  • BackgroundLoader - Non-blocking asset loading")
    print()
    
    engine = UnityAssetPipelineEngine()
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Example3_Streaming/Assets/Scripts/AssetPipeline",
        preset="streaming"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} files")
    print("\nUsage:")
    print("  1. Add LODStreamingSystem to scene")
    print("  2. Add StreamableLOD component to objects")
    print("  3. Assign LOD mesh paths")
    print("\nExample Code:")
    print('  await SmartResourceLoader.Instance.LoadAsync<Texture>("Textures/HighRes", LoadPriority.High);')
    

def example_4_hybrid_pipeline():
    """
    Example 4: Hybrid Pipeline (Addressables + Streaming)
    
    Best for: AAA games, complex asset management, multiple platforms
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Hybrid Pipeline (Addressables + Streaming)")
    print("=" * 70)
    print("\nGenerating hybrid system...")
    print("  • Addressables for remote content")
    print("  • Smart loading for priority management")
    print("  • LOD streaming for memory optimization")
    print()
    
    engine = UnityAssetPipelineEngine()
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Example4_Hybrid/Assets/Scripts/AssetPipeline",
        preset="hybrid"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} files")
    print(f"✓ Total size: ~{sum(len(c) for c in files.values()) / 1000:.1f} KB C#")
    print("\nFeatures:")
    print("  • Remote content updates via Addressables")
    print("  • Priority-based loading queues")
    print("  • Dynamic LOD based on distance")
    print("  • Background asset streaming")
    

def example_5_complete_pipeline():
    """
    Example 5: Complete Asset Pipeline
    
    Best for: Learning, maximum flexibility, enterprise projects
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Complete Asset Pipeline")
    print("=" * 70)
    print("\nGenerating complete system...")
    print("  • All Addressables features")
    print("  • All AssetBundle features")
    print("  • All Resource Loading features")
    print()
    
    engine = UnityAssetPipelineEngine()
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Example5_Complete/Assets/Scripts/AssetPipeline",
        preset="full"
    )
    
    engine.write_to_disk(files)
    
    print(f"\n✓ Generated {len(files)} files")
    print(f"✓ Total size: ~{sum(len(c) for c in files.values()) / 1000:.1f} KB C#")
    print("\nSystems Included:")
    print("  Addressables:")
    print("    - AddressableLoader (async loading, handle management)")
    print("    - ContentCatalogManager (remote updates)")
    print("    - AddressablePool (object pooling)")
    print("  AssetBundles:")
    print("    - BundleLoader (dependency management)")
    print("    - BundleBuilder (editor tool)")
    print("    - BundleCacheManager (cache control)")
    print("  Resource Loading:")
    print("    - SmartResourceLoader (priority queues)")
    print("    - LODStreamingSystem (dynamic LOD)")
    print("    - BackgroundLoader (non-blocking)")
    

def example_6_custom_configuration():
    """
    Example 6: Custom Configuration
    
    Pick exactly which systems you need
    """
    
    print("\n" + "=" * 70)
    print("EXAMPLE 6: Custom Configuration")
    print("=" * 70)
    print("\nCreating custom configuration...")
    print()
    
    # Custom config: Addressables + LOD streaming only
    config = AssetPipelineConfig(
        enable_addressables=True,
        enable_asset_bundles=False,
        enable_resource_loading=True,
        
        # Addressables
        addressable_loader=True,
        content_catalog=True,
        addressable_pool=False,  # Skip pooling
        
        # Resource Loading
        smart_loader=False,  # Skip smart loader
        lod_streaming=True,
        background_loader=True
    )
    
    engine = UnityAssetPipelineEngine()
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Example6_Custom/Assets/Scripts/AssetPipeline",
        config=config
    )
    
    engine.write_to_disk(files)
    
    print(f"✓ Generated {len(files)} custom files")
    print("\nEnabled Features:")
    print(engine.get_feature_summary(config))
    

def run_all_examples():
    """Run all examples in sequence"""
    
    print("\n" + "=" * 70)
    print("UNITY ASSET PIPELINE INTELLIGENCE - QUICKSTART")
    print("Module #165")
    print("=" * 70)
    print("\nRunning all examples...")
    
    example_1_addressables_pipeline()
    example_2_asset_bundle_system()
    example_3_streaming_lod_system()
    example_4_hybrid_pipeline()
    example_5_complete_pipeline()
    example_6_custom_configuration()
    
    print("\n" + "=" * 70)
    print("ALL EXAMPLES COMPLETE!")
    print("=" * 70)
    print(f"\nGenerated outputs in Output/ directory")
    print("\nNext Steps:")
    print("  1. Copy generated files to your Unity project")
    print("  2. Install Unity Addressables package (for Addressables features)")
    print("  3. Configure asset loading in your game code")
    print("\nDocumentation:")
    print("  • README.md - Complete documentation")
    print("  • Each class includes inline comments")
    print("\nSupported Unity Versions:")
    print("  • Unity 2020.3 LTS and newer")
    print("  • Addressables 1.19.0+ (for Addressables features)")
    print("=" * 70)


if __name__ == "__main__":
    # Run all examples
    run_all_examples()
