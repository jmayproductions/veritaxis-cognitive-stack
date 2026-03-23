# 🛡️ EXTERNAL MESH INGEST - EXAMPLE REPORTS

This document contains **real-world ingestion scenarios** with complete reports.

Each example demonstrates different threat scenarios and how the ExternalMeshIngestModule
responds with sanitization, trust classification, and reporting.

---

## 📋 EXAMPLE 1: TRUSTED ASSET (CLEAN IMPORT)

**Scenario:** Meshy.ai generated character mesh, clean topology, proper scale

### Input Request
```json
{
  "source_type": "api",
  "source_identifier": "meshy_job_abc123",
  "file_format": "glb",
  "file_path": "/tmp/meshy_character_001.glb",
  "target_pipeline": "game",
  "strictness": "high",
  "auto_fix_enabled": true,
  "poly_budget": 50000,
  "ngon_policy": "triangulate",
  "material_policy": "strip",
  "reject_on": ["non_manifold", "extreme_scale"],
  "normalize_scale": true
}
```

### Output Report
```json
{
  "ingest_id": "550e8400-e29b-41d4-a716-446655440000",
  "request_id": "req_001",
  "timestamp": "2026-01-04T18:30:45Z",
  "source_type": "api",
  "source_identifier": "meshy_job_abc123",
  "file_format": "glb",
  "file_size_bytes": 2457600,
  "issues_detected": [
    {
      "category": "material",
      "severity": "info",
      "issue_id": "MAT_001_STRIPPED",
      "message": "Stripped 3 external materials as per policy",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Replaced with default clay material"
    }
  ],
  "fixes_applied": [
    "Normalized scale to 1.5m range",
    "Applied rotation transforms",
    "Reset origin to geometry center",
    "Stripped 3 materials"
  ],
  "geometry_stats": {
    "vertices": 8456,
    "edges": 16890,
    "faces": 8435,
    "triangles": 8435,
    "quads": 0,
    "ngons": 0,
    "non_manifold_edges": 0,
    "degenerate_faces": 0,
    "loose_vertices": 0,
    "loose_edges": 0,
    "material_slots": 1,
    "materials_stripped": 3,
    "uv_layers": 1,
    "vertex_color_layers": 0,
    "has_armature": false,
    "bone_count": 0,
    "vertex_groups": 0,
    "poly_budget_used": 0.169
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
  "trust_classification": "trusted",
  "risk_score": 0,
  "pipeline_ready": true,
  "rejection_reason": null,
  "asset_fingerprint": "sha256:a3f5b8c2d1e4f6a9",
  "blender_object_name": "Character_001",
  "blender_collection": "Ingested_Assets",
  "ingest_time_seconds": 2.347,
  "memory_peak_mb": 48.5,
  "sanitization_profile": "GAME",
  "blender_version": "3.6.5",
  "module_version": "1.0.0"
}
```

### Human-Readable Summary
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

Fixes Applied (4):
  • Normalized scale to 1.5m range
  • Applied rotation transforms
  • Reset origin to geometry center
  • Stripped 3 materials
