# 🛡️ EXTERNAL MESH INGEST MODULE
## Quick Reference Card

**Version:** 1.0.0 | **Security Critical:** YES | **Headless Only:** YES

---

## 🚀 QUICK START

### Most Common Use Cases

```python
# 1. Ingest for game engine
from blender_agent.modules.external_mesh_ingest_module import ingest_for_game_engine
report = ingest_for_game_engine("model.fbx", FileFormat.FBX)

# 2. Ingest for PixelSynth
from blender_agent.modules.external_mesh_ingest_module import ingest_for_pixelsynth
report = ingest_for_pixelsynth("character.glb")

# 3. Ingest for ML dataset
from blender_agent.modules.external_mesh_ingest_module import ingest_for_ml_dataset
report = ingest_for_ml_dataset("scan.obj")
```

---

## 📊 TRUST CLASSIFICATIONS

| Classification | Risk Score | Meaning | Action |
|----------------|------------|---------|--------|
| **TRUSTED** | 0-20 | Clean asset | ✅ Use in production |
| **CONDITIONALLY_TRUSTED** | 21-50 | Fixed issues | ⚠️ Review recommended |
| **REJECTED** | 51-100 | Failed checks | ❌ Return to artist |

---

## 🔧 STRICTNESS LEVELS

```python
StrictnessLevel.LOW       # Permissive (ML datasets)
StrictnessLevel.MEDIUM    # Balanced (default)
StrictnessLevel.HIGH      # Strict (game assets)
StrictnessLevel.CRITICAL  # Maximum (PixelSynth)
```

---

## 🎨 MATERIAL POLICIES

| Policy | Behavior | Use Case |
|--------|----------|----------|
| `STRIP` | Remove all materials | Game assets (default) |
| `STRIP_FORCE` | Remove + clear node trees | PixelSynth |
| `VALIDATE_PATHS` | Keep, check texture paths | Asset review |
| `WHITELIST` | Allow specific shaders | Custom pipeline |
| `PRESERVE` | Keep everything | ⚠️ Dangerous! |

---

## 🔺 NGON POLICIES

```python
NgonPolicy.ALLOW          # Keep ngons (risky)
NgonPolicy.ALLOW_QUADS    # Allow quads only
NgonPolicy.TRIANGULATE    # Auto-triangulate (recommended)
NgonPolicy.REJECT         # Block assets with ngons
```

---

## 🚨 COMMON ISSUES & FIXES

### Issue: Non-Manifold Edges
**Severity:** FAIL  
**Auto-Fix:** Merge close vertices + recalc normals  
**Rejection:** If unfixable  

### Issue: Degenerate Faces
**Severity:** FAIL  
**Auto-Fix:** Delete zero-area faces  

### Issue: Extreme Scale
**Severity:** FAIL  
**Auto-Fix:** Normalize to 1.0-2.0m range  

### Issue: Inverted Normals
**Severity:** WARN  
**Auto-Fix:** Recalculate all normals  

### Issue: Loose Geometry
**Severity:** WARN  
**Auto-Fix:** Delete loose verts/edges  

---

## 📋 CUSTOM REQUEST TEMPLATE

```python
from blender_agent.modules.external_mesh_ingest_schemas import IngestRequest

request = IngestRequest(
    # Source
    source_type=SourceType.LOCAL,
    source_identifier="my_asset.fbx",
    file_format=FileFormat.FBX,
    file_path="/path/to/my_asset.fbx",
    
    # Target
    target_pipeline=TargetPipeline.GAME,
    strictness=StrictnessLevel.HIGH,
    
    # Sanitization
    auto_fix_enabled=True,
    poly_budget=50000,
    ngon_policy=NgonPolicy.TRIANGULATE,
    material_policy=MaterialPolicy.STRIP,
    
    # Validation
    reject_on=[
        "non_manifold",
        "extreme_scale",
        "degenerate_faces"
    ]
)

report = ExternalMeshIngestModule.ingest(request)
```

---

## 🌐 API INTEGRATION

### Meshy.ai
```python
from blender_agent.modules.external_mesh_ingest_api_hooks import MeshyIngestHook

hook = MeshyIngestHook(api_key="your_key")
job_id = hook.create_text_to_3d_task(prompt="low poly sword")
hook.wait_for_completion(job_id)
report = hook.ingest(job_id)
```

### Tripo3D
```python
from blender_agent.modules.external_mesh_ingest_api_hooks import TripoIngestHook

hook = TripoIngestHook(api_key="your_key")
task_id = hook.create_image_to_3d_task(image_path="concept.png")
report = hook.ingest(task_id)
```

### Batch API
```python
from blender_agent.modules.external_mesh_ingest_api_hooks import BatchAPIIngestion

reports = BatchAPIIngestion.ingest_multiple(
    hook=hook,
    job_ids=["job1", "job2", "job3"]
)
summary = BatchAPIIngestion.get_summary(reports)
```

---

## 📊 READING REPORTS

```python
# Check if ready
if report.pipeline_ready:
    print(f"✅ Ready: {report.blender_object_name}")

# Get summary
print(report.get_summary())

# Check geometry
stats = report.geometry_stats
print(f"Faces: {stats.faces:,}")
print(f"Triangles: {stats.triangles:,}")
print(f"Poly Budget: {stats.poly_budget_used * 100:.1f}%")

# Review issues
for issue in report.issues_detected:
    print(f"{issue.severity.value}: {issue.message}")
    if issue.auto_fixed:
        print(f"  Fixed: {issue.fix_description}")

# Save report
report.save_to_file("ingest_report.json")
```

