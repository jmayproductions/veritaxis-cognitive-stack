# DeterministicDatasetCICDMode - Example Outputs
# ===============================================

This directory contains example configurations and expected outputs
for deterministic dataset builds.

## Files

### Dataset Specifications
- `combat_training_spec.json` - Complete ML training dataset specification
- `validation_set_spec.json` - Smaller validation dataset
- `game_asset_spec.json` - Game engine asset export configuration

### CI/CD Configurations
- `github_actions_workflow.yml` - GitHub Actions workflow
- `gitlab_ci_config.yml` - GitLab CI configuration
- `jenkins_pipeline.groovy` - Jenkins pipeline script
- `azure_pipelines.yml` - Azure DevOps pipeline

### Example Outputs
- `example_manifest.json` - Sample dataset manifest
- `example_build_report.json` - Sample build report
- `example_regression_report.json` - Sample regression analysis
- `example_lineage_graph.json` - Sample lineage graph

## Quick Start

### Local Build

```bash
# Activate virtual environment
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate.ps1  # Windows

# Install dependencies
pip install numpy pillow jsonschema

# Run dataset build
blender --background --python dataset_cicd/cicd_pipeline.py -- \
  --spec dataset_cicd/examples/combat_training_spec.json \
  --output ./output/
```

### CI Build

```bash
# With CI mode (strict exit codes)
blender --background --python dataset_cicd/cicd_pipeline.py -- \
  --spec dataset_cicd/examples/combat_training_spec.json \
  --output ./output/ \
  --ci

# With regression testing
blender --background --python dataset_cicd/cicd_pipeline.py -- \
  --spec dataset_cicd/examples/combat_training_spec.json \
  --output ./output/ \
  --ci \
  --baseline v1.0.0-20260101T120000Z
```

## Expected Build Output

```
═══════════════════════════════════════════════════════════
  DETERMINISTIC DATASET BUILD
═══════════════════════════════════════════════════════════

Dataset: combat_training_dataset
Version: v1.0.0-20260104T153022Z
Mode: STRICT DETERMINISM

[Stage 1] Spec Validation
  ✓ Schema valid
  ✓ Source assets verified (3/3)
  ✓ Execution plan hash: 8a3f2b...

[Stage 2] Environment Setup
  ✓ Blender 4.0.0
  ✓ DeterministicDatasetCICDMode initialized
  ✓ Random seeds locked: global=42
  ✓ Cycles configured (CPU only, 128 samples)
  ✓ Non-deterministic features disabled

[Stage 3] Asset Ingestion
  ✓ warrior_rig.fbx (hash match)
  ✓ arena.blend (hash match)
  ✓ combat_library.fbx (hash match)
  ✓ QA lint passed (0 errors, 2 warnings)

[Stage 4] Dataset Generation
  ✓ Frame 0-299 rendered
  ✓ Metadata captured (300 frames)
  ✓ Determinism checkpoints: 30/30 passed

[Stage 5] Validation & QA
  ✓ Frame count: 300 (expected 300)
  ✓ Output hashes computed
  ✓ Metadata schema valid
  ✓ No regressions detected

[Stage 6] Manifest Generation
  ✓ Manifest created: dataset_v1.0.0-20260104T153022Z.json
  ✓ Lineage recorded
  ✓ Artifact hash: f7e9c4...

[Stage 7] Publishing
  ✓ Uploaded to s3://mayskull-datasets/combat_training_dataset/v1.0.0/
  ✓ Registry updated
  ✓ Build report: build_report_20260104T153022Z.json

═══════════════════════════════════════════════════════════
  BUILD SUCCESSFUL
═══════════════════════════════════════════════════════════

Duration: 1834 seconds (30m 34s)
Frames: 300
Total Size: 2.4 GB
Reproducibility Hash: f7e9c45a8b3d...

Exit Code: 0
```

## Directory Structure After Build

```
output/
├── frames/
│   ├── frame_000000.png
│   ├── frame_000001.png
│   └── ... (300 frames)
├── depth/
│   ├── depth_000000.exr
│   └── ...
├── normals/
│   ├── normals_000000.exr
│   └── ...
├── segmentation/
│   ├── segmentation_000000.png
│   └── ...
├── metadata/
│   ├── annotations.json (COCO format)
│   ├── poses.json
│   └── camera_data.json
├── dataset_v1.0.0-20260104T153022Z.json  # Manifest
├── build_report_20260104T153022Z.json     # Build report
└── .hash                                   # Reproducibility hash
```

