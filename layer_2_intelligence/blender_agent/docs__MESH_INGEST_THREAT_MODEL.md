# 🛡️ EXTERNAL MESH INGEST MODULE
## Threat Model & Architecture

**Module:** `ExternalMeshIngestModule`  
**Role:** Pipeline Security & Asset Sanitization (Front Door)  
**Status:** Production-Grade Specification  
**Date:** January 2026

---

## 🎯 MISSION STATEMENT

**Assume all external 3D assets are hostile until proven safe.**

The ExternalMeshIngestModule is the **gatekeeper** of the MaySkull Blender pipeline.  
It transforms untrusted, chaotic, API-sourced geometry into **clean, normalized, pipeline-compliant Blender assets**.

This module exists because:
- **External APIs return garbage** (broken topology, extreme scales, shader chaos)
- **User uploads are unpredictable** (arbitrary transforms, incompatible formats)
- **ML generators produce unstable meshes** (non-manifold, floating verts, inverted normals)
- **Silent failures destroy pipelines** (corrupted assets propagate downstream)

---

## ⚠️ THREAT MODEL

### **Threat Categories**

#### 1️⃣ **TOPOLOGY THREATS**
| Threat | Impact | Detection | Mitigation |
|--------|--------|-----------|------------|
| Non-manifold edges | Rendering glitches, export failures | BMesh.from_mesh() + edge.is_manifold | Auto-fix or reject |
| Degenerate faces | Zero-area triangles, Z-fighting | face.calc_area() < epsilon | Delete faces |
| Loose vertices | Invisible artifacts, broken UVs | vert.link_edges == [] | Delete or flag |
| Self-intersections | Boolean operation failures | BVH tree overlap detection | Flag, cannot auto-fix |
| Open boundaries | Water-tight requirement violations | Edge boundary loop detection | Reject or manual fix |

#### 2️⃣ **SCALE THREATS**
| Threat | Impact | Detection | Mitigation |
|--------|--------|-----------|------------|
| Extreme scale | Physics breaks, animation errors | Check world-space bounds | Normalize to 1.0-2.0m |
| Inconsistent units | API imports in cm/mm/inches | Parse import metadata | Force meter conversion |
| Scale baked into mesh | Prevents uniform operations | Check obj.scale != (1,1,1) | Apply scale, bake geometry |
| Armature-mesh mismatch | Rigging distortion | Compare armature vs mesh scale | Force consistency |

#### 3️⃣ **TRANSFORM THREATS**
| Threat | Impact | Detection | Mitigation |
|--------|--------|-----------|------------|
| Arbitrary rotation | Breaks axis-aligned ops | Check obj.rotation_euler | Apply rotation |
| Off-center origin | Pivot issues, animation drift | Check obj.location vs bounds center | Reset origin to geometry |
| Nested transforms | Compounded errors | Check parent hierarchy | Flatten transforms |
| Shear/skew | Invalid matrices | Check matrix orthogonality | Reject or decompose |

#### 4️⃣ **MATERIAL THREATS**
| Threat | Impact | Detection | Mitigation |
|--------|--------|-----------|------------|
| External shaders | DCC-specific, non-portable | Check node_tree complexity | Strip all materials |
| Missing textures | Broken file paths | Check image.filepath validity | Flag or assign default |
| Cycles vs Eevee | Incompatible node setups | Check shader node types | Convert or strip |
| Alpha chaos | Premultiplied vs straight | Check blend_method | Force opaque default |
| Excessive slots | >8 materials on one mesh | len(material_slots) | Merge or reject |

#### 5️⃣ **RIGGING THREATS**
| Threat | Impact | Detection | Mitigation |
|--------|--------|-----------|------------|
| Invalid bone names | Special chars, duplicates | Regex validation | Sanitize names |
| Broken parenting | Mesh not weight-painted | Check armature modifier | Flag or reject |
| Excessive bones | >256 for Unity/Godot | len(armature.bones) | Reject or warn |
| Invalid weights | Sum != 1.0 per vertex | Check vertex_groups | Normalize weights |
| Auto-rig artifacts | Mixamo/AccuRIG leftovers | Detect naming patterns | Strip metadata |

