# DeterministicDatasetCICDMode Integration Guide
## Integrating Dataset CI/CD into Blender Agent

---

## Quick Start

### 1. Import the Module

```python
from blender_agent.dataset_cicd import (
    DatasetCICDPipeline,
    LineageTracker,
    DeterminismEnforcer,
    DeterminismLevel
)
```

### 2. Create a Dataset Specification

```json
{
  "name": "my_dataset",
  "version": "v1.0.0",
  "intent": "ml_training",
  "determinism_level": "strict",
  "source_assets": [...],
  "pipeline_steps": [...],
  "render_settings": {...}
}
```

See [examples/combat_training_spec.json](dataset_cicd/examples/combat_training_spec.json) for complete example.

### 3. Run a Build

```python
from pathlib import Path

# Create pipeline
pipeline = DatasetCICDPipeline(
    spec_path=Path("dataset_spec.json"),
    output_dir=Path("./output"),
    ci_mode=True
)

# Execute build
exit_code = pipeline.run()

if exit_code == 0:
    print("✓ Dataset built successfully")
else:
    print(f"✗ Build failed with exit code {exit_code}")
```

### 4. Command Line Usage

```bash
# Headless build
blender --background --python dataset_cicd/cicd_pipeline.py -- \
  --spec dataset_spec.json \
  --output ./artifacts/ \
  --ci

# With regression testing
blender --background --python dataset_cicd/cicd_pipeline.py -- \
  --spec dataset_spec.json \
  --output ./artifacts/ \
  --ci \
  --baseline v1.0.0-20260101T120000Z
```

---

## Integration with Existing Modules

### PixelSynthCaptureModule Integration

```python
# In PixelSynthCaptureModule
class PixelSynthCaptureModule:
    def capture_frame(self, frame_num):
        # Check if DeterministicDatasetCICDMode is active
        if mayskull_state.is_mode_active("DeterministicDatasetCICD"):
            # Use deterministic seed for this frame
            seed = mayskull_state.get_module_seed("PixelSynthCaptureModule")
            random.seed(seed + frame_num)
            
            # Enforce ordered writes
            output_path = self._get_deterministic_path(frame_num)
            
            # Compute hash for verification
            file_hash = self._compute_hash(output_path)
            self.register_output(frame_num, output_path, file_hash)
```

### AssetQALintModule Integration

```python
# In AssetQALintModule
class AssetQALintModule:
    def validate_asset(self, asset_path):
        # Verify asset hash if in CICD mode
        if mayskull_state.is_mode_active("DeterministicDatasetCICD"):
            expected_hash = mayskull_state.get_asset_hash(asset_path)
            actual_hash = self._compute_hash(asset_path)
            
            if expected_hash != actual_hash:
                raise AssetHashMismatchError(
                    f"Asset {asset_path} hash mismatch: "
                    f"expected {expected_hash}, got {actual_hash}"
                )
        
        # Continue with normal validation
        return self._run_qa_checks(asset_path)
```

### IntentPlanExecuteOrchestrator Integration

```python
# In IntentPlanExecuteOrchestrator
class IntentPlanExecuteOrchestrator:
    def execute_plan(self, plan):
        # Check if DeterministicDatasetCICDMode overrides execution
        if mayskull_state.is_mode_active("DeterministicDatasetCICD"):
            # Override to deterministic execution
            plan = self._apply_determinism_overrides(plan)
            
            # Disable async execution
            plan.disable_async = True
            plan.disable_parallel = True
            
            # Lock frame stepping
            plan.fixed_frame_step = True
        
        # Execute plan
        return self._execute(plan)
```

---

## MaySkull State Integration

### Activating the Mode

```python
# In MaySkull state system
mayskull_state.activate_mode(
    mode_name="DeterministicDatasetCICD",
    config={
        "determinism_level": "strict",
        "dataset_spec": dataset_spec,
        "enforcer": enforcer
    }
)
```

### Checking Mode Status

```python
# Check if mode is active
if mayskull_state.is_mode_active("DeterministicDatasetCICD"):
    # Use deterministic behavior
    pass

# Get mode configuration
config = mayskull_state.get_mode_config("DeterministicDatasetCICD")
determinism_level = config.get("determinism_level")
```

