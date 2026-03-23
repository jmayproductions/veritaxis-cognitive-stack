# 🛡️ EXTERNAL MESH INGEST - INTEGRATION GUIDE

Complete guide for integrating ExternalMeshIngestModule into your MaySkull pipeline.

---

## 🚀 QUICK START

### Basic Usage (3 Lines)
```python
from blender_agent.modules import ingest_for_game_engine

# Ingest external mesh file
report = ingest_for_game_engine("path/to/mesh.glb")

print(f"Trust: {report.trust_classification.value}")
print(f"Ready: {report.pipeline_ready}")
```

### API Integration (5 Lines)
```python
from blender_agent.modules import ingest_from_meshy

# Fetch and ingest from Meshy.ai
report = ingest_from_meshy(
    api_key="your_meshy_api_key",
    job_id="meshy_abc123",
    target_pipeline="game"
)
```

---

## 📊 PIPELINE INTEGRATION

### Position in MaySkull Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                  COMPLETE ASSET PIPELINE FLOW                   │
└─────────────────────────────────────────────────────────────────┘

External APIs / User Uploads / Generators
         ↓
    [UNTRUSTED INPUT]
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  🛡️ STAGE 1: ExternalMeshIngestModule                          │
│  Purpose: Sanitize and normalize untrusted geometry            │
│  Input:   Raw 3D files (FBX, OBJ, glTF, STL, .blend)          │
│  Output:  Clean, normalized Blender objects                     │
│  Trust:   TRUSTED | CONDITIONALLY_TRUSTED | REJECTED           │
└─────────────────────────────────────────────────────────────────┘
         ↓
    [SANITIZED ASSETS]
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  ✅ STAGE 2: AssetQALintModule                                  │
│  Purpose: Validate naming, hierarchy, scene hygiene            │
│  Input:   Sanitized Blender objects                            │
│  Output:  QA validation report                                  │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  🎮 STAGE 3A: GameEngineValidationAgent (if game pipeline)      │
│  Purpose: Validate engine-specific constraints                 │
│  Checks:  Unity/Godot/Unreal/GameMaker compliance              │
└─────────────────────────────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────────────────────────────┐
│  🎨 STAGE 3B: PixelSynthCaptureModule (if pixel pipeline)       │
│  Purpose: Render pixel-perfect sprites                         │
│  Requires: Clean geometry (from ingest), stripped materials     │
└─────────────────────────────────────────────────────────────────┘
         ↓
    [PIPELINE OUTPUTS]
```

---

## 🔌 INTEGRATION PATTERNS

### Pattern 1: Pre-Export Gate (Game Engine)

```python
from blender_agent.modules import (
    ExternalMeshIngestModule,
    IngestRequest,
    TargetPipeline,
    FileFormat
)

def import_and_prepare_for_unity(external_file: str) -> bool:
    """
    Complete workflow: Ingest → Sanitize → Validate → Export
    """
    
    # ─── STEP 1: Ingest & Sanitize ───
    ingest_request = IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier=external_file,
        file_format=FileFormat.GLB,
        file_path=external_file,
        target_pipeline=TargetPipeline.GAME,
        strictness=StrictnessLevel.HIGH,
        auto_fix_enabled=True,
        poly_budget=50000,
        ngon_policy=NgonPolicy.TRIANGULATE,
        material_policy=MaterialPolicy.STRIP
    )
    
    ingest_report = ExternalMeshIngestModule.ingest(ingest_request)
    
    # Check if ingestion succeeded
    if not ingest_report.pipeline_ready:
        print(f"❌ Ingestion failed: {ingest_report.rejection_reason}")
        return False
    
    print(f"✅ Ingested: {ingest_report.blender_object_name}")
    print(f"   Trust: {ingest_report.trust_classification.value}")
    print(f"   Risk: {ingest_report.risk_score}/100")
    
    # ─── STEP 2: QA Validation (optional) ───
    from blender_agent.modules import AssetQALintModule
    
    sanitized_obj = bpy.data.objects[ingest_report.blender_object_name]
    qa_report = AssetQALintModule.validate(sanitized_obj)
    
    if qa_report.has_errors:
        print(f"⚠️ QA issues detected: {qa_report.error_count} errors")
    
    # ─── STEP 3: Engine Validation ───
    from blender_agent.modules import validate_for_unity
    
    engine_report = validate_for_unity(sanitized_obj)
    
    if not engine_report.export_ready:
        print(f"❌ Unity validation failed")
        return False
    
    # ─── STEP 4: Export ───
    export_path = f"/exports/{ingest_report.blender_object_name}.fbx"
    bpy.ops.export_scene.fbx(
        filepath=export_path,
        use_selection=True,
        object_types={'MESH', 'ARMATURE'}
    )
    
    print(f"✅ Exported to {export_path}")
    return True
