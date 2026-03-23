"""
🛡️ EXTERNAL MESH INGEST MODULE - USAGE EXAMPLES
================================================

Real-world workflow examples for secure mesh ingestion.

Author: MaySkull Pipeline Security Team
Version: 1.0.0
"""

import bpy
from pathlib import Path
from typing import List
import sys

# Add module path
sys.path.insert(0, str(Path(__file__).parent.parent))

from modules.external_mesh_ingest_module import (
    ExternalMeshIngestModule,
    ingest_for_pixelsynth,
    ingest_for_game_engine,
    ingest_for_ml_dataset
)
from modules.external_mesh_ingest_schemas import (
    IngestRequest, IngestReport,
    SourceType, FileFormat, TargetPipeline,
    StrictnessLevel, MaterialPolicy, NgonPolicy
)
from modules.external_mesh_ingest_api_hooks import (
    MeshyIngestHook, TripoIngestHook, KaedimIngestHook,
    BatchAPIIngestion, ingest_api_for_pixelsynth
)


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 1: Basic Local File Ingestion
# ═══════════════════════════════════════════════════════════════════════════

def example_01_basic_ingestion():
    """Most basic ingestion workflow."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Local File Ingestion")
    print("="*60)
    
    # Create request
    request = IngestRequest(
        source_type=SourceType.LOCAL,
        source_identifier="my_character.fbx",
        file_format=FileFormat.FBX,
        file_path="C:/assets/my_character.fbx",
        target_pipeline=TargetPipeline.GAME
    )
    
    # Run ingestion
    report = ExternalMeshIngestModule.ingest(request)
    
    # Check results
    print(f"\n{'='*60}")
    print(report.get_summary())
    print(f"{'='*60}\n")
    
    if report.pipeline_ready:
        print(f"✅ SUCCESS: Asset is pipeline-ready")
        print(f"   Object Name: {report.blender_object_name}")
        print(f"   Risk Score: {report.risk_score}/100")
        print(f"   Vertices: {report.geometry_stats.vertices:,}")
        print(f"   Faces: {report.geometry_stats.faces:,}")
    else:
        print(f"❌ REJECTED: {report.rejection_reason}")
    
    # Save report
    report.save_to_file("ingest_report.json")
    print(f"\n📄 Report saved to: ingest_report.json")
    
    return report


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 2: PixelSynth Pipeline (Strict Validation)
# ═══════════════════════════════════════════════════════════════════════════

def example_02_pixelsynth_pipeline():
    """Ingest for pixel-perfect sprite generation."""
    print("\n" + "="*60)
    print("EXAMPLE 2: PixelSynth Pipeline (Strict Validation)")
    print("="*60)
    
    # Use convenience function with strict settings
    report = ingest_for_pixelsynth("C:/assets/sprite_character.glb")
    
    print(report.get_summary())
    
    if report.trust_classification.value == "trusted":
        print(f"\n✅ TRUSTED for PixelSynth")
        print(f"   Poly Budget Used: {report.geometry_stats.poly_budget_used * 100:.1f}%")
        
        # Ready for PixelSynth rendering
        print(f"\n🎨 Proceeding to PixelSynth render...")
        # render_with_pixelsynth(report.blender_object_name)
    
    elif report.trust_classification.value == "conditionally_trusted":
        print(f"\n⚠️ CONDITIONALLY TRUSTED")
        print(f"   Fixes Applied: {len(report.fixes_applied)}")
        print(f"   Manual review recommended for production")
    
    else:
        print(f"\n❌ REJECTED for PixelSynth")
        print(f"   Reason: {report.rejection_reason}")
    
    return report


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 3: Batch Ingestion (Multiple Assets)
# ═══════════════════════════════════════════════════════════════════════════

def example_03_batch_ingestion():
    """Ingest multiple assets in batch."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Batch Ingestion")
    print("="*60)
    
    # Define asset list
    asset_paths = [
        "C:/assets/character_01.fbx",
        "C:/assets/character_02.fbx",
        "C:/assets/prop_sword.glb",
        "C:/assets/prop_shield.glb",
        "C:/assets/environment_tree.obj"
    ]
    
    # Create requests
    requests = []
    for path in asset_paths:
        ext = Path(path).suffix.lower().lstrip('.')
        format_type = FileFormat(ext) if ext in [f.value for f in FileFormat] else FileFormat.UNKNOWN
        
        requests.append(IngestRequest(
            source_type=SourceType.LOCAL,
            source_identifier=Path(path).name,
            file_format=format_type,
            file_path=path,
            target_pipeline=TargetPipeline.GAME
        ))
    
    # Run batch ingestion
    print(f"\n🔄 Processing {len(requests)} assets...\n")
    reports = ExternalMeshIngestModule.ingest_batch(requests)
    
    # Analyze results
    trusted = sum(1 for r in reports if r.trust_classification.value == "trusted")
    conditional = sum(1 for r in reports if r.trust_classification.value == "conditionally_trusted")
    rejected = sum(1 for r in reports if r.trust_classification.value == "rejected")
    
    print(f"\n{'='*60}")
    print(f"BATCH RESULTS:")
    print(f"  ✅ Trusted: {trusted}/{len(reports)}")
    print(f"  ⚠️ Conditional: {conditional}/{len(reports)}")
    print(f"  ❌ Rejected: {rejected}/{len(reports)}")
    print(f"  Success Rate: {(trusted + conditional) / len(reports) * 100:.1f}%")
    print(f"{'='*60}\n")
    
    # Print details for each asset
    for report in reports:
        status_icon = {
            "trusted": "✅",
            "conditionally_trusted": "⚠️",
            "rejected": "❌"
        }[report.trust_classification.value]
        
        print(f"{status_icon} {report.source_identifier}")
        print(f"   Risk: {report.risk_score}/100 | Faces: {report.geometry_stats.faces:,}")
        
        if report.rejection_reason:
            print(f"   Reason: {report.rejection_reason}")
    
    return reports


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 4: API Integration (Meshy.ai)
# ═══════════════════════════════════════════════════════════════════════════

