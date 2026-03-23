# 🛡️ EXTERNAL MESH INGEST MODULE

**Production-grade secure mesh ingestion for MaySkull Blender pipelines**

---

## 📖 WHAT IS THIS?

The **ExternalMeshIngestModule** is the **security gatekeeper** for the MaySkull asset pipeline.

It transforms **untrusted, chaotic 3D assets** from external sources (APIs, user uploads, generators) into **clean, normalized, pipeline-compliant Blender objects**.

### The Problem

External 3D assets are **hostile by nature**:
- ❌ **Broken topology** (non-manifold, degenerate faces, self-intersections)
- ❌ **Extreme scale errors** (1000x too big or microscopic)
- ❌ **Transform chaos** (arbitrary rotations, off-center origins)
- ❌ **Shader incompatibilities** (DCC-specific materials)
- ❌ **Metadata injection** (embedded scripts, custom properties)
- ❌ **Coordinate system mismatches** (Y-up vs Z-up)

**Silent acceptance = pipeline corruption.**

### The Solution

This module implements a **9-stage sanitization pipeline** that:
- ✅ Detects and fixes broken geometry automatically
- ✅ Normalizes scale, rotation, and origin deterministically
- ✅ Strips external materials and rebuilds them safely
- ✅ Classifies assets as TRUSTED / CONDITIONALLY_TRUSTED / REJECTED
- ✅ Generates detailed JSON reports for audit trails
- ✅ Integrates with Meshy, Tripo, Kaedim, and custom APIs

---

## 🎯 KEY FEATURES

### 🔒 **Security-First Design**
- Sandboxed imports (no script execution)
- Memory and timeout limits per asset
- Whitelist-based material handling
- Deterministic sanitization (no guessing)

### 🛠️ **Auto-Fix Engine**
- Non-manifold edge repair
- Degenerate face removal
- Normal recalculation
- Loose geometry cleanup
- Ngon triangulation
- Scale normalization

### 📊 **Trust Classification**
Every asset is scored and classified:
- **TRUSTED** (0-20 risk score) - Clean, no fixes needed
- **CONDITIONALLY_TRUSTED** (21-50) - Fixed automatically
- **REJECTED** (51-100) - Unfixable or exceeds limits

### 🔌 **API Integrations**
Built-in hooks for:
- **Meshy.ai** (text-to-3D, image-to-3D)
- **Tripo3D** (fast image-to-3D)
- **Kaedim** (concept art conversion)
- **Generic REST APIs** (custom endpoints)

### 📁 **Format Support**
- **FBX** (Autodesk)
- **OBJ** (Wavefront)
- **glTF/GLB** (Khronos standard)
- **STL** (3D printing)
- **.blend** (Blender native, restricted)

### 🎮 **Pipeline Profiles**
Pre-configured for:
- **Game Engine** (Unity, Godot, Unreal, GameMaker)
- **PixelSynth** (pixel-perfect sprites)
- **ML Dataset** (machine learning training)
- **Cinematic** (high-fidelity rendering)

---

## 🚀 QUICK START

### Installation

The module is part of the MaySkull `blender_agent` package:

```python
from blender_agent.modules import (
    ExternalMeshIngestModule,
    ingest_for_game_engine,
    ingest_for_pixelsynth,
    ingest_from_meshy,
    ingest_from_tripo
)
```

### Basic Usage (Local File)

```python
from blender_agent.modules import ingest_for_game_engine

# Ingest external mesh
report = ingest_for_game_engine("path/to/external_mesh.glb")

# Check results
if report.pipeline_ready:
    print(f"✅ Asset ready: {report.blender_object_name}")
    print(f"   Trust: {report.trust_classification.value}")
    print(f"   Risk: {report.risk_score}/100")
else:
    print(f"❌ Rejected: {report.rejection_reason}")
```

### API Integration (Meshy.ai)

```python
from blender_agent.modules import ingest_from_meshy

# Fetch and ingest from Meshy API
report = ingest_from_meshy(
    api_key="your_meshy_api_key",
    job_id="meshy_abc123",
    target_pipeline="game"
)

print(report.get_summary())
```

### PixelSynth Pipeline

```python
from blender_agent.modules import ingest_for_pixelsynth

# Ingest for pixel-perfect sprite rendering
report = ingest_for_pixelsynth("character.glb")

if report.pipeline_ready:
    # Asset is ready for PixelSynthCaptureModule
    obj = bpy.data.objects[report.blender_object_name]
    # ... render sprites
```

---

## 📋 PIPELINE POSITION

```
External Sources (APIs, Uploads)
         ↓
    [UNTRUSTED INPUT]
         ↓
┌─────────────────────────────────────────┐
│  🛡️ ExternalMeshIngestModule             │  ← YOU ARE HERE
│  Sanitize, normalize, classify          │
└─────────────────────────────────────────┘
         ↓
    [SANITIZED ASSETS]
         ↓
┌─────────────────────────────────────────┐
│  ✅ AssetQALintModule                    │
│  Validate naming, hierarchy             │
└─────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────┐
│  🎮 GameEngineValidationAgent (if game)  │
│  🎨 PixelSynthCaptureModule (if pixel)   │
└─────────────────────────────────────────┘
```