```

### Pattern 2: PixelSynth Integration (Sprite Pipeline)

```python
from blender_agent.modules import (
    ExternalMeshIngestModule,
    PixelSynthCaptureModule,
    create_pixelsynth_request
)

def ingest_and_render_sprite(external_mesh: str, output_dir: str):
    """
    Complete workflow: Ingest → Sanitize → PixelSynth Render
    """
    
    # ─── STEP 1: Ingest with PixelSynth profile ───
    ingest_request = create_pixelsynth_request(external_mesh)
    ingest_report = ExternalMeshIngestModule.ingest(ingest_request)
    
    if not ingest_report.pipeline_ready:
        print(f"❌ Mesh rejected: {ingest_report.rejection_reason}")
        return
    
    # Check if geometry is suitable for pixel art
    if ingest_report.geometry_stats.faces > 10000:
        print(f"⚠️ High poly count: {ingest_report.geometry_stats.faces}")
        print(f"   PixelSynth works best with <10k faces")
    
    # ─── STEP 2: PixelSynth Rendering ───
    sanitized_obj = bpy.data.objects[ingest_report.blender_object_name]
    
    sprite_dataset = PixelSynthCaptureModule.capture_sprite_dataset(
        obj=sanitized_obj,
        directions=8,
        frames=4,
        output_dir=output_dir,
        pixel_scale=1.0  # 1:1 pixel mapping
    )
    
    print(f"✅ Sprite dataset generated: {len(sprite_dataset)} frames")
    print(f"   Output: {output_dir}")
    
    # Save ingest report alongside sprites
    report_path = f"{output_dir}/ingest_report.json"
    ingest_report.save_to_file(report_path)
```

### Pattern 3: Batch API Ingestion (ML Dataset)

```python
from blender_agent.modules import (
    MeshyIngestHook,
    BatchAPIIngestion,
    TargetPipeline
)

def batch_ingest_meshy_assets(api_key: str, job_ids: list):
    """
    Fetch and ingest multiple assets from Meshy.ai
    """
    
    # Create API hook
    meshy_hook = MeshyIngestHook(api_key)
    
    # Batch ingest
    reports = BatchAPIIngestion.ingest_multiple(
        hook=meshy_hook,
        job_ids=job_ids,
        target_pipeline=TargetPipeline.ML,
        strictness=StrictnessLevel.LOW,
        auto_fix_enabled=True,
        poly_budget=100000
    )
    
    # Get summary
    summary = BatchAPIIngestion.get_summary(reports)
    
    print(f"═══ BATCH INGESTION COMPLETE ═══")
    print(f"Total:      {summary['total_assets']}")
    print(f"Trusted:    {summary['trusted']}")
    print(f"Rejected:   {summary['rejected']}")
    print(f"Success:    {summary['success_rate']*100:.1f}%")
    print(f"Avg Risk:   {summary['avg_risk_score']:.1f}/100")
    
    # Export successful assets
    for report in reports:
        if report.pipeline_ready:
            obj = bpy.data.objects[report.blender_object_name]
            export_path = f"/ml_dataset/{report.asset_fingerprint}.glb"
            # ... export logic
    
    return reports
```

### Pattern 4: CI/CD Integration (Automated Pipeline)

```python
# batch_ingest_ci.py
import sys
import json
from blender_agent.modules import (
    ExternalMeshIngestModule,
    IngestRequest,
    FileFormat,
    TargetPipeline
)

