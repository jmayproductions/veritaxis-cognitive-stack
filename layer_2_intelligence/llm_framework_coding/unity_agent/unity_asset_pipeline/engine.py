"""
Unity Asset Pipeline Intelligence Engine
Module #165

Main orchestrator for Unity asset pipeline generation.
Generates complete asset management systems (Addressables, AssetBundles, Resources).

Usage:
    from unity_asset_pipeline.engine import UnityAssetPipelineEngine
    
    engine = UnityAssetPipelineEngine()
    
    # Generate asset pipeline
    project = engine.generate_asset_pipeline(
        output_path="MyUnityProject/Assets/Scripts/AssetPipeline",
        preset="addressables"
    )
"""

from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

from generators.addressables_system import AddressablesGenerator
from generators.asset_bundle_manager import AssetBundleGenerator
from generators.resource_loading import ResourceLoadingGenerator


@dataclass
class AssetPipelineConfig:
    """Configuration for Unity asset pipeline"""
    
    # Systems
    enable_addressables: bool = True
    enable_asset_bundles: bool = True
    enable_resource_loading: bool = True
    
    # Addressables
    addressable_loader: bool = True
    content_catalog: bool = True
    addressable_pool: bool = True
    
    # Asset Bundles
    bundle_loader: bool = True
    bundle_builder: bool = True
    bundle_cache: bool = True
    
    # Resource Loading
    smart_loader: bool = True
    lod_streaming: bool = True
    background_loader: bool = True


