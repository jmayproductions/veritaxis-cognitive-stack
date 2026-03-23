# 📋 EXAMPLE EXECUTION PLANS
Complete orchestration examples from intent to audit.

---

## Example 1: Simple PixelSynth Workflow

### **Intent (Natural Language)**
```
"Create pixel sprites for hero character"
```

### **Parsed Intent (JSON)**
```json
{
  "intent_id": "550e8400-e29b-41d4-a716-446655440000",
  "action": "generate_sprites",
  "target_pipeline": "pixel",
  "entities": ["hero", "character"],
  "constraints": [
    {
      "constraint_type": "style",
      "key": "style",
      "value": "pixel",
      "required": true
    },
    {
      "constraint_type": "poly_budget",
      "key": "max_triangles",
      "value": 10000,
      "required": false
    }
  ],
  "execution_strategy": "deterministic",
  "modules_required": [
    "ExternalMeshIngestModule",
    "AssetQALintModule",
    "GameEngineValidationAgent",
    "PixelSynthCaptureModule"
  ],
  "raw_intent": "Create pixel sprites for hero character",
  "confidence": 0.90,
  "ambiguities": [],
  "timestamp": "2026-01-04T12:00:00Z"
}
```

### **Execution Plan (DAG)**
```json
{
  "plan_id": "660e8400-e29b-41d4-a716-446655440001",
  "intent_id": "550e8400-e29b-41d4-a716-446655440000",
  "nodes": [
    {
      "node_id": "node_0_ExternalMeshIngestModule",
      "module_name": "ExternalMeshIngestModule",
      "inputs": {
        "file_path": "assets/hero.glb",
        "target_pipeline": "pixel"
      },
      "outputs": {
        "sanitized_object": "mesh_0"
      },
      "depends_on": [],
      "estimated_runtime_seconds": 5.0,
      "estimated_memory_mb": 256,
      "status": "pending"
    },
    {
      "node_id": "node_1_AssetQALintModule",
      "module_name": "AssetQALintModule",
      "inputs": {
        "object": "${node_0_outputs.sanitized_object}"
      },
      "outputs": {
        "qa_report": "qa_report_1"
      },
      "depends_on": ["node_0_ExternalMeshIngestModule"],
      "estimated_runtime_seconds": 2.0,
      "estimated_memory_mb": 128,
      "status": "pending"
    },
    {
      "node_id": "node_2_GameEngineValidationAgent",
      "module_name": "GameEngineValidationAgent",
      "inputs": {
        "object": "${node_0_outputs.sanitized_object}",
        "target_engine": "gamemaker"
      },
      "outputs": {
        "validation_report": "validation_2"
      },
      "depends_on": ["node_1_AssetQALintModule"],
      "estimated_runtime_seconds": 3.0,
      "estimated_memory_mb": 256,
      "status": "pending"
    },
    {
      "node_id": "node_3_PixelSynthCaptureModule",
      "module_name": "PixelSynthCaptureModule",
      "inputs": {
        "object": "${node_0_outputs.sanitized_object}",
        "style": "pixel"
      },
      "outputs": {
        "sprite_sheet": "sprites_3.png"
      },
      "depends_on": ["node_2_GameEngineValidationAgent"],
      "estimated_runtime_seconds": 15.0,
      "estimated_memory_mb": 512,
      "status": "pending"
    }
  ],
  "edges": [
    ["node_0_ExternalMeshIngestModule", "node_1_AssetQALintModule"],
    ["node_1_AssetQALintModule", "node_2_GameEngineValidationAgent"],
    ["node_2_GameEngineValidationAgent", "node_3_PixelSynthCaptureModule"]
  ],
  "topological_order": [
    "node_0_ExternalMeshIngestModule",
    "node_1_AssetQALintModule",
    "node_2_GameEngineValidationAgent",
    "node_3_PixelSynthCaptureModule"
  ],
  "is_valid": true,
  "validation_errors": [],
  "estimated_total_runtime_seconds": 25.0,
  "estimated_peak_memory_mb": 512
}
```

