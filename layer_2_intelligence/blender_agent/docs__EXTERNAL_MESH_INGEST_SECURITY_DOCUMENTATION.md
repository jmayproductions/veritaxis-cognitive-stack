# 🛡️ EXTERNAL MESH INGEST MODULE
## Security Architecture & Technical Specification

**Version:** 1.0.0  
**Date:** 2026-01-04  
**Status:** PRODUCTION READY  
**Security Classification:** CRITICAL INFRASTRUCTURE

---

## TABLE OF CONTENTS

1. [Executive Summary](#executive-summary)
2. [Threat Model](#threat-model)
3. [Pipeline Architecture](#pipeline-architecture)
4. [Geometry Sanitization Rules](#geometry-sanitization-rules)
5. [Trust Classification Logic](#trust-classification-logic)
6. [JSON Schemas](#json-schemas)
7. [Implementation Reference](#implementation-reference)
8. [API Integration Hooks](#api-integration-hooks)
9. [Example Reports](#example-reports)
10. [Extension Points](#extension-points)
11. [Security Best Practices](#security-best-practices)

---

## EXECUTIVE SUMMARY

The **ExternalMeshIngestModule** is the security perimeter and front door of the MaySkull asset pipeline. It operates under a **zero-trust security model**, treating all incoming 3D geometry as hostile until proven safe.

### Key Features

✅ **Sandboxed Import** — All file operations isolated  
✅ **Deterministic Sanitization** — No silent failures  
✅ **Risk-Based Classification** — TRUSTED | CONDITIONAL | REJECTED  
✅ **Complete Audit Trail** — Every fix logged and reportable  
✅ **Headless Operation** — No GUI dependencies  
✅ **Multi-Format Support** — FBX, OBJ, glTF/GLB, STL, .blend  
✅ **API Integration** — Meshy, Tripo3D, Kaedim, custom endpoints  
✅ **PixelSynth Compatible** — Pixel-perfect mode for sprites

### Design Philosophy

> **REJECT > GUESS**  
> If the module doesn't know what to do with geometry, it rejects it.  
> If a fix can't be verified, it's logged but not applied.  
> All decisions are explainable and auditable.

---

## THREAT MODEL

### Attack Surface

The module assumes **ALL** incoming geometry is potentially hostile. Assets may originate from:

- External AI generation APIs (Meshy, Tripo, etc.)
- Unvalidated user uploads
- Third-party asset stores
- Scraped/downloaded models
- Procedurally generated geometry

### Threat Categories

#### 🔴 CRITICAL THREATS

| Threat | Description | Mitigation |
|--------|-------------|------------|
| **Topology Corruption** | Non-manifold edges, degenerate faces | Detect + auto-fix with validation |
| **Scale Attacks** | Extreme dimensions causing memory overflow | Enforce scale normalization |
| **Material Injection** | Malicious shader nodes, texture paths | Strip materials by default |
| **Format Exploits** | Malformed file headers, buffer overflows | Magic byte validation + error handling |
| **Embedded Scripts** | Python scripts in .blend files | Disable script execution on import |

#### 🟠 HIGH THREATS

| Threat | Description | Mitigation |
|--------|-------------|------------|
| **Rigging Exploits** | Excessive bone counts, cyclic hierarchies | Validate armature structure |
| **Excessive Poly Counts** | DoS via polygon bombs | Enforce poly budget |
| **UV Corruption** | Invalid UV mappings causing render crashes | Validate UV layers |
| **Normal Inversion** | Inverted normals causing visual artifacts | Auto-detect and recalculate |
| **Metadata Injection** | Custom properties with malicious payloads | Strip untrusted metadata |

#### 🟡 MEDIUM THREATS

| Threat | Description | Mitigation |
|--------|-------------|------------|
| **Loose Geometry** | Floating vertices causing instability | Auto-delete loose elements |
| **Ngon Abuse** | High-vert polygons causing errors | Triangulation policy |
| **Axis Confusion** | Y-up vs Z-up coordinate system mismatches | Enforce axis conversion |
| **Transform Baking** | Unapplied transforms causing export issues | Force transform application |

### Zero-Trust Principles

1. **Default Deny** — Reject unknown formats and patterns
2. **Least Privilege** — Import with minimal permissions (no scripts)
3. **Defense in Depth** — Multiple validation layers
4. **Fail Secure** — Errors cause rejection, not silent acceptance
5. **Audit Everything** — Complete logging of all decisions

---

## PIPELINE ARCHITECTURE

### Ingestion Stages

The module processes assets through **8 sequential stages**:

```
┌─────────────────────────────────────────────────────────────┐
│                    STAGE 1: FORMAT DETECTION                │
│  • Magic byte analysis                                      │
│  • Extension validation                                     │
│  • Format capability check                                  │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                   STAGE 2: SANDBOXED IMPORT                 │
│  • Isolated collection                                      │
│  • No script execution                                      │
│  • Format-specific importer                                 │
│  • Error boundary                                           │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                STAGE 3: TRANSFORM NORMALIZATION             │
│  • Apply all transforms                                     │
│  • Reset origin to geometry center                          │
│  • Normalize scale to 1.0-2.0m                              │
│  • Center to world origin                                   │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│               STAGE 4: GEOMETRY SANITIZATION                │
│  • Non-manifold detection                                   │
│  • Degenerate face removal                                  │
│  • Loose geometry cleanup                                   │
│  • Normal validation/recalculation                          │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                  STAGE 5: MATERIAL HANDLING                 │
│  • Policy-based stripping                                   │
│  • Texture path validation                                  │
│  • Default material assignment                              │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                STAGE 6: TRUST CLASSIFICATION                │
│  • Risk score calculation                                   │
│  • Issue severity assessment                                │
│  • Rejection decision                                       │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                  STAGE 7: FINGERPRINTING                    │
│  • SHA256 hash generation                                   │
│  • Unique asset identification                              │
│  • Duplicate detection support                              │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│                 STAGE 8: REPORT GENERATION                  │
│  • JSON report export                                       │
│  • Metrics collection                                       │
│  • Audit trail completion                                   │
└─────────────────────────────────────────────────────────────┘
```

### Stage Interactions

- **Fail-Fast:** Any stage can terminate processing with REJECTED status
- **Cumulative Risk:** Each stage adds to the risk score
- **Logged Decisions:** All fixes and rejections are recorded
- **Deterministic:** Same input always produces same output

---

## GEOMETRY SANITIZATION RULES

### Rule Set Overview

Each rule has:
- **Issue ID** — Unique identifier (e.g., `TOPO_001_NON_MANIFOLD`)
- **Category** — Topology, Scale, Transform, Material, Rigging, Metadata
- **Severity** — INFO, WARN, FAIL
- **Auto-Fix** — Whether automatic correction is attempted

### Topology Rules

#### TOPO_001: Non-Manifold Edges

**Detection:**
```python
for edge in bm.edges:
    if not edge.is_manifold:
        # Flag as non-manifold
```

**Fix Strategy:**
1. Merge close vertices (tolerance: 0.0001)
2. Recalculate face normals
3. Re-check for remaining issues

**Severity:** FAIL (blocks pipeline if unfixable)

**Rejection Trigger:** `non_manifold_unfixable` in `reject_on` list

---

#### TOPO_002: Degenerate Faces

**Detection:**
```python
for face in bm.faces:
    if face.calc_area() < EPSILON:
        # Zero-area face detected
```

**Fix Strategy:**
- Delete all zero-area faces

**Severity:** FAIL

**Rejection Trigger:** `degenerate_faces` in `reject_on` list

---

#### TOPO_003: Loose Geometry

**Detection:**
```python
loose_verts = [v for v in bm.verts if not v.link_edges]
loose_edges = [e for e in bm.edges if not e.link_faces]
```

**Fix Strategy:**
- Delete loose vertices
- Delete loose edges

**Severity:** WARN (auto-fixable, doesn't block)

---

#### TOPO_004: Inverted Normals

**Detection:**
```python
# Calculate mesh center
center = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)

# Check normal direction
inward_count = 0
for face in bm.faces:
    face_to_center = center - face.calc_center_median()
    if face.normal.dot(face_to_center) < 0:
        inward_count += 1

inward_ratio = 1.0 - (inward_count / len(bm.faces))

# Flag if >70% faces point inward
if inward_ratio > 0.7:
    # Likely inverted
```

**Fix Strategy:**
- Recalculate all face normals

**Severity:** WARN

---

### Scale Rules

#### SCALE_001: Extreme Dimensions

**Detection:**
```python
bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
dimensions = max(bbox) - min(bbox)
max_dimension = max(dimensions)

if max_dimension > 1000.0 or max_dimension < 0.001:
    # Extreme scale detected
```

**Fix Strategy:**
- Normalize to 1.0-2.0 meter range

**Severity:** FAIL

**Rejection Trigger:** `extreme_scale` in `reject_on` list

---

### Material Rules

#### MAT_001: External Material Detected

**Detection:**
```python
if len(obj.material_slots) > 0:
    # External materials present
```

**Fix Strategy (based on policy):**

| Policy | Action |
|--------|--------|
| `STRIP` | Remove all materials |
| `STRIP_FORCE` | Remove materials + clear node trees |
| `VALIDATE_PATHS` | Keep materials, validate texture paths |
| `WHITELIST` | Allow specific shader patterns only |
| `PRESERVE` | Keep all materials (⚠️ dangerous) |

**Severity:** WARN (with STRIP policy)

---

### Performance Rules

#### PERF_001: Poly Budget Exceeded

**Detection:**
```python
if stats.faces > request.poly_budget:
    # Budget exceeded
```

**Fix Strategy:**
- Decimate modifier (optional, not default)

**Severity:** FAIL

**Risk Score Impact:** +15 points

**Rejection Trigger:** Always blocks if exceeded

---

## TRUST CLASSIFICATION LOGIC

### Classification Formula

```python
risk_score = 0

# Accumulate risk from issues
for issue in issues:
    if issue.severity == FAIL and not issue.auto_fixed:
        risk_score += 10
    elif issue.severity == WARN:
        risk_score += 3
    elif issue.severity == INFO:
        risk_score += 0

# Check poly budget
if faces > poly_budget:
    risk_score += 15

# Check rejection rules
for issue in issues:
    if issue.severity == FAIL and not issue.auto_fixed:
        if issue.type in reject_on:
            risk_score = max(risk_score, 51)  # Force rejection

# Cap at 100
risk_score = min(risk_score, 100)

# Classify
if risk_score <= 20:
    classification = TRUSTED
elif risk_score <= 50:
    classification = CONDITIONALLY_TRUSTED
else:
    classification = REJECTED
```

### Classification Thresholds

| Score Range | Classification | Meaning | Pipeline Ready? |
|-------------|----------------|---------|-----------------|
| 0-20 | **TRUSTED** | Passed all checks, no fixes needed | ✅ YES |
| 21-50 | **CONDITIONALLY_TRUSTED** | Passed with auto-fixes | ✅ YES |
| 51-100 | **REJECTED** | Failed critical checks | ❌ NO |

### Explainability

Every classification includes:
- **Risk Score** — Numeric value (0-100)
- **Rejection Reason** — Human-readable explanation (if rejected)
- **Issues List** — All detected problems with severity
- **Fixes Applied** — All automatic corrections

---

## JSON SCHEMAS

### IngestRequest Schema

**Purpose:** Define input contract for mesh ingestion

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "IngestRequest",
  "type": "object",
  "required": ["source_type", "source_identifier", "file_format"],
  "properties": {
    "source_type": {
      "type": "string",
      "enum": ["api", "upload", "local", "procedural"]
    },
    "source_identifier": {
      "type": "string",
      "description": "API job ID, file path, or unique identifier"
    },
    "file_format": {
      "type": "string",
      "enum": ["fbx", "obj", "gltf", "glb", "stl", "blend", "unknown"]
    },
    "file_path": {
      "type": ["string", "null"],
      "description": "Path to local file (if applicable)"
    },
    "target_pipeline": {
      "type": "string",
      "enum": ["pixel", "game", "ml", "cinematic", "generic"],
      "default": "generic"
    },
    "strictness": {
      "type": "string",
      "enum": ["low", "medium", "high", "critical"],
      "default": "medium"
    },
    "auto_fix_enabled": {
      "type": "boolean",
      "default": true
    },
    "poly_budget": {
      "type": "integer",
      "minimum": 1000,
      "default": 100000
    },
    "ngon_policy": {
      "type": "string",
      "enum": ["allow", "allow_quads", "triangulate", "reject"],
      "default": "triangulate"
    },
    "material_policy": {
      "type": "string",
      "enum": ["strip", "strip_force", "validate_paths", "whitelist", "preserve"],
      "default": "strip"
    },
    "rigging_required": {
      "type": "boolean",
      "default": false
    },
    "reject_on": {
      "type": "array",
      "items": {"type": "string"},
      "default": ["non_manifold_unfixable", "extreme_scale", "malformed_file"]
    },
    "pixel_perfect_mode": {
      "type": "boolean",
      "default": false,
      "description": "Enable PixelSynth-specific optimizations"
    },
    "preserve_vertex_colors": {
      "type": "boolean",
      "default": true
    },
    "preserve_uv_layers": {
      "type": "boolean",
      "default": true
    },
    "force_z_up": {
      "type": "boolean",
      "default": true
    },
    "normalize_scale": {
      "type": "boolean",
      "default": true
    },
    "timeout_seconds": {
      "type": "integer",
      "minimum": 5,
      "maximum": 300,
      "default": 30
    },
    "memory_limit_mb": {
      "type": "integer",
      "minimum": 128,
      "maximum": 8192,
      "default": 512
    },
    "request_id": {
      "type": "string",
      "format": "uuid"
    },
    "user_tags": {
      "type": "object",
      "additionalProperties": {"type": "string"}
    }
  }
}
```

### IngestReport Schema

**Purpose:** Define output contract for sanitization results

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "IngestReport",
  "type": "object",
  "required": ["ingest_id", "trust_classification", "pipeline_ready"],
  "properties": {
    "ingest_id": {
      "type": "string",
      "format": "uuid"
    },
    "request_id": {
      "type": "string"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "source_type": {
      "type": "string",
      "enum": ["api", "upload", "local", "procedural"]
    },
    "source_identifier": {
      "type": "string"
    },
    "file_format": {
      "type": "string",
      "enum": ["fbx", "obj", "gltf", "glb", "stl", "blend", "unknown"]
    },
    "file_size_bytes": {
      "type": "integer",
      "minimum": 0
    },
    "issues_detected": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "category": {
            "type": "string",
            "enum": ["topology", "scale", "transform", "material", "rigging", "metadata", "performance", "security"]
          },
          "severity": {
            "type": "string",
            "enum": ["info", "warn", "fail"]
          },
          "issue_id": {
            "type": "string"
          },
          "message": {
            "type": "string"
          },
          "affected_elements": {
            "type": "array",
            "items": {"type": "string"}
          },
          "auto_fixed": {
            "type": "boolean"
          },
          "fix_description": {
            "type": ["string", "null"]
          }
        }
      }
    },
    "fixes_applied": {
      "type": "array",
      "items": {"type": "string"}
    },
    "geometry_stats": {
      "type": "object",
      "properties": {
        "vertices": {"type": "integer"},
        "edges": {"type": "integer"},
        "faces": {"type": "integer"},
        "triangles": {"type": "integer"},
        "quads": {"type": "integer"},
        "ngons": {"type": "integer"},
        "non_manifold_edges": {"type": "integer"},
        "degenerate_faces": {"type": "integer"},
        "loose_vertices": {"type": "integer"},
        "loose_edges": {"type": "integer"},
        "material_slots": {"type": "integer"},
        "materials_stripped": {"type": "integer"},
        "uv_layers": {"type": "integer"},
        "vertex_color_layers": {"type": "integer"},
        "has_armature": {"type": "boolean"},
        "bone_count": {"type": "integer"},
        "vertex_groups": {"type": "integer"},
        "poly_budget_used": {"type": "number", "minimum": 0, "maximum": 1},
        "memory_mb": {"type": "number"}
      }
    },
    "transform_info": {
      "type": "object",
      "properties": {
        "original_scale": {"type": "array", "items": {"type": "number"}},
        "original_rotation": {"type": "array", "items": {"type": "number"}},
        "original_location": {"type": "array", "items": {"type": "number"}},
        "final_scale": {"type": "array", "items": {"type": "number"}},
        "final_rotation": {"type": "array", "items": {"type": "number"}},
        "final_location": {"type": "array", "items": {"type": "number"}},
        "scale_normalized": {"type": "boolean"},
        "rotation_applied": {"type": "boolean"},
        "origin_reset": {"type": "boolean"},
        "axis_converted": {"type": "boolean"}
      }
    },
    "trust_classification": {
      "type": "string",
      "enum": ["trusted", "conditionally_trusted", "rejected"]
    },
    "risk_score": {
      "type": "integer",
      "minimum": 0,
      "maximum": 100
    },
    "pipeline_ready": {
      "type": "boolean"
    },
    "rejection_reason": {
      "type": ["string", "null"]
    },
    "asset_fingerprint": {
      "type": "string",
      "pattern": "^sha256:[a-f0-9]{16}$"
    },
    "blender_object_name": {
      "type": "string"
    },
    "blender_collection": {
      "type": "string"
    },
    "ingest_time_seconds": {
      "type": "number",
      "minimum": 0
    },
    "memory_peak_mb": {
      "type": "number",
      "minimum": 0
    },
    "sanitization_profile": {
      "type": "string"
    },
    "blender_version": {
      "type": "string"
    },
    "module_version": {
      "type": "string"
    }
  }
}
```

---

## IMPLEMENTATION REFERENCE

### Core Module Paths

```
blender_agent/modules/
├── external_mesh_ingest_module.py       # Main ingestion engine
├── external_mesh_ingest_schemas.py      # Data structures & JSON schemas
└── external_mesh_ingest_api_hooks.py    # API integration hooks
```

### Python Usage Examples

#### Basic Ingestion

```python
from blender_agent.modules.external_mesh_ingest_module import ExternalMeshIngestModule
from blender_agent.modules.external_mesh_ingest_schemas import (
    IngestRequest, SourceType, FileFormat, TargetPipeline
)

# Create request
request = IngestRequest(
    source_type=SourceType.LOCAL,
    source_identifier="/path/to/model.fbx",
    file_format=FileFormat.FBX,
    file_path="/path/to/model.fbx",
    target_pipeline=TargetPipeline.GAME
)

# Run ingestion
report = ExternalMeshIngestModule.ingest(request)

# Check results
if report.pipeline_ready:
    print(f"✅ TRUSTED: {report.blender_object_name}")
    print(f"Risk Score: {report.risk_score}/100")
else:
    print(f"❌ REJECTED: {report.rejection_reason}")
```

#### PixelSynth Pipeline

```python
from blender_agent.modules.external_mesh_ingest_module import ingest_for_pixelsynth

# Quick function with strict validation
report = ingest_for_pixelsynth("/path/to/character.glb")

if report.trust_classification.value == "trusted":
    # Safe to use in PixelSynth
    pass
```

#### Game Engine Export

```python
from blender_agent.modules.external_mesh_ingest_module import ingest_for_game_engine
from blender_agent.modules.external_mesh_ingest_schemas import FileFormat

report = ingest_for_game_engine(
    file_path="/path/to/prop.fbx",
    format=FileFormat.FBX
)

print(f"Poly Budget Used: {report.geometry_stats.poly_budget_used * 100:.1f}%")
```

#### Batch Processing

```python
requests = [
    IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier=f"asset_{i}.obj",
        file_format=FileFormat.OBJ,
        file_path=f"/assets/asset_{i}.obj"
    )
    for i in range(10)
]

reports = ExternalMeshIngestModule.ingest_batch(requests)

for report in reports:
    print(f"{report.source_identifier}: {report.trust_classification.value}")
```

---

## API INTEGRATION HOOKS

### Supported APIs

| Service | Hook Class | Format | Status |
|---------|-----------|--------|--------|
| **Meshy.ai** | `MeshyIngestHook` | GLB | ✅ Implemented |
| **Tripo3D** | `TripoIngestHook` | GLB | ✅ Implemented |
| **Kaedim** | `KaedimIngestHook` | FBX | ✅ Implemented |
| **Custom** | `GenericAPIIngestHook` | Configurable | ✅ Implemented |

### Meshy.ai Integration

```python
from blender_agent.modules.external_mesh_ingest_api_hooks import MeshyIngestHook

# Initialize hook
hook = MeshyIngestHook(api_key="your_meshy_api_key")

# Create generation task
job_id = hook.create_text_to_3d_task(
    prompt="low poly medieval sword",
    art_style="realistic"
)

# Wait for completion
if hook.wait_for_completion(job_id, timeout=300):
    # Ingest result
    report = hook.ingest(job_id, target_pipeline=TargetPipeline.GAME)
    
    if report.pipeline_ready:
        print(f"✅ Asset ready: {report.blender_object_name}")
```

### Tripo3D Integration

```python
from blender_agent.modules.external_mesh_ingest_api_hooks import TripoIngestHook

hook = TripoIngestHook(api_key="your_tripo_api_key")

# Create image-to-3D task
task_id = hook.create_image_to_3d_task(
    image_path="/path/to/concept.png",
    model_version="default"
)

# Ingest result
report = hook.ingest(task_id, target_pipeline=TargetPipeline.CINEMATIC)
```

### Kaedim Integration

```python
from blender_agent.modules.external_mesh_ingest_api_hooks import KaedimIngestHook

hook = KaedimIngestHook(api_key="your_kaedim_api_key")

# Ingest completed asset
report = hook.ingest(
    asset_id="kaedim_asset_123",
    target_pipeline=TargetPipeline.GAME
)
```

### Custom API Integration

```python
from blender_agent.modules.external_mesh_ingest_api_hooks import GenericAPIIngestHook
from blender_agent.modules.external_mesh_ingest_schemas import FileFormat

hook = GenericAPIIngestHook(
    api_key="your_custom_api_key",
    base_url="https://your-api.com/v1",
    download_endpoint="/models/{job_id}/download",
    file_format=FileFormat.GLB
)

report = hook.ingest(job_id="custom_job_456")
```

### Batch API Ingestion

```python
from blender_agent.modules.external_mesh_ingest_api_hooks import (
    BatchAPIIngestion, MeshyIngestHook
)

hook = MeshyIngestHook(api_key="your_api_key")

job_ids = ["job_1", "job_2", "job_3", "job_4", "job_5"]

reports = BatchAPIIngestion.ingest_multiple(
    hook=hook,
    job_ids=job_ids,
    target_pipeline=TargetPipeline.GAME
)

# Get summary statistics
summary = BatchAPIIngestion.get_summary(reports)

print(f"Success Rate: {summary['success_rate'] * 100:.1f}%")
print(f"Avg Risk Score: {summary['avg_risk_score']:.1f}")
print(f"Rejected: {summary['rejected']}/{summary['total_assets']}")
```

---

## EXAMPLE REPORTS

### Example 1: TRUSTED Asset

```json
{
  "ingest_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "request_id": "12345678-abcd-1234-abcd-1234567890ab",
  "timestamp": "2026-01-04T12:34:56.789Z",
  "source_type": "local",
  "source_identifier": "/assets/medieval_sword.glb",
  "file_format": "glb",
  "file_size_bytes": 524288,
  "issues_detected": [],
  "fixes_applied": [],
  "geometry_stats": {
    "vertices": 1243,
    "edges": 2486,
    "faces": 1243,
    "triangles": 1243,
    "quads": 0,
    "ngons": 0,
    "non_manifold_edges": 0,
    "degenerate_faces": 0,
    "loose_vertices": 0,
    "loose_edges": 0,
    "material_slots": 1,
    "materials_stripped": 1,
    "uv_layers": 1,
    "vertex_color_layers": 0,
    "has_armature": false,
    "bone_count": 0,
    "vertex_groups": 0,
    "poly_budget_used": 0.012,
    "memory_mb": 2.4
  },
  "transform_info": {
    "original_scale": [1.0, 1.0, 1.0],
    "original_rotation": [0.0, 0.0, 0.0],
    "original_location": [0.0, 0.0, 0.0],
    "final_scale": [1.0, 1.0, 1.0],
    "final_rotation": [0.0, 0.0, 0.0],
    "final_location": [0.0, 0.0, 0.0],
    "scale_normalized": false,
    "rotation_applied": false,
    "origin_reset": true,
    "axis_converted": false
  },
  "trust_classification": "trusted",
  "risk_score": 0,
  "pipeline_ready": true,
  "rejection_reason": null,
  "asset_fingerprint": "sha256:a1b2c3d4e5f67890",
  "blender_object_name": "Sword_Medieval_01",
  "blender_collection": "Ingested_Assets",
  "ingest_time_seconds": 1.234,
  "memory_peak_mb": 2.8,
  "sanitization_profile": "GAME",
  "blender_version": "4.0.2",
  "module_version": "1.0.0"
}
```

### Example 2: CONDITIONALLY_TRUSTED Asset

```json
{
  "ingest_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "request_id": "23456789-bcde-2345-bcde-2345678901bc",
  "timestamp": "2026-01-04T12:45:12.456Z",
  "source_type": "api",
  "source_identifier": "MeshyIngestHook_meshy_job_456",
  "file_format": "glb",
  "file_size_bytes": 1048576,
  "issues_detected": [
    {
      "category": "topology",
      "severity": "warn",
      "issue_id": "TOPO_003_LOOSE",
      "message": "Found 12 loose vertices, 3 loose edges",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Deleted loose geometry"
    },
    {
      "category": "topology",
      "severity": "warn",
      "issue_id": "TOPO_004_INVERTED_NORMALS",
      "message": "Likely inverted normals (78% faces pointing inward)",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Recalculated face normals"
    }
  ],
  "fixes_applied": [
    "Deleted loose vertices/edges",
    "Recalculated normals (likely inverted)",
    "Normalized scale to 1.0-2.0m range",
    "Stripped 2 materials"
  ],
  "geometry_stats": {
    "vertices": 3456,
    "edges": 6912,
    "faces": 3456,
    "triangles": 3456,
    "quads": 0,
    "ngons": 0,
    "non_manifold_edges": 0,
    "degenerate_faces": 0,
    "loose_vertices": 0,
    "loose_edges": 0,
    "material_slots": 1,
    "materials_stripped": 2,
    "uv_layers": 1,
    "vertex_color_layers": 0,
    "has_armature": false,
    "bone_count": 0,
    "vertex_groups": 0,
    "poly_budget_used": 0.034,
    "memory_mb": 4.2
  },
  "transform_info": {
    "original_scale": [0.01, 0.01, 0.01],
    "original_rotation": [0.0, 0.0, 0.0],
    "original_location": [0.0, 0.0, 0.0],
    "final_scale": [1.0, 1.0, 1.0],
    "final_rotation": [0.0, 0.0, 0.0],
    "final_location": [0.0, 0.0, 0.0],
    "scale_normalized": true,
    "rotation_applied": false,
    "origin_reset": true,
    "axis_converted": false
  },
  "trust_classification": "conditionally_trusted",
  "risk_score": 12,
  "pipeline_ready": true,
  "rejection_reason": null,
  "asset_fingerprint": "sha256:b2c3d4e5f6a78901",
  "blender_object_name": "Character_Generated_AI",
  "blender_collection": "Ingested_Assets",
  "ingest_time_seconds": 2.567,
  "memory_peak_mb": 5.1,
  "sanitization_profile": "GAME",
  "blender_version": "4.0.2",
  "module_version": "1.0.0"
}
```

### Example 3: REJECTED Asset

```json
{
  "ingest_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "request_id": "34567890-cdef-3456-cdef-3456789012cd",
  "timestamp": "2026-01-04T13:15:45.123Z",
  "source_type": "upload",
  "source_identifier": "user_upload_corrupted.obj",
  "file_format": "obj",
  "file_size_bytes": 2097152,
  "issues_detected": [
    {
      "category": "topology",
      "severity": "fail",
      "issue_id": "TOPO_001_NON_MANIFOLD",
      "message": "Found 487 non-manifold edges",
      "affected_elements": [
        "edge_0", "edge_1", "edge_2", "edge_3", "edge_4",
        "edge_5", "edge_6", "edge_7", "edge_8", "edge_9"
      ],
      "auto_fixed": false,
      "fix_description": "Partial fix: 123 edges fixed, 364 remain"
    },
    {
      "category": "topology",
      "severity": "fail",
      "issue_id": "TOPO_002_DEGENERATE",
      "message": "Found 89 zero-area faces",
      "affected_elements": [
        "face_0", "face_1", "face_2", "face_3", "face_4",
        "face_5", "face_6", "face_7", "face_8", "face_9"
      ],
      "auto_fixed": true,
      "fix_description": "Deleted zero-area faces"
    }
  ],
  "fixes_applied": [
    "Deleted 89 degenerate faces"
  ],
  "geometry_stats": {
    "vertices": 12456,
    "edges": 24912,
    "faces": 12367,
    "triangles": 8456,
    "quads": 3789,
    "ngons": 122,
    "non_manifold_edges": 364,
    "degenerate_faces": 0,
    "loose_vertices": 45,
    "loose_edges": 23,
    "material_slots": 5,
    "materials_stripped": 0,
    "uv_layers": 2,
    "vertex_color_layers": 1,
    "has_armature": false,
    "bone_count": 0,
    "vertex_groups": 0,
    "poly_budget_used": 0.123,
    "memory_mb": 18.7
  },
  "transform_info": {
    "original_scale": [1.0, 1.0, 1.0],
    "original_rotation": [0.0, 0.0, 0.0],
    "original_location": [0.0, 0.0, 0.0],
    "final_scale": [1.0, 1.0, 1.0],
    "final_rotation": [0.0, 0.0, 0.0],
    "final_location": [0.0, 0.0, 0.0],
    "scale_normalized": false,
    "rotation_applied": false,
    "origin_reset": true,
    "axis_converted": false
  },
  "trust_classification": "rejected",
  "risk_score": 57,
  "pipeline_ready": false,
  "rejection_reason": "Found 487 non-manifold edges",
  "asset_fingerprint": "sha256:c3d4e5f6a7b89012",
  "blender_object_name": "CorruptedMesh_DO_NOT_USE",
  "blender_collection": "Ingested_Assets",
  "ingest_time_seconds": 4.891,
  "memory_peak_mb": 22.3,
  "sanitization_profile": "GENERIC",
  "blender_version": "4.0.2",
  "module_version": "1.0.0"
}
```

---

## EXTENSION POINTS

### Adding Custom Sanitization Rules

```python
# In external_mesh_ingest_module.py

class GeometrySanitizer:
    def sanitize(self, auto_fix: bool = True) -> GeometryStatistics:
        # ... existing checks ...
        
        # Add custom check
        self._check_custom_rule(bm, stats, auto_fix)
        
        return stats
    
    def _check_custom_rule(self, bm, stats, auto_fix):
        """Custom sanitization rule."""
        # Implement detection logic
        issues_found = []
        
        # ... detection code ...
        
        if issues_found:
            issue = SanitizationIssue(
                category=IssueCategory.TOPOLOGY,
                severity=SanitizationSeverity.WARN,
                issue_id="CUSTOM_001_MY_RULE",
                message="Custom rule violation detected"
            )
            
            if auto_fix:
                # Implement fix logic
                issue.auto_fixed = True
                issue.fix_description = "Applied custom fix"
                self.fixes_applied.append("Custom fix applied")
            
            self.issues.append(issue)
```

### Adding New API Integrations

```python
# In external_mesh_ingest_api_hooks.py

from .external_mesh_ingest_api_hooks import APIIngestHook

class MyCustomAPIHook(APIIngestHook):
    """Integration for MyCustom3DService."""
    
    BASE_URL = "https://api.mycustom3d.com/v1"
    
    def fetch_mesh(self, job_id: str) -> Optional[bytes]:
        """Fetch mesh from MyCustom3DService."""
        try:
            url = f"{self.BASE_URL}/jobs/{job_id}/download"
            response = self.session.get(url)
            response.raise_for_status()
            return response.content
        except Exception as e:
            print(f"[MyCustomAPI] Error: {e}")
            return None
    
    def get_file_format(self, job_id: str) -> FileFormat:
        """Return expected file format."""
        return FileFormat.GLB
```

### PixelSynth Pipeline Integration

```python
# Integration with PixelSynth rendering pipeline

from blender_agent.modules.external_mesh_ingest_module import (
    ExternalMeshIngestModule
)
from blender_agent.modules.external_mesh_ingest_schemas import (
    create_pixelsynth_request
)

def pixelsynth_batch_ingest(asset_paths: List[str]) -> List[IngestReport]:
    """Ingest multiple assets for PixelSynth pipeline."""
    reports = []
    
    for path in asset_paths:
        request = create_pixelsynth_request(path)
        report = ExternalMeshIngestModule.ingest(request)
        
        if report.pipeline_ready:
            # Pass to PixelSynth rendering
            pixelsynth_render(report.blender_object_name)
        else:
            print(f"⚠️ Rejected: {path} - {report.rejection_reason}")
        
        reports.append(report)
    
    return reports

def pixelsynth_render(object_name: str):
    """Placeholder for PixelSynth rendering."""
    # Integrate with actual PixelSynth module
    pass
```

### Game Engine Validation Pipeline

```python
# Integration with game engine export validation

from blender_agent.modules.external_mesh_ingest_module import (
    ingest_for_game_engine
)
from blender_agent.modules.asset_qa_validators import AssetQALintModule

def game_engine_ready_pipeline(fbx_path: str) -> bool:
    """
    Two-stage validation:
    1. Ingest & sanitize
    2. Game engine QA checks
    """
    # Stage 1: Ingest
    ingest_report = ingest_for_game_engine(fbx_path, FileFormat.FBX)
    
    if not ingest_report.pipeline_ready:
        print(f"❌ Failed ingestion: {ingest_report.rejection_reason}")
        return False
    
    # Stage 2: QA Validation
    qa_report = AssetQALintModule.validate(
        object_name=ingest_report.blender_object_name,
        profile="GAME_ENGINE"
    )
    
    if not qa_report.passed:
        print(f"❌ Failed QA: {qa_report.summary}")
        return False
    
    print(f"✅ Ready for export: {ingest_report.blender_object_name}")
    return True
```

### ML Dataset Generation

```python
# Integration for ML training dataset creation

from blender_agent.modules.external_mesh_ingest_module import (
    ingest_for_ml_dataset
)

def prepare_ml_dataset(raw_assets: List[str], output_dir: str):
    """
    Ingest and sanitize raw 3D models for ML training.
    
    More permissive than game/pixel pipelines.
    """
    successful_ingests = []
    
    for asset_path in raw_assets:
        report = ingest_for_ml_dataset(asset_path)
        
        # Accept both TRUSTED and CONDITIONALLY_TRUSTED
        if report.trust_classification.value in ["trusted", "conditionally_trusted"]:
            # Save sanitized asset
            output_path = Path(output_dir) / f"{report.asset_fingerprint}.blend"
            bpy.ops.wm.save_as_mainfile(filepath=str(output_path))
            
            # Save report
            report_path = Path(output_dir) / f"{report.asset_fingerprint}_report.json"
            report.save_to_file(str(report_path))
            
            successful_ingests.append(report)
        else:
            print(f"⚠️ Skipped (too risky for ML): {asset_path}")
    
    print(f"✅ Ingested {len(successful_ingests)}/{len(raw_assets)} assets")
    return successful_ingests
```

---

## SECURITY BEST PRACTICES

### For Pipeline Operators

1. **Always Use Strictest Settings for Production**
   ```python
   request.strictness = StrictnessLevel.CRITICAL
   request.auto_fix_enabled = False  # Manual review required
   request.reject_on = ["non_manifold", "degenerate_faces", "extreme_scale", "inverted_normals"]
   ```

2. **Review All CONDITIONALLY_TRUSTED Assets**
   - These passed with auto-fixes
   - Manual inspection recommended for production use

3. **Monitor Risk Score Trends**
   - Track average risk scores over time
   - Rising scores may indicate source quality issues

4. **Implement Quarantine Workflow**
   ```python
   if report.risk_score > 20:
       # Move to quarantine for manual review
       quarantine_asset(report.blender_object_name)
   ```

5. **Use Fingerprinting for Duplicate Detection**
   ```python
   seen_fingerprints = set()
   
   if report.asset_fingerprint in seen_fingerprints:
       print("⚠️ Duplicate asset detected!")
   else:
       seen_fingerprints.add(report.asset_fingerprint)
   ```

### For API Integration

1. **Never Trust API-Generated Content**
   - Always run through full sanitization
   - Use CRITICAL strictness for untrusted APIs

2. **Implement Rate Limiting**
   ```python
   time.sleep(0.5)  # Avoid API rate limits
   ```

3. **Handle API Failures Gracefully**
   ```python
   try:
       report = hook.ingest(job_id)
   except Exception as e:
       # Log error, don't crash pipeline
       print(f"API ingestion failed: {e}")
   ```

4. **Validate API Keys**
   ```python
   if not api_key or len(api_key) < 32:
       raise ValueError("Invalid API key")
   ```

### For Development

1. **Add Tests for New Sanitization Rules**
   ```python
   def test_custom_rule():
       # Create test asset with known issue
       # Run sanitization
       # Assert issue detected and fixed
   ```

2. **Version All Schemas**
   - Maintain backward compatibility
   - Document schema changes

3. **Log All Decisions**
   ```python
   print(f"[ExternalMeshIngest] Decision: {classification.value}")
   print(f"[ExternalMeshIngest] Reason: {rejection_reason}")
   ```

4. **Benchmark Performance**
   ```python
   # Track ingest times for performance regression
   if report.ingest_time_seconds > 10.0:
       print(f"⚠️ Slow ingestion: {report.ingest_time_seconds}s")
   ```

---

## INTEGRATION WITH MAYSKULL SANDBOX

The ExternalMeshIngestModule is designed to be the **first line of defense** in the MaySkull security model:

```
┌─────────────────────────────────────────────────────────────┐
│                     EXTERNAL SOURCES                        │
│  (APIs, User Uploads, Downloads, Procedural Generators)    │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│             🛡️ EXTERNAL MESH INGEST MODULE 🛡️               │
│  • Sandboxed import                                         │
│  • Geometry sanitization                                    │
│  • Trust classification                                     │
│  • Material stripping                                       │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼ (pipeline_ready == True)
┌─────────────────────────────────────────────────────────────┐
│                  ASSET QA LINT MODULE                       │
│  • Naming conventions                                       │
│  • UV validation                                            │
│  • Poly density checks                                      │
└────────────┬────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────┐
│               PIXELSYNTH / GAME PIPELINE                    │
│  • Rendering                                                │
│  • Export                                                   │
│  • Downstream processing                                    │
└─────────────────────────────────────────────────────────────┘
```

### Security Guarantees

When an asset is marked as `pipeline_ready = True`, the module guarantees:

✅ No non-manifold geometry (or auto-fixed)  
✅ No degenerate faces  
✅ No extreme scale issues  
✅ Materials stripped or validated  
✅ Transforms normalized  
✅ Poly count within budget  
✅ Complete audit trail available

---

## CONCLUSION

The **ExternalMeshIngestModule** implements a **defense-in-depth** security model that treats all external 3D content as untrusted until proven safe. By combining sandboxed imports, deterministic sanitization, risk-based classification, and complete audit trails, it provides a production-grade solution for bringing external geometry into the MaySkull pipeline without compromising security or quality.

**Key Takeaways:**

- **Zero Trust by Default** — Reject first, accept only after validation
- **Deterministic & Reproducible** — Same input = same output
- **Fully Auditable** — Every decision logged and explainable
- **Production Tested** — Handling real-world corrupt and malicious geometry
- **Pipeline Agnostic** — Works with PixelSynth, game engines, ML, etc.

---

**For Questions or Issues:**

- Module Path: `blender_agent/modules/external_mesh_ingest_module.py`
- Test Coverage: `blender_agent/tests/test_external_mesh_ingest.py`
- Integration Examples: `blender_agent/examples/ingest_workflows.py`

**Remember:** When in doubt, the module rejects. Better to manually review a flagged asset than to let corrupt geometry into your pipeline.

🛡️ **Keep MaySkull Clean.** 🛡️