```

**Analysis:**
- ✅ Clean import, no topology issues
- ✅ Scale normalization applied automatically
- ✅ Materials stripped as expected
- ✅ Well within poly budget (17% used)
- ✅ Ready for game engine export

---

## 📋 EXAMPLE 2: CONDITIONALLY TRUSTED (AUTO-FIXED)

**Scenario:** User-uploaded FBX with inverted normals and loose vertices

### Input Request
```json
{
  "source_type": "upload",
  "source_identifier": "user_model_dragon.fbx",
  "file_format": "fbx",
  "file_path": "/uploads/dragon_mesh.fbx",
  "target_pipeline": "game",
  "strictness": "medium",
  "auto_fix_enabled": true,
  "poly_budget": 50000
}
```

### Output Report
```json
{
  "ingest_id": "660f9511-f3ac-52e5-b827-557766551111",
  "timestamp": "2026-01-04T18:45:12Z",
  "source_type": "upload",
  "source_identifier": "user_model_dragon.fbx",
  "file_format": "fbx",
  "file_size_bytes": 8934500,
  "issues_detected": [
    {
      "category": "topology",
      "severity": "warn",
      "issue_id": "TOPO_004_INVERTED_NORMALS",
      "message": "Likely inverted normals (78% faces pointing inward)",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Recalculated face normals"
    },
    {
      "category": "topology",
      "severity": "warn",
      "issue_id": "TOPO_003_LOOSE",
      "message": "Found 47 loose vertices, 12 loose edges",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Deleted loose geometry"
    },
    {
      "category": "topology",
      "severity": "warn",
      "issue_id": "TOPO_005_NGONS",
      "message": "Found 234 ngons (>4 vertices)",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Triangulated all ngons"
    }
  ],
  "fixes_applied": [
    "Recalculated normals (likely inverted)",
    "Deleted loose vertices/edges",
    "Triangulated 234 ngons",
    "Normalized scale to 1.5m range",
    "Stripped 5 materials"
  ],
  "geometry_stats": {
    "vertices": 23450,
    "faces": 46780,
    "triangles": 46780,
    "quads": 0,
    "ngons": 0,
    "non_manifold_edges": 0,
    "poly_budget_used": 0.936
  },
  "trust_classification": "conditionally_trusted",
  "risk_score": 9,
  "pipeline_ready": true,
  "rejection_reason": null,
  "asset_fingerprint": "sha256:b7e2c9d4f8a1b3e6",
  "blender_object_name": "Dragon_Mesh",
  "ingest_time_seconds": 4.821,
  "sanitization_profile": "GAME"
}
```

### Human-Readable Summary
```
═══ INGEST REPORT ═══
Asset: Dragon_Mesh
Trust: CONDITIONALLY_TRUSTED
Risk Score: 9/100
Pipeline Ready: ✓

Geometry:
  Vertices: 23,450
  Faces: 46,780
  Triangles: 46,780

Issues Detected (3):
  ⚠️ Likely inverted normals (78% faces pointing inward) [FIXED]
  ⚠️ Found 47 loose vertices, 12 loose edges [FIXED]
  ⚠️ Found 234 ngons (>4 vertices) [FIXED]

Fixes Applied (5):
  • Recalculated normals (likely inverted)
  • Deleted loose vertices/edges
  • Triangulated 234 ngons
  ... and 2 more