def example_04_meshy_api():
    """Ingest from Meshy.ai text-to-3D API."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Meshy.ai API Integration")
    print("="*60)
    
    # Initialize API hook
    api_key = "your_meshy_api_key_here"  # Replace with real key
    hook = MeshyIngestHook(api_key=api_key)
    
    # Create text-to-3D generation task
    print("\n📝 Creating text-to-3D task...")
    job_id = hook.create_text_to_3d_task(
        prompt="low poly medieval knight character, heroic pose",
        art_style="realistic",
        negative_prompt="modern, sci-fi, weapons"
    )
    
    if not job_id:
        print("❌ Failed to create task")
        return None
    
    print(f"✅ Task created: {job_id}")
    
    # Wait for completion
    print(f"\n⏳ Waiting for generation (max 5 minutes)...")
    success = hook.wait_for_completion(job_id, timeout=300, poll_interval=10)
    
    if not success:
        print("❌ Generation failed or timed out")
        return None
    
    print("✅ Generation complete!")
    
    # Ingest result
    print(f"\n🔄 Ingesting generated mesh...")
    report = hook.ingest(job_id, target_pipeline=TargetPipeline.GAME)
    
    print(report.get_summary())
    
    if report.pipeline_ready:
        print(f"\n✅ API-generated asset is pipeline-ready")
    else:
        print(f"\n❌ API-generated asset rejected: {report.rejection_reason}")
    
    return report


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 5: Tripo3D Image-to-3D
# ═══════════════════════════════════════════════════════════════════════════

def example_05_tripo_image_to_3d():
    """Ingest from Tripo3D image-to-3D API."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Tripo3D Image-to-3D")
    print("="*60)
    
    # Initialize API hook
    api_key = "your_tripo_api_key_here"  # Replace with real key
    hook = TripoIngestHook(api_key=api_key)
    
    # Create image-to-3D task
    concept_image = "C:/concepts/character_concept.png"
    print(f"\n📸 Creating image-to-3D task from: {concept_image}")
    
    task_id = hook.create_image_to_3d_task(
        image_path=concept_image,
        model_version="default"
    )
    
    if not task_id:
        print("❌ Failed to create task")
        return None
    
    print(f"✅ Task created: {task_id}")
    
    # Note: Tripo3D is fast (usually <2 minutes)
    # For this example, assume task is already complete
    
    # Ingest result
    print(f"\n🔄 Ingesting generated 3D model...")
    report = hook.ingest(task_id, target_pipeline=TargetPipeline.CINEMATIC)
    
    print(report.get_summary())
    
    return report


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 6: Batch API Ingestion
# ═══════════════════════════════════════════════════════════════════════════

