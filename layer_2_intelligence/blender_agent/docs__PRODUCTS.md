# BLENDER AGENT PRODUCTS

**Version:** 1.0.0  
**Date:** STEP 5 Complete  
**Status:** 🏪 PRODUCTS DEFINED

---

## Product Overview

The Blender Agent monolith contains **5 distinct product lines** that can be deployed independently or together:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          BLENDER AGENT PRODUCTS                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│  │  PIXELSYNTH │  │  GAMEREADY  │  │  MLFORGE    │  │  GEOWORKS   │        │
│  │   Studio    │  │   Export    │  │  Datasets   │  │   Terrain   │        │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
│        │                │                │                │                 │
│        └────────────────┴────────────────┴────────────────┘                 │
│                                    │                                         │
│                           ┌────────────────┐                                │
│                           │   CORE ENGINE  │                                │
│                           │  (Shared Base) │                                │
│                           └────────────────┘                                │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 1. CORE ENGINE (Shared Base)

**Purpose:** Foundation layer used by all products

### Modules
| Module | Description |
|--------|-------------|
| `scene` | Scene management, object creation |
| `material` | PBR materials, shaders |
| `lighting` | HDRIs, three-point lighting |
| `render` | Render settings, output |
| `validation` | Asset validation |
| `recovery` | Error recovery, rollback |

### Components
- `core/registry.py` - Module registry
- `core/hardening.py` - Security validators
- `orchestrator/` - DAG execution engine

### Deployment
```
blender_agent/
├── core/
├── orchestrator/
└── modules/
    ├── scene_module.py
    ├── material_module.py
    ├── lighting_module.py
    ├── render_module.py
    ├── validation_module.py
    └── recovery_module.py
```

---

## 2. PIXELSYNTH STUDIO

**Purpose:** Pixel-art sprite generation for 2D games

**Target Market:** Indie game developers, pixel art studios

### Modules
| Module | Description |
|--------|-------------|
| `pixel_shader` | Pixel art shaders, dithering |
| `pixel_synth_capture` | Multi-angle sprite capture |
| `camera_array` | Orthographic camera arrays |
| `animation` | Animation playback |
| `post_process` | Outline, color quantization |

### Key Features
- 8-direction sprite sheets
- Automatic palette quantization
- Animation frame export
- GameMaker/Unity integration

### Entry Points
```python
from blender_agent.products.pixelsynth import PixelSynthPipeline

pipeline = PixelSynthPipeline()
pipeline.generate_sprite_sheet(
    character="hero",
    directions=8,
    animations=["idle", "walk", "attack"]
)
```

### Files
```
modules/
├── pixel_shader_module.py
├── pixel_synth_capture_module.py
├── pixel_synth_components.py
├── pixel_synth_schemas.py
├── camera_array_module.py
├── animation_module.py
└── post_process_module.py

demo/
├── mk_demo_pipeline.py
├── vertical_slice_demo.py
└── MK_DEMO/
```

---

## 3. GAMEREADY EXPORT

**Purpose:** Production asset export for game engines

**Target Market:** Game studios, technical artists

### Modules
| Module | Description |
|--------|-------------|
| `export` | FBX/GLTF export |
| `unreal_export` | Unreal Engine optimized |
| `asset_import` | External asset ingestion |
| `mesh_utils` | Mesh optimization |
| `asset_qa_lint` | Quality assurance |
| `external_mesh_ingest` | Secure mesh import |

### Key Features
- Unreal-optimized FBX export
- LOD generation
- Material baking
- Security-hardened import pipeline
- Asset fingerprinting

### Entry Points
```python
from blender_agent.products.gameready import GameReadyExporter

exporter = GameReadyExporter()
exporter.export_for_unreal(
    objects=["HeroMesh", "WeaponMesh"],
    output_path="/exports/hero.fbx",
    lod_levels=3
)
```

### Files
```
modules/
├── export_module.py
├── unreal_export_module.py
├── asset_import_module.py
├── mesh_utils_module.py
├── asset_qa_lint_module.py
├── external_mesh_ingest_module.py
└── external_mesh_ingest_schemas.py
```

---

## 4. MLFORGE DATASETS

**Purpose:** ML training dataset generation

**Target Market:** ML engineers, research teams