#### 6️⃣ **METADATA THREATS**
| Threat | Impact | Detection | Mitigation |
|--------|--------|-----------|------------|
| Arbitrary custom props | Injection vectors | Scan obj.keys() | Whitelist only |
| Embedded scripts | Security risk | Check .blend text blocks | Reject all |
| EXIF/GPS data | Privacy leak (STL) | Parse file headers | Strip on import |
| Malformed names | Unicode, special chars | Regex validation | Sanitize to ASCII |

---

## 🏗️ ARCHITECTURE

### **Pipeline Position**

```
┌─────────────────────────────────────────────────────────────────┐
│                    MAYSKULL ASSET PIPELINE                      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│  External APIs  │  (Meshy, Tripo, Kaedim, user uploads)
│  Generators     │
│  Unknown Files  │
└────────┬────────┘
         │ (UNTRUSTED INPUT)
         ▼
┌─────────────────────────────────────────────────────────────────┐
│             🛡️ ExternalMeshIngestModule 🛡️                      │
├─────────────────────────────────────────────────────────────────┤
│  1. FORMAT DETECTION   → Identify file type                     │
│  2. SANDBOXED IMPORT   → Isolated Blender context               │
│  3. NORMALIZATION      → Scale, origin, rotation, axes          │
│  4. SANITIZATION       → Fix/reject broken geometry             │
│  5. MATERIAL STRIP     → Remove external shaders                │
│  6. RIGGING VALIDATE   → Check armature consistency             │
│  7. TRUST CLASSIFY     → TRUSTED | CONDITIONAL | REJECTED       │
│  8. FINGERPRINT        → Hash for tracking                      │
│  9. REPORT EMIT        → JSON manifest + metadata               │
└────────┬────────────────────────────────────────────────────────┘
         │ (SANITIZED ASSETS)
         ▼
┌─────────────────────────────────────────────────────────────────┐
│              AssetQALintModule (Validation)                     │
└────────┬────────────────────────────────────────────────────────┘
         ▼
┌─────────────────────────────────────────────────────────────────┐
│       PixelSynthCaptureModule / GameEngineValidationAgent       │
└─────────────────────────────────────────────────────────────────┘
```

**Critical Position:**
- **BEFORE** AssetQALint (QA validates *sanitized* assets, not raw imports)
- **BEFORE** PixelSynth (pixel-perfect rendering requires clean geometry)
- **BEFORE** GameEngineValidation (engine checks assume trusted meshes)

---

## 🔄 INGESTION STAGES

### **Stage 1: Format Detection**
```python
Supported Formats:
  - FBX        → Auto-detect binary/ASCII
  - OBJ        → Parse .obj + .mtl
  - glTF/GLB   → Validate JSON schema
  - STL        → Binary/ASCII detection
  - .blend     → Restricted append (no scripts)

Detection Strategy:
  1. Check file extension
  2. Read magic bytes (header validation)
  3. Parse format-specific metadata
  4. Reject unsupported/malformed files
```

### **Stage 2: Sandboxed Import**
```python
Isolation Strategy:
  - Create temporary Blender context
  - Import into isolated collection
  - No script execution
  - No external dependencies
  - Timeout enforcement (30s per asset)
  - Memory limits (512MB per import)

Safety Mechanisms:
  - No bpy.ops.wm.append(..., link=True)  # Prevent external file links
  - No bpy.data.texts                    # Block embedded scripts
  - No custom node trees                 # Block shader injection
```