### Getting Module Seeds

```python
# Get seed for specific module
module_seed = mayskull_state.get_module_seed("PixelSynthCaptureModule")

# Use seed
random.seed(module_seed)
np.random.seed(module_seed)
```

---

## Policy Engine Integration

### Defining Dataset Policies

```python
# In policy definitions
DATASET_POLICIES = {
    "dataset_determinism_strict": {
        "enforce_cpu_only": True,
        "enforce_cycles_only": True,
        "disable_denoising": True,
        "disable_adaptive_sampling": True,
        "enforce_fixed_seeds": True,
        "block_async_operations": True
    },
    
    "dataset_determinism_reproducible": {
        "enforce_cpu_only": False,  # Allow GPU
        "enforce_cycles_only": True,
        "disable_denoising": False,
        "disable_adaptive_sampling": True,
        "enforce_fixed_seeds": True,
        "block_async_operations": False
    }
}
```

### Enforcing Policies

```python
# In policy engine
policy_engine.enforce_policy("dataset_determinism_strict")

# Validate against policy
if not policy_engine.validate_scene(bpy.context.scene):
    raise PolicyViolationError("Scene does not comply with dataset policy")
```

---

## Audit Logging Integration

### Logging Dataset Operations

```python
# Log mode activation
audit_log.record_event(
    event_type="mode_activation",
    mode="DeterministicDatasetCICD",
    user=current_user,
    config=mode_config,
    timestamp=datetime.utcnow().isoformat()
)

# Log dataset build start
audit_log.record_event(
    event_type="dataset_build_start",
    dataset_id=dataset_id,
    version=version,
    spec_hash=spec_hash,
    timestamp=datetime.utcnow().isoformat()
)

# Log determinism violations
audit_log.record_event(
    event_type="determinism_violation",
    dataset_id=dataset_id,
    violation=violation.to_dict(),
    severity=violation.severity.value,
    timestamp=datetime.utcnow().isoformat()
)

# Log dataset build complete
audit_log.record_event(
    event_type="dataset_build_complete",
    dataset_id=dataset_id,
    version=version,
    manifest_hash=manifest_hash,
    reproducibility_hash=reproducibility_hash,
    build_duration=duration,
    timestamp=datetime.utcnow().isoformat()
)
```

---

## Error Handling

### Custom Exceptions

```python
from dataset_cicd import (
    DeterminismViolationError,
    BudgetExceededError
)

try:
    pipeline.run()
except DeterminismViolationError as e:
    print(f"Determinism violation: {e}")
    # Handle violation (abort build, notify team)
    
except BudgetExceededError as e:
    print(f"Budget exceeded: {e}")
    # Handle budget issue (optimize, increase limits)
    
except Exception as e:
    print(f"Unexpected error: {e}")
    # Handle generic errors
```

### Exit Code Handling

```python
exit_code = pipeline.run()

if exit_code == 0:
    # Success
    notify_success()
elif exit_code == 2:
    # Determinism violation
    notify_determinism_issue()
elif exit_code == 4:
    # Regression detected
    notify_regression()
else:
    # Other failure
    notify_failure(exit_code)
```

---

## Testing

### Unit Tests

```python
import pytest
from dataset_cicd import DeterminismEnforcer, DeterminismLevel

def test_determinism_enforcer():
    enforcer = DeterminismEnforcer(
        level=DeterminismLevel.STRICT,
        seeds=RandomSeeds(global_seed=42)
    )
    
    # Mock Blender scene
    scene = mock_blender_scene()
    
    # Should pass
    assert enforcer.enforce(scene) == True
    
def test_determinism_violation():
    enforcer = DeterminismEnforcer(
        level=DeterminismLevel.STRICT,
        seeds=RandomSeeds(global_seed=42)
    )
    
    # Scene with Eevee (non-deterministic)
    scene = mock_blender_scene(engine="BLENDER_EEVEE")
    
    # Should raise violation
    with pytest.raises(DeterminismViolationError):
        enforcer.enforce(scene)
```

### Integration Tests