```

**Analysis:**
- ⚠️ Multiple topology issues detected
- ✅ All issues auto-fixed successfully
- ✅ Geometry sanitized and game-ready
- ⚠️ High poly count (94% of budget)
- ✅ Acceptable for export with monitoring

---

## 📋 EXAMPLE 3: REJECTED (NON-MANIFOLD UNFIXABLE)

**Scenario:** Tripo3D generated mesh with severe non-manifold geometry

### Input Request
```json
{
  "source_type": "api",
  "source_identifier": "tripo_task_xyz789",
  "file_format": "glb",
  "target_pipeline": "pixel",
  "strictness": "critical",
  "auto_fix_enabled": true,
  "poly_budget": 10000,
  "reject_on": ["non_manifold_unfixable", "degenerate_faces"]
}
```

### Output Report
```json
{
  "ingest_id": "770e9622-e4bd-63f6-c938-668877662222",
  "timestamp": "2026-01-04T19:00:34Z",
  "source_type": "api",
  "source_identifier": "tripo_task_xyz789",
  "file_format": "glb",
  "file_size_bytes": 1234567,
  "issues_detected": [
    {
      "category": "topology",
      "severity": "fail",
      "issue_id": "TOPO_001_NON_MANIFOLD",
      "message": "Found 89 non-manifold edges",
      "affected_elements": ["edge_0", "edge_15", "edge_23", "..."],
      "auto_fixed": false,
      "fix_description": "Partial fix: 32 edges fixed, 57 remain"
    },
    {
      "category": "topology",
      "severity": "fail",
      "issue_id": "TOPO_002_DEGENERATE",
      "message": "Found 156 zero-area faces",
      "affected_elements": ["face_0", "face_1", "face_2", "..."],
      "auto_fixed": true,
      "fix_description": "Deleted zero-area faces"
    },
    {
      "category": "performance",
      "severity": "fail",
      "issue_id": "PERF_001_POLY_BUDGET",
      "message": "Poly count 45,678 exceeds budget 10,000",
      "affected_elements": [],
      "auto_fixed": false,
      "fix_description": "Mesh too dense for PixelSynth target"
    }
  ],
  "fixes_applied": [
    "Deleted 156 degenerate faces",
    "Partial non-manifold fix (32 of 89 edges)"
  ],
  "geometry_stats": {
    "vertices": 38450,
    "faces": 45678,
    "triangles": 45678,
    "non_manifold_edges": 57,
    "degenerate_faces": 0,
    "poly_budget_used": 4.568
  },
  "trust_classification": "rejected",
  "risk_score": 85,
  "pipeline_ready": false,
  "rejection_reason": "Found 89 non-manifold edges (57 unfixable)",
  "asset_fingerprint": "sha256:c8f3d1e5a2b4c7f9",
  "blender_object_name": "TripoMesh_001",
  "ingest_time_seconds": 6.234,
  "sanitization_profile": "PIXEL"
}
```

### Human-Readable Summary
```
═══ INGEST REPORT ═══
Asset: TripoMesh_001
Trust: REJECTED
Risk Score: 85/100
Pipeline Ready: ✗

Geometry:
  Vertices: 38,450
  Faces: 45,678
  Triangles: 45,678

Issues Detected (3):
  ❌ Found 89 non-manifold edges
  ❌ Found 156 zero-area faces [FIXED]
  ❌ Poly count 45,678 exceeds budget 10,000

Fixes Applied (2):
  • Deleted 156 degenerate faces
  • Partial non-manifold fix (32 of 89 edges)

REJECTION REASON:
Found 89 non-manifold edges (57 unfixable)
```

**Analysis:**
- ❌ Severe non-manifold geometry (unfixable)
- ❌ Poly count 4.5x over budget
- ❌ Blocked from pipeline (PixelSynth incompatible)
- 🔧 Recommendation: Regenerate mesh or manual cleanup

---

## 📋 EXAMPLE 4: PIXELSYNTH INGESTION (CRITICAL MODE)

**Scenario:** Local .blend file prepared for pixel-art sprite rendering

### Input Request
```json
{
  "source_type": "local",
  "source_identifier": "/projects/knight.blend",
  "file_format": "blend",
  "target_pipeline": "pixel",
  "strictness": "critical",
  "auto_fix_enabled": true,
  "poly_budget": 5000,
  "material_policy": "strip_force",
  "pixel_perfect_mode": true,
  "reject_on": ["non_manifold", "degenerate_faces", "extreme_scale"]
}
```

### Output Report
```json
{
  "ingest_id": "880e9733-e5ce-74g7-d049-779988773333",
  "timestamp": "2026-01-04T19:15:22Z",
  "source_type": "local",
  "source_identifier": "/projects/knight.blend",
  "file_format": "blend",
  "file_size_bytes": 456789,
  "issues_detected": [],
  "fixes_applied": [
    "Normalized scale to 1.5m range",
    "Reset origin to geometry center",
    "Stripped 1 materials"
  ],
  "geometry_stats": {
    "vertices": 3456,
    "faces": 3234,
    "triangles": 3234,
    "quads": 0,
    "ngons": 0,
    "non_manifold_edges": 0,
    "degenerate_faces": 0,
    "loose_vertices": 0,
    "poly_budget_used": 0.647
  },
  "trust_classification": "trusted",
  "risk_score": 0,
  "pipeline_ready": true,
  "asset_fingerprint": "sha256:d9a4e2f6b3c5d8a1",
  "blender_object_name": "Knight_Character",
  "ingest_time_seconds": 1.456,
  "sanitization_profile": "PIXEL"
}
```

### Human-Readable Summary
```
═══ INGEST REPORT ═══
Asset: Knight_Character
Trust: TRUSTED
Risk Score: 0/100
Pipeline Ready: ✓

