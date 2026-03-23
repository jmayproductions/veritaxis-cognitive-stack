#!/usr/bin/env python3
"""Quick test of product imports."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from products.pixelsynth import PixelSynthPipeline
from products.gameready import GameReadyExporter
from products.mlforge import MLDatasetPipeline
from products.geoworks import TerrainGenerator

print("=" * 60)
print(" PRODUCT IMPORT TEST")
print("=" * 60)

# Test PixelSynth
p = PixelSynthPipeline()
result = p.generate_sprite_sheet("hero", 8, ["idle", "walk"])
print(f"\n✅ PixelSynth: {result['sprite_count']} sprites planned")

# Test GameReady
e = GameReadyExporter()
result = e.export_for_unreal(["HeroMesh"], "/exports/hero.fbx", lod_levels=3)
print(f"✅ GameReady: Export for {result['engine']} planned")

# Test MLForge
m = MLDatasetPipeline()
result = m.capture_dataset("scene.blend", frames=100, outputs=["rgb", "depth"])
print(f"✅ MLForge: {result['frames']} frames, {len(result['outputs'])} outputs")

# Test GeoWorks
g = TerrainGenerator()
result = g.import_dem("terrain.tif", crs="EPSG:4326", subdivisions=512)
print(f"✅ GeoWorks: {result['mesh_info']['vertices']} vertices planned")

print("\n" + "=" * 60)
print(" ALL PRODUCTS VERIFIED")
print("=" * 60)