### **Dry-Run Report**
```json
{
  "dry_run_id": "770e8400-e29b-41d4-a716-446655440002",
  "plan_id": "660e8400-e29b-41d4-a716-446655440001",
  "plan_valid": true,
  "ready_for_execution": true,
  "issues": [
    {
      "severity": "WARNING",
      "category": "resource",
      "message": "High estimated runtime for PixelSynthCaptureModule (15s)",
      "node_id": "node_3_PixelSynthCaptureModule",
      "remediation": "Consider reducing render quality or frame count"
    }
  ],
  "blocking_issues": [],
  "warnings": [
    {
      "severity": "WARNING",
      "category": "resource",
      "message": "High estimated runtime for PixelSynthCaptureModule (15s)",
      "node_id": "node_3_PixelSynthCaptureModule",
      "remediation": "Consider reducing render quality or frame count"
    }
  ],
  "estimated_runtime_seconds": 25.0,
  "estimated_memory_mb": 512,
  "within_runtime_budget": true,
  "within_memory_budget": true,
  "policy_violations": []
}
```

### **Execution Report (SUCCESS)**
```json
{
  "execution_id": "880e8400-e29b-41d4-a716-446655440003",
  "plan_id": "660e8400-e29b-41d4-a716-446655440001",
  "dry_run_id": "770e8400-e29b-41d4-a716-446655440002",
  "status": "completed",
  "start_time": "2026-01-04T12:00:10Z",
  "end_time": "2026-01-04T12:00:36Z",
  "total_duration_seconds": 26.3,
  "node_results": [
    {
      "node_id": "node_0_ExternalMeshIngestModule",
      "status": "success",
      "start_time": "2026-01-04T12:00:10Z",
      "end_time": "2026-01-04T12:00:15Z",
      "duration_seconds": 5.2,
      "outputs": {"sanitized_object": "<Object:hero_mesh>"},
      "checkpoint_id": "checkpoint_node_0.json"
    },
    {
      "node_id": "node_1_AssetQALintModule",
      "status": "success",
      "start_time": "2026-01-04T12:00:15Z",
      "end_time": "2026-01-04T12:00:17Z",
      "duration_seconds": 2.1,
      "outputs": {"qa_report": {"issues": [], "score": 100}},
      "checkpoint_id": "checkpoint_node_1.json"
    },
    {
      "node_id": "node_2_GameEngineValidationAgent",
      "status": "success",
      "start_time": "2026-01-04T12:00:17Z",
      "end_time": "2026-01-04T12:00:20Z",
      "duration_seconds": 3.0,
      "outputs": {"validation_report": {"valid": true, "warnings": []}},
      "checkpoint_id": "checkpoint_node_2.json"
    },
    {
      "node_id": "node_3_PixelSynthCaptureModule",
      "status": "success",
      "start_time": "2026-01-04T12:00:20Z",
      "end_time": "2026-01-04T12:00:36Z",
      "duration_seconds": 16.0,
      "outputs": {"sprite_sheet": "sprites_1735997836.png"},
      "checkpoint_id": "checkpoint_node_3.json"
    }
  ],
  "successful_nodes": 4,
  "failed_nodes": 0,
  "skipped_nodes": 0,
  "output_artifacts": [
    {
      "name": "sprites_1735997836.png",
      "type": "str",
      "value": "sprites_1735997836.png",
      "fingerprint": "sha256:a1b2c3d4e5f6789a"
    }
  ],
  "failure_diagnostic": null
}
```