class UnityAssetPipelineEngine:
    """Main engine for Unity asset pipeline generation"""
    
    # Preset configurations
    PRESETS = {
        "addressables_only": AssetPipelineConfig(
            enable_addressables=True,
            enable_asset_bundles=False,
            enable_resource_loading=False
        ),
        "bundles_only": AssetPipelineConfig(
            enable_addressables=False,
            enable_asset_bundles=True,
            enable_resource_loading=False
        ),
        "streaming": AssetPipelineConfig(
            enable_addressables=False,
            enable_asset_bundles=False,
            enable_resource_loading=True
        ),
        "hybrid": AssetPipelineConfig(
            enable_addressables=True,
            enable_asset_bundles=False,
            enable_resource_loading=True
        ),
        "full": AssetPipelineConfig(
            # All features enabled
        )
    }
    
    def __init__(self):
        self.addressables_gen = AddressablesGenerator()
        self.bundles_gen = AssetBundleGenerator()
        self.loading_gen = ResourceLoadingGenerator()
    
    def generate_asset_pipeline(
        self,
        output_path: str,
        config: Optional[AssetPipelineConfig] = None,
        preset: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Generate complete Unity asset pipeline
        
        Args:
            output_path: Path to Unity project's Scripts folder
            config: Custom configuration
            preset: Preset configuration name
        
        Returns:
            Dictionary mapping file paths to generated code
        """
        
        # Use preset if specified
        if preset and preset in self.PRESETS:
            config = self.PRESETS[preset]
        elif config is None:
            config = AssetPipelineConfig()
        
        output_path = Path(output_path)
        files = {}
        
        # Generate Addressables system
        if config.enable_addressables:
            files.update(self._generate_addressables(output_path, config))
        
        # Generate AssetBundle system
        if config.enable_asset_bundles:
            files.update(self._generate_asset_bundles(output_path, config))
        
        # Generate Resource Loading system
        if config.enable_resource_loading:
            files.update(self._generate_resource_loading(output_path, config))
        
        return files
    
    def _generate_addressables(
        self,
        output_path: Path,
        config: AssetPipelineConfig
    ) -> Dict[str, str]:
        """Generate Addressables systems"""
        
        files = {}
        addr_path = output_path / "Addressables"
        
        if config.addressable_loader:
            files[str(addr_path / "AddressableLoader.cs")] = \
                self.addressables_gen.generate_addressable_loader()
        
        if config.content_catalog:
            files[str(addr_path / "ContentCatalogManager.cs")] = \
                self.addressables_gen.generate_content_catalog_manager()
        
        if config.addressable_pool:
            files[str(addr_path / "AddressablePool.cs")] = \
                self.addressables_gen.generate_addressable_pool()
        
        return files
    
    def _generate_asset_bundles(
        self,
        output_path: Path,
        config: AssetPipelineConfig
    ) -> Dict[str, str]:
        """Generate AssetBundle systems"""
        
        files = {}
        bundle_path = output_path / "Bundles"
        
        if config.bundle_loader:
            files[str(bundle_path / "BundleLoader.cs")] = \
                self.bundles_gen.generate_bundle_loader()
        
        if config.bundle_builder:
            files[str(bundle_path / "Editor" / "BundleBuilder.cs")] = \
                self.bundles_gen.generate_bundle_builder()
        
        if config.bundle_cache:
            files[str(bundle_path / "BundleCacheManager.cs")] = \
                self.bundles_gen.generate_bundle_cache_manager()
        
        return files
    
    def _generate_resource_loading(
        self,
        output_path: Path,
        config: AssetPipelineConfig
    ) -> Dict[str, str]:
        """Generate Resource Loading systems"""
        
        files = {}
        res_path = output_path / "Resources"
        
        if config.smart_loader:
            files[str(res_path / "SmartResourceLoader.cs")] = \
                self.loading_gen.generate_smart_resource_loader()
        
        if config.lod_streaming:
            files[str(res_path / "LODStreamingSystem.cs")] = \
                self.loading_gen.generate_lod_streaming_system()
        
        if config.background_loader:
            files[str(res_path / "BackgroundLoader.cs")] = \
                self.loading_gen.generate_background_loader()
        
        return files
    
    def write_to_disk(self, files: Dict[str, str]) -> None:
        """Write generated files to disk"""
        
        for file_path, content in files.items():
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
            print(f"✓ Created: {file_path}")
    
    def get_feature_summary(self, config: AssetPipelineConfig) -> str:
        """Get summary of enabled features"""
        
        features = []
        
        if config.enable_addressables:
            addr = []
            if config.addressable_loader: addr.append("Loader")
            if config.content_catalog: addr.append("Content Catalog")
            if config.addressable_pool: addr.append("Object Pool")
            features.append(f"Addressables ({len(addr)}): {', '.join(addr)}")
        
        if config.enable_asset_bundles:
            bundles = []
            if config.bundle_loader: bundles.append("Loader")
            if config.bundle_builder: bundles.append("Builder")
            if config.bundle_cache: bundles.append("Cache Manager")
            features.append(f"Asset Bundles ({len(bundles)}): {', '.join(bundles)}")
        
        if config.enable_resource_loading:
            loading = []
            if config.smart_loader: loading.append("Smart Loader")
            if config.lod_streaming: loading.append("LOD Streaming")
            if config.background_loader: loading.append("Background Loader")
            features.append(f"Resource Loading ({len(loading)}): {', '.join(loading)}")
        
        return "\n".join(f"  • {f}" for f in features)


def main():
    """Example usage"""
    
    print("Unity Asset Pipeline Intelligence")
    print("=" * 60)
    print()
    
    # Example 1: Full pipeline
    print("Example 1: Full Asset Pipeline")
    print("-" * 60)
    
    engine = UnityAssetPipelineEngine()
    files = engine.generate_asset_pipeline(
        output_path="Output/FullPipeline/Assets/Scripts/AssetPipeline",
        preset="full"
    )
    
    print(f"Generated {len(files)} files")
    print(f"Total size: ~{sum(len(c) for c in files.values()) / 1000:.1f} KB C#")
    print()
    
    # Example 2: Addressables only
    print("Example 2: Addressables Only")
    print("-" * 60)
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Addressables/Assets/Scripts/AssetPipeline",
        preset="addressables_only"
    )
    
    print(f"Generated {len(files)} files")
    print()
    
    # Example 3: Hybrid (Addressables + Streaming)
    print("Example 3: Hybrid Pipeline")
    print("-" * 60)
    
    files = engine.generate_asset_pipeline(
        output_path="Output/Hybrid/Assets/Scripts/AssetPipeline",
        preset="hybrid"
    )
    
    print(f"Generated {len(files)} files")
    print()
    
    print("=" * 60)
    print("Module #165: Unity Asset Pipeline Intelligence - Ready!")
    print()
    print("Available Presets:")
    print("  • addressables_only - Modern asset management")
    print("  • bundles_only - Traditional AssetBundle system")
    print("  • streaming - Dynamic LOD and background loading")
    print("  • hybrid - Addressables + advanced loading")
    print("  • full - All systems enabled")
    print()
    print("Features:")
    print("  • 3 Addressables Systems (Loader, Catalog, Pool)")
    print("  • 3 AssetBundle Systems (Loader, Builder, Cache)")
    print("  • 3 Resource Loading Systems (Smart, LOD, Background)")
    print("=" * 60)


if __name__ == "__main__":
    main()