### **Stage 3: Normalization**
```python
Operations (applied in order):
  1. Apply all transforms         → bpy.ops.object.transform_apply()
  2. Reset origin to geometry     → bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY')
  3. Normalize scale to meters    → Detect bounds, scale to 1.0-2.0m target
  4. Align to world axes          → Force rotation_euler = (0, 0, 0)
  5. Center to world origin       → obj.location = (0, 0, 0)
  6. Validate coordinate system   → Check Z-up vs Y-up, convert if needed

Post-Normalization Checks:
  - obj.scale == (1.0, 1.0, 1.0)
  - obj.rotation_euler == (0, 0, 0)
  - obj.location close to (0, 0, 0) or documented offset
  - Matrix is orthonormal
```

### **Stage 4: Geometry Sanitization**
```python
Sanitization Rules:
  A. Non-Manifold Detection
     - Check edge.is_manifold for all edges
     - Flag edges with != 2 linked faces
     - Auto-fix: Remove doubles, recalc normals
     - If unfixable → REJECT

  B. Degenerate Face Removal
     - Detect faces with area < 1e-6
     - Delete zero-area triangles
     - Merge close vertices (threshold 0.0001m)

  C. Normal Validation
     - Check face.normal length (should be ~1.0)
     - Detect inverted normals (inside-out mesh)
     - Auto-fix: bpy.ops.mesh.normals_make_consistent()

  D. Ngon Policy
     - Count faces with >4 vertices
     - If count > threshold → triangulate or reject
     - Support quad-preserve mode for subd workflows

  E. Poly Budget Enforcement
     - Count total faces
     - If exceeds budget → decimate or reject
     - Log original vs final poly count

  F. UV Validation
     - Check for UV layers
     - Detect overlapping UVs (if critical)
     - Flag missing UVs (not blocking)

  G. Vertex Color Validation
     - Detect vertex color layers
     - Check for NaN/Inf values
     - Strip or normalize
```

### **Stage 5: Material Handling**
```python
Default Policy: STRIP ALL

Workflow:
  1. Remove all material slots
  2. Clear all node trees
  3. Assign default_material (clay gray)
  4. Log stripped material names

Whitelist Mode (optional):
  - Allow specific Principled BSDF patterns
  - Convert external shaders to Principled
  - Validate texture paths (must be in project)

PixelSynth Mode:
  - Strip materials
  - Prepare for PixelMaterial assignment
  - Preserve vertex colors if present
```

### **Stage 6: Rigging Validation**
```python
Detection:
  - Check for armature modifier
  - Validate vertex groups
  - Count bones

Validation Rules:
  A. Bone Naming
     - ASCII alphanumeric + underscore only
     - No special chars: <>:"|?*
     - No duplicates
     - Max length 63 chars

  B. Weight Validation
     - Check all vertices have normalized weights
     - Detect unweighted vertices (orphans)
     - Sum of weights per vertex == 1.0 ± 0.01

  C. Scale Consistency
     - Compare armature.scale vs mesh.scale
     - Force both to (1, 1, 1)
     - Apply pose as rest pose if needed

  D. Bone Count Limits
     - Unity: <= 256 bones
     - Godot: <= 512 bones
     - Unreal: <= 512 bones
     - GameMaker: N/A (sprite-only)

Actions:
  - If rigged but broken → REJECT (don't guess)
  - If unrigged → FLAG for downstream
  - If rigged and valid → TRUSTED (rigging preserved)
```

### **Stage 7: Trust Classification**
```python
Classification Logic:

TRUSTED:
  - All sanitization rules PASSED
  - No auto-fixes required
  - No geometry issues detected
  - Rigging (if present) is valid
  - Risk score 0-20

CONDITIONALLY_TRUSTED:
  - Minor auto-fixes applied (triangulation, scale)
  - Warnings present but not blocking
  - Rigging valid but non-standard
  - Risk score 21-50

REJECTED:
  - Non-manifold unfixable
  - Extreme scale beyond repair
  - Broken rigging (if rig required)
  - Poly count exceeds hard limit
  - Risk score 51+

Trust Score Calculation:
  Score = Σ(issue_weight × severity)
  - Non-manifold edge: 10 pts
  - Degenerate face: 3 pts
  - Inverted normal: 2 pts
  - Scale issue: 5 pts
  - Missing UVs: 1 pt
  - Material stripped: 0 pts (expected)
```