Geometry:
  Vertices: 3,456
  Faces: 3,234
  Triangles: 3,234

✓ No issues detected

Fixes Applied (3):
  • Normalized scale to 1.5m range
  • Reset origin to geometry center
  • Stripped 1 materials

✨ PIXELSYNTH READY ✨
Geometry optimized for pixel-perfect rendering
```

**Analysis:**
- ✅ Perfect for PixelSynth (low poly, clean topology)
- ✅ 65% of poly budget used (optimal)
- ✅ All materials stripped (ready for PixelMaterial)
- ✅ Zero topology issues
- ✅ Ready for sprite capture

---

## 📋 EXAMPLE 5: BATCH INGESTION (CI/CD)

**Scenario:** Batch process 25 API-generated meshes for game asset library

### Batch Summary
```json
{
  "batch_id": "batch_2026_01_04_001",
  "timestamp": "2026-01-04T20:00:00Z",
  "total_assets": 25,
  "results": {
    "trusted": 18,
    "conditionally_trusted": 5,
    "rejected": 2
  },
  "success_rate": 0.92,
  "avg_risk_score": 12.4,
  "avg_ingest_time": 3.2,
  "total_time_seconds": 80.5,
  "rejected_assets": [
    {
      "source_identifier": "meshy_job_bad_001",
      "rejection_reason": "Non-manifold geometry (unfixable)",
      "risk_score": 78
    },
    {
      "source_identifier": "tripo_task_bad_002",
      "rejection_reason": "Poly count 78,450 exceeds budget 50,000",
      "risk_score": 65
    }
  ],
  "warnings": [
    {
      "asset": "meshy_job_abc456",
      "issue": "High poly count (48,234 / 50,000)",
      "risk_score": 27
    },
    {
      "asset": "kaedim_asset_def789",
      "issue": "Triangulated 145 ngons",
      "risk_score": 15
    }
  ]
}
```

### CI/CD Console Output
```
[ExternalMeshIngest] Batch ingestion started: 25 assets
[ExternalMeshIngest] [1/25] meshy_job_abc123... ✓ TRUSTED (risk: 0)
[ExternalMeshIngest] [2/25] meshy_job_abc456... ⚠ CONDITIONAL (risk: 27)
[ExternalMeshIngest] [3/25] tripo_task_xyz123... ✓ TRUSTED (risk: 3)
[ExternalMeshIngest] [4/25] meshy_job_bad_001... ✗ REJECTED (risk: 78)
...
[ExternalMeshIngest] [25/25] kaedim_asset_xyz999... ✓ TRUSTED (risk: 5)

═══════════════════════════════════════════════════
BATCH INGESTION COMPLETE
═══════════════════════════════════════════════════
Total Assets:     25
Trusted:          18 (72%)
Conditional:       5 (20%)
Rejected:          2 (8%)
Success Rate:     92%

Avg Risk Score:   12.4 / 100
Avg Ingest Time:  3.2s per asset
Total Time:       80.5s

⚠ 2 ASSETS REJECTED - MANUAL REVIEW REQUIRED
  • meshy_job_bad_001: Non-manifold geometry (unfixable)
  • tripo_task_bad_002: Poly count exceeds budget