```python
def test_full_pipeline():
    spec_path = Path("test_dataset_spec.json")
    output_dir = Path("test_output")
    
    pipeline = DatasetCICDPipeline(
        spec_path=spec_path,
        output_dir=output_dir,
        ci_mode=True
    )
    
    exit_code = pipeline.run()
    
    assert exit_code == 0
    assert (output_dir / "dataset_v*.json").exists()
    
    # Verify reproducibility
    manifest = load_manifest(output_dir / "dataset_v*.json")
    assert manifest["determinism_report"]["validated"] == True
```

---

## Monitoring & Metrics

### Prometheus Metrics (Future)

```python
from prometheus_client import Counter, Histogram, Gauge

dataset_builds_total = Counter(
    "dataset_builds_total",
    "Total dataset builds",
    ["status", "dataset_name"]
)

dataset_build_duration = Histogram(
    "dataset_build_duration_seconds",
    "Dataset build duration",
    ["dataset_name"]
)

determinism_violations = Counter(
    "determinism_violations_total",
    "Total determinism violations",
    ["violation_type", "severity"]
)

# Record metrics
dataset_builds_total.labels(status="success", dataset_name=dataset_name).inc()
dataset_build_duration.labels(dataset_name=dataset_name).observe(duration)
```

---

## Configuration Management

### Environment Variables

```bash
# Set determinism level
export MAYSKULL_DETERMINISM_LEVEL="strict"

# Set registry database location
export MAYSKULL_REGISTRY_DB="/path/to/registry.db"

# Set storage backend
export MAYSKULL_STORAGE_BACKEND="s3"
export MAYSKULL_S3_BUCKET="mayskull-datasets"

# Set credentials
export AWS_ACCESS_KEY_ID="..."
export AWS_SECRET_ACCESS_KEY="..."
```

### Configuration File

```yaml
# mayskull_dataset_cicd.yml
determinism:
  default_level: "strict"
  global_seed: 42
  enforce_cpu_only: true

storage:
  default_backend: "local"
  local_path: "/mnt/datasets"
  s3_bucket: "mayskull-datasets"
  s3_region: "us-west-2"

ci:
  timeout_seconds: 21600
  max_retries: 1
  fail_on_regression: false

registry:
  database_path: "/var/lib/mayskull/registry.db"
  backup_enabled: true
  backup_interval_hours: 24
```

---

## Best Practices

1. **Always version your source assets**
   - Use SHA-256 hashes in dataset specs
   - Store assets in version control (Git LFS)

2. **Run regression tests against baselines**
   - Keep baseline manifests for comparison
   - Define appropriate regression thresholds

3. **Use STRICT mode for production datasets**
   - Ensures bit-for-bit reproducibility
   - Critical for ML training datasets

4. **Archive manifests and lineage**
   - Store all manifests permanently
   - Maintain lineage database backups

5. **Monitor build performance**
   - Track build times for regressions
   - Optimize hot paths in pipeline

6. **Document dataset intent**
   - Clear descriptions in metadata
   - Tag datasets for searchability

7. **Implement dataset expiration policies**
   - Deprecate outdated versions
   - Archive unused datasets

8. **Test locally before CI**
   - Validate specs before committing
   - Run small test builds first

---

## Troubleshooting

### Common Issues

**Q: "Determinism violation: Eevee is non-deterministic"**
A: Change render engine to Cycles in dataset spec:
```json
"render_settings": {
  "engine": "CYCLES"
}
```

**Q: "Asset hash mismatch"**
A: Asset file was modified. Either:
1. Update hash in spec to match new file
2. Restore original asset file

**Q: "Build timeout in CI"**
A: Increase budget or optimize:
```json
"budget": {
  "max_duration_seconds": 43200  // Increase to 12 hours
}
```

**Q: "Out of memory"**
A: Reduce render load:
```json
"render_settings": {
  "samples": 64,  // Reduce from 128
  "resolution": {
    "width": 1280,  // Reduce from 1920
    "height": 720
  }
}
```

---

## Support

- **Documentation**: [DeterministicDatasetCICDMode.md](dataset_cicd/DeterministicDatasetCICDMode.md)
- **Examples**: [dataset_cicd/examples/](dataset_cicd/examples/)
- **Issues**: GitHub Issues
- **Email**: datasets@mayskull.io

---

## License

MIT License - See LICENSE file for details