def run_ci_ingestion(input_manifest: str, output_dir: str) -> int:
    """
    CI/CD entrypoint for batch ingestion.
    
    Returns:
        Exit code (0 = success, 1 = failures detected)
    """
    
    # Load manifest (list of files to ingest)
    with open(input_manifest, 'r') as f:
        manifest = json.load(f)
    
    reports = []
    failures = []
    
    for item in manifest['assets']:
        request = IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier=item['file'],
            file_format=FileFormat(item['format']),
            file_path=item['file'],
            target_pipeline=TargetPipeline(item.get('target', 'game')),
            strictness=StrictnessLevel.HIGH,
            auto_fix_enabled=True,
            poly_budget=item.get('poly_budget', 50000)
        )
        
        report = ExternalMeshIngestModule.ingest(request)
        reports.append(report)
        
        if not report.pipeline_ready:
            failures.append({
                'file': item['file'],
                'reason': report.rejection_reason,
                'risk_score': report.risk_score
            })
    
    # Save batch report
    batch_report = {
        'total': len(reports),
        'trusted': sum(1 for r in reports if r.trust_classification.value == 'trusted'),
        'rejected': len(failures),
        'failures': failures
    }
    
    with open(f"{output_dir}/batch_report.json", 'w') as f:
        json.dump(batch_report, f, indent=2)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"CI/CD INGESTION COMPLETE")
    print(f"{'='*60}")
    print(f"Total:    {batch_report['total']}")
    print(f"Trusted:  {batch_report['trusted']}")
    print(f"Rejected: {batch_report['rejected']}")
    
    if failures:
        print(f"\n❌ {len(failures)} FAILURES:")
        for fail in failures:
            print(f"  • {fail['file']}")
            print(f"    {fail['reason']}")
    
    # Return exit code
    return 1 if failures else 0

if __name__ == "__main__":
    exit_code = run_ci_ingestion(sys.argv[1], sys.argv[2])
    sys.exit(exit_code)
```

**Usage in CI/CD:**
```bash
# GitHub Actions / Jenkins
blender --background --python batch_ingest_ci.py -- \
  manifest.json \
  output_reports/

# Check exit code
if [ $? -eq 0 ]; then
  echo "✅ All assets ingested successfully"
else
  echo "❌ Ingestion failures detected"
  exit 1
fi
```

---

## 🔧 CUSTOM SANITIZATION RULES

### Creating Custom Rules

```python
from blender_agent.modules import GeometrySanitizer, SanitizationIssue
import bpy
import bmesh

class CustomUVDensityRule:
    """
    Custom rule: Check UV island density for texture optimization.
    """
    
    def validate(self, obj: bpy.types.Object, bm: bmesh.types.BMesh) -> SanitizationIssue:
        """Check if UV islands are too sparse (wasted texture space)."""
        
        if not obj.data.uv_layers:
            return None
        
        uv_layer = bm.loops.layers.uv.active
        if not uv_layer:
            return None
        
        # Calculate UV coverage
        min_u, max_u = 1.0, 0.0
        min_v, max_v = 1.0, 0.0
        
        for face in bm.faces:
            for loop in face.loops:
                uv = loop[uv_layer].uv
                min_u = min(min_u, uv.x)
                max_u = max(max_u, uv.x)
                min_v = min(min_v, uv.y)
                max_v = max(max_v, uv.y)
        
        coverage = (max_u - min_u) * (max_v - min_v)
        
        if coverage < 0.5:  # Using <50% of UV space
            return SanitizationIssue(
                category=IssueCategory.PERFORMANCE,
                severity=SanitizationSeverity.WARN,
                issue_id="CUSTOM_UV_SPARSE",
                message=f"UV islands only use {coverage*100:.0f}% of texture space",
                affected_elements=[],
                auto_fixed=False,
                fix_description="Consider repacking UV islands to optimize texture usage"
            )
        
        return None

# Integrate custom rule
def custom_ingest_with_uv_check(file_path: str):
    """Ingest with custom UV density check."""
    
    # Standard ingestion
    from blender_agent.modules import ingest_for_game_engine
    report = ingest_for_game_engine(file_path)
    
    if report.pipeline_ready:
        # Run custom validation
        obj = bpy.data.objects[report.blender_object_name]
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        
        custom_rule = CustomUVDensityRule()
        custom_issue = custom_rule.validate(obj, bm)
        
        if custom_issue:
            report.issues_detected.append(custom_issue)
            report.risk_score += 3  # Minor risk increase
        
        bm.free()
    
    return report