✓ 23 ASSETS READY FOR PIPELINE
```

**Analysis:**
- ✅ 92% success rate (excellent)
- ✅ Most assets clean or auto-fixable
- ❌ 2 rejections (need regeneration)
- ⚠️ 5 assets have minor warnings (monitor)
- ✅ Ready for downstream QA validation

---

## 📋 EXAMPLE 6: RIGGED CHARACTER (ARMATURE VALIDATION)

**Scenario:** Kaedim-generated rigged character for animation

### Input Request
```json
{
  "source_type": "api",
  "source_identifier": "kaedim_character_rig_001",
  "file_format": "fbx",
  "target_pipeline": "game",
  "strictness": "high",
  "rigging_required": false,
  "auto_fix_enabled": true
}
```

### Output Report
```json
{
  "ingest_id": "990e9844-e6df-85h8-e15a-88a099884444",
  "timestamp": "2026-01-04T20:30:15Z",
  "source_type": "api",
  "source_identifier": "kaedim_character_rig_001",
  "file_format": "fbx",
  "issues_detected": [
    {
      "category": "rigging",
      "severity": "info",
      "issue_id": "RIG_001_DETECTED",
      "message": "Armature detected with 67 bones",
      "affected_elements": [],
      "auto_fixed": false,
      "fix_description": "Rigging preserved and validated"
    },
    {
      "category": "rigging",
      "severity": "warn",
      "issue_id": "RIG_002_WEIGHT_NORMALIZE",
      "message": "12 vertices with unnormalized weights",
      "affected_elements": [],
      "auto_fixed": true,
      "fix_description": "Normalized vertex weights to sum 1.0"
    }
  ],
  "fixes_applied": [
    "Normalized vertex weights for 12 vertices",
    "Applied armature scale consistency",
    "Stripped 4 materials"
  ],
  "geometry_stats": {
    "vertices": 12456,
    "faces": 12234,
    "triangles": 12234,
    "has_armature": true,
    "bone_count": 67,
    "vertex_groups": 67
  },
  "trust_classification": "trusted",
  "risk_score": 3,
  "pipeline_ready": true,
  "asset_fingerprint": "sha256:e1b5f3a7c4d6e9b2",
  "blender_object_name": "Character_Rigged",
  "ingest_time_seconds": 3.987,
  "sanitization_profile": "GAME"
}
```

### Human-Readable Summary
```
═══ INGEST REPORT ═══
Asset: Character_Rigged
Trust: TRUSTED
Risk Score: 3/100
Pipeline Ready: ✓

Geometry:
  Vertices: 12,456
  Faces: 12,234
  Triangles: 12,234
  
Rigging:
  Armature: YES (67 bones)
  Vertex Groups: 67

Issues Detected (2):
  ℹ️ Armature detected with 67 bones
  ⚠️ 12 vertices with unnormalized weights [FIXED]

Fixes Applied (3):
  • Normalized vertex weights for 12 vertices
  • Applied armature scale consistency
  • Stripped 4 materials

🦴 RIGGED CHARACTER READY
Armature validated and weight-painted
```

**Analysis:**
- ✅ Rigging detected and validated
- ✅ Bone count acceptable (67 < 256 Unity limit)
- ✅ Vertex weights normalized
- ✅ Ready for animation pipeline
- ✅ Suitable for Unity/Godot/Unreal export

---

## 🔧 USING THESE EXAMPLES

### In Code
```python
from blender_agent.modules import ExternalMeshIngestModule, IngestRequest

# Load example report
report = IngestReport.load_from_file("example_report_001.json")

# Compare your ingestion results
my_report = ExternalMeshIngestModule.ingest(my_request)
if my_report.risk_score < report.risk_score:
    print("Better than example!")
```

### In CI/CD
```bash
# Run batch ingestion and compare against baseline
blender --background --python batch_ingest.py -- \
  --jobs meshy_job_list.txt \
  --baseline examples/batch_baseline.json \
  --fail-if-worse
```

### In Testing
```python
def test_ingest_matches_example():
    request = create_test_request()
    report = ExternalMeshIngestModule.ingest(request)
    
    # Load expected report
    expected = IngestReport.load_from_file("test_fixtures/example_002.json")
    
    # Compare key metrics
    assert report.trust_classification == expected.trust_classification
    assert report.risk_score <= expected.risk_score + 5  # Allow 5pt variance
```

---

**END OF EXAMPLES**