### Modules
| Module | Description |
|--------|-------------|
| `dataset_capture` | Multi-modal capture |
| `ground_truth_emitter` | Per-frame ground truth |
| `ground_truth_export` | Batch export formats |
| `pose_library` | Canonical pose storage |
| `synthetic_actor` | Procedural actors |

### Key Features
- COCO/Pascal VOC format export
- Per-frame depth, normals, segmentation
- Deterministic reproducibility
- Pose library integration

### Entry Points
```python
from blender_agent.products.mlforge import MLDatasetPipeline

pipeline = MLDatasetPipeline()
pipeline.capture_dataset(
    scene="training_scene.blend",
    frames=1000,
    outputs=["rgb", "depth", "segmentation"],
    format="coco"
)
```

### Files
```
modules/
├── dataset_capture_module.py
├── ground_truth_emitter.py
├── ground_truth_export_module.py
├── pose_library_module.py
└── synthetic_actor_module.py

dataset_cicd/
└── (CI/CD integration)
```

---

## 5. GEOWORKS TERRAIN

**Purpose:** GIS-integrated terrain generation

**Target Market:** Simulation studios, mapping applications

### Modules
| Module | Description |
|--------|-------------|
| `gis_terrain` | DEM/heightmap import |
| `geometry_nodes` | Procedural geometry |
| `rigging` | Armature generation |

### Key Features
- DEM/GeoTIFF import
- Coordinate system validation
- Procedural terrain features
- Large-scale mesh handling

### Entry Points
```python
from blender_agent.products.geoworks import TerrainGenerator

generator = TerrainGenerator()
generator.import_dem(
    heightmap="terrain.tif",
    crs="EPSG:4326",
    subdivisions=512
)
```

### Files
```
modules/
├── gis_terrain_module.py
├── geometry_nodes_module.py
└── rigging_module.py
```

---

## Product Matrix

| Feature | Core | PixelSynth | GameReady | MLForge | GeoWorks |
|---------|------|------------|-----------|---------|----------|
| Scene Management | ✅ | ✅ | ✅ | ✅ | ✅ |
| Materials/Shaders | ✅ | ✅ | ✅ | ✅ | ✅ |
| DAG Orchestration | ✅ | ✅ | ✅ | ✅ | ✅ |
| Security Hardening | ✅ | ✅ | ✅ | ✅ | ✅ |
| Pixel Art Pipeline | ❌ | ✅ | ❌ | ❌ | ❌ |
| Game Engine Export | ❌ | ❌ | ✅ | ❌ | ❌ |
| ML Dataset Export | ❌ | ❌ | ❌ | ✅ | ❌ |
| GIS Integration | ❌ | ❌ | ❌ | ❌ | ✅ |

---

## Deployment Options

### Option A: Full Monolith
```bash
pip install blender-agent[full]
```
Includes all products.

### Option B: Product-Specific
```bash
pip install blender-agent[pixelsynth]
pip install blender-agent[gameready]
pip install blender-agent[mlforge]
pip install blender-agent[geoworks]
```

### Option C: Core Only
```bash
pip install blender-agent
```
Base orchestrator + security layer.

---

## Package Structure (Future)

```
blender_agent/
├── __init__.py
├── core/                    # CORE ENGINE
│   ├── registry.py
│   ├── hardening.py
│   └── agent.py
├── orchestrator/            # CORE ENGINE
│   ├── dag_executor.py
│   └── orchestrator_schemas.py
├── modules/                 # Shared modules
│   └── ...
└── products/                # Product entry points
    ├── __init__.py
    ├── pixelsynth/
    │   ├── __init__.py
    │   └── pipeline.py
    ├── gameready/
    │   ├── __init__.py
    │   └── exporter.py
    ├── mlforge/
    │   ├── __init__.py
    │   └── dataset.py
    └── geoworks/
        ├── __init__.py
        └── terrain.py
```

---

## Revenue Model (Reference)

| Product | Pricing Model | Target |
|---------|--------------|--------|
| Core Engine | Open Source | Community |
| PixelSynth | $29/mo | Indie devs |
| GameReady | $99/mo | Studios |
| MLForge | $199/mo | ML teams |
| GeoWorks | $149/mo | Simulation |
| Full Suite | $299/mo | Enterprise |

---

## Signatures

```
PRODUCTS_DEFINED
Version: 1.0.0
Products: 5 (1 core + 4 specialized)
Modules: 20
Status: READY FOR PACKAGING
```