---

## ⚠️ PRODUCTION SECURITY CHECKLIST

- [ ] Use `StrictnessLevel.CRITICAL` for production assets
- [ ] Set `auto_fix_enabled=False` to require manual review
- [ ] Implement quarantine workflow for CONDITIONALLY_TRUSTED
- [ ] Monitor average risk scores over time
- [ ] Use fingerprinting for duplicate detection
- [ ] Log all rejections for audit trail
- [ ] Validate API keys before use
- [ ] Set appropriate poly budgets per pipeline
- [ ] Review all fixes_applied in reports
- [ ] Never use `MaterialPolicy.PRESERVE` in production

---

## 🔬 DEBUGGING

### Enable Verbose Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Inspect Report Details
```python
# Print full JSON
print(report.to_json())

# Check fingerprint
print(f"Fingerprint: {report.asset_fingerprint}")

# Review transforms
print(f"Original Scale: {report.transform_info.original_scale}")
print(f"Final Scale: {report.transform_info.final_scale}")

# Check performance
print(f"Ingest Time: {report.ingest_time_seconds:.2f}s")
print(f"Memory Peak: {report.memory_peak_mb:.1f} MB")
```

### Common Errors

**Error:** "File not found"  
**Fix:** Check `file_path` is absolute path

**Error:** "Unknown file format"  
**Fix:** Specify `file_format` explicitly

**Error:** "Import succeeded but no objects found"  
**Fix:** File may be corrupted or empty

**Error:** "Poly count exceeds budget"  
**Fix:** Increase `poly_budget` or use decimation

---

## 📦 SUPPORTED FORMATS

| Format | Extension | Import Quality | Notes |
|--------|-----------|----------------|-------|
| **glTF** | `.gltf` | Excellent | Recommended |
| **GLB** | `.glb` | Excellent | Binary glTF |
| **FBX** | `.fbx` | Good | Industry standard |
| **OBJ** | `.obj` | Good | Simple meshes |
| **STL** | `.stl` | Fair | No materials |
| **Blend** | `.blend` | Restricted | No scripts |

---

## 🎯 PIPELINE PROFILES

### PixelSynth Profile
- Strictness: `CRITICAL`
- Poly Budget: `10,000`
- Ngon Policy: `TRIANGULATE`
- Material Policy: `STRIP_FORCE`
- Pixel Perfect Mode: `True`

### Game Engine Profile
- Strictness: `HIGH`
- Poly Budget: `50,000`
- Ngon Policy: `TRIANGULATE`
- Material Policy: `STRIP`

### ML Dataset Profile
- Strictness: `LOW`
- Poly Budget: `100,000`
- Ngon Policy: `TRIANGULATE`
- Material Policy: `STRIP`
- Auto-Fix: `True`

### Cinematic Profile
- Strictness: `MEDIUM`
- Poly Budget: `200,000`
- Ngon Policy: `ALLOW`
- Material Policy: `VALIDATE_PATHS`

---

## 🔑 KEY CONCEPTS

### Zero Trust Model
All assets are **hostile until proven safe**. Never skip validation.

### Deterministic Processing
Same input → Same output. No randomness, no silent failures.

### Defense in Depth
Multiple validation layers: Import → Normalize → Sanitize → Classify

### Fail Secure
When in doubt, **REJECT**. Better to block good asset than allow bad one.

### Complete Audit Trail
Every decision logged. Every fix recorded. Full explainability.

---

## 📞 INTEGRATION POINTS

### Before This Module
- External APIs (Meshy, Tripo, etc.)
- User uploads
- File downloads
- Procedural generators

### After This Module
- `AssetQALintModule` (naming, UVs, etc.)
- `PixelSynth` (sprite rendering)
- Game engine exporters
- ML dataset builders

---

## 🆘 EMERGENCY PROCEDURES

### Pipeline Blocked by False Positive
1. Check `report.rejection_reason`
2. Review `report.issues_detected`
3. If false positive, adjust `reject_on` rules
4. Re-run with lower strictness temporarily
5. File bug report with asset + report JSON

### Malicious Asset Detected
1. **DO NOT** override rejection
2. Save report for forensics
3. Quarantine original file
4. Notify security team
5. Review source of asset

### Performance Issues
1. Check `report.ingest_time_seconds`
2. If >10s, asset may be too complex
3. Reduce `poly_budget`
4. Enable `timeout_seconds`
5. Consider pre-processing asset

---

## 📚 ADDITIONAL RESOURCES

- **Full Documentation:** `EXTERNAL_MESH_INGEST_SECURITY_DOCUMENTATION.md`
- **Code Examples:** `examples/ingest_workflows.py`
- **Test Suite:** `tests/test_external_mesh_ingest.py`
- **API Reference:** See docstrings in module files

---

## 🛡️ SECURITY REMINDER

> **This module is the FRONT DOOR of your pipeline.**  
> **Never bypass it. Never assume an asset is safe.**  
> **When in doubt, REJECT and review manually.**

**Keep MaySkull Clean. 🛡️**

---

**Last Updated:** 2026-01-04  
**Module Version:** 1.0.0  
**Blender Compatibility:** 3.0+