### **Audit Report**
```json
{
  "audit_id": "990e8400-e29b-41d4-a716-446655440004",
  "execution_id": "880e8400-e29b-41d4-a716-446655440003",
  "execution_timeline": [
    {
      "node_id": "node_0_ExternalMeshIngestModule",
      "status": "success",
      "duration_seconds": 5.2
    },
    {
      "node_id": "node_1_AssetQALintModule",
      "status": "success",
      "duration_seconds": 2.1
    },
    {
      "node_id": "node_2_GameEngineValidationAgent",
      "status": "success",
      "duration_seconds": 3.0
    },
    {
      "node_id": "node_3_PixelSynthCaptureModule",
      "status": "success",
      "duration_seconds": 16.0
    }
  ],
  "asset_lineage": [
    {
      "asset_name": "mesh_0",
      "fingerprint": "sha256:abc123...",
      "produced_by_node": "node_0_ExternalMeshIngestModule",
      "transformed_from": [],
      "transformed_to": ["qa_report_1", "validation_2", "sprites_3.png"]
    },
    {
      "asset_name": "sprites_3.png",
      "fingerprint": "sha256:def456...",
      "produced_by_node": "node_3_PixelSynthCaptureModule",
      "transformed_from": ["mesh_0"],
      "transformed_to": []
    }
  ],
  "output_artifacts": [
    {
      "name": "sprites_1735997836.png",
      "type": "str",
      "fingerprint": "sha256:a1b2c3d4e5f6789a"
    }
  ],
  "determinism_verified": true,
  "determinism_hash": "sha256:xyz789abcd...",
  "total_runtime_seconds": 26.3,
  "peak_memory_mb": 512
}
```

---

## Example 2: Failed Execution with Rollback

### **Intent**
```
"Ingest mesh from Meshy API with 5k poly budget"
```

### **Parsed Intent**
```json
{
  "action": "ingest_mesh",
  "target_pipeline": "game",
  "entities": [],
  "constraints": [
    {
      "constraint_type": "poly_budget",
      "key": "max_triangles",
      "value": 5000,
      "required": true
    }
  ],
  "modules_required": [
    "ExternalMeshIngestModule",
    "AssetQALintModule"
  ]
}
```

### **Execution Report (FAILED)**
```json
{
  "execution_id": "abc123...",
  "status": "failed",
  "start_time": "2026-01-04T13:00:00Z",
  "end_time": "2026-01-04T13:00:08Z",
  "total_duration_seconds": 8.2,
  "node_results": [
    {
      "node_id": "node_0_ExternalMeshIngestModule",
      "status": "success",
      "duration_seconds": 5.1,
      "checkpoint_id": "checkpoint_node_0.json"
    },
    {
      "node_id": "node_1_AssetQALintModule",
      "status": "failed",
      "duration_seconds": 3.1,
      "error_message": "Poly count 12,450 exceeds budget of 5,000",
      "checkpoint_id": null
    }
  ],
  "successful_nodes": 1,
  "failed_nodes": 1,
  "skipped_nodes": 0,
  "failure_diagnostic": {
    "failure_id": "def456...",
    "failure_type": "validation_failure",
    "failed_node_id": "node_1_AssetQALintModule",
    "failed_module": "AssetQALintModule",
    "root_cause": "Poly count constraint violated: 12,450 > 5,000",
    "error_message": "Poly count 12,450 exceeds budget of 5,000",
    "execution_trace": [
      "node_0_ExternalMeshIngestModule",
      "node_1_AssetQALintModule"
    ],
    "remediation_steps": [
      "Increase poly budget to at least 12,450",
      "Use MeshOptimizerModule to reduce poly count before QA",
      "Regenerate mesh with lower detail settings"
    ],
    "retry_suggested": false,
    "rollback_checkpoint_id": "checkpoint_node_0.json",
    "rollback_succeeded": true
  }
}
```

---

## Example 3: Batch Processing

### **Intent**
```
"Process 50 meshes from Meshy API for ML dataset"
```

### **Parsed Intent**
```json
{
  "action": "batch_process",
  "target_pipeline": "ml",
  "entities": [],
  "constraints": [
    {
      "constraint_type": "runtime_budget",
      "key": "max_runtime_seconds",
      "value": 600,
      "required": true
    }
  ],
  "modules_required": [
    "ExternalMeshIngestModule"
  ]
}
```

### **Execution Plan** (Parallel DAG)
```
[Batch 1: Meshes 1-10]
[Batch 2: Meshes 11-20]
[Batch 3: Meshes 21-30]
[Batch 4: Meshes 31-40]
[Batch 5: Meshes 41-50]
```