```

---

## 🌐 API INTEGRATION EXAMPLES

### Example 1: Meshy.ai Text-to-3D Workflow

```python
from blender_agent.modules import MeshyIngestHook
import time

def generate_and_ingest_from_text(api_key: str, prompt: str):
    """
    Complete workflow: Generate → Wait → Ingest
    """
    
    meshy = MeshyIngestHook(api_key)
    
    # Step 1: Create generation task
    print(f"🎨 Generating 3D model from: '{prompt}'")
    job_id = meshy.create_text_to_3d_task(
        prompt=prompt,
        art_style="realistic",
        negative_prompt="low quality, distorted"
    )
    
    if not job_id:
        print("❌ Failed to create generation task")
        return None
    
    print(f"⏳ Task created: {job_id}")
    
    # Step 2: Wait for completion
    success = meshy.wait_for_completion(job_id, timeout=300, poll_interval=10)
    
    if not success:
        print("❌ Generation failed or timed out")
        return None
    
    print(f"✅ Generation complete!")
    
    # Step 3: Ingest
    print(f"🛡️ Ingesting and sanitizing...")
    report = meshy.ingest(job_id, target_pipeline=TargetPipeline.GAME)
    
    print(f"\n{'='*60}")
    print(report.get_summary())
    print(f"{'='*60}")
    
    return report

# Usage
report = generate_and_ingest_from_text(
    api_key="your_meshy_key",
    prompt="fantasy dragon character, game asset"
)
```

### Example 2: Tripo3D Image-to-3D Workflow

```python
from blender_agent.modules import TripoIngestHook

def convert_image_to_3d_and_ingest(api_key: str, image_path: str):
    """
    Convert image to 3D and ingest.
    """
    
    tripo = TripoIngestHook(api_key)
    
    # Step 1: Upload image and create task
    print(f"📷 Converting image to 3D: {image_path}")
    task_id = tripo.create_image_to_3d_task(image_path)
    
    if not task_id:
        print("❌ Failed to create conversion task")
        return None
    
    print(f"⏳ Processing: {task_id}")
    # Note: Tripo is typically fast (30-60 seconds)
    time.sleep(60)
    
    # Step 2: Ingest
    print(f"🛡️ Ingesting...")
    report = tripo.ingest(task_id, target_pipeline=TargetPipeline.PIXEL)
    
    print(report.get_summary())
    return report
```

### Example 3: Generic API (Custom Endpoint)

```python
from blender_agent.modules import GenericAPIIngestHook, FileFormat

def ingest_from_custom_api(api_key: str, asset_id: str):
    """
    Ingest from custom 3D generation service.
    """
    
    hook = GenericAPIIngestHook(
        api_key=api_key,
        base_url="https://my-3d-api.com/v1",
        download_endpoint="/assets/{job_id}/download",
        file_format=FileFormat.GLB
    )
    
    report = hook.ingest(asset_id, target_pipeline=TargetPipeline.ML)
    return report
```

---

## 🧪 TESTING INTEGRATION

### Unit Test Example

```python
import pytest
from blender_agent.modules import ExternalMeshIngestModule, IngestRequest

def test_ingest_clean_mesh():
    """Test ingestion of a known-good mesh."""
    
    request = IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier="test_cube.glb",
        file_format=FileFormat.GLB,
        file_path="tests/fixtures/clean_cube.glb",
        target_pipeline=TargetPipeline.GAME
    )
    
    report = ExternalMeshIngestModule.ingest(request)
    
    # Assertions
    assert report.pipeline_ready == True
    assert report.trust_classification.value == "trusted"
    assert report.risk_score < 20
    assert report.geometry_stats.non_manifold_edges == 0

def test_ingest_broken_mesh():
    """Test ingestion of a mesh with known issues."""
    
    request = IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier="test_broken.glb",
        file_path="tests/fixtures/broken_mesh.glb",
        auto_fix_enabled=True
    )
    
    report = ExternalMeshIngestModule.ingest(request)
    
    # Should auto-fix
    assert len(report.fixes_applied) > 0
    assert report.trust_classification.value == "conditionally_trusted"