def example_06_batch_api_ingestion():
    """Batch ingest from API service."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Batch API Ingestion")
    print("="*60)
    
    # Initialize API hook
    api_key = "your_meshy_api_key_here"
    hook = MeshyIngestHook(api_key=api_key)
    
    # List of completed job IDs
    job_ids = [
        "meshy_job_001",
        "meshy_job_002",
        "meshy_job_003",
        "meshy_job_004",
        "meshy_job_005"
    ]
    
    print(f"\n🔄 Batch ingesting {len(job_ids)} API-generated assets...\n")
    
    # Run batch ingestion
    reports = BatchAPIIngestion.ingest_multiple(
        hook=hook,
        job_ids=job_ids,
        target_pipeline=TargetPipeline.GAME,
        strictness=StrictnessLevel.HIGH
    )
    
    # Get summary
    summary = BatchAPIIngestion.get_summary(reports)
    
    print(f"\n{'='*60}")
    print(f"BATCH API INGESTION RESULTS:")
    print(f"  Total Assets: {summary['total_assets']}")
    print(f"  ✅ Trusted: {summary['trusted']}")
    print(f"  ⚠️ Conditional: {summary['conditionally_trusted']}")
    print(f"  ❌ Rejected: {summary['rejected']}")
    print(f"  Success Rate: {summary['success_rate'] * 100:.1f}%")
    print(f"  Avg Risk Score: {summary['avg_risk_score']:.1f}/100")
    print(f"  Avg Ingest Time: {summary['avg_ingest_time']:.2f}s")
    print(f"{'='*60}\n")
    
    return reports


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 7: Custom Validation Rules (Production Pipeline)
# ═══════════════════════════════════════════════════════════════════════════

def example_07_custom_production_pipeline():
    """Production pipeline with custom validation."""
    print("\n" + "="*60)
    print("EXAMPLE 7: Custom Production Pipeline")
    print("="*60)
    
    # Custom request with strict settings
    request = IngestRequest(
        source_type=SourceType.UPLOAD,
        source_identifier="user_submitted_asset.fbx",
        file_format=FileFormat.FBX,
        file_path="C:/uploads/user_asset.fbx",
        
        # Pipeline config
        target_pipeline=TargetPipeline.GAME,
        strictness=StrictnessLevel.CRITICAL,
        
        # Sanitization settings
        auto_fix_enabled=False,  # Manual review required
        poly_budget=50000,
        ngon_policy=NgonPolicy.REJECT,  # No ngons allowed
        material_policy=MaterialPolicy.STRIP_FORCE,
        rigging_required=True,
        
        # Rejection rules (very strict)
        reject_on=[
            "non_manifold",
            "degenerate_faces",
            "extreme_scale",
            "inverted_normals",
            "loose_geometry"
        ],
        
        # Advanced options
        pixel_perfect_mode=False,
        preserve_vertex_colors=True,
        preserve_uv_layers=True,
        force_z_up=True,
        normalize_scale=True,
        timeout_seconds=60,
        memory_limit_mb=1024
    )
    
    # Run ingestion
    print("\n🔍 Running CRITICAL validation...")
    report = ExternalMeshIngestModule.ingest(request)
    
    print(report.get_summary())
    
    # Production decision tree
    if report.trust_classification.value == "trusted":
        print(f"\n✅ APPROVED for production")
        print(f"   Proceeding to game engine export...")
        # export_to_game_engine(report.blender_object_name)
    
    elif report.trust_classification.value == "conditionally_trusted":
        print(f"\n⚠️ MANUAL REVIEW REQUIRED")
        print(f"   Risk Score: {report.risk_score}/100")
        print(f"   Issues Fixed: {len(report.fixes_applied)}")
        print(f"   Action: Send to QA team for inspection")
        # send_to_qa_queue(report)
    
    else:
        print(f"\n❌ REJECTED from production")
        print(f"   Reason: {report.rejection_reason}")
        print(f"   Action: Return to artist for fixes")
        # notify_artist(report)
    
    return report


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 8: ML Dataset Generation (Permissive)
# ═══════════════════════════════════════════════════════════════════════════

def example_08_ml_dataset_generation():
    """Prepare assets for ML training dataset."""
    print("\n" + "="*60)
    print("EXAMPLE 8: ML Dataset Generation")
    print("="*60)
    
    # List of raw 3D scans
    raw_scans = [
        "C:/scans/scan_001.obj",
        "C:/scans/scan_002.obj",
        "C:/scans/scan_003.glb",
        "C:/scans/scan_004.stl",
        "C:/scans/scan_005.fbx"
    ]
    
    successful_ingests = []
    output_dir = Path("C:/ml_dataset")
    output_dir.mkdir(exist_ok=True)
    
    print(f"\n🔄 Processing {len(raw_scans)} raw scans for ML dataset...\n")
    
    for scan_path in raw_scans:
        print(f"Processing: {Path(scan_path).name}")
        
        # Use ML-optimized settings (more permissive)
        report = ingest_for_ml_dataset(scan_path)
        
        # Accept both TRUSTED and CONDITIONALLY_TRUSTED
        if report.trust_classification.value in ["trusted", "conditionally_trusted"]:
            # Save sanitized asset
            output_blend = output_dir / f"{report.asset_fingerprint}.blend"
            bpy.ops.wm.save_as_mainfile(filepath=str(output_blend))
            
            # Save metadata
            report_json = output_dir / f"{report.asset_fingerprint}_metadata.json"
            report.save_to_file(str(report_json))
            
            successful_ingests.append(report)
            print(f"  ✅ Saved to dataset")
        else:
            print(f"  ⚠️ Skipped (risk score: {report.risk_score})")
    
    print(f"\n{'='*60}")
    print(f"ML DATASET GENERATION COMPLETE:")
    print(f"  Ingested: {len(successful_ingests)}/{len(raw_scans)} assets")
    print(f"  Output: {output_dir}")
    print(f"{'='*60}\n")
    
    return successful_ingests


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 9: PixelSynth + API Integration
# ═══════════════════════════════════════════════════════════════════════════

def example_09_pixelsynth_api_workflow():
    """Complete workflow: API generation → PixelSynth rendering."""
    print("\n" + "="*60)
    print("EXAMPLE 9: PixelSynth + API Integration")
    print("="*60)
    
    # Initialize API
    api_key = "your_meshy_api_key_here"
    hook = MeshyIngestHook(api_key=api_key)
    
    # Generate character
    print("\n📝 Generating sprite character via API...")
    job_id = hook.create_text_to_3d_task(
        prompt="chibi style RPG hero character, low poly",
        art_style="cartoon"
    )
    
    if not job_id:
        print("❌ Generation failed")
        return None
    
    # Wait for completion
    print(f"⏳ Waiting for generation...")
    if not hook.wait_for_completion(job_id, timeout=300):
        print("❌ Timeout")
        return None
    
    # Ingest with PixelSynth settings
    print(f"\n🔄 Ingesting for PixelSynth pipeline...")
    report = ingest_api_for_pixelsynth(hook, job_id)
    
    print(report.get_summary())
    
    if report.pipeline_ready:
        print(f"\n✅ Ready for PixelSynth rendering")
        print(f"   Object: {report.blender_object_name}")
        print(f"   Poly Count: {report.geometry_stats.faces:,}")
        
        # Proceed to rendering
        # render_sprite_sheet(report.blender_object_name)
    else:
        print(f"\n❌ Not suitable for PixelSynth: {report.rejection_reason}")
    
    return report


# ═══════════════════════════════════════════════════════════════════════════
# EXAMPLE 10: Error Handling & Recovery
# ═══════════════════════════════════════════════════════════════════════════

def example_10_error_handling():
    """Demonstrate robust error handling."""
    print("\n" + "="*60)
    print("EXAMPLE 10: Error Handling & Recovery")
    print("="*60)
    
    # List of potentially problematic assets
    test_assets = [
        ("valid_asset.glb", FileFormat.GLB),
        ("corrupted_asset.fbx", FileFormat.FBX),
        ("missing_file.obj", FileFormat.OBJ),
        ("malformed_data.stl", FileFormat.STL)
    ]
    
    results = []
    
    for asset_name, file_format in test_assets:
        print(f"\n{'─'*60}")
        print(f"Testing: {asset_name}")
        
        try:
            request = IngestRequest(
                source_type=SourceType.LOCAL,
                source_identifier=asset_name,
                file_format=file_format,
                file_path=f"C:/test_assets/{asset_name}",
                target_pipeline=TargetPipeline.GENERIC,
                timeout_seconds=30
            )
            
            report = ExternalMeshIngestModule.ingest(request)
            
            if report.pipeline_ready:
                print(f"✅ SUCCESS: {report.trust_classification.value}")
            else:
                print(f"⚠️ REJECTED: {report.rejection_reason}")
            
            results.append((asset_name, "processed", report))
        
        except FileNotFoundError:
            print(f"❌ ERROR: File not found")
            results.append((asset_name, "file_not_found", None))
        
        except Exception as e:
            print(f"❌ ERROR: {type(e).__name__}: {str(e)}")
            results.append((asset_name, "exception", None))
    
    # Summary
    print(f"\n{'='*60}")
    print(f"ERROR HANDLING RESULTS:")
    processed = sum(1 for _, status, _ in results if status == "processed")
    errors = len(results) - processed
    print(f"  Processed: {processed}/{len(results)}")
    print(f"  Errors: {errors}/{len(results)}")
    print(f"{'='*60}\n")
    
    return results


# ═══════════════════════════════════════════════════════════════════════════
# MAIN RUNNER
# ═══════════════════════════════════════════════════════════════════════════

def run_all_examples():
    """Run all workflow examples."""
    print("\n" + "█"*60)
    print("█" + " "*58 + "█")
    print("█" + "  EXTERNAL MESH INGEST MODULE - WORKFLOW EXAMPLES  ".center(58) + "█")
    print("█" + " "*58 + "█")
    print("█"*60 + "\n")
    
    examples = [
        ("Basic Ingestion", example_01_basic_ingestion),
        ("PixelSynth Pipeline", example_02_pixelsynth_pipeline),
        ("Batch Ingestion", example_03_batch_ingestion),
        # ("Meshy API", example_04_meshy_api),  # Requires API key
        # ("Tripo3D API", example_05_tripo_image_to_3d),  # Requires API key
        # ("Batch API", example_06_batch_api_ingestion),  # Requires API key
        ("Production Pipeline", example_07_custom_production_pipeline),
        ("ML Dataset", example_08_ml_dataset_generation),
        # ("PixelSynth + API", example_09_pixelsynth_api_workflow),  # Requires API key
        ("Error Handling", example_10_error_handling)
    ]
    
    for name, example_func in examples:
        try:
            print(f"\n{'▓'*60}")
            print(f"▓ Running: {name}")
            print(f"{'▓'*60}")
            
            result = example_func()
            
            print(f"\n✅ {name} completed")
        
        except Exception as e:
            print(f"\n❌ {name} failed: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'█'*60}")
    print(f"█{'  ALL EXAMPLES COMPLETE  '.center(58)}█")
    print(f"{'█'*60}\n")


if __name__ == "__main__":
    # Run individual example or all
    import sys
    
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        example_func = globals().get(f"example_{example_num}")
        
        if example_func:
            example_func()
        else:
            print(f"Example {example_num} not found")
    else:
        # Run all examples
        run_all_examples()