### **Stage 8: Fingerprinting**
```python
Asset Hash (SHA256):
  Inputs:
    - Vertex positions (rounded to 6 decimals)
    - Face indices
    - Vertex count
    - Face count
    - Bone names (if rigged)
    - File source identifier

  Purpose:
    - Deduplicate imports
    - Track asset versions
    - Audit trail for security
    - Cache sanitization results
```

### **Stage 9: Report Emission**
```python
Ingest Report (JSON):
  {
    "ingest_id": "uuid",
    "timestamp": "ISO 8601",
    "source": {
      "type": "api | upload | local",
      "identifier": "meshy_job_123",
      "format": "glb",
      "file_size_bytes": 4567890
    },
    "sanitization": {
      "fixes_applied": [...],
      "issues_detected": [...],
      "geometry_stats": {
        "vertices": 12453,
        "faces": 24680,
        "triangles": 24680,
        "ngons_found": 0,
        "poly_budget_used": 0.25
      }
    },
    "trust_classification": "TRUSTED",
    "risk_score": 15,
    "asset_fingerprint": "sha256:abc123...",
    "blender_object_name": "sanitized_mesh_001",
    "pipeline_ready": true
  }
```

---

## 🔧 DESIGN PRINCIPLES

### **1. Reject > Guess**
**Never silently accept broken geometry.**  
If a mesh is non-manifold and auto-fix fails → REJECT with clear error.  
Guessing propagates corruption downstream.

### **2. Determinism First**
**Same input → same output, always.**  
No random behavior. No timestamp-dependent logic.  
Enable caching and reproducibility.

### **3. Explicit Over Implicit**
**Every fix is logged.**  
Every rejection is explained.  
No "magic" that hides problems.

### **4. Defense in Depth**
**Multiple validation layers:**
- Format validation (file header)
- Import sandboxing (isolated context)
- Geometry checks (BMesh analysis)
- Trust scoring (risk quantification)
- Post-ingest QA (AssetQALint integration)

### **5. Performance Boundaries**
**Per-asset limits:**
- Import timeout: 30 seconds
- Memory limit: 512MB
- Poly count hard limit: 1M triangles (configurable)
- Batch size: 50 assets max

---

## 🎛️ CONFIGURATION PROFILES

### **Profile: ML_DATASET**
```python
{
  "strictness": "low",
  "auto_fix": true,
  "poly_budget": 100000,
  "ngon_policy": "triangulate",
  "material_policy": "strip",
  "rigging_required": false,
  "reject_on": ["non_manifold_unfixable"]
}
```

### **Profile: GAME_ENGINE**
```python
{
  "strictness": "high",
  "auto_fix": true,
  "poly_budget": 50000,
  "ngon_policy": "reject",
  "material_policy": "strip",
  "rigging_required": false,
  "reject_on": ["non_manifold", "extreme_scale", "inverted_normals"]
}
```

### **Profile: PIXELSYNTH**
```python
{
  "strictness": "critical",
  "auto_fix": true,
  "poly_budget": 10000,
  "ngon_policy": "triangulate",
  "material_policy": "strip_force",
  "rigging_required": false,
  "reject_on": ["non_manifold", "degenerate_faces", "scale_error"],
  "pixel_perfect_mode": true
}
```

### **Profile: CINEMATIC**
```python
{
  "strictness": "medium",
  "auto_fix": false,  # Manual review required
  "poly_budget": 5000000,
  "ngon_policy": "allow_quads",
  "material_policy": "validate_paths",
  "rigging_required": false,
  "reject_on": ["non_manifold_unfixable"]
}
```

---

## 🔌 EXTENSION HOOKS

### **Custom Sanitization Rules**
```python
from blender_agent.modules import SanitizationRule

class CustomTopologyRule(SanitizationRule):
    def validate(self, obj, context):
        # Custom validation logic
        pass
    
    def auto_fix(self, obj, context):
        # Custom fix logic
        return success

# Register custom rule
SANITIZATION_REGISTRY.register(CustomTopologyRule)
```