def test_ingest_reject_non_manifold():
    """Test rejection of unfixable geometry."""
    
    request = IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier="test_unfixable.glb",
        file_path="tests/fixtures/non_manifold.glb",
        auto_fix_enabled=True,
        reject_on=["non_manifold_unfixable"]
    )
    
    report = ExternalMeshIngestModule.ingest(request)
    
    assert report.pipeline_ready == False
    assert report.trust_classification.value == "rejected"
```

---

## 📦 DEPLOYMENT

### Production Deployment Checklist

```markdown
## Pre-Deployment

- [ ] Test with hostile input samples (see MESH_INGEST_THREAT_MODEL.md)
- [ ] Benchmark performance on target hardware
- [ ] Configure poly budgets per pipeline
- [ ] Set up monitoring for rejection rates
- [ ] Document custom sanitization rules (if any)

## Deployment

- [ ] Deploy to staging environment
- [ ] Run batch test (100+ assets)
- [ ] Verify integration with AssetQALintModule
- [ ] Verify integration with PixelSynthCaptureModule
- [ ] Test API hooks (Meshy, Tripo, etc.)
- [ ] Validate CI/CD pipeline integration

## Post-Deployment

- [ ] Monitor ingestion success rates (target: >95%)
- [ ] Track rejection reasons (aggregate data)
- [ ] Review risk score distribution
- [ ] Optimize auto-fix rules based on data
- [ ] Update poly budgets if needed

## Rollback Plan

- [ ] Keep old ingestion code available
- [ ] Document rollback procedure
- [ ] Test rollback on staging first
```

### Environment Variables

```bash
# .env file for production
MESHY_API_KEY=your_meshy_key_here
TRIPO_API_KEY=your_tripo_key_here
KAEDIM_API_KEY=your_kaedim_key_here

# Ingestion defaults
INGEST_DEFAULT_POLY_BUDGET=50000
INGEST_DEFAULT_STRICTNESS=high
INGEST_TIMEOUT_SECONDS=30
INGEST_MEMORY_LIMIT_MB=512

# Pipeline targets
INGEST_GAME_POLY_BUDGET=50000
INGEST_PIXEL_POLY_BUDGET=10000
INGEST_ML_POLY_BUDGET=100000
```

---

## 🔍 TROUBLESHOOTING

### Common Issues

**Issue: Import timeout**
```
Error: Ingest exception: Import timeout after 30s
```
**Solution:**
- Increase `timeout_seconds` in IngestRequest
- Check file size (large FBX files can be slow)
- Optimize input files before ingestion

**Issue: Non-manifold unfixable**
```
Rejection: Found 57 non-manifold edges (unfixable)
```
**Solution:**
- Regenerate mesh from source
- Use "Merge by Distance" in Blender manually
- Adjust auto-fix tolerance (currently 0.0001m)

**Issue: Poly budget exceeded**
```
Rejection: Poly count 78,450 exceeds budget 50,000
```
**Solution:**
- Increase poly_budget for this pipeline
- Decimate mesh before ingestion
- Use LOD (Level of Detail) system

**Issue: Materials not stripped**
```
Warning: 5 materials still present after strip policy
```
**Solution:**
- Use MaterialPolicy.STRIP_FORCE instead of STRIP
- Manually clear node trees before ingestion
- Check for locked materials

---

## 📚 RELATED DOCUMENTATION

- [MESH_INGEST_THREAT_MODEL.md](MESH_INGEST_THREAT_MODEL.md) - Security threat model
- [MESH_INGEST_EXAMPLES.md](MESH_INGEST_EXAMPLES.md) - Real-world examples
- [external_mesh_ingest_schemas.py](external_mesh_ingest_schemas.py) - JSON schemas
- [external_mesh_ingest_module.py](external_mesh_ingest_module.py) - Core implementation
- [external_mesh_ingest_api_hooks.py](external_mesh_ingest_api_hooks.py) - API integrations

---

**END OF INTEGRATION GUIDE**