## Exit Codes

| Code | Meaning | Description |
|------|---------|-------------|
| 0 | Success | Build completed successfully |
| 1 | Spec Validation Failed | Invalid dataset spec or missing assets |
| 2 | Determinism Violation | Non-deterministic settings detected |
| 3 | Asset Verification Failed | Asset hash mismatch |
| 4 | Regression Detected | Dataset differs from baseline |
| 5 | Budget Exceeded | Time/memory/size budget exceeded |
| 6 | Generation Failed | Pipeline execution error |
| 7 | QA Failed | Quality assurance checks failed |

## Integration Examples

### Python Integration

```python
from pathlib import Path
from dataset_cicd.cicd_pipeline import DatasetCICDPipeline

pipeline = DatasetCICDPipeline(
    spec_path=Path("combat_training_spec.json"),
    output_dir=Path("./output"),
    ci_mode=True
)

exit_code = pipeline.run()
print(f"Build {'succeeded' if exit_code == 0 else 'failed'}")
```

### Docker Integration

```bash
docker run --rm \
  -v $(pwd):/workspace \
  -v /path/to/assets:/assets:ro \
  mayskull/blender-deterministic:4.0 \
  blender --background --python /workspace/dataset_cicd/cicd_pipeline.py -- \
    --spec /workspace/combat_training_spec.json \
    --output /workspace/output \
    --ci
```

### Kubernetes Job

```yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: dataset-build-combat-training
spec:
  template:
    spec:
      containers:
      - name: blender
        image: mayskull/blender-deterministic:4.0
        resources:
          requests:
            memory: "16Gi"
            cpu: "8"
          limits:
            memory: "16Gi"
            cpu: "8"
        command:
          - blender
          - --background
          - --python
          - /workspace/dataset_cicd/cicd_pipeline.py
          - --
          - --spec
          - /workspace/combat_training_spec.json
          - --output
          - /workspace/output
          - --ci
        volumeMounts:
          - name: workspace
            mountPath: /workspace
          - name: assets
            mountPath: /assets
            readOnly: true
      volumes:
        - name: workspace
          persistentVolumeClaim:
            claimName: dataset-workspace
        - name: assets
          persistentVolumeClaim:
            claimName: source-assets
      restartPolicy: Never
  backoffLimit: 1
```

## Regression Testing

### Running Regression Tests

```bash
python dataset_cicd/regression_detector.py \
  --baseline ./baseline/dataset_v1.0.0.json \
  --current ./current/dataset_v1.1.0.json \
  --baseline-dir ./baseline/ \
  --current-dir ./current/ \
  --output regression_report.json
```

### Expected Regression Report

See `example_regression_report.json` for full structure.

## Lineage Tracking

### Query Lineage

```python
from dataset_cicd.lineage_tracker import LineageTracker

tracker = LineageTracker(Path("dataset_registry.db"))

# Get dataset version
version = tracker.get_version("dataset-uuid")

# Get ancestors
ancestors = tracker.get_ancestors("dataset-uuid")

# Get consumers
consumers = tracker.get_consumers("dataset-uuid")

# Export graph
graph = tracker.export_lineage_graph("dataset-uuid")
```

## Best Practices

1. **Always specify all random seeds** in dataset spec
2. **Pin asset versions** with SHA-256 hashes
3. **Use STRICT determinism** for production datasets
4. **Run regression tests** against baseline versions
5. **Archive manifests** for rebuild verification
6. **Tag datasets** for searchability
7. **Document lineage** for reproducibility
8. **Monitor build times** for performance regressions
9. **Validate before publishing** to external storage
10. **Maintain CI pipelines** for automated builds

## Troubleshooting

### Common Issues

**Q: Build fails with determinism violation**
A: Check render settings - ensure Eevee is disabled, CPU-only, no adaptive sampling

**Q: Asset hash mismatch**
A: Asset file was modified. Update hash in spec or restore original file.

**Q: Regression test fails**
A: Compare manifests to identify changes. Adjust regression rules if intentional.

**Q: Build timeout in CI**
A: Increase budget or reduce frame count. Check for performance regressions.

**Q: Out of memory**
A: Reduce resolution, sample count, or number of simultaneous renders.

## Support

For issues or questions:
- GitHub Issues: https://github.com/mayskull/blender-agent/issues
- Documentation: https://docs.mayskull.io/dataset-cicd
- Email: datasets@mayskull.io