---

## 🔄 INGESTION STAGES

### 1️⃣ **Format Detection**
Auto-detect file format from extension and magic bytes.

### 2️⃣ **Sandboxed Import**
Import into isolated Blender collection with security restrictions.

### 3️⃣ **Transform Normalization**
- Apply all transforms (bake into mesh)
- Reset origin to geometry center
- Normalize scale to 1.0-2.0m range
- Force Z-up coordinate system

### 4️⃣ **Geometry Sanitization**
- Detect and fix non-manifold edges
- Remove degenerate faces
- Delete loose vertices/edges
- Recalculate inverted normals
- Triangulate ngons (optional)

### 5️⃣ **Material Handling**
- Strip external materials (default)
- Assign default clay material
- Validate texture paths (optional)

### 6️⃣ **Rigging Validation**
- Check for armature
- Validate bone naming
- Normalize vertex weights
- Enforce scale consistency

### 7️⃣ **Trust Classification**
Calculate risk score and classify:
- **TRUSTED** - Ready for production
- **CONDITIONALLY_TRUSTED** - Auto-fixed, monitor
- **REJECTED** - Unfixable, block pipeline

### 8️⃣ **Fingerprinting**
Generate SHA256 hash for asset tracking and deduplication.

### 9️⃣ **Report Generation**
Emit detailed JSON report with all metadata.

---

## 📊 EXAMPLE REPORTS

### Example 1: Clean Asset (TRUSTED)

```
═══ INGEST REPORT ═══
Asset: Character_001
Trust: TRUSTED
Risk Score: 0/100
Pipeline Ready: ✓

Geometry:
  Vertices: 8,456
  Faces: 8,435
  Triangles: 8,435

✓ No issues detected

Fixes Applied (3):
  • Normalized scale to 1.5m range
  • Reset origin to geometry center
  • Stripped 3 materials
```

### Example 2: Auto-Fixed Asset (CONDITIONALLY_TRUSTED)

```
═══ INGEST REPORT ═══
Asset: Dragon_Mesh
Trust: CONDITIONALLY_TRUSTED
Risk Score: 9/100
Pipeline Ready: ✓

Geometry:
  Vertices: 23,450
  Faces: 46,780

Issues Detected (3):
  ⚠️ Inverted normals (78% faces inward) [FIXED]
  ⚠️ Found 47 loose vertices [FIXED]
  ⚠️ Found 234 ngons [FIXED]
```

### Example 3: Rejected Asset

```
═══ INGEST REPORT ═══
Asset: TripoMesh_001
Trust: REJECTED
Risk Score: 85/100
Pipeline Ready: ✗

Issues:
  ❌ Found 89 non-manifold edges (57 unfixable)
  ❌ Poly count 45,678 exceeds budget 10,000

REJECTION REASON:
Non-manifold geometry unfixable
```

---

## 🔌 API INTEGRATION

### Meshy.ai (Text-to-3D)

```python
from blender_agent.modules import MeshyIngestHook

meshy = MeshyIngestHook(api_key="your_key")

# Generate 3D from text
job_id = meshy.create_text_to_3d_task(
    prompt="fantasy dragon, game asset",
    art_style="realistic"
)

# Wait for completion
meshy.wait_for_completion(job_id, timeout=300)

# Ingest
report = meshy.ingest(job_id)
```

### Tripo3D (Image-to-3D)

```python
from blender_agent.modules import TripoIngestHook

tripo = TripoIngestHook(api_key="your_key")

# Convert image to 3D
task_id = tripo.create_image_to_3d_task("character.png")

# Ingest (fast, ~60s)
report = tripo.ingest(task_id)
```

### Batch Processing

```python
from blender_agent.modules import BatchAPIIngestion

# Ingest multiple assets
reports = BatchAPIIngestion.ingest_multiple(
    hook=meshy_hook,
    job_ids=["job1", "job2", "job3"],
    target_pipeline="game"
)

# Get summary
summary = BatchAPIIngestion.get_summary(reports)
print(f"Success rate: {summary['success_rate']*100:.0f}%")
```

---

## 🛠️ CONFIGURATION

### Ingestion Profiles

**Game Engine (High Strictness)**
```python
IngestRequest(
    target_pipeline=TargetPipeline.GAME,
    strictness=StrictnessLevel.HIGH,
    poly_budget=50000,
    ngon_policy=NgonPolicy.TRIANGULATE,
    material_policy=MaterialPolicy.STRIP,
    reject_on=["non_manifold", "extreme_scale"]
)
```

**PixelSynth (Critical Strictness)**
```python
IngestRequest(
    target_pipeline=TargetPipeline.PIXEL,
    strictness=StrictnessLevel.CRITICAL,
    poly_budget=10000,
    material_policy=MaterialPolicy.STRIP_FORCE,
    pixel_perfect_mode=True,
    reject_on=["non_manifold", "degenerate_faces"]
)
```