### **Execution Summary**
```
Total meshes: 50
Successful: 48
Failed: 2 (mesh #23: timeout, mesh #47: non-manifold)
Total duration: 485.3s
Average per mesh: 9.7s
Success rate: 96%
```

---

## Example 4: Complex Multi-Stage Pipeline

### **Intent**
```
"Create game-ready character: ingest from Kaedim, validate for Unity, optimize to 20k polys, export FBX"
```

### **Execution Plan (6 Nodes)**
```
node_0: ExternalMeshIngestModule (source: Kaedim)
   ↓
node_1: AssetQALintModule (hygiene check)
   ↓
node_2: MeshOptimizerModule (target: 20k)
   ↓
node_3: AssetQALintModule (post-optimization check)
   ↓
node_4: GameEngineValidationAgent (Unity validation)
   ↓
node_5: ExportModule (format: FBX)
```

### **Execution Timeline**
```
00:00 - 00:08  node_0 (ingest)           [SUCCESS] 8.2s
00:08 - 00:11  node_1 (qa lint)          [SUCCESS] 2.8s
00:11 - 00:17  node_2 (optimize)         [SUCCESS] 6.1s
00:17 - 00:20  node_3 (qa lint again)    [SUCCESS] 2.5s
00:20 - 00:24  node_4 (unity validate)   [SUCCESS] 3.7s
00:24 - 00:26  node_5 (export fbx)       [SUCCESS] 1.4s

Total: 24.7s
```

### **Asset Lineage**
```
kaedim_mesh_001.glb (input)
    → mesh_0 (ingested, 45k polys)
        → qa_report_1 (passed)
            → optimized_mesh_2 (20k polys)
                → qa_report_3 (passed)
                    → validation_4 (Unity OK)
                        → character_final.fbx (output)
```

---

## Example 5: Dry-Run Rejection

### **Intent**
```
"Create cinematic render with 5 million polygons in 30 seconds"
```

### **Dry-Run Report (BLOCKED)**
```json
{
  "plan_valid": false,
  "ready_for_execution": false,
  "blocking_issues": [
    {
      "severity": "BLOCKING",
      "category": "resource",
      "message": "Estimated runtime (180s) exceeds budget (30s)",
      "remediation": "Increase runtime budget or reduce asset complexity"
    },
    {
      "severity": "BLOCKING",
      "category": "resource",
      "message": "Estimated memory (12GB) exceeds budget (8GB)",
      "remediation": "Reduce poly count or increase memory budget"
    },
    {
      "severity": "BLOCKING",
      "category": "policy",
      "message": "Poly count (5M) exceeds policy limit (1M)",
      "remediation": "Request policy exception or reduce scope"
    }
  ],
  "within_runtime_budget": false,
  "within_memory_budget": false,
  "policy_violations": [
    "Poly count exceeds organizational limit"
  ]
}
```

**Result:** Execution blocked by dry-run. User must adjust parameters.

---

## Example 6: Retry with Parameter Adjustment

### **Intent**
```
"Optimize mesh to 10k polys with aggressive settings"
```

### **Attempt 1: Timeout**
```
Node: MeshOptimizerModule
Error: Timeout after 30 seconds
Retry suggested: Yes
Adjusted params: timeout increased to 45s
```

### **Attempt 2: Success**
```
Node: MeshOptimizerModule  
Duration: 38.2s
Result: Mesh optimized from 85k to 9,847 polys
```

---

## Summary

These examples demonstrate:
1. ✅ **Simple workflows** (4-node pipeline)
2. ❌ **Failure handling** with rollback
3. 📦 **Batch processing** (50 assets)
4. 🔄 **Complex pipelines** (6+ stages)
5. 🚫 **Dry-run rejection** (policy/budget violations)
6. 🔁 **Retry logic** with parameter adjustment

All examples use the same orchestrator interface:
```python
orchestrator = IntentPlanExecuteOrchestrator()
result = orchestrator.orchestrate("Your intent here")
```