### **API Integrations**
```python
# Meshy API Hook
class MeshyIngestHook:
    def fetch_and_ingest(self, job_id):
        mesh_data = meshy_client.download(job_id)
        return ExternalMeshIngestModule.ingest(
            source_type="api",
            identifier=f"meshy_{job_id}",
            format="glb",
            data=mesh_data,
            profile="GAME_ENGINE"
        )

# Tripo API Hook
class TripoIngestHook:
    def fetch_and_ingest(self, task_id):
        mesh_data = tripo_client.download(task_id)
        return ExternalMeshIngestModule.ingest(
            source_type="api",
            identifier=f"tripo_{task_id}",
            format="obj",
            data=mesh_data,
            profile="ML_DATASET"
        )
```

---

## 📊 SUCCESS METRICS

**Ingest Success Rate:**
- Target: >95% TRUSTED or CONDITIONALLY_TRUSTED
- Reject rate: <5% (catastrophic failures only)

**Performance:**
- Average ingest time: <5 seconds per asset
- Batch ingest: 50 assets in <3 minutes

**Reliability:**
- Zero silent failures
- 100% report generation
- Deterministic results (same hash → same output)

**Security:**
- Zero script injections
- Zero external file links
- Zero unvalidated metadata

---

## 🚨 FAILURE MODES

### **Hard Rejections (Block Import)**
- Non-manifold geometry (unfixable)
- Extreme scale (>1000x or <0.001x)
- Malformed file (corrupt headers)
- Timeout exceeded
- Memory limit exceeded

### **Soft Failures (Import with Warnings)**
- Minor scale corrections applied
- Ngons triangulated
- Materials stripped
- Missing UVs (non-critical)

### **Logging Requirements**
All failures must emit:
- Error code (e.g., `INGEST_E001_NON_MANIFOLD`)
- Human-readable message
- Affected geometry details (vert/face indices)
- Suggested manual fix (if available)
- Trust classification rationale

---

## 🧪 TESTING STRATEGY

### **Unit Tests**
- Test each sanitization rule in isolation
- Test each format importer (FBX, OBJ, glTF, STL)
- Test trust classification logic
- Test fingerprint uniqueness

### **Integration Tests**
- Test full ingest → QA → PixelSynth pipeline
- Test batch ingestion (50 assets)
- Test API hook integrations (Meshy, Tripo)

### **Hostile Input Tests**
- Malformed FBX (truncated file)
- Extreme scale meshes (1000000x)
- Self-intersecting geometry
- Inverted normals
- Embedded scripts in .blend
- 10M poly mesh (exceed budget)
- Non-manifold cube
- Zero-area faces

---

## 📚 RELATED MODULES

**AssetQALintModule:**
- Runs AFTER ExternalMeshIngestModule
- Validates sanitized assets
- Checks naming, hierarchy, scene hygiene

**GameEngineValidationAgent:**
- Runs AFTER QA
- Validates engine-specific constraints
- Checks for Unity/Godot/Unreal/GameMaker compliance

**PixelSynthCaptureModule:**
- Consumes sanitized meshes
- Requires clean geometry for pixel-perfect rendering
- Relies on ExternalMeshIngestModule's material stripping

---

## 🛠️ IMPLEMENTATION PRIORITY

**Phase 1: Core (Week 1)**
- Format detection
- Sandboxed import
- Basic normalization
- Non-manifold detection

**Phase 2: Sanitization (Week 2)**
- Geometry sanitization rules
- Material stripping
- Trust classification
- Report generation

**Phase 3: Integration (Week 3)**
- API hooks (Meshy, Tripo)
- PixelSynth integration
- QA pipeline connection
- Batch processing

**Phase 4: Production (Week 4)**
- Performance optimization
- Hostile input testing
- Documentation finalization
- Deployment readiness

---

**END OF THREAT MODEL**