**ML Dataset (Low Strictness)**
```python
IngestRequest(
    target_pipeline=TargetPipeline.ML,
    strictness=StrictnessLevel.LOW,
    poly_budget=100000,
    auto_fix_enabled=True,
    reject_on=["non_manifold_unfixable"]
)
```

---

## 📚 DOCUMENTATION

| Document | Purpose |
|----------|---------|
| [MESH_INGEST_THREAT_MODEL.md](MESH_INGEST_THREAT_MODEL.md) | Complete threat model and architecture |
| [MESH_INGEST_EXAMPLES.md](MESH_INGEST_EXAMPLES.md) | 6 real-world example reports |
| [MESH_INGEST_INTEGRATION.md](MESH_INGEST_INTEGRATION.md) | Integration patterns and CI/CD |
| [external_mesh_ingest_schemas.py](external_mesh_ingest_schemas.py) | JSON schemas and type definitions |
| [external_mesh_ingest_module.py](external_mesh_ingest_module.py) | Core implementation |
| [external_mesh_ingest_api_hooks.py](external_mesh_ingest_api_hooks.py) | API integrations |

---

## 🧪 TESTING

### Unit Tests

```python
def test_ingest_clean_mesh():
    request = IngestRequest(
        source_type=SourceType.LOCAL,
        file_path="tests/clean_cube.glb"
    )
    report = ExternalMeshIngestModule.ingest(request)
    
    assert report.pipeline_ready == True
    assert report.risk_score < 20
```

### CI/CD Integration

```bash
# Run batch ingestion in CI pipeline
blender --background --python batch_ingest_ci.py -- \
  manifest.json \
  output_reports/

# Check exit code
if [ $? -eq 0 ]; then
  echo "✅ All assets passed"
else
  echo "❌ Ingestion failures"
  exit 1
fi
```

---

## 📈 SUCCESS METRICS

| Metric | Target | Current |
|--------|--------|---------|
| Ingestion Success Rate | >95% | - |
| Avg Risk Score | <15 | - |
| Avg Ingest Time | <5s | - |
| Auto-Fix Success | >80% | - |
| Rejection Rate | <5% | - |

---

## 🚨 THREAT MITIGATION

| Threat | Mitigation |
|--------|------------|
| Non-manifold geometry | Auto-fix with BMesh ops, reject if unfixable |
| Extreme scale | Normalize to 1.0-2.0m range |
| Inverted normals | Recalculate face normals |
| Material injection | Strip all, rebuild with default |
| Script injection | .blend imports restricted, no text blocks |
| Memory overflow | 512MB limit per asset |
| Timeout DoS | 30s timeout per asset |

---

## 🔒 SECURITY GUARANTEES

✅ **No silent failures** - Every fix is logged  
✅ **No script execution** - Imports are sandboxed  
✅ **No external dependencies** - Self-contained  
✅ **Deterministic** - Same input → same output  
✅ **Auditable** - Full JSON reports  

---

## 🛣️ ROADMAP

### ✅ Completed (v1.0.0)
- Core sanitization engine
- Multi-format support (FBX, OBJ, glTF, STL, .blend)
- API hooks (Meshy, Tripo, Kaedim)
- Trust classification system
- Batch processing
- Complete documentation

### 🚧 In Progress
- Performance optimization (parallel processing)
- Enhanced rigging validation
- Custom rule extensibility

### 📅 Planned (v1.1.0)
- Maya/3ds Max file support
- Real-time preview UI
- HTML report generation
- Asset version tracking
- Deduplication cache

---

## ❓ FAQ

**Q: Does this replace AssetQALintModule?**  
A: No. This runs BEFORE AssetQALint. Ingest sanitizes untrusted imports, QA validates trusted assets.

**Q: Can I use this without API integrations?**  
A: Yes! The core module works with local files. API hooks are optional.

**Q: What happens if auto-fix fails?**  
A: Asset is REJECTED with detailed error message. Regenerate or manually fix.

**Q: Does this modify my original files?**  
A: No. All fixes are applied to imported Blender objects, not source files.

**Q: Can I customize sanitization rules?**  
A: Yes! Extend `GeometrySanitizer` or create custom validation functions.

**Q: Is this deterministic?**  
A: Yes. Same input + same settings = same output, always.

**Q: How do I integrate with PixelSynth?**  
A: Use `ingest_for_pixelsynth()` or set `pixel_perfect_mode=True`. See [MESH_INGEST_INTEGRATION.md](MESH_INGEST_INTEGRATION.md).

**Q: What's the performance?**  
A: Typically 2-5s per asset. Large meshes (>100k polys) may take longer.

---

## 📞 SUPPORT

**Documentation:** See [MESH_INGEST_THREAT_MODEL.md](MESH_INGEST_THREAT_MODEL.md) for full architecture  
**Examples:** See [MESH_INGEST_EXAMPLES.md](MESH_INGEST_EXAMPLES.md) for 6 real-world scenarios  
**Integration:** See [MESH_INGEST_INTEGRATION.md](MESH_INGEST_INTEGRATION.md) for pipeline patterns  

---

## ⚖️ LICENSE

Part of the MaySkull Blender Agent System.

---

**🛡️ Keep your pipeline clean. Reject > Guess.**
